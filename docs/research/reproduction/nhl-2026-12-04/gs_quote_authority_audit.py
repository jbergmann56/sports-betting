"""Audit current Grand Salami quote/model presentation evidence.

The current artifact is a research presentation from user-pasted lines.  It
is not a historical V13/V14 quote cohort and cannot establish production EV,
Kelly or account P&L.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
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


def audit(spec: Path, gs_audit: Path, ledger: Path) -> dict[str, object]:
    spec_data = load_json(spec)
    audit_data = load_json(gs_audit)
    with ledger.open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    return {
        "audit": "NHL-GS-QUOTE-AUTHORITY-AUDIT-2026-12-04",
        "inputs": {
            "spec": {"path": str(spec), "sha256": sha256(spec)},
            "gs_audit": {"path": str(gs_audit), "sha256": sha256(gs_audit)},
            "ledger": {"path": str(ledger), "sha256": sha256(ledger)},
        },
        "population": {
            "games": len(spec_data.get("game_ids", [])),
            "contracts": len(spec_data.get("contracts", [])),
            "ledger_rows": len(rows),
            "ledger_models": sorted({row.get("model", "") for row in rows}),
            "ledger_markets": sorted({row.get("market", "") for row in rows}),
        },
        "provenance": {
            "spec_quote_status": spec_data.get("quote_status"),
            "spec_source": spec_data.get("source"),
            "original_totals_cdf": audit_data.get("original_totals_cdf"),
            "all_ledger_quote_statuses": sorted({row.get("quote_status", "") for row in rows}),
            "all_ledger_stakes_zero": all(float(row.get("authorized_stake_usd", 0)) == 0 for row in rows),
            "adjusted_kelly_populated": sum(bool(row.get("adjusted_kelly", "").strip()) for row in rows),
            "actual_pnl": "NOT_APPLICABLE_RESEARCH_ONLY",
        },
        "production_authority_changed": False,
        "disposition": "USER_PASTED_RESEARCH_ONLY; GS_V13_V14_QUOTE_GATE_OPEN",
        "missing_data_policy": "NO_QUOTE_OR_PNL_SYNTHESIS",
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--spec", type=Path, required=True)
    parser.add_argument("--gs-audit", type=Path, required=True)
    parser.add_argument("--ledger", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(audit(args.spec, args.gs_audit, args.ledger), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
