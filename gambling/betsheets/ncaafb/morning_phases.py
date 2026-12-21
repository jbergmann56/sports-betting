"""Price each fresh main contract with two frozen research releases after R13 seals."""
import hashlib
import json
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory

from scripts.research import ncaafb_p6 as p6
from scripts.research import ncaafb_p6_report as report
from scripts.research import ncaafb_p7 as p7
from scripts.research.ncaafb_p7_prices import forecast

from ..ncaafb_daily import render_ledger, write_views
from . import morning_challenger as challenger, morning_report
from .bowl_inputs import save, stamp
from .bowl_tracking import movements
from .bowls import game_coverage, write_csv

PHASES = morning_report.PHASES
CALIBRATION_SHA = "a3b8ad757f73fd8412a58d61a0f6799bc7c2d4625e791ef8e9c083a1f6ce8a76"
# Only quote, schedule and external comparison evidence may transfer to a new signal.
SHARED = (
    "date tip matchup period market side selection line odds quote_source event_id start_utc "
    "description matchup_status espn_id espn_start book_notes quote_id market_id outcome_id "
    "quote_status source_attempt_id quote_as_of_utc received_utc"
).split()


def parameters(root):
    blob = (root / "phase6_20261219_verified/model.json").read_bytes()
    calibration = (root / "phase7_20261219/commitment/calibration.json").read_bytes()
    if hashlib.sha256(calibration).hexdigest() != CALIBRATION_SHA:
        raise ValueError("Phase 7 calibration hash mismatch")
    params = json.loads(calibration)["2026"]
    if params["version"] != p7.VERSION or params["production"] != "NO" or params["target_year"] != 2026:
        raise ValueError("Unexpected Phase 7 release")
    return p6.Model(blob), params


def research_rows(loaded, model, params, clock):
    receipt, originals, quotes = loaded[:3]
    index = {report.key(r): r for r in originals}
    if len(index) != receipt["listed_events"] * 6:
        raise ValueError("R13 contract count mismatch")
    for base in report.forecasts(model, loaded, clock):
        key = report.key(base)
        ref = index.pop(key)
        reason = base["reason"]
        if stamp(clock) >= stamp(ref["start_utc"]):
            raise ValueError("Kickoff during comparison")
        if ref["status_reason"] in ("MISSING_OR_INCONSISTENT_PAIR", "INCOMPLETE_QUOTE_ID"):
            reason = ref["status_reason"]
        values = {}
        if base["status"] == "SCORED_EV" and not reason:
            try:
                values = forecast(model, params, quotes[key], base["strength_diff"], base["expected_points_input"])
            except ValueError as exc:
                # A candidate support failure must never suppress the original or Phase 6.
                values = {"blocked": str(exc)}
        for version in PHASES:
            candidate = version == p7.VERSION
            block = reason or (values.get("blocked") if candidate else None)
            if base["status"] != "SCORED_EV" and not block:
                block = "NO_VERIFIED_FORECAST"
            row = {k: "" for k in ref}
            row.update({k: v for k, v in ref.items() if k in SHARED or k.startswith("published_spplus_")})
            row.update(model_version=version, tier="Unscored" if block else "Research only",
                       scope="MORNING_RESEARCH_COMPARISON", production="NO", score_utc=clock,
                       status=block or "RESEARCH_ONLY", status_reason=block or "Research only, zero allocation",
                       feature_source="P6 retrospective regular-season inputs through " + receipt["feature_cutoff"],
                       numeric_score_status="UNSCORED" if block else "SCORED_EV",
                       baseline_status="NO_VERIFIED_SPPLUS", cash_attribution_status="NO_VERIFIED_PREBET_LINK")
            if not block:
                for field in ("p_win", "p_push", "p_loss", "ev", "full_kelly", "adjusted_kelly"):
                    if values.get("raw_" + field, base[field]) != base[field]:
                        raise ValueError("Phase 6 reproduction failure")
                    row[field] = values["cal_" + field] if candidate else base[field]
            yield row
    if index:
        raise ValueError("Unaccounted contract")


def daily_changes(root, run, selection, added):
    previous = []
    for path in sorted(root.glob("????-??-??/*/daily_betsheet/receipt.json"), reverse=True):
        if path.parent.parent == run:
            continue
        info = json.loads(path.read_bytes())
        if stamp(info["selection_utc"]) < stamp(selection):
            previous = [r for r in p6.read(path.parent / "all.csv", info["files"]["all.csv"])
                        if r["model_version"] in PHASES]
            break
    return list(movements(previous, added)) if previous else []


def publish_daily(paths, run):
    """Publish the combined morning sheet. A failure leaves the original receipt usable."""
    from .morning_view import write_board

    target = run / "daily_betsheet"
    if target.exists():
        raise FileExistsError(target)
    root = paths.data_dir / "daily/NCAAFB"
    parent = p6.sha(run / "run_receipt.json")
    model, params = parameters(root)
    loaded = report.load_run(run, paths.captures)
    receipt, originals = loaded[:2]
    clock = report.now()
    if stamp(clock) < stamp(receipt["score_utc"]):
        raise ValueError("Invalid score clock")
    added = list(research_rows(loaded, model, params, clock))
    if len(added) != 12 * receipt["listed_events"]:
        raise ValueError("Incomplete Phase 6/7 ledger")
    # Validate only priced pairs. Independent unavailable sides stay explicitly unscored.
    for version in PHASES:
        scored = [dict(r, status="SCORED_EV") for r in added
                  if r["model_version"] == version and r["numeric_score_status"] == "SCORED_EV"]
        report.check_pairs(scored)
    rows = sorted(originals + added, key=lambda r: (r["start_utc"], r["event_id"], r["market"], r["side"]))
    # Use a consistent numeric representation for coverage without rewriting the original ledger.
    coverage = list(game_coverage([dict(r, ev=report.number(r["ev"])) for r in rows], expected_rows=22))
    positive = [r for r in rows if (report.number(r["ev"]) or 0) > 0]
    changes = p6.read(run / "changes.csv") if "changes.csv" in receipt["files"] else []
    changes.extend(daily_changes(root, run, receipt["selection_utc"], added))
    summary = dict(mode="DAILY_RESEARCH", scope="R13_PLUS_PHASE_6_AND_7", production="NO",
                   selection_utc=receipt["selection_utc"], score_utc=clock, capture=receipt["capture"],
                   scheduled_games=receipt["scheduled_games"], listed_events=receipt["listed_events"],
                   model_rows=len(rows), positive_rows=len(positive), original_rows=len(originals),
                   contracts=len({report.key(r) for r in rows}),
                   positive_contracts=len({report.key(r) for r in positive}),
                   **Counter(r["numeric_score_status"] for r in rows))
    for version, label in PHASES.items():
        group = [r for r in added if r["model_version"] == version]
        summary[label] = dict(release=version, scored=sum(r["ev"] != "" for r in group),
                              positive=sum((r["ev"] or 0) > 0 for r in group))
    forecasts, summary[challenger.TITLE] = challenger.projections(root, run, loaded)
    summary["positive_ev_summary"] = morning_report.positive_summary(rows, PHASES)
    with TemporaryDirectory(dir=run) as staging:
        dest = Path(staging) / "daily_betsheet"
        dest.mkdir()
        write_csv(dest / "postseason_challenger.csv", forecasts)
        write_csv(dest / "all.csv", rows)
        write_csv(dest / "positive_ev.csv", positive, list(rows[0]))
        write_csv(dest / "coverage.csv", coverage)
        if changes:
            write_csv(dest / "changes.csv", changes)
        chat, export, presentation = render_ledger(dest / "all.csv", research_models=PHASES)
        if chat["eligible_records"] != len(positive) or len(export["rows"]) != len(rows):
            raise ValueError("Presentation parity failed")
        export["game_coverage"] = coverage
        # Earlier sealed runs stored R13 views directly beside the ledger.
        original = "original_r13/complete_export.json"
        export_path = original if original in receipt["files"] else "complete_export.json"
        reports = json.loads((run / export_path).read_bytes())["reports"]
        reports["Changes"] = [r for r in changes if r["change"] != "UNCHANGED" or r["signal"]]
        export["reports"] = {challenger.TITLE: forecasts, **reports}
        write_views(dest, chat, export, summary | presentation, True)
        write_board(dest, rows, changes, summary, PHASES, forecasts)
        if p6.sha(run / "run_receipt.json") != parent or any(
                p6.sha(run / f) != digest for f, digest in receipt["files"].items()):
            raise ValueError("Changed original evidence")
        published = report.now()
        if any(stamp(published) >= stamp(r["start_utc"]) for r in added):
            raise ValueError("Kickoff during publication")
        save(dest / "receipt.json", dict(summary, parent_sha256=parent,
             implementation={f.name: p6.sha(f) for f in (
                 Path(__file__), Path(challenger.__file__), Path(__file__).with_name("morning_view.py"),
                 Path(morning_report.__file__), Path(p6.__file__),
                 Path(report.__file__), Path(p7.__file__), Path(p7.__file__).with_name("ncaafb_p7_prices.py"))},
             phase6_sha256=p6.MODEL_SHA, phase7_sha256=CALIBRATION_SHA,
             feature_cutoff=receipt["feature_cutoff"], published_utc=published,
             files={p.name: p6.sha(p) for p in dest.iterdir()}))
        dest.rename(target)
    return dict(summary, workbook=str(target / "standardized_betsheet.xlsx"),
                interactive=str(target / "betsheet.html"), ledger=str(target / "all.csv"))
