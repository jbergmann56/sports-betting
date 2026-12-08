"""Offline tests for final-result external-baseline scoring controls."""

import importlib.util
import json
import tempfile
import unittest
from pathlib import Path


SOURCE = (Path(__file__).resolve().parents[1] /
          "docs/research/reproduction/nhl-2026-12-04/"
          "external_baseline_outcome_audit.py")
spec = importlib.util.spec_from_file_location("nhl_external_baseline_outcome_audit", SOURCE)
audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)


class TestNHLExternalBaselineOutcomeAudit(unittest.TestCase):
    def test_pinned_dec03_audit_is_research_only(self):
        artifact = (Path(__file__).resolve().parents[1] /
                    "docs/research/reproduction/nhl-2026-12-04/"
                    "external_baseline_outcome_audit_20261204.json")
        record = json.loads(artifact.read_text(encoding="utf-8"))
        self.assertEqual(record["official_games"], 12)
        self.assertEqual(record["final_games"], 12)
        self.assertEqual(record["matched_rows"], 6)
        self.assertAlmostEqual(record["metrics"]["brier"], 0.23656016666666665)
        self.assertTrue(record["eligible_for_outcome_evaluation"])
        self.assertFalse(record["production_authority_changed"])
        self.assertIn("NO_PROMOTION", record["disposition"])

    def test_final_exact_join_scores_without_authorizing(self):
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            puckcast = root / "puckcast.json"
            puckcast.write_text(json.dumps({
                "provider": "PuckCast", "slate_date": "2026-12-03",
                "source_url": "https://puckcast.ai/predictions",
                "source_kind": "RENDERED_TEXT_UNAUTHENTICATED",
                "forecasts": [{"away": "A", "home": "B", "market": "ML", "home_p": 0.7}],
            }), encoding="utf-8")
            score = root / "score.json"
            score.write_text(json.dumps({
                "games": [{"id": 1, "gameState": "OFF",
                           "awayTeam": {"abbrev": "A", "score": 1},
                           "homeTeam": {"abbrev": "B", "score": 2}}],
            }), encoding="utf-8")
            result = audit.audit(puckcast, score)
            self.assertTrue(result["eligible_for_outcome_evaluation"])
            self.assertEqual(result["matched_rows"], 1)
            self.assertEqual(result["metrics"]["accuracy"], 1.0)
            self.assertFalse(result["production_authority_changed"])
            self.assertIn("NO_PROMOTION", result["disposition"])

    def test_incomplete_final_snapshot_remains_ineligible(self):
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            puckcast = root / "puckcast.json"
            puckcast.write_text(json.dumps({
                "forecasts": [{"away": "A", "home": "B", "market": "ML", "home_p": 0.7}],
            }), encoding="utf-8")
            score = root / "score.json"
            score.write_text(json.dumps({
                "games": [{"gameState": "LIVE", "awayTeam": {"abbrev": "A", "score": 0},
                           "homeTeam": {"abbrev": "B", "score": 0}}],
            }), encoding="utf-8")
            result = audit.audit(puckcast, score)
            self.assertFalse(result["eligible_for_outcome_evaluation"])
            self.assertEqual(result["matched_rows"], 0)


if __name__ == "__main__":
    unittest.main()
