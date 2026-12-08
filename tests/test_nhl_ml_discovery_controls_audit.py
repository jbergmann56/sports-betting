"""Offline tests for later ML discovery-control auditing."""

import csv
import importlib.util
import tempfile
import unittest
from pathlib import Path


SOURCE = (Path(__file__).resolve().parents[1] /
          "docs/research/reproduction/nhl-2026-12-04/ml_discovery_controls_audit.py")
spec = importlib.util.spec_from_file_location("nhl_ml_discovery_controls_audit", SOURCE)
audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)


class TestNHLMLDiscoveryControlsAudit(unittest.TestCase):
    def write(self, path: Path, fields: list[str], rows: list[dict[str, str]]) -> None:
        with path.open("w", newline="", encoding="utf-8") as stream:
            writer = csv.DictWriter(stream, fieldnames=fields)
            writer.writeheader(); writer.writerows(rows)

    def test_partial_controls_are_not_called_full_gate(self):
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            self.write(root / "metrics.csv", ["season_end", "evaluation_status"], [
                {"season_end": "2023", "evaluation_status": "Schema selection"},
                {"season_end": "2024", "evaluation_status": "Forward validation"},
                {"season_end": "2025", "evaluation_status": "Frozen final test"},
            ])
            self.write(root / "clustered.csv", ["season_end", "week_clusters", "point", "ci_low", "ci_high"], [
                {"season_end": "2024", "week_clusters": "38", "point": "0", "ci_low": "-1", "ci_high": "1"},
                {"season_end": "2025", "week_clusters": "37", "point": "0", "ci_low": "-1", "ci_high": "1"},
            ])
            self.write(root / "nominations.csv", ["qualified_pre2025_shadow", "production_status"], [
                {"qualified_pre2025_shadow": "1", "production_status": "Shadow only; no production promotion"},
            ])
            result = audit.audit(root / "metrics.csv", root / "clustered.csv", root / "nominations.csv")
            self.assertFalse(result["explicit_adjusted_multiple_testing_field"])
            self.assertFalse(result["full_declared_discovery_gate"])
            self.assertEqual(result["qualified_pre2025_shadow_rows"], 1)
            self.assertFalse(result["production_authority_changed"])


if __name__ == "__main__":
    unittest.main()
