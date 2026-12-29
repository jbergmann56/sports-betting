"""Price frozen research releases on eligible contracts after R13 seals."""
import hashlib
import json
import math
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory

from gambling.models.base import SCORED, ScoreRow
from gambling.scoring import pricing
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


def research_record(ref, version, clock, block, source):
    row = {k: "" for k in ref}
    row.update({k: v for k, v in ref.items() if k in SHARED or k.startswith("published_spplus_")})
    row.update(model_version=version, tier="Unscored" if block else "Research only",
               scope="MORNING_RESEARCH_COMPARISON", production="NO", score_utc=clock,
               status=block or "RESEARCH_ONLY", status_reason=block or "Research only, zero allocation",
               feature_source=source, numeric_score_status="UNSCORED" if block else "SCORED_EV",
               baseline_status="NO_VERIFIED_SPPLUS", cash_attribution_status="NO_VERIFIED_PREBET_LINK")
    return row


def challenger_row(ref, quote, game, selection, clock):
    """Use the sealed away win probability and its complement on verified two-way ML only."""
    source = f"Postseason W8 through {game['feature_cutoff']} sealed {game['sealed_utc']}"
    try:
        if game["Source status"] != "FORECAST":
            raise ValueError(game["Source status"])
        if ref["market"] != "Moneyline" or ref["period"] != "Full Game" or ref["line"]:
            raise ValueError("BLOCKED_UNSUPPORTED_MARKET")
        if (ref["event_id"] != game["event_id"] or ref["espn_id"] != game["espn_id"]
                or ref["start_utc"] != game["Time CT"] or ref["side"] not in ("Away", "Home")
                or ref["selection"] != game["Matchup"].split(" @ ")[int(ref["side"] == "Home")]):
            raise ValueError("BLOCKED_IDENTITY")
        if ref["status_reason"] in ("MISSING_OR_INCONSISTENT_PAIR", "INCOMPLETE_QUOTE_ID"):
            raise ValueError(ref["status_reason"])
        reason = report.eligible(quote)
        if reason:
            raise ValueError(reason)
        if not (stamp(game["feature_cutoff"]) <= stamp(game["sealed_utc"]) <= stamp(quote["snapshot_as_of_utc"])
                and stamp(quote["received_utc"]) <= stamp(selection) <= stamp(clock) < stamp(ref["start_utc"])):
            raise ValueError("BLOCKED_QUOTE_TIMING")
        odds = float(ref["odds"])
        if not math.isfinite(odds) or abs(odds) < 100:
            raise ValueError("BLOCKED_INVALID_PRICE")
        win = game[ref["side"] + " win"]
        loss = game["Home win" if ref["side"] == "Away" else "Away win"]
        score = ScoreRow(challenger.VERSION, ref["quote_id"], SCORED, p_win=win, p_push=0.0, p_loss=loss)
        value = pricing.price(score, odds)
    except (KeyError, IndexError, TypeError, ValueError) as exc:
        return research_record(ref, challenger.VERSION, clock, str(exc) or "BLOCKED_INVALID_INPUT", source)
    row = research_record(ref, challenger.VERSION, clock, None, source)
    row.update(p_win=win, p_loss=loss, p_push=0.0, ev=value.ev, full_kelly=value.full_kelly, adjusted_kelly=0.0)
    return row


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
            row = research_record(ref, version, clock, block,
                                  "P6 retrospective regular-season inputs through " + receipt["feature_cutoff"])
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
                        if r["model_version"] in morning_report.RESEARCH]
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
    forecasts, study = challenger.projections(root, run, loaded)
    models = PHASES
    # Never replay new pricing on snapshots from before this release existed.
    if study.get("sealed_utc") and stamp(study["sealed_utc"]) <= stamp(receipt["selection_utc"]):
        models = morning_report.RESEARCH
        by_event = {g["event_id"]: g for g in forecasts}
        added.extend(challenger_row(r, loaded[2][report.key(r)], by_event[r["event_id"]],
                                    receipt["selection_utc"], clock)
                     for r in originals if r["market"] == "Moneyline")
    # Validate only priced pairs. Independent unavailable sides stay explicitly unscored.
    for version in models:
        scored = [dict(r, status="SCORED_EV") for r in added
                  if r["model_version"] == version and r["numeric_score_status"] == "SCORED_EV"]
        report.check_pairs(scored)
    rows = sorted(originals + added, key=lambda r: (r["start_utc"], r["event_id"], r["market"], r["side"]))
    # Use a consistent numeric representation for coverage without rewriting the original ledger.
    coverage = list(game_coverage([dict(r, ev=report.number(r["ev"])) for r in rows], expected_rows=24 if challenger.VERSION in models else 22))
    from . import cash_view, master_sheet, model_comparison
    rows, cash = cash_view.apply(rows, paths.data_dir / "accounts" / "accounts.sqlite")
    positive = [r for r in rows if (report.number(r["ev"]) or 0) > 0]
    consensus = morning_report.consensus_indices(rows)
    changes = p6.read(run / "changes.csv") if "changes.csv" in receipt["files"] else []
    changes.extend(daily_changes(root, run, receipt["selection_utc"], added))
    summary = dict(mode="DAILY_RESEARCH", scope="R13_PLUS_PHASE_6_AND_7" + ("_W8_ML" if challenger.VERSION in models else ""), production="NO",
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
    summary["postseason_champion"] = any(map(model_comparison.champion, rows))
    summary["cash_windows"] = cash
    summary["consensus_selections"] = len(consensus) // len(morning_report.CONSENSUS_MODELS)
    summary[challenger.TITLE] = study
    summary["positive_ev_summary"] = morning_report.positive_summary(rows, PHASES)
    with TemporaryDirectory(dir=run) as staging:
        dest = Path(staging) / "daily_betsheet"
        dest.mkdir()
        write_csv(dest / "postseason_challenger.csv", forecasts)
        write_csv(dest / "all.csv", rows)
        write_csv(dest / "positive_ev.csv", positive, list(rows[0]))
        write_csv(dest / morning_report.CONSENSUS_FILES[0], [rows[i] for i in consensus], list(rows[0]))
        write_csv(dest / "coverage.csv", coverage)
        if changes:
            write_csv(dest / "changes.csv", changes)
        chat, export, presentation = render_ledger(dest / "all.csv", research_models=models)
        if chat["eligible_records"] != len(positive) or len(export["rows"]) != len(rows):
            raise ValueError("Presentation parity failed")
        export["game_coverage"] = coverage
        export["consensus_indices"] = consensus
        # Earlier sealed runs stored R13 views directly beside the ledger.
        original = "original_r13/complete_export.json"
        export_path = original if original in receipt["files"] else "complete_export.json"
        reports = json.loads((run / export_path).read_bytes())["reports"]
        reports["Changes"] = [r for r in changes if r["change"] != "UNCHANGED" or r["signal"]]
        accounts_db = paths.data_dir / "accounts" / "accounts.sqlite"
        master = master_sheet.combined(rows, changes, accounts_db, export)
        write_csv(dest / "master_betsheet_pos_ev.csv", master[master_sheet.SHEET][:-1],
                  [*master_sheet.STANDARD, *master_sheet.ADDITIONS, master_sheet.CONSENSUS])
        export["reports"] = {**master, challenger.TITLE: forecasts, **reports,
                             **model_comparison.report_tables(rows),
                             **cash_view.report_tables(rows, accounts_db)}
        write_views(dest, chat, export, summary | presentation, True)
        write_board(dest, rows, changes, summary, models, forecasts, consensus, export["rows"])
        if p6.sha(run / "run_receipt.json") != parent or any(
                p6.sha(run / f) != digest for f, digest in receipt["files"].items()):
            raise ValueError("Changed original evidence")
        published = report.now()
        if any(stamp(published) >= stamp(r["start_utc"]) for r in added):
            raise ValueError("Kickoff during publication")
        save(dest / "receipt.json", dict(summary, parent_sha256=parent,
             implementation={f.name: p6.sha(f) for f in (
                 Path(__file__), Path(challenger.__file__), Path(pricing.__file__), Path(__file__).with_name("morning_view.py"),
                 Path(morning_report.__file__), Path(master_sheet.__file__), Path(cash_view.__file__),
                 Path(model_comparison.__file__), Path(p6.__file__),
                 Path(report.__file__), Path(p7.__file__), Path(p7.__file__).with_name("ncaafb_p7_prices.py"))},
             phase6_sha256=p6.MODEL_SHA, phase7_sha256=CALIBRATION_SHA,
             feature_cutoff=receipt["feature_cutoff"], published_utc=published,
             files={p.name: p6.sha(p) for p in dest.iterdir()}))
        dest.rename(target)
    from ...accounts.freshness import ct_day, record_run   # receipt outside the sealed run; never fatal
    summary = dict(summary, cash_receipt=record_run(
        "NCAAFB", slate_date=ct_day(summary.get("selection_utc")), run_id=Path(run).name,
        accounts_db=accounts_db, data_dir=paths.data_dir, run_dir=target,
        published=[p.name for p in target.iterdir()]).get("freshness_status"))
    return dict(summary, workbook=str(target / "standardized_betsheet.xlsx"),
                interactive=str(target / "betsheet.html"), ledger=str(target / "all.csv"))
