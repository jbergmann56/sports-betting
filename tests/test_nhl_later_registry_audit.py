"""Offline tests for later NHL registry exports."""

import csv
import importlib.util
import tempfile
import unittest
from pathlib import Path


SOURCE = (Path(__file__).resolve().parents[1] /
          "docs/research/reproduction/nhl-2026-12-04/later_registry_audit.py")
spec = importlib.util.spec_from_file_location("nhl_later_registry_audit", SOURCE)
audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)


class TestNHLLaterRegistryAudit(unittest.TestCase):
    def test_ml_registry_has_one_probability_authority_without_promotion(self):
        with tempfile.TemporaryDirectory() as raw:
            path = Path(raw) / "ml.csv"
            with path.open("w", newline="", encoding="utf-8") as stream:
                writer = csv.DictWriter(stream, fieldnames=[
                    "model", "role", "production_probability_authority", "betting_status",
                ])
                writer.writeheader()
                writer.writerows([
                    {"model": "MarketAnchor", "role": "Champion", "production_probability_authority": "1", "betting_status": "Pass by default; no independent edge"},
                    {"model": "OffsetLinear", "role": "Primary challenger", "production_probability_authority": "0", "betting_status": "Shadow only"},
                ])
            result = audit.audit_ml(path)
            self.assertEqual(result["production_probability_models"], ["MarketAnchor"])
            self.assertFalse(result["production_promotion"])
            self.assertEqual(result["invalid_authority_flags"], [])

    def test_ou_registry_retains_unvalidated_shadow_rows(self):
        with tempfile.TemporaryDirectory() as raw:
            path = Path(raw) / "ou.csv"
            with path.open("w", newline="", encoding="utf-8") as stream:
                writer = csv.DictWriter(stream, fieldnames=[
                    "value_model", "governance_status", "research_tier",
                    "production_promotion", "price_validation_2024", "evidence_conclusion",
                ])
                writer.writeheader()
                writer.writerow({
                    "value_model": "GradientResidual", "governance_status": "shadow",
                    "research_tier": "Lean", "production_promotion": "False",
                    "price_validation_2024": "UNAVAILABLE", "evidence_conclusion": "monitor",
                })
            result = audit.audit_ou(path)
            self.assertEqual(result["production_promotion_rows"], [])
            self.assertEqual(result["price_validation_2024"], {"UNAVAILABLE": 1})


if __name__ == "__main__":
    unittest.main()
