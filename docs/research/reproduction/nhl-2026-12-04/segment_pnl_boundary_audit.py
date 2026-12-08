"""Audit actual-cash and hypothetical NHL segment P&L boundaries.

The external cash ledger may reconcile to an account receipt, but that does
not make proxy or unverified model evidence attributable to a model.  Paper
ledger rows remain hypothetical research performance.
"""

from __future__ import annotations

import argparse
import csv
import json
from decimal import Decimal
from pathlib import Path
from typing import Any


ACTUAL_REQUIRED = {
    "Bovada Ref", "Staked", "P&L", "Result", "Model evidence",
    "Settlement transaction ID",
}


def _money(rows: list[dict[str, str]], field: str) -> Decimal:
    return sum((Decimal(row[field].strip() or "0") for row in rows), Decimal("0"))


def _read(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def audit(
    actual_ledger: Path,
    actual_receipt: Path,
    paper_ledger: Path | None = None,
) -> dict[str, Any]:
    actual_rows = _read(actual_ledger)
    missing = sorted(ACTUAL_REQUIRED - set(actual_rows[0] if actual_rows else ()))
    if missing:
        raise ValueError(f"actual ledger missing columns: {missing}")
    receipt = json.loads(actual_receipt.read_text(encoding="utf-8"))
    refs = sum(bool(row["Bovada Ref"].strip()) for row in actual_rows)
    transaction_ids = sum(bool(row["Settlement transaction ID"].strip()) for row in actual_rows)
    proxy_rows = sum("proxy" in row["Model evidence"].lower() for row in actual_rows)
    ledger_stake = _money(actual_rows, "Staked")
    ledger_pnl = _money(actual_rows, "P&L")
    receipt_stake = Decimal(str(receipt.get("stake_cents", 0))) / Decimal("100")
    receipt_pnl = Decimal(str(receipt.get("pnl_cents", 0))) / Decimal("100")
    paper = _read(paper_ledger) if paper_ledger is not None else []
    paper_transaction_ids = sum(
        bool(row.get("Settlement transaction ID", "").strip()) for row in paper
    )
    return {
        "audit": "NHL-SEGMENT-PNL-BOUNDARY-AUDIT-2026-12-04",
        "actual_rows": len(actual_rows),
        "actual_rows_with_bovada_ref": refs,
        "actual_rows_with_settlement_transaction_id": transaction_ids,
        "actual_proxy_or_unverified_evidence_rows": proxy_rows,
        "actual_receipt_tickets": int(receipt.get("tickets", 0)),
        "actual_ledger_stake_usd": str(ledger_stake),
        "actual_receipt_stake_usd": str(receipt_stake),
        "actual_ledger_pnl_usd": str(ledger_pnl),
        "actual_receipt_pnl_usd": str(receipt_pnl),
        "cash_ledger_reconciles": (
            len(actual_rows) == int(receipt.get("tickets", 0))
            and ledger_stake == receipt_stake
            and ledger_pnl == receipt_pnl
        ),
        "paper_rows": len(paper),
        "paper_transaction_id_rows": paper_transaction_ids,
        "model_pnl_attribution_allowed": False,
        "disposition": (
            "CASH_LEDGER_RECONCILES_BUT_MODEL_ATTRIBUTION_BLOCKED"
            if proxy_rows or transaction_ids < len(actual_rows)
            else "CASH_LEDGER_RECONCILES_MODEL_ATTRIBUTION_STILL_REQUIRES_AUTHORIZATION"
        ),
        "paper_disposition": "HYPOTHETICAL_RESEARCH_ONLY",
        "production_authority_changed": False,
        "missing_data_policy": "NO_MODEL_PNL_INFERENCE_FROM_PROXY_OR_UNVERIFIED_QUOTES",
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--actual-ledger", type=Path, required=True)
    parser.add_argument("--actual-receipt", type=Path, required=True)
    parser.add_argument("--paper-ledger", type=Path)
    args = parser.parse_args()
    print(json.dumps(audit(args.actual_ledger, args.actual_receipt, args.paper_ledger), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
