"""Audit V15 historical market coverage without promoting synthetic quotes.

The V15 joint manifest separates observed archived totals from retrospective
Day-0 proxy totals.  This helper keeps those populations separate and never
counts proxy rows as provenance-complete market quotes.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any, Mapping


def audit(path: Path) -> dict[str, Any]:
    manifest: Mapping[str, Any] = json.loads(path.read_text(encoding="utf-8"))
    coverage = manifest.get("synthetic_market_coverage")
    if not isinstance(coverage, Mapping) or not coverage:
        raise ValueError("manifest is missing synthetic_market_coverage")
    caveats = [str(item).lower() for item in manifest.get("caveats", [])]
    synthetic_caveat = any(
        "synthetic" in item and "not genuine market tests" in item
        for item in caveats
    )
    seasons: dict[str, dict[str, int]] = {}
    observed_total = 0
    proxy_total = 0
    for season, values in sorted(coverage.items()):
        if not isinstance(values, Mapping):
            raise ValueError(f"coverage for {season!r} is not an object")
        observed = int(values.get("OBSERVED_ARCHIVED", 0))
        proxy = int(values.get("RETROSPECTIVE_DAY0_PROXY", 0))
        if observed < 0 or proxy < 0:
            raise ValueError(f"negative coverage count for {season!r}")
        seasons[str(season)] = {
            "observed_archived_rows": observed,
            "retrospective_day0_proxy_rows": proxy,
            "proxy_quote_eligible_rows": 0,
        }
        observed_total += observed
        proxy_total += proxy
    return {
        "audit": "NHL-V15-MARKET-COVERAGE-AUDIT-2026-12-04",
        "manifest": str(path.resolve()),
        "seasons": seasons,
        "observed_archived_rows": observed_total,
        "retrospective_day0_proxy_rows": proxy_total,
        "proxy_quote_eligible_rows": 0,
        "synthetic_market_caveat_present": synthetic_caveat,
        "status": (
            "RESEARCH_ONLY_PROXY_COVERAGE_BLOCKED"
            if synthetic_caveat
            else "BLOCKED_MISSING_SYNTHETIC_MARKET_CAVEAT"
        ),
        "production_authority_changed": False,
        "quote_policy": "BLOCK_RETROSPECTIVE_PROXY_ROWS_FROM_QUOTE_COHORT",
        "missing_data_policy": "NO_QUOTE_OR_PROBABILITY_SYNTHESIS",
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("manifest", type=Path)
    args = parser.parse_args()
    print(json.dumps(audit(args.manifest), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
