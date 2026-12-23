"""Weekly P&L package for ChatGPT (docs/betsheets/attribution-spec.md section 6; format agreed with ChatGPT 2026-12-09).

It runs after the Tuesday import, cleanse and link. It writes, to a folder per export date (Google Drive by default):

* tickets.csv: the authoritative actual cash, one row per ticket of the import, with its primary attribution;
* segment_pnl.csv: original pre-bet attribution by sport x release x market x segment x kind (signal / against_model),
  for the report week and to date: bets, stake, P&L, expected P&L, price-difference bets, observed W/L/P and the sums
  of predicted win and push probabilities (calibration);
* user_paste_links.csv and user_paste_segment_pnl.csv: ``user_paste_prebet`` links (linker /8, table
  ``ticket_paste_links``) and their segments by the same keys: research only, user-pasted runs without a Bovada quote
  time, never cash and never in segment_pnl.csv;
* lookback_pnl.csv: the latest look-back reports by the same keys, retrospective only (never cash);
* ticket_sheet_links.csv: every link (ticket -> run, row, chronology, quoted and placed line and price);
* unattributed.csv: every ticket whose primary link is not a signal, with a reason code;
* MANIFEST.json: export cutoff, report week, to-date start, reconciliation and SHA-256 of every file.

Weeks are Monday-Sunday by settlement date in America/Chicago. The report week is the last complete week before the
export cutoff; settlements after it are counted to date and listed in the manifest as the partial week.
A ticket can sit in several analytical views (D3), but its cash counts once: tickets.csv and the primary links.
Account data: written to the destination folder only, never to the repository.
"""
from __future__ import annotations

import csv
import hashlib
import json
import sqlite3
from contextlib import closing
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Optional
from zoneinfo import ZoneInfo

from gambling.accounts import paste_links
from gambling.accounts.sheet_links import AGAINST_MODEL_CODES, COLUMNS, PASTE_COLUMNS, SIGNAL_CLASSES, current_linker

REPORT = "gambling.accounts.weekly_report/4"   # /4: user_paste_segment_pnl.csv
CT = ZoneInfo("America/Chicago")
WINDOWS = ("week", "to_date")


def _write(path: Path, rows: list[dict], fields: list[str]) -> None:
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields, lineterminator="\n", extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def _sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def _usd(cents) -> Optional[float]:
    return None if cents is None else round(cents / 100, 2)


def _ts(v) -> Optional[datetime]:
    return datetime.fromisoformat(str(v).replace("Z", "+00:00")).astimezone(timezone.utc) if v else None


def _ct_date(v) -> Optional[date]:
    t = _ts(v)
    return t.astimezone(CT).date() if t else None


def _monday(d: date) -> date:
    return d - timedelta(days=d.weekday())


def report_week(cutoff_utc: datetime) -> tuple[date, date]:
    """The last complete Monday-Sunday week (Central) whose Sunday ends at or before the export cutoff."""
    monday = _monday(cutoff_utc.astimezone(CT).date())        # the cutoff's own (incomplete) week starts here
    return monday - timedelta(days=7), monday - timedelta(days=1)


COUNTERS = ("bets", "stake_cents", "pnl_cents", "price_diff_bets", "wins", "losses", "pushes", "prob_bets",
            "prob_stake_cents", "prob_pnl_cents", "prob_wins", "prob_losses", "prob_pushes", "uncovered_bets",
            "uncovered_stake_cents", "uncovered_pnl_cents", "decisive_bets", "decisive_wins")


def _segment_rows(links: list[dict], week: tuple[date, date], signal_classes=SIGNAL_CLASSES,
                  against_codes=AGAINST_MODEL_CODES, basis: str = "original_prebet",
                  price_diff: str = "SHEET_SIGNAL_PRICE_DIFF") -> list[dict]:
    """Per release view and window: all-ticket cash, and the expectation-covered cohort on exactly the same tickets
    (PR #73 G1). Expected P&L and its residual are only ever compared with that cohort's realized P&L; uncovered
    tickets are reported apart, never as zero expectation. Decisive-outcome calibration (G2) is its own cohort."""
    seg: dict = {}
    seen: set = set()
    for lk in links:                                  # per-release views (D3): every signal and against-model link
        if lk["ticket_status"] != "SETTLED":
            continue
        if lk.get("attribution_basis", "original_prebet") != basis:
            continue
        if lk["attribution_class"] in signal_classes:
            kind = "signal"
        elif lk["reason_code"] in against_codes:
            kind = "against_model"
        else:
            continue
        k = (lk["sport"], lk["release_id"], lk["market"], lk["segment"], kind)
        if (k, lk["bovada_reference"]) in seen:           # one ticket once per view
            continue
        seen.add((k, lk["bovada_reference"]))
        a = seg.setdefault(k, {f"{w}_{m}": 0 for w in WINDOWS for m in COUNTERS})
        settled = _ct_date(lk["settled_utc"])
        stake, pnl, res = lk["risk_cents"] or 0, lk["net_pnl_cents"] or 0, lk["result"]
        covered = lk["p_win_scored"] is not None and lk["ev_placed"] is not None
        pd = lk.get("p_win_decisive_scored")
        for w in WINDOWS:
            if w == "week" and not (settled and week[0] <= settled <= week[1]):
                continue
            a[f"{w}_bets"] += 1
            a[f"{w}_stake_cents"] += stake
            a[f"{w}_pnl_cents"] += pnl
            a[f"{w}_price_diff_bets"] += lk["attribution_class"] == price_diff
            a[f"{w}_wins"] += res == "WIN"
            a[f"{w}_losses"] += res == "LOSS"
            a[f"{w}_pushes"] += res == "PUSH"
            if covered:
                a[f"{w}_prob_bets"] += 1
                a[f"{w}_prob_stake_cents"] += stake
                a[f"{w}_prob_pnl_cents"] += pnl
                a[f"{w}_prob_wins"] += res == "WIN"
                a[f"{w}_prob_losses"] += res == "LOSS"
                a[f"{w}_prob_pushes"] += res == "PUSH"
                a[f"{w}_expected"] = a.get(f"{w}_expected", 0.0) + stake / 100 * lk["ev_placed"]
                a[f"{w}_sum_p_win"] = a.get(f"{w}_sum_p_win", 0.0) + lk["p_win_scored"]
                a[f"{w}_sum_p_push"] = a.get(f"{w}_sum_p_push", 0.0) + (lk["p_push_scored"] or 0)
            else:
                a[f"{w}_uncovered_bets"] += 1
                a[f"{w}_uncovered_stake_cents"] += stake
                a[f"{w}_uncovered_pnl_cents"] += pnl
            if pd is not None and res in ("WIN", "LOSS"):
                a[f"{w}_decisive_bets"] += 1
                a[f"{w}_decisive_wins"] += res == "WIN"
                a[f"{w}_sum_p_win_decisive"] = a.get(f"{w}_sum_p_win_decisive", 0.0) + pd
    out = []
    for k, a in sorted(seg.items(), key=lambda kv: tuple(str(x) for x in kv[0])):
        row = {"sport": k[0], "release_id": k[1], "market": k[2], "segment": k[3], "kind": k[4],
               "attribution_basis": basis}
        for w in WINDOWS:
            row.update({f"{w}_bets": a[f"{w}_bets"], f"{w}_stake_usd": _usd(a[f"{w}_stake_cents"]),
                        f"{w}_pnl_usd": _usd(a[f"{w}_pnl_cents"]),
                        # null (not zero) when no bet in the group had a usable model probability
                        f"{w}_expected_pnl_usd": round(a[f"{w}_expected"], 2) if f"{w}_expected" in a else None,
                        f"{w}_price_diff_bets": a[f"{w}_price_diff_bets"], f"{w}_wins": a[f"{w}_wins"],
                        f"{w}_losses": a[f"{w}_losses"], f"{w}_pushes": a[f"{w}_pushes"],
                        f"{w}_prob_bets": a[f"{w}_prob_bets"],
                        f"{w}_sum_p_win": round(a[f"{w}_sum_p_win"], 6) if f"{w}_sum_p_win" in a else None,
                        f"{w}_sum_p_push": round(a[f"{w}_sum_p_push"], 6) if f"{w}_sum_p_push" in a else None,
                        f"{w}_prob_stake_usd": _usd(a[f"{w}_prob_stake_cents"]),
                        f"{w}_prob_pnl_usd": _usd(a[f"{w}_prob_pnl_cents"]),
                        f"{w}_prob_wins": a[f"{w}_prob_wins"], f"{w}_prob_losses": a[f"{w}_prob_losses"],
                        f"{w}_prob_pushes": a[f"{w}_prob_pushes"],
                        # realized minus expected on exactly the covered tickets; null when none is covered
                        f"{w}_residual_pnl_usd": round(a[f"{w}_prob_pnl_cents"] / 100 - a[f"{w}_expected"], 2)
                        if f"{w}_expected" in a else None,
                        f"{w}_uncovered_bets": a[f"{w}_uncovered_bets"],
                        f"{w}_uncovered_stake_usd": _usd(a[f"{w}_uncovered_stake_cents"]),
                        f"{w}_uncovered_pnl_usd": _usd(a[f"{w}_uncovered_pnl_cents"]),
                        f"{w}_decisive_bets": a[f"{w}_decisive_bets"], f"{w}_decisive_wins": a[f"{w}_decisive_wins"],
                        f"{w}_sum_p_win_decisive": round(a[f"{w}_sum_p_win_decisive"], 6)
                        if f"{w}_sum_p_win_decisive" in a else None})
        out.append(row)
    return out


SEGMENT_FIELDS = ["sport", "release_id", "market", "segment", "kind", "attribution_basis"] + [
    f"{w}_{m}" for w in WINDOWS for m in ("bets", "stake_usd", "pnl_usd", "expected_pnl_usd", "price_diff_bets",
                                          "wins", "losses", "pushes", "prob_bets", "sum_p_win", "sum_p_push",
                                          "prob_stake_usd", "prob_pnl_usd", "prob_wins", "prob_losses", "prob_pushes",
                                          "residual_pnl_usd", "uncovered_bets", "uncovered_stake_usd",
                                          "uncovered_pnl_usd", "decisive_bets", "decisive_wins",
                                          "sum_p_win_decisive")]
LOOKBACK_FIELDS = ["sport", "report", "kind", "attribution_basis", "release_id", "legacy_label", "aggregation_level",
                   "window", "additive", "market", "segment", "nfl_week", "bets", "stake_usd", "pnl_usd",
                   "expected_pnl_usd", "wins", "losses", "pushes", "prob_bets", "prob_stake_usd", "prob_pnl_usd",
                   "sum_p_win", "sum_p_push", "decisive_bets", "decisive_wins", "sum_p_win_decisive", "basis"]


def _registry_roles(data_dir: Path) -> dict:
    """{release_id: role} from the scoring database's registry, read-only; {} when it is not there."""
    db = Path(data_dir) / "gambling.sqlite"
    if not db.is_file():
        return {}
    try:
        with closing(sqlite3.connect(db.resolve().as_uri() + "?mode=ro", uri=True)) as con:
            return dict(con.execute("SELECT release_id, role FROM current_release_status"))
    except sqlite3.Error:
        return {}


ROLE_BASIS = {"CHAMPION": "retrospective_champion", "CHALLENGER": "retrospective_challenger",
              "SHADOW": "retrospective_shadow"}


def _lookback_basis(release: str, v: dict, roles: dict) -> str:
    """The report's own label first; else the release's registry role; else the NFL report's labels."""
    if v.get("attribution_basis"):
        return v["attribution_basis"]
    if release in roles:
        return ROLE_BASIS.get(roles[release], "retrospective_unlabelled")
    if release.startswith("slate_champion"):
        return "retrospective_champion"
    if release.startswith("stale_champion"):
        return "retrospective_shadow"     # NFL: the former champion, now SHADOW
    return "retrospective_unlabelled"


def _lookback_rows(data_dir: Path) -> list[dict]:
    look, latest, roles = [], {}, _registry_roles(data_dir)
    for rep in sorted(Path(data_dir).glob("accounts/reports/retro-*")):     # newest look-back report per sport
        if (rep / "segments.json").is_file():
            latest[rep.name.split("-")[1]] = rep
    for sport, rep in sorted(latest.items()):
        data = json.loads((rep / "segments.json").read_text(encoding="utf-8"))
        for kind, block in (("release_tier", "segments"), ("broad_v3_research", "research_segments")):
            for key, v in (data.get(block) or {}).items():
                parts = key.split("|")
                structured = "release_id" in v and "aggregation_level" in v      # NFL retro /PR #73 G3 records
                release = v["release_id"] if structured else parts[0]
                look.append({"sport": sport.upper(), "report": rep.name, "kind": kind,
                             "attribution_basis": _lookback_basis(release, v, roles), "release_id": release,
                             "legacy_label": v.get("legacy_label"),
                             "aggregation_level": v["aggregation_level"] if structured else "RELEASE_MARKET_SEGMENT",
                             "window": v.get("window", "TO_DATE_OF_IMPORT"), "additive": v.get("additive", True),
                             "market": v["market"] if structured else (parts[1] if len(parts) > 1 else ""),
                             "segment": v["tier"] if structured else "|".join(parts[2:]),
                             "nfl_week": v.get("nfl_week") if structured else None,
                             "prob_stake_usd": v.get("prob_stake"), "prob_pnl_usd": v.get("prob_pnl"),
                             "decisive_bets": v.get("decisive_bets"), "decisive_wins": v.get("decisive_wins"),
                             "sum_p_win_decisive": v.get("sum_p_win_decisive"),
                             "bets": v.get("n"), "stake_usd": v.get("stake"), "pnl_usd": v.get("pnl"),
                             "expected_pnl_usd": v.get("expected_pnl"), "wins": v.get("wins"),
                             "losses": v.get("losses"), "pushes": v.get("pushes"), "prob_bets": v.get("prob_bets"),
                             "sum_p_win": v.get("sum_p_win"), "sum_p_push": v.get("sum_p_push"),
                             "basis": "RETROSPECTIVE_CURRENT_AUTHORITY: re-scored after the fact; never cash, never "
                                      "replaces the original pre-bet attribution"})
    return look


def weekly_report(accounts_db: Path, data_dir: Path, dest_root: Path, now: Optional[datetime] = None) -> dict:
    now = now or datetime.now(timezone.utc)
    with closing(sqlite3.connect(Path(accounts_db).resolve().as_uri() + "?mode=ro", uri=True)) as con:
        con.row_factory = sqlite3.Row
        lr = con.execute("SELECT * FROM link_runs ORDER BY link_run_id DESC LIMIT 1").fetchone()
        if lr is None:
            raise RuntimeError("no link run yet: run `python -m gambling accounts link` after the import")
        rid = lr["accounts_run_id"]
        if not current_linker(lr["linker"]) or rid != con.execute("SELECT run_id FROM latest_passed_run").fetchone()[0]:
            raise RuntimeError("stale attribution evidence, rerun accounts link before reporting")
        links = [dict(r) for r in con.execute("SELECT * FROM ticket_sheet_links WHERE link_run_id=? "
                                              "ORDER BY placed_utc, bovada_reference, link_no", (lr["link_run_id"],))]
        has_paste = con.execute("SELECT 1 FROM sqlite_master WHERE name='ticket_paste_links'").fetchone()
        pasted = [dict(r) for r in con.execute("SELECT * FROM ticket_paste_links WHERE link_run_id=? "
                                               "ORDER BY placed_utc, bovada_reference, link_no",
                                               (lr["link_run_id"],))] if has_paste else []
        raw = [dict(r) for r in con.execute(
            "SELECT bovada_reference, sport, market, direction, away, home, selection, price_american, placed_utc, "
            "settled_utc, ticket_status, result, risk_cents, net_pnl_cents FROM c_raw_tickets WHERE run_id=? "
            "ORDER BY placed_utc, bovada_reference", (rid,))]
        cov = con.execute("SELECT min(from_utc), max(to_utc) FROM coverage_windows WHERE covers = 1").fetchone()
        dq = con.execute("SELECT status, gates_json FROM dq_runs WHERE run_id=?", (rid,)).fetchone()
        adjustments = [dict(r) for r in con.execute(
            "SELECT ledger_category, treatment, count(*) AS transactions, sum(delta_cents) AS wallet_delta_cents, "
            "sum(recognized_pnl_cents) AS recognized_pnl_cents FROM c_raw_non_sports WHERE run_id=? "
            "GROUP BY 1, 2 ORDER BY 1, 2", (rid,))]
    if cov[1] is None:
        raise RuntimeError("the import has no covered export window: nothing to date the report by")
    cutoff = _ts(cov[1])
    week = report_week(cutoff)
    primary = {lk["bovada_reference"]: lk for lk in links if lk["is_primary"]}
    out = Path(dest_root) / cutoff.astimezone(CT).date().isoformat()
    out.mkdir(parents=True, exist_ok=True)

    tickets = []
    for t in raw:
        p = primary.get(t["bovada_reference"], {})
        settled = _ct_date(t["settled_utc"])
        tickets.append({**t, "settled_date_ct": settled.isoformat() if settled else None,
                        "settlement_week_ct": _monday(settled).isoformat() if settled else None,
                        "stake_usd": _usd(t["risk_cents"]), "pnl_usd": _usd(t["net_pnl_cents"]),
                        "line_placed": p.get("line_placed"), "attribution_class": p.get("attribution_class"),
                        "reason_code": p.get("reason_code"), "release_id": p.get("release_id"),
                        "segment": p.get("segment")})
    _write(out / "tickets.csv", tickets, [
        "bovada_reference", "sport", "market", "direction", "away", "home", "selection", "line_placed",
        "price_american", "placed_utc", "settled_utc", "settled_date_ct", "settlement_week_ct", "ticket_status",
        "result", "stake_usd", "pnl_usd", "attribution_class", "reason_code", "release_id", "segment"])
    _write(out / "ticket_sheet_links.csv", links, list(COLUMNS) + ["is_primary"])
    seg_rows = _segment_rows(links, week)
    _write(out / "segment_pnl.csv", seg_rows, SEGMENT_FIELDS)
    # user_paste_prebet (linker /8): non-primary research links from user-pasted runs, never cash or primary counts
    _write(out / "user_paste_links.csv", pasted, list(PASTE_COLUMNS[1:]))
    _write(out / "user_paste_segment_pnl.csv",
           _segment_rows(pasted, week, paste_links.SIGNAL_CLASSES, paste_links.AGAINST_MODEL_CODES,
                         paste_links.BASIS, "PASTE_SIGNAL_PRICE_DIFF"), SEGMENT_FIELDS)
    unattr = [{**lk, "stake_usd": _usd(lk["risk_cents"]), "pnl_usd": _usd(lk["net_pnl_cents"])}
              for lk in primary.values() if lk["attribution_class"] not in SIGNAL_CLASSES]
    _write(out / "unattributed.csv", unattr, ["bovada_reference", "sport", "market", "attribution_class",
                                              "reason_code", "reason", "placed_utc", "settled_utc", "ticket_status",
                                              "result", "stake_usd", "pnl_usd"])
    _write(out / "lookback_pnl.csv", _lookback_rows(data_dir), LOOKBACK_FIELDS)

    # reconciliation: tickets.csv (raw import) == primary links, by ID, count, stake and cash P&L; cash counted once
    settled_raw = [t for t in raw if t["ticket_status"] == "SETTLED"]
    settled_primary = [lk for lk in primary.values() if lk["ticket_status"] == "SETTLED"]
    raw_ids = sorted(t["bovada_reference"] for t in raw)
    sig_pnl = sum(lk["net_pnl_cents"] or 0 for lk in settled_primary if lk["attribution_class"] in SIGNAL_CLASSES)
    other_pnl = sum(lk["net_pnl_cents"] or 0 for lk in settled_primary
                    if lk["attribution_class"] not in SIGNAL_CLASSES)
    checks = {
        "ticket_ids_match": raw_ids == sorted(primary),
        "one_primary_link_per_ticket": sum(lk["is_primary"] for lk in links) == len(primary) == len(raw),
        "stake_matches": sum(t["risk_cents"] for t in raw) == sum(lk["risk_cents"] or 0 for lk in primary.values()),
        "settled_pnl_matches": sum(t["net_pnl_cents"] or 0 for t in settled_raw) == sig_pnl + other_pnl,
        "import_passed_dq_gates": bool(dq) and dq["status"] == "PASSED",
    }
    gates = json.loads(dq["gates_json"]) if dq else {}
    after_week = [t for t in settled_raw if (_ct_date(t["settled_utc"]) or date.min) > week[1]]
    first_link = min((lk["placed_utc"] for lk in links if lk["attribution_class"] in SIGNAL_CLASSES
                      or lk["reason_code"] in AGAINST_MODEL_CODES), default=None)
    manifest = {
        "report": REPORT, "created_utc": now.isoformat(), "accounts_run_id": rid,
        "link_run_id": lr["link_run_id"], "linker": lr["linker"],
        "export": {"from_utc": cov[0], "cutoff_utc": cov[1]},
        "report_week": {"start_ct": week[0].isoformat(), "end_ct": week[1].isoformat(), "complete": True,
                        "basis": "Monday-Sunday by settlement date, America/Chicago"},
        "partial_week_after_report_week": {"from_ct": (week[1] + timedelta(days=1)).isoformat(),
                                           "through_cutoff_utc": cov[1], "settled_tickets": len(after_week),
                                           "pnl_usd": _usd(sum(t["net_pnl_cents"] or 0 for t in after_week)),
                                           "counted_in": "to_date only"},
        "to_date": {"cash_from_utc": cov[0], "through_cutoff_utc": cov[1],
                    "through_cutoff_ct": cutoff.astimezone(CT).strftime("%m/%d/%Y %I:%M %p CT"),
                    "first_attributed_placement_utc": first_link,
                    "note": "to_date sums every settled ticket of the import; sheet attribution exists only from each "
                            "sport's first recorded run"},
        "counts": json.loads(lr["counts_json"]), "tickets": len(raw),
        "reconciliation": {
            "tickets": len(raw), "settled_tickets": len(settled_raw),
            "stake_usd": _usd(sum(t["risk_cents"] for t in raw)),
            "settled_pnl_usd": _usd(sum(t["net_pnl_cents"] or 0 for t in settled_raw)),
            "signal_primary_pnl_usd": _usd(sig_pnl), "unattributed_primary_pnl_usd": _usd(other_pnl),
            "ticket_ids_sha256": hashlib.sha256("\n".join(raw_ids).encode()).hexdigest(),
            "checks": checks, "balanced": all(checks.values()),
            "raw_transaction_gates": {k: gates[k] for k in (
                "stake_total", "itemized_pnl", "sportsbook_account_pnl", "settled_ticket_rows_conserved",
                "raw_vs_baseline_pnl_mismatches", "raw_vs_baseline_stake_mismatches") if k in gates},
        },
        "accounting_adjustments": {
            "note": "Non-ticket wallet items, kept apart from sportsbook ticket P&L",
            "prior_adjustment": gates.get("prior_adjustment"), "non_sports": adjustments},
        "data_quality": {
            "links_by_archive_status": {k: sum(1 for lk in links if lk["run_key"] and lk["archive_status"] == k)
                                        for k in sorted({lk["archive_status"] for lk in links if lk["run_key"]})},
            "note": "only INTACT sealed run folders give original_prebet links (linker /3); other evidence statuses "
                    "appear on SEAL_BROKEN no-link rows"},
        "expectation_coverage": {
            "note": "expected_pnl_usd and residual_pnl_usd cover only the prob_* tickets (same ticket IDs); "
                    "uncovered_* tickets have no usable unconditional probability and are never counted as zero. "
                    "decisive_* compares P(win | decisive) with wins and losses only (pushes excluded).",
            "links_by_expectation_status": {k: sum(1 for lk in links if lk.get("expectation_status") == k)
                                            for k in sorted({lk.get("expectation_status") for lk in links
                                                             if lk.get("expectation_status")})}},
        "user_paste_prebet": {
            "note": "research attribution from user-pasted runs without a Bovada quote time or IDs (chronology "
                    "INGEST_BOUNDED), stored apart in ticket_paste_links: not in tickets.csv classes, primary "
                    "links, segment_pnl.csv or any sheet cash column. Files: user_paste_links.csv, "
                    "user_paste_segment_pnl.csv.",
            "tickets": len({lk["bovada_reference"] for lk in pasted}),
            "links_by_class": {k: sum(1 for lk in pasted if lk["attribution_class"] == k)
                               for k in sorted({lk["attribution_class"] for lk in pasted})},
            "tickets_by_sport": {k: len({lk["bovada_reference"] for lk in pasted if lk["sport"] == k})
                                 for k in sorted({lk["sport"] for lk in pasted})}},
        "views": {"segment_pnl_additive_across_releases": False,
                  "lookback_levels_overlap": "aggregation_level rows with additive=False share tickets",
                  "authoritative_cash": "tickets.csv (each ticket once)",
                  "lookback_is_cash": False},
        "files": {},
    }
    for p in sorted(out.glob("*.csv")):
        manifest["files"][p.name] = {"sha256": _sha(p), "bytes": p.stat().st_size}
    (out / "MANIFEST.json").write_bytes(json.dumps(manifest, indent=2).encode("utf-8"))
    return {"dir": str(out), "accounts_run_id": rid, "link_run_id": lr["link_run_id"], "counts": manifest["counts"],
            "report_week": manifest["report_week"], "to_date": manifest["to_date"],
            "reconciliation": manifest["reconciliation"]}


__all__ = ["REPORT", "report_week", "weekly_report"]
