"""Offline tests for paired external/frozen probability diagnostics."""

import importlib.util
import json
import tempfile
import unittest
from pathlib import Path


SOURCE = (Path(__file__).resolve().parents[1] /
          "docs/research/reproduction/nhl-2026-12-04/"
          "external_baseline_comparison_audit.py")
spec = importlib.util.spec_from_file_location("nhl_external_baseline_comparison_audit", SOURCE)
audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)


class TestNHLExternalBaselineComparisonAudit(unittest.TestCase):
    def test_full_slate_provenance_variant_audit_is_explicit(self):
        artifact = (Path(__file__).resolve().parents[1] /
                    "docs/research/reproduction/nhl-2026-12-04/"
                    "external_baseline_full_slate_audit_20261204.json")
        record = json.loads(artifact.read_text(encoding="utf-8"))
        self.assertEqual(record["primary_capture"]["forecast_rows"], 12)
        self.assertTrue(record["primary_capture"]["receipt_hash_matches_capture"])
        self.assertFalse(record["row_level_hash_matches_primary_capture"])
        self.assertEqual(record["matched_rows"], 12)
        self.assertLess(record["metrics"]["frozen_day0"]["brier"], record["metrics"]["puckcast"]["brier"])
        self.assertIn("NO_PROMOTION", record["disposition"])

    def test_pinned_comparison_preserves_frozen_authority(self):
        artifact = (Path(__file__).resolve().parents[1] /
                    "docs/research/reproduction/nhl-2026-12-04/"
                    "external_baseline_comparison_audit_20261204.json")
        record = json.loads(artifact.read_text(encoding="utf-8"))
        self.assertEqual(record["matched_rows"], 6)
        self.assertLess(record["metrics"]["frozen_day0"]["brier"], record["metrics"]["puckcast"]["brier"])
        self.assertTrue(record["eligible_for_probability_comparison"])
        self.assertFalse(record["production_authority_changed"])
        self.assertIn("NO_PROMOTION", record["disposition"])

    def test_exact_final_join_compares_without_promotion(self):
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            puckcast = root / "puckcast.json"
            puckcast.write_text(json.dumps({
                "provider": "PuckCast", "source_url": "https://puckcast.ai/predictions",
                "source_kind": "RENDERED_TEXT_UNAUTHENTICATED", "published_utc": "2026-12-03T19:17:00Z",
                "forecasts": [{"away": "A", "home": "B", "market": "ML", "home_p": 0.7}],
            }), encoding="utf-8")
            score = root / "score.json"
            score.write_text(json.dumps({"games": [{"id": 1, "gameState": "OFF",
                "awayTeam": {"abbrev": "A", "score": 1}, "homeTeam": {"abbrev": "B", "score": 2}}]}), encoding="utf-8")
            frozen = root / "frozen.json"
            frozen.write_text(json.dumps({"model_rows": [{"market": "ML", "model": "Day-0 Champion",
                "game": "A @ B", "selection": "B", "p_win": 0.6}]}), encoding="utf-8")
            result = audit.audit(puckcast, score, frozen)
            self.assertTrue(result["eligible_for_probability_comparison"])
            self.assertEqual(result["matched_rows"], 1)
            self.assertIsNotNone(result["metrics"]["brier_puckcast_minus_frozen"])
            self.assertFalse(result["production_authority_changed"])

    def test_missing_frozen_row_is_not_synthesized(self):
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            puckcast = root / "puckcast.json"
            puckcast.write_text(json.dumps({"forecasts": [{"away": "A", "home": "B", "market": "ML", "home_p": 0.7}]}), encoding="utf-8")
            score = root / "score.json"
            score.write_text(json.dumps({"games": [{"gameState": "OFF", "awayTeam": {"abbrev": "A", "score": 1}, "homeTeam": {"abbrev": "B", "score": 2}}]}), encoding="utf-8")
            frozen = root / "frozen.json"
            frozen.write_text(json.dumps({"model_rows": []}), encoding="utf-8")
            result = audit.audit(puckcast, score, frozen)
            self.assertFalse(result["eligible_for_probability_comparison"])
            self.assertEqual(result["matched_rows"], 0)
            self.assertEqual(result["missing_matches"][0]["reason"], "NO_FROZEN_DAY0_HOME_PROBABILITY")


if __name__ == "__main__":
    unittest.main()
