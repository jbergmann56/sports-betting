"""Offline tests for NHL sizing-governance field inventory."""

import csv
import importlib.util
import tempfile
import unittest
from pathlib import Path


SOURCE = (Path(__file__).resolve().parents[1] /
          "docs/research/reproduction/nhl-2026-12-04/sizing_governance_audit.py")
spec = importlib.util.spec_from_file_location("nhl_sizing_governance_audit", SOURCE)
audit_module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit_module)


class TestNHLSizingGovernanceAudit(unittest.TestCase):
    def write(self, path: Path, fields: list[str], rows: list[dict[str, str]]) -> None:
        with path.open("w", newline="", encoding="utf-8") as stream:
            writer = csv.DictWriter(stream, fieldnames=fields)
            writer.writeheader()
            writer.writerows(rows)

    def test_zero_recommended_kelly_is_not_a_certification(self):
        with tempfile.TemporaryDirectory() as raw:
            path = Path(raw) / "pl.csv"
            self.write(path, ["recommended_kelly", "anchor"], [
                {"recommended_kelly": "0", "anchor": "0.55"},
                {"recommended_kelly": "0", "anchor": "0.45"},
            ])
            result = audit_module.audit(path, "PL")
            field = result["field_inventory"]["recommended_kelly"][0]
            self.assertEqual(field["nonblank"], 2)
            self.assertEqual(field["nonzero_or_nontrivial"], 0)
            self.assertFalse(result["sizing_certified"])
            self.assertEqual(result["disposition"], "RESEARCH_ONLY_SIZING_BLOCKED")

    def test_full_kelly_without_uncertainty_or_exposure_remains_blocked(self):
        with tempfile.TemporaryDirectory() as raw:
            path = Path(raw) / "ou.csv"
            self.write(path, ["gradient_value_full_kelly", "recommended_kelly"], [
                {"gradient_value_full_kelly": "0.12", "recommended_kelly": "0"},
            ])
            result = audit_module.audit(path, "OU")
            self.assertEqual(result["field_inventory"]["full_kelly"][0]["nonzero_or_nontrivial"], 1)
            self.assertIn("probability_uncertainty", result["missing_governance_categories"])
            self.assertIn("exposure", result["missing_governance_categories"])
            self.assertFalse(result["production_authorization_changed"])

    def test_missing_sizing_headers_are_explicit(self):
        with tempfile.TemporaryDirectory() as raw:
            path = Path(raw) / "ml.csv"
            self.write(path, ["game_id", "probability"], [{"game_id": "1", "probability": "0.5"}])
            result = audit_module.audit(path, "ML")
            self.assertIn("full_kelly", result["missing_governance_categories"])
            self.assertIn("dependence", result["missing_governance_categories"])
            self.assertEqual(result["rows"], 1)


if __name__ == "__main__":
    unittest.main()
