"""Audit the recovered V15 October 27 prospective research package.

This package is useful frozen prospective evidence, but it is not a wager
ledger and its ten-game intervals are exploratory.  The audit reads JSON/CSV
evidence and hashes the recovered artifact/source; it never loads or executes
the external joblib model and never promotes V15.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
from pathlib import Path
from typing import Any


EXPECTED_AUTHORITY_ID = "NHL-MODEL-AUTHORITY-V15-2026-10-22"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def audit(
    paired: Path,
    metrics: Path,
    contracts: Path,
    manifest: Path,
    results: Path,
    model_artifact: Path,
    scorer_source: Path,
) -> dict[str, object]:
    paired_rows = load_json(paired)
    metric_rows = load_json(metrics)
    contract_rows = load_json(contracts)
    manifest_data = load_json(manifest)
    with results.open(encoding="utf-8-sig", newline="") as stream:
        result_rows = list(csv.DictReader(stream))
    source_text = scorer_source.read_text(encoding="utf-8")

    intervals_include_zero = []
    research_only_flags = []
    for row in paired_rows:
        interval = row.get("exploratory_game_bootstrap_95pct_brier_ci", [])
        intervals_include_zero.append(len(interval) == 2 and interval[0] <= 0 <= interval[1])
        research_only_flags.append("RESEARCH_ONLY" in str(row.get("use", "")))

    zero_stakes = all(float(row.get("authorized_stake_usd", 0)) == 0 for row in contract_rows)
    official_urls = all(str(row.get("official_source_url", "")).startswith("https://api-web.nhle.com/") for row in contract_rows)
    unique_games = len({row.get("game_id") for row in contract_rows})
    return {
        "audit": "NHL-V15-PROSPECTIVE-AUDIT-2026-12-04",
        "inputs": {
            "paired_bootstrap": {"path": str(paired), "sha256": sha256(paired)},
            "market_metrics": {"path": str(metrics), "sha256": sha256(metrics)},
            "model_only_contracts": {"path": str(contracts), "sha256": sha256(contracts)},
            "official_manifest": {"path": str(manifest), "sha256": sha256(manifest)},
            "official_results": {"path": str(results), "sha256": sha256(results)},
            "v15_model_artifact": {"path": str(model_artifact), "sha256": sha256(model_artifact)},
            "v15_scorer_source": {"path": str(scorer_source), "sha256": sha256(scorer_source)},
        },
        "population": {
            "official_final_games": len(result_rows),
            "model_only_contracts": len(contract_rows),
            "unique_games_in_contracts": unique_games,
            "manifest_final_games": manifest_data.get("final_games"),
            "manifest_matched_model_only_contracts": manifest_data.get("matched_model_only_contracts"),
            "model_names": sorted({row.get("model") for row in contract_rows}),
            "all_official_result_urls": official_urls,
        },
        "governance": {
            "manifest_status": manifest_data.get("status"),
            "manifest_model_promotion": manifest_data.get("model_promotion"),
            "manifest_account_pnl": manifest_data.get("account_pnl"),
            "all_contract_stakes_zero": zero_stakes,
            "metrics_account_dollars": sorted({row.get("account_dollars") for row in metric_rows}),
            "all_bootstrap_intervals_include_zero": all(intervals_include_zero),
            "all_paired_rows_research_only": all(research_only_flags),
            "v15_authority_id_present_in_source": EXPECTED_AUTHORITY_ID in source_text,
            "production_promotion": False,
            "production_authorization_changed": False,
        },
        "disposition": "RECOVERED_PROSPECTIVE_RESEARCH_ONLY; NO_PROMOTION_OR_STAKES",
        "missing_data_policy": "NO_ACCOUNT_PNL_INFERENCE; no quote-time verification synthesis",
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    for name in ("paired", "metrics", "contracts", "manifest", "results", "model-artifact", "scorer-source"):
        parser.add_argument(f"--{name}", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(audit(args.paired, args.metrics, args.contracts, args.manifest,
                           args.results, args.model_artifact, args.scorer_source),
                     indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
