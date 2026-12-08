"""Append validated PuckCast evidence to the authoritative modeldata SQLite store."""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import sqlite3
from pathlib import Path

from .migrate import apply_migrations, connect
from ..betsheets.nhl import puckcast


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _utc(value: str) -> str:
    parsed = dt.datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        raise ValueError("timestamp must include timezone")
    return parsed.astimezone(dt.timezone.utc).isoformat().replace("+00:00", "Z")


def import_capture(capture_dir: Path, database: Path) -> dict:
    """Import one successful PuckCast capture idempotently.

    This writes only external_forecast_* tables. It never writes model_scores,
    model-release status, wager records, or the separate actual-account DB.
    """
    root = Path(capture_dir).resolve()
    receipt_path = root / "puckcast_receipt.json"
    raw_path = root / "puckcast_raw.json"
    normalized_path = root / "puckcast_predictions.json"
    for path in (receipt_path, raw_path, normalized_path):
        if not path.is_file():
            raise FileNotFoundError(path)
    receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
    if receipt.get("status") != "CAPTURED":
        raise ValueError("only CAPTURED PuckCast evidence may be imported")
    if receipt.get("http_status") != 200:
        raise ValueError("PuckCast capture HTTP status is not 200")
    raw_sha = _sha(raw_path)
    if receipt.get("raw_sha256") != raw_sha:
        raise ValueError("raw PuckCast checksum mismatch")
    captured = _utc(str(receipt["captured_utc"]))
    rows = puckcast.validate(raw_path.read_bytes(), captured_utc=captured)
    normalized = json.loads(normalized_path.read_text(encoding="utf-8"))
    if normalized != rows:
        raise ValueError("normalized PuckCast rows do not match raw response")
    normalized_sha = _sha(normalized_path)
    capture_id = "puckcast:" + raw_sha
    receipt_json = receipt_path.read_text(encoding="utf-8")
    ingested = dt.datetime.now(dt.timezone.utc).isoformat()
    con = connect(Path(database))
    try:
        apply_migrations(con)
        existing = con.execute(
            "SELECT raw_sha256, normalized_sha256, games FROM external_forecast_captures WHERE capture_id = ?",
            (capture_id,),
        ).fetchone()
        if existing:
            if (existing["raw_sha256"], existing["normalized_sha256"], existing["games"]) != (
                raw_sha, normalized_sha, len(rows)
            ):
                raise ValueError("existing capture_id has conflicting evidence")
            return {"status": "SKIPPED_DUPLICATE", "capture_id": capture_id, "games": len(rows)}
        con.execute("BEGIN")
        con.execute(
            """INSERT INTO external_forecast_captures
            (capture_id, provider, endpoint, response_url, http_status,
             request_started_utc, captured_utc, generated_at_utc, model_version,
             status, games, raw_path, raw_sha256, normalized_path,
             normalized_sha256, receipt_json, ingested_utc)
            VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
            (capture_id, "PuckCast", receipt["endpoint"], receipt["response_url"],
             int(receipt["http_status"]), _utc(str(receipt["request_started_utc"])),
             captured, receipt.get("generated_at_utc"), receipt.get("model_version"),
             "CAPTURED", len(rows), str(raw_path), raw_sha, str(normalized_path),
             normalized_sha, receipt_json, ingested),
        )
        con.executemany(
            """INSERT INTO external_forecast_rows
            (capture_id, provider_game_id, game_date, start_time_utc,
             home_team, away_team, home_win_prob, away_win_prob, grade)
            VALUES (?,?,?,?,?,?,?,?,?)""",
            [(capture_id, r["game_id"], r["game_date"], r["start_time_utc"],
              r["home_team"], r["away_team"], r["home_win_prob"],
              r["away_win_prob"], r["grade"]) for r in rows],
        )
        con.execute("COMMIT")
    except Exception:
        if con.in_transaction:
            con.execute("ROLLBACK")
        raise
    finally:
        con.close()
    return {"status": "IMPORTED", "capture_id": capture_id, "games": len(rows)}
