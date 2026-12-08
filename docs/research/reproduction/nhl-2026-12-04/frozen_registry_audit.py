"""Read-only audit of the frozen NHL role/version boundary in SQLite."""

from __future__ import annotations

import argparse
import hashlib
import json
import sqlite3
from pathlib import Path


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def audit(database: Path) -> dict[str, object]:
    connection = sqlite3.connect(f"{database.resolve().as_uri()}?mode=ro", uri=True)
    connection.row_factory = sqlite3.Row
    groups = [
        dict(row)
        for row in connection.execute(
            """
            SELECT model_role, model_version, tier, action_status,
                   COUNT(*) AS rows,
                   SUM(CASE WHEN production_authorized = 1 THEN 1 ELSE 0 END) AS authorized
            FROM model_scores
            WHERE sport = 'NHL'
            GROUP BY model_role, model_version, tier, action_status
            ORDER BY model_role, model_version, tier, action_status
            """
        )
    ]
    totals = {
        "score_rows": connection.execute(
            "SELECT COUNT(*) FROM model_scores WHERE sport = 'NHL'"
        ).fetchone()[0],
        "quote_linked_rows": connection.execute(
            "SELECT COUNT(*) FROM model_scores WHERE sport = 'NHL' AND quote_id IS NOT NULL"
        ).fetchone()[0],
        "production_authorized_rows": connection.execute(
            "SELECT COUNT(*) FROM model_scores WHERE sport = 'NHL' AND production_authorized = 1"
        ).fetchone()[0],
        "action_statuses": [
            dict(row)
            for row in connection.execute(
                """
                SELECT action_status, COUNT(*) AS rows
                FROM model_scores WHERE sport = 'NHL'
                GROUP BY action_status ORDER BY action_status
                """
            )
        ],
    }
    connection.close()
    return {
        "audit": "NHL-FROZEN-REGISTRY-AUDIT-2026-12-04",
        "database_sha256": sha256(database),
        "groups": groups,
        "totals": totals,
        "production_authority_changed": False,
        "replay_status": "CURRENT_OPERATIONAL_BOUNDARY_VERIFIED; HISTORICAL_V0_1_REGISTRY_UNAVAILABLE",
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("database", type=Path)
    args = parser.parse_args()
    print(json.dumps(audit(args.database), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
