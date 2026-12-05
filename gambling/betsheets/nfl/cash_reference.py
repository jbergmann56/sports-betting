"""Read-only adapter for the recurring Bovada settlement export.

The export is an actual-account source, not a model-attribution source. This
module preserves settled ticket facts and wallet components without inferring
cash P&L or joining a ticket to a model prediction.
"""

from __future__ import annotations

import csv
import argparse
import hashlib
import json
from pathlib import Path
from typing import Iterable, Mapping


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Export a read-only Bovada settlement audit CSV")
    parser.add_argument("--source", type=Path, required=True, help="Bovada transaction JSON export")
    parser.add_argument("--output", type=Path, required=True, help="New settled-ticket CSV")
    parser.add_argument("--sport", default="", help="Optional sport-path filter, e.g. NFL")
    return parser


def load(path: Path) -> dict[str, object]:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def source_manifest(path: Path, payload: Mapping[str, object] | None = None) -> dict[str, object]:
    path = Path(path)
    payload = payload or load(path)
    return {
        "source_filename": path.name,
        "source_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "coverage_start": payload.get("created_at_from"),
        "transaction_count": payload.get("transaction_count"),
        "cash_pnl_status": "SOURCE_SETTLEMENT_FACTS_ONLY",
        "model_attribution": "NOT_INFERRED",
    }


def settled_rows(payload: Mapping[str, object]) -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    for transaction in payload.get("transactions", []):
        aggregate = transaction.get("aggregate", {})
        sports = aggregate.get("sports") or {}
        if sports.get("txType") != "Settled":
            continue
        selection = (sports.get("selections") or [{}])[0]
        event = selection.get("event") or {}
        wallet_delta = aggregate.get("wallet", {}).get("delta", {})
        rows.append({
            "ticket_id": transaction.get("id"),
            "product_group_id": transaction.get("productGroupId"),
            "settled_at": transaction.get("timestamp"),
            "outcome": sports.get("outcome"),
            "risk_usd": sports.get("risk"),
            "win_field_usd": sports.get("win"),
            "wallet_delta_total_usd": wallet_delta.get("total"),
            "wallet_delta_by_type_json": json.dumps(wallet_delta.get("byType", {}), sort_keys=True),
            "market": (selection.get("market") or {}).get("description"),
            "selection": selection.get("description"),
            "event_id": event.get("id"),
            "event_start_utc": event.get("date"),
            "event_description": event.get("description"),
            "sport_path": event.get("path"),
            "price": sports.get("price"),
            "cash_pnl_status": "SOURCE_SETTLEMENT_FACTS_ONLY",
            "model_attribution_status": "NOT_INFERRED",
        })
    return rows


def write_csv(path: Path, rows: Iterable[Mapping[str, object]]) -> Path:
    rows = [dict(row) for row in rows]
    if not rows:
        raise ValueError("Settlement export contains no settled sportsbook rows")
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)
    return path


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    rows = settled_rows(load(args.source))
    if args.sport:
        rows = [row for row in rows if args.sport.lower() in str(row.get("sport_path", "")).lower()]
    write_csv(args.output, rows)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
