"""Append validated official NHL completed-result evidence to modeldata."""
from __future__ import annotations

import datetime as dt
import hashlib
import json
from pathlib import Path

from .migrate import apply_migrations, connect
from ..betsheets.nhl import completed_results


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _utc(value: str) -> str:
    parsed = dt.datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        raise ValueError("timestamp must include timezone")
    return parsed.astimezone(dt.timezone.utc).isoformat().replace("+00:00", "Z")


def import_capture(capture_dir: Path, database: Path) -> dict:
    root = Path(capture_dir).resolve()
    receipt_path = root / "official_results_receipt.json"
    raw_path = root / "official_results_raw.json"
    normalized_path = root / "official_results.json"
    for path in (receipt_path, raw_path, normalized_path):
        if not path.is_file():
            raise FileNotFoundError(path)
    receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
    if receipt.get("status") != "CAPTURED" or receipt.get("http_status") != 200:
        raise ValueError("only successful official result evidence may be imported")
    raw_sha = _sha(raw_path)
    if receipt.get("raw_sha256") != raw_sha:
        raise ValueError("official result raw checksum mismatch")
    normalized = json.loads(normalized_path.read_text(encoding="utf-8"))
    if normalized.get("raw_sha256") != raw_sha:
        raise ValueError("normalized official result checksum mismatch")
    expected = completed_results.verify_saved(raw_path.read_bytes(), normalized)
    if expected != normalized:
        raise ValueError("normalized official result evidence mismatch")
    normalized_sha = _sha(normalized_path)
    capture_id = f"nhl-score:{normalized['date_ct']}:{raw_sha}"
    ingested = dt.datetime.now(dt.timezone.utc).isoformat()
    con = connect(Path(database))
    try:
        apply_migrations(con)
        existing = con.execute(
            "SELECT raw_sha256, normalized_sha256, games FROM official_result_captures WHERE capture_id = ?",
            (capture_id,),
        ).fetchone()
        if existing:
            if (existing["raw_sha256"], existing["normalized_sha256"], existing["games"]) != (
                raw_sha, normalized_sha, len(normalized["games"])
            ):
                raise ValueError("existing official capture has conflicting evidence")
            return {"status": "SKIPPED_DUPLICATE", "capture_id": capture_id, "games": len(normalized["games"])}
        con.execute("BEGIN")
        con.execute(
            """INSERT INTO official_result_captures
            (capture_id, sport, date_ct, endpoint, response_url, http_status,
             captured_utc, raw_sha256, status, games, raw_path, normalized_path,
             normalized_sha256, receipt_json, ingested_utc)
            VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
            (capture_id, "NHL", normalized["date_ct"], receipt["endpoint"],
             receipt["response_url"], int(receipt["http_status"]),
             _utc(str(receipt["captured_utc"])), raw_sha, "CAPTURED",
             len(normalized["games"]), str(raw_path), str(normalized_path),
             normalized_sha, receipt_path.read_text(encoding="utf-8"), ingested),
        )
        con.executemany(
            """INSERT INTO official_result_rows
            (capture_id, official_game_id, game_date, start_utc, away_team,
             home_team, away_score, home_score, game_state, result_status)
            VALUES (?,?,?,?,?,?,?,?,?,?)""",
            [(capture_id, row["official_game_id"], row["game_date"], row["start_utc"],
              row["away_team"], row["home_team"], row["away_score"],
              row["home_score"], row["game_state"], row["result_status"])
             for row in normalized["games"]],
        )
        con.execute("COMMIT")
    except Exception:
        if con.in_transaction:
            con.execute("ROLLBACK")
        raise
    finally:
        con.close()
    return {"status": "IMPORTED", "capture_id": capture_id, "games": len(normalized["games"])}


def main(argv=None):
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--capture", type=Path, required=True)
    parser.add_argument("--database", type=Path, required=True)
    args = parser.parse_args(argv)
    import sqlite3
    sqlite3.connect(args.database).close()
    print(json.dumps(import_capture(args.capture, args.database), sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
