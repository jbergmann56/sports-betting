"""Read-only adapter for the recurring Bovada settlement export.

The export is an actual-account source, not a model-attribution source. This
module preserves settled ticket facts and wallet components without inferring
cash P&L or joining a ticket to a model prediction.
"""

from __future__ import annotations

import csv
import argparse
from collections import defaultdict
from decimal import Decimal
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
    transactions = list(payload.get("transactions", []))
    placements_by_reference: dict[str, dict[str, Mapping[str, object]]] = defaultdict(dict)
    for transaction in transactions:
        sports = transaction.get("aggregate", {}).get("sports", {})
        if sports.get("txType") != "Placed":
            continue
        wallet = transaction.get("aggregate", {}).get("wallet", {})
        for reference in wallet.get("references", []) or []:
            placements_by_reference[str(reference)][str(transaction.get("id"))] = transaction

    rows: list[dict[str, object]] = []
    for transaction in transactions:
        aggregate = transaction.get("aggregate", {})
        sports = aggregate.get("sports") or {}
        if sports.get("txType") != "Settled":
            continue
        selection = (sports.get("selections") or [{}])[0]
        event = selection.get("event") or {}
        wallet_delta = aggregate.get("wallet", {}).get("delta", {})
        wallet = aggregate.get("wallet", {})
        references = sorted({str(value) for value in wallet.get("references", []) or []})
        matches = {
            transaction_id: placement
            for reference in references
            for transaction_id, placement in placements_by_reference.get(reference, {}).items()
        }
        placement = next(iter(matches.values())) if len(matches) == 1 else None
        placement_sports = (placement or {}).get("aggregate", {}).get("sports", {})
        placement_wallet_delta = (placement or {}).get("aggregate", {}).get("wallet", {}).get("delta", {})
        placement_by_type = placement_wallet_delta.get("byType", {})
        settlement_by_type = wallet_delta.get("byType", {})
        net_by_type: dict[str, Decimal] = defaultdict(Decimal)
        for source_types in (placement_by_type, settlement_by_type):
            for fund_type, values in source_types.items():
                net_by_type[fund_type] += Decimal(str(values.get("total") or 0))
        risk_matches = (
            placement is not None
            and Decimal(str(placement_sports.get("risk") or 0)) == Decimal(str(sports.get("risk") or 0))
        )
        if len(matches) > 1:
            placement_status = "AMBIGUOUS_WALLET_REFERENCE"
        elif placement is None:
            placement_status = "NO_PLACEMENT_WALLET_REFERENCE_MATCH"
        elif not risk_matches:
            placement_status = "PLACEMENT_RISK_MISMATCH"
        else:
            placement_status = "MATCHED_BY_WALLET_REFERENCE"
        settled_wallet_net = (
            sum(net_by_type.values(), Decimal("0")).quantize(Decimal("0.01"))
            if placement_status == "MATCHED_BY_WALLET_REFERENCE"
            else None
        )
        rows.append({
            "ticket_id": transaction.get("id"),
            "product_group_id": transaction.get("productGroupId"),
            "settled_at": transaction.get("timestamp"),
            "outcome": sports.get("outcome"),
            "risk_usd": sports.get("risk"),
            "win_field_usd": sports.get("win"),
            "wallet_delta_total_usd": wallet_delta.get("total"),
            "wallet_delta_by_type_json": json.dumps(wallet_delta.get("byType", {}), sort_keys=True),
            "wallet_reference_ids_json": json.dumps(references),
            "placement_transaction_ids_json": json.dumps(sorted(matches)),
            "placement_match_status": placement_status,
            "placement_risk_usd": placement_sports.get("risk") if placement else None,
            "placement_wallet_delta_by_type_json": json.dumps(placement_by_type, sort_keys=True),
            "settled_wallet_net_by_type_json": json.dumps(
                {key: str(value.quantize(Decimal("0.01"))) for key, value in sorted(net_by_type.items())}
                if placement_status == "MATCHED_BY_WALLET_REFERENCE" else {},
                sort_keys=True,
            ),
            "settled_wallet_net_usd": float(settled_wallet_net) if settled_wallet_net is not None else None,
            "settled_wallet_net_status": (
                "SOURCE_WALLET_DELTA_BY_EXACT_REFERENCE"
                if settled_wallet_net is not None else "UNAVAILABLE_PLACEMENT_MATCH"
            ),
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
