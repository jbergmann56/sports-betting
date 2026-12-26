"""Build a privacy-safe, fixed-cohort research projection from immutable inputs.

Import and call build_projection(output_path). This module has no CLI or runtime
integration and never writes to a database.
"""
from __future__ import annotations

import csv
import hashlib
import io
import json
from pathlib import Path
import sqlite3
import zipfile

ARCHIVE_SHA = "a6ab7b0a36a0bedf6c55a769396034208b1fc98fe83edf4e6ced00b81effa9e1"
SQLITE_MEMBER = "GAMBLING_ROLLING_SCORING_HISTORY.sqlite"
SQLITE_SHA = "55e8774b2c286df6d9f80c12b6afd81b2960ae8d37a63366df666a4868773577"
RESULT_MEMBER = "exports/official_game_results.csv"
RESULT_SHA = "a8819e6357e75ad34f2c035535ad6c461d6aa48c06cb7485b62d788db5ea721c"
V4 = "NCAABB_V4_THROUGH2025"
V5 = "NCAABB_V5_PROSPECTIVE_SHADOW"
COHORTS = (
    ("2026-11-08", "NCAABB_20261108_133817Z_UPDATE", 16, 14),
    ("2026-11-09", "NCAABB_20261109_203707Z_UPDATE", 34, 29),
    ("2026-11-10", "NCAABB_20261110_132610Z_UPDATE", 56, 51),
)
FIELDS = (
    "game_date", "event_id", "espn_game_id", "batch_id", "quote_captured_utc",
    "v4_selected_side", "v4_away_p", "v5_away_p", "market_no_vig_away_p",
    "away_win", "result_observed_utc", "feature_cutoff_status",
    "quote_provenance_status", "archive_sha256", "sqlite_sha256", "result_sha256",
)


def _sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _implied(odds: object) -> float:
    number = float(odds)
    return 100 / (100 + number) if number > 0 else -number / (100 - number)


def _time(value: str):
    from datetime import datetime
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def build_projection(output_path: Path, archive_path: Path) -> dict:
    """Write only fixed, non-account research columns; fail on cohort drift."""
    if _sha(archive_path.read_bytes()) != ARCHIVE_SHA:
        raise ValueError("archive hash mismatch")
    with zipfile.ZipFile(archive_path) as archive:
        database = archive.read(SQLITE_MEMBER)
        result_bytes = archive.read(RESULT_MEMBER)
    if _sha(database) != SQLITE_SHA or _sha(result_bytes) != RESULT_SHA:
        raise ValueError("member hash mismatch")
    results = {str(r["espn_game_id"]): r for r in csv.DictReader(io.StringIO(result_bytes.decode("utf-8-sig")))
               if r["sport"] == "NCAABB" and r["status"] == "Final" and r["game_date"] in {x[0] for x in COHORTS}}
    connection = sqlite3.connect(":memory:")
    rows = []
    exclusions = {}
    try:
        connection.deserialize(database)
        connection.execute("PRAGMA query_only=ON")
        for date, batch, expected_events, expected_paired in COHORTS:
            events = {event: json.loads(raw) for event, raw in connection.execute(
                "SELECT event_id,raw_board_json FROM events WHERE batch_id=? AND sport='NCAABB'", (batch,))}
            if len(events) != expected_events:
                raise ValueError("event coverage drift: " + date)
            score_rows = list(connection.execute(
                "SELECT event_id,model_version,selection_side,tier,model_probability,quote_captured_utc,scored_at_utc "
                "FROM model_scores WHERE batch_id=? AND sport='NCAABB' AND market='Moneyline'", (batch,)))
            selected = {}
            v5_away = {}
            for event, model, side, tier, probability, quote_time, scored_time in score_rows:
                if model == V4 and tier is not None:
                    if event in selected:
                        raise ValueError("multiple selected V4 sides")
                    selected[event] = (side, float(probability), quote_time, scored_time)
                elif model == V5 and side == "Away":
                    if event in v5_away:
                        raise ValueError("multiple V5 Away rows")
                    v5_away[event] = (float(probability), quote_time, scored_time)
            count = 0
            for event, board in events.items():
                if board["game_date"] != date:
                    raise ValueError("board date drift")
                if board["moneyline_time_status"] != "Verified before scheduled tip":
                    exclusions[date] = exclusions.get(date, 0) + 1
                    continue
                if event not in selected or event not in v5_away:
                    raise ValueError("missing paired model score")
                result = results.get(str(board["espn_game_id"]))
                if result is None or board["away_moneyline"] is None or board["home_moneyline"] is None:
                    raise ValueError("missing priced final result")
                side, p4, q4, s4 = selected[event]
                p5, q5, s5 = v5_away[event]
                tip = _time(board["start_time_utc"])
                if not (_time(q4) < _time(s4) < tip and _time(q5) < _time(s5) < tip and tip < _time(result["observed_utc"])):
                    raise ValueError("chronology drift")
                if float(result["away_score"]) == float(result["home_score"]):
                    raise ValueError("moneyline tie")
                away_p4 = p4 if side == "Away" else 1 - p4
                pa, ph = _implied(board["away_moneyline"]), _implied(board["home_moneyline"])
                away_market = pa / (pa + ph)
                if not all(0 < p < 1 for p in (away_p4, p5, away_market)):
                    raise ValueError("invalid probability")
                rows.append({
                    "game_date": date, "event_id": event, "espn_game_id": str(board["espn_game_id"]),
                    "batch_id": batch, "quote_captured_utc": q4, "v4_selected_side": side,
                    "v4_away_p": repr(away_p4), "v5_away_p": repr(p5),
                    "market_no_vig_away_p": repr(away_market),
                    "away_win": int(float(result["away_score"]) > float(result["home_score"])),
                    "result_observed_utc": result["observed_utc"],
                    "feature_cutoff_status": "UNVERIFIED_ORIGINAL_BUILD",
                    "quote_provenance_status": "ARCHIVED_PRETIP_RAW_CHAIN_UNVERIFIED",
                    "archive_sha256": ARCHIVE_SHA, "sqlite_sha256": SQLITE_SHA,
                    "result_sha256": RESULT_SHA,
                })
                count += 1
            if count != expected_paired:
                raise ValueError("paired coverage drift: " + date)
    finally:
        connection.close()
    rows.sort(key=lambda r: (r["game_date"], r["espn_game_id"]))
    with output_path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=FIELDS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    return {"rows": len(rows), "by_date": {d: sum(r["game_date"] == d for r in rows) for d, *_ in COHORTS},
            "excluded_missing_moneyline": exclusions, "projection_sha256": _sha(output_path.read_bytes())}
