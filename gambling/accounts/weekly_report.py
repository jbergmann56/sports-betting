"""Weekly P&L package for ChatGPT (docs/betsheets/attribution-spec.md section 6).

It runs after the Tuesday import and link (``accounts import`` then ``accounts link``). It writes, to a folder per
import date (Google Drive by default):

* tickets.csv: every ticket of the import, with its primary attribution class;
* segment_pnl.csv: actual cash by sport x release x market x segment, for the week and to date (signal links);
* lookback_pnl.csv: the latest look-back reports by the same keys, labelled research;
* ticket_sheet_links.csv: every link (ticket -> run, row, price difference);
* unattributed.csv: primary links not in a signal class, with the reason;
* MANIFEST.json: import, link run, coverage, row counts, SHA-256 of every file.

The totals reconcile against the import's raw ticket table: one primary link per ticket, and primary signal P&L plus
unattributed P&L equals the import's settled total (MANIFEST.json reconciliation.balanced).
Account data: written to the destination folder only, never to the repository.
"""
from __future__ import annotations

import csv
import hashlib
import json
import sqlite3
from contextlib import closing
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Optional

from gambling.accounts.sheet_links import COLUMNS, SIGNAL_CLASSES

REPORT = "gambling.accounts.weekly_report/1"


def _write(path: Path, rows: list[dict], fields: list[str]) -> None:
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields, lineterminator="\n", extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def _sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def _dollars(cents) -> float:
    return round((cents or 0) / 100, 2)


def weekly_report(accounts_db: Path, data_dir: Path, dest_root: Path, now: Optional[datetime] = None) -> dict:
    now = now or datetime.now(timezone.utc)
    with closing(sqlite3.connect(Path(accounts_db).resolve().as_uri() + "?mode=ro", uri=True)) as con:
        con.row_factory = sqlite3.Row
        lr = con.execute("SELECT * FROM link_runs ORDER BY link_run_id DESC LIMIT 1").fetchone()
        if lr is None:
            raise RuntimeError("no link run yet: run `python -m gambling accounts link` after the import")
        links = [dict(r) for r in con.execute("SELECT * FROM ticket_sheet_links WHERE link_run_id=? "
                                              "ORDER BY placed_utc, bovada_reference, link_no", (lr["link_run_id"],))]
        cov = con.execute("SELECT min(from_utc), max(to_utc) FROM coverage_windows WHERE covers = 1").fetchone()
        raw = con.execute("SELECT count(*), coalesce(sum(CASE WHEN ticket_status = 'SETTLED' THEN net_pnl_cents END), 0) "
                          "FROM c_raw_tickets WHERE run_id = ?", (lr["accounts_run_id"],)).fetchone()
    primary = [lk for lk in links if lk["is_primary"]]
    export_to = cov[1]
    stamp = (datetime.fromisoformat(export_to.replace("Z", "+00:00")) if export_to else now).date().isoformat()
    out = Path(dest_root) / stamp
    out.mkdir(parents=True, exist_ok=True)
    week_start = (datetime.fromisoformat(export_to.replace("Z", "+00:00")) - timedelta(days=7)) if export_to else None

    _write(out / "tickets.csv", primary, ["bovada_reference", "sport", "market", "side", "away", "home", "placed_utc",
                                          "settled_utc", "ticket_status", "result", "risk_cents", "net_pnl_cents",
                                          "price_placed", "line_placed", "attribution_class", "reason"])
    _write(out / "ticket_sheet_links.csv", links, list(COLUMNS))
    seg: dict = {}
    for lk in links:                                                  # per-release views (D3): every signal link
        if lk["attribution_class"] not in SIGNAL_CLASSES and lk["attribution_class"] != "SHEET_SCORED_NOT_SIGNAL":
            continue
        if lk["ticket_status"] != "SETTLED":
            continue
        k = (lk["sport"], lk["release_id"], lk["market"], lk["segment"],
             "against model" if lk["attribution_class"] == "SHEET_SCORED_NOT_SIGNAL" else "signal")
        a = seg.setdefault(k, {"bets_to_date": 0, "stake_to_date": 0, "pnl_to_date": 0,
                               "bets_week": 0, "stake_week": 0, "pnl_week": 0, "price_diff_bets": 0})
        a["bets_to_date"] += 1
        a["stake_to_date"] += lk["risk_cents"] or 0
        a["pnl_to_date"] += lk["net_pnl_cents"] or 0
        if lk["attribution_class"] == "SHEET_SIGNAL_PRICE_DIFF":
            a["price_diff_bets"] += 1
        if week_start and lk["settled_utc"] and \
                datetime.fromisoformat(lk["settled_utc"].replace("Z", "+00:00")) > week_start:
            a["bets_week"] += 1
            a["stake_week"] += lk["risk_cents"] or 0
            a["pnl_week"] += lk["net_pnl_cents"] or 0
    seg_rows = [{"sport": k[0], "release_id": k[1], "market": k[2], "segment": k[3], "kind": k[4],
                 "bets_week": v["bets_week"], "stake_week": _dollars(v["stake_week"]),
                 "pnl_week": _dollars(v["pnl_week"]), "bets_to_date": v["bets_to_date"],
                 "stake_to_date": _dollars(v["stake_to_date"]), "pnl_to_date": _dollars(v["pnl_to_date"]),
                 "price_diff_bets": v["price_diff_bets"],
                 "basis": "ACTUAL_CASH: tickets linked before placement to a sealed sheet row (per-release view; "
                          "a ticket with signals from two releases appears under each, never twice in totals)"}
                for k, v in sorted(seg.items(), key=lambda kv: tuple(str(x) for x in kv[0]))]
    _write(out / "segment_pnl.csv", seg_rows, list(seg_rows[0]) if seg_rows else ["sport"])
    unattr = [lk for lk in primary if lk["attribution_class"] not in SIGNAL_CLASSES]
    _write(out / "unattributed.csv", unattr, ["bovada_reference", "sport", "market", "attribution_class", "reason",
                                              "placed_utc", "settled_utc", "ticket_status", "risk_cents",
                                              "net_pnl_cents"])
    look = []
    latest: dict = {}
    for rep in sorted(Path(data_dir).glob("accounts/reports/retro-*")):     # newest look-back report per sport
        if (rep / "segments.json").is_file():
            latest[rep.name.split("-")[1]] = rep
    for sport, rep in sorted(latest.items()):
        data = json.loads((rep / "segments.json").read_text(encoding="utf-8"))
        for kind, block in (("release tier", "segments"), ("broad V3 research", "research_segments")):
            for key, v in (data.get(block) or {}).items():
                parts = key.split("|")
                look.append({"sport": sport.upper(), "report": rep.name, "kind": kind, "release": parts[0],
                             "market": parts[1] if len(parts) > 1 else "", "segment": "|".join(parts[2:]),
                             "bets": v.get("n"), "stake": v.get("stake"), "pnl": v.get("pnl"),
                             "basis": "RETROSPECTIVE_CURRENT_AUTHORITY (look-back; never added to actual cash)"})
    _write(out / "lookback_pnl.csv", look, ["sport", "report", "kind", "release", "market", "segment", "bets", "stake",
                                            "pnl", "basis"])

    settled = [lk for lk in primary if lk["ticket_status"] == "SETTLED"]
    signal_primary = sum(lk["net_pnl_cents"] or 0 for lk in settled if lk["attribution_class"] in SIGNAL_CLASSES)
    other = sum(lk["net_pnl_cents"] or 0 for lk in settled if lk["attribution_class"] not in SIGNAL_CLASSES)
    total = sum(lk["net_pnl_cents"] or 0 for lk in settled)
    manifest = {"report": REPORT, "created_utc": now.isoformat(), "accounts_run_id": lr["accounts_run_id"],
                "link_run_id": lr["link_run_id"], "linker": lr["linker"],
                "coverage": {"export_from_utc": cov[0], "export_to_utc": export_to},
                "week": {"settled_after_utc": week_start.isoformat() if week_start else None},
                "counts": json.loads(lr["counts_json"]), "tickets": len(primary),
                # independent check: the link run's primary rows against the import's own raw ticket table
                "reconciliation": {"import_tickets": raw[0], "linked_tickets": len(primary),
                                   "import_settled_total": _dollars(raw[1]), "settled_total": _dollars(total),
                                   "signal_primary": _dollars(signal_primary), "other_primary": _dollars(other),
                                   "balanced": raw[0] == len(primary) and raw[1] == total
                                   and signal_primary + other == total},
                "files": {}}
    for p in sorted(out.glob("*.csv")):
        manifest["files"][p.name] = {"sha256": _sha(p), "bytes": p.stat().st_size}
    (out / "MANIFEST.json").write_bytes(json.dumps(manifest, indent=2).encode("utf-8"))
    return {"dir": str(out), **{k: manifest[k] for k in ("accounts_run_id", "link_run_id", "counts", "reconciliation")}}


__all__ = ["REPORT", "weekly_report"]
