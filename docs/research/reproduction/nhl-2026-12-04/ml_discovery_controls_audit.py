"""Audit chronology, clustering, and multiplicity controls in later ML exports."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
from collections import Counter
from pathlib import Path


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def read(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def audit(metrics: Path, clustered: Path, nominations: Path) -> dict[str, object]:
    metric_rows = read(metrics)
    cluster_rows = read(clustered)
    nomination_rows = read(nominations)
    years = sorted({row.get("season_end", "") for row in metric_rows})
    cluster_years = sorted({row.get("season_end", "") for row in cluster_rows})
    statuses = Counter(row.get("evaluation_status", "") for row in metric_rows)
    no_adjusted_fields = not any(
        "adjust" in field.lower() or "holm" in field.lower() or "fdr" in field.lower()
        for row in cluster_rows + nomination_rows for field in row
    )
    production_statuses = Counter(row.get("production_status", "") for row in nomination_rows)
    qualified = sum(row.get("qualified_pre2025_shadow", "0") == "1" for row in nomination_rows)
    return {
        "audit": "NHL-ML-DISCOVERY-CONTROLS-AUDIT-2026-12-04",
        "metrics_sha256": sha256(metrics),
        "clustered_sha256": sha256(clustered),
        "nominations_sha256": sha256(nominations),
        "metric_rows": len(metric_rows),
        "chronological_evaluation_statuses": dict(sorted(statuses.items())),
        "metric_years": years,
        "clustered_years": cluster_years,
        "cluster_week_counts": dict(sorted(Counter(row.get("week_clusters", "") for row in cluster_rows).items())),
        "nomination_rows": len(nomination_rows),
        "qualified_pre2025_shadow_rows": qualified,
        "nomination_production_statuses": dict(sorted(production_statuses.items())),
        "explicit_adjusted_multiple_testing_field": not no_adjusted_fields,
        "full_declared_discovery_gate": set(years) >= {"2022", "2023", "2024", "2025"} and set(cluster_years) >= {"2022", "2023", "2024", "2025"} and not no_adjusted_fields,
        "production_authority_changed": False,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--metrics", type=Path, required=True)
    parser.add_argument("--clustered", type=Path, required=True)
    parser.add_argument("--nominations", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(audit(args.metrics, args.clustered, args.nominations), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
