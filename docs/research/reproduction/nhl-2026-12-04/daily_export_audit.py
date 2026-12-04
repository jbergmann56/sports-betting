"""Read-only audit for external NHL daily betsheet exports.

This checks presentation artifacts only. It never recalculates probabilities,
settles tickets, or promotes a model. Source CSVs and SQLite exports stay
outside Git and are hash-pinned in the accompanying decision record.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import sqlite3
from collections import Counter
from pathlib import Path


REQUIRED = {
    "market",
    "model",
    "role",
    "scoring_status",
    "authorized_stake_usd",
    "adjusted_kelly",
    "quote_status",
}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _summary(rows: list[dict[str, str]]) -> dict[str, object]:
    violations: list[dict[str, object]] = []
    for number, row in enumerate(rows, start=2):
        raw_stake = row.get("authorized_stake_usd", "").strip()
        try:
            stake = float(raw_stake)
        except ValueError:
            violations.append({"row": number, "field": "authorized_stake_usd", "value": raw_stake})
            continue
        if stake != 0:
            violations.append({"row": number, "field": "authorized_stake_usd", "value": raw_stake})
    return {
        "rows": len(rows),
        "markets": dict(sorted(Counter(row.get("market", "") for row in rows).items())),
        "models": dict(sorted(Counter(row.get("model", "") for row in rows).items())),
        "roles": dict(sorted(Counter(row.get("role", "") for row in rows).items())),
        "scoring_statuses": dict(sorted(Counter(row.get("scoring_status", "") for row in rows).items())),
        "quote_statuses": dict(sorted(Counter(row.get("quote_status", "") for row in rows).items())),
        "adjusted_kelly_populated": sum(bool(row.get("adjusted_kelly", "").strip()) for row in rows),
        "nonzero_authorized_stake_rows": len(violations),
        "violations": violations,
        "production_authority_changed": bool(violations),
    }


def audit_csv(path: Path) -> dict[str, object]:
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        missing = sorted(REQUIRED - set(reader.fieldnames or ()))
        if missing:
            raise ValueError(f"Missing required columns: {missing}")
        result = _summary(list(reader))
    return {"artifact": "CSV", "path": str(path), "sha256": sha256(path), **result}


def audit_snapshot(database: Path) -> dict[str, object]:
    connection = sqlite3.connect(f"{database.resolve().as_uri()}?mode=ro", uri=True)
    connection.row_factory = sqlite3.Row
    row = connection.execute(
        "SELECT date, sha, forecast_json FROM snapshots ORDER BY date DESC LIMIT 1"
    ).fetchone()
    if row is None:
        raise ValueError("No snapshot rows")
    forecasts = json.loads(row["forecast_json"])
    if not isinstance(forecasts, list) or not all(isinstance(item, dict) for item in forecasts):
        raise ValueError("Snapshot forecast_json is not a list of objects")
    normalized = [
        {
            "market": str(item.get("market", "")),
            "model": str(item.get("model", "")),
            "role": str(item.get("role", "")),
            "scoring_status": str(item.get("scoring_status", "")),
            "authorized_stake_usd": str(item.get("authorized_stake_usd", "")),
            "adjusted_kelly": str(item.get("adjusted_kelly", "")),
            "quote_status": str(item.get("quote_status", "")),
        }
        for item in forecasts
    ]
    connection.close()
    return {
        "artifact": "SQLite_SNAPSHOT",
        "path": str(database),
        "sha256": sha256(database),
        "snapshot_date": row["date"],
        "snapshot_sha": row["sha"],
        **_summary(normalized),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--csv", type=Path, action="append", default=[])
    parser.add_argument("--snapshot-db", type=Path)
    args = parser.parse_args()
    if not args.csv and args.snapshot_db is None:
        parser.error("provide --csv and/or --snapshot-db")
    results = [audit_csv(path) for path in args.csv]
    if args.snapshot_db is not None:
        results.append(audit_snapshot(args.snapshot_db))
    print(json.dumps(results, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
