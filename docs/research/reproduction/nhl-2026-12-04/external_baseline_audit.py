"""Inventory PuckCast/MomentumNHL baseline evidence without validating it.

The external files are saved research inputs.  This audit records coverage,
published timestamps, source-kind and comparison status; it does not turn an
unauthenticated forecast into a verified prospective/OOS baseline.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
from collections import Counter
from pathlib import Path
from typing import Any


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def audit(
    puckcast_files: list[Path],
    comparison: Path,
    receipt: Path | None = None,
    official_score: Path | None = None,
) -> dict[str, object]:
    puckcast = []
    for path in puckcast_files:
        data = load_json(path)
        forecasts = data.get("forecasts", [])
        puckcast.append({
            "path": str(path),
            "sha256": sha256(path),
            "provider": data.get("provider"),
            "slate_date": data.get("slate_date"),
            "published_utc": data.get("published_utc"),
            "source_url": data.get("source_url"),
            "source_kind": data.get("source_kind"),
            "forecast_rows": len(forecasts),
            "unique_games": len({(x.get("away"), x.get("home")) for x in forecasts}),
            "markets": sorted({x.get("market") for x in forecasts}),
            "probability_rows": sum(isinstance(x.get("home_p"), (float, int)) for x in forecasts),
        })

    with comparison.open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    puckcast_status = Counter(row.get("puckcast_status", "") for row in rows)
    momentum_status = Counter(row.get("momentum_status", "") for row in rows)
    quote_status = Counter(row.get("quote_status", "") for row in rows)
    outcome_snapshot = None
    if official_score is not None:
        score_data = load_json(official_score)
        states = Counter(game.get("gameState", "") for game in score_data.get("games", []))
        final_games = sum(states.get(state, 0) for state in ("OFF", "FINAL", "OVER"))
        outcome_snapshot = {
            "path": str(official_score),
            "sha256": sha256(official_score),
            "games": len(score_data.get("games", [])),
            "game_states": dict(states),
            "final_games": final_games,
            "eligible_for_outcome_evaluation": bool(score_data.get("games")) and final_games == len(score_data.get("games", [])),
        }
    return {
        "audit": "NHL-EXTERNAL-BASELINE-AUDIT-2026-12-04",
        "puckcast": puckcast,
        "comparison": {
            "path": str(comparison),
            "sha256": sha256(comparison),
            "rows": len(rows),
            "markets": dict(Counter(row.get("market", "") for row in rows)),
            "puckcast_status": dict(puckcast_status),
            "puckcast_ev_rows": sum(bool(row.get("puckcast_ev", "").strip()) for row in rows),
            "momentum_status": dict(momentum_status),
            "momentum_ev_rows": sum(bool(row.get("momentum_ev", "").strip()) for row in rows),
            "quote_status": dict(quote_status),
            "production_authorized_rows": sum(row.get("production_authorized", "").lower() == "true" for row in rows),
        },
        "receipt": ({"path": str(receipt), "sha256": sha256(receipt), "data": load_json(receipt)}
                    if receipt else None),
        "official_score_snapshot": outcome_snapshot,
        "disposition": "EXTERNAL_RESEARCH_BASELINE_UNAUTHENTICATED; NO_PROMOTION",
        "production_authority_changed": False,
        "missing_data_policy": "UNVERIFIED_OR_UNAVAILABLE_EXTERNAL_FIELDS_REMAIN_UNSCORED",
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--puckcast", type=Path, action="append", required=True)
    parser.add_argument("--comparison", type=Path, required=True)
    parser.add_argument("--receipt", type=Path)
    parser.add_argument("--official-score", type=Path)
    args = parser.parse_args()
    print(json.dumps(audit(args.puckcast, args.comparison, args.receipt, args.official_score), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
