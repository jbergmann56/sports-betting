"""Offline tests for NHL external-baseline evidence controls."""

import csv
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path


SOURCE = (Path(__file__).resolve().parents[1] /
          "docs/research/reproduction/nhl-2026-12-04/external_baseline_audit.py")
spec = importlib.util.spec_from_file_location("nhl_external_baseline_audit", SOURCE)
audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)


class TestNHLExternalBaselineAudit(unittest.TestCase):
    def test_puckcast_and_momentum_statuses_remain_explicit(self):
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            puckcast = root / "puckcast.json"
            puckcast.write_text(json.dumps({
                "provider": "PuckCast", "slate_date": "2026-12-04",
                "published_utc": "2026-12-03T19:17:00Z",
                "source_url": "https://puckcast.ai/predictions",
                "source_kind": "RENDERED_TEXT_UNAUTHENTICATED",
                "forecasts": [{"away": "A", "home": "B", "market": "ML", "home_p": 0.55}],
            }), encoding="utf-8")
            comparison = root / "comparison.csv"
            with comparison.open("w", newline="", encoding="utf-8") as stream:
                writer = csv.DictWriter(stream, fieldnames=[
                    "market", "puckcast_status", "puckcast_ev", "momentum_status",
                    "momentum_ev", "quote_status", "production_authorized",
                ])
                writer.writeheader()
                writer.writerow({
                    "market": "ML", "puckcast_status": "PUBLISHED_PREGAME_TIME_RESEARCH_UNAUTHENTICATED",
                    "puckcast_ev": "0.01", "momentum_status": "MOMENTUM_NUMERIC_PROBABILITIES_NOT_VERIFIED",
                    "momentum_ev": "", "quote_status": "SAVED_INPUT_UNVERIFIED", "production_authorized": "False",
                })
            result = audit.audit([puckcast], comparison)
            self.assertEqual(result["puckcast"][0]["forecast_rows"], 1)
            self.assertEqual(result["comparison"]["puckcast_ev_rows"], 1)
            self.assertEqual(result["comparison"]["momentum_ev_rows"], 0)
            self.assertEqual(result["comparison"]["production_authorized_rows"], 0)
            self.assertEqual(result["disposition"], "EXTERNAL_RESEARCH_BASELINE_UNAUTHENTICATED; NO_PROMOTION")

    def test_non_ml_markets_are_not_implied_by_ml_forecasts(self):
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            puckcast = root / "puckcast.json"
            puckcast.write_text(json.dumps({"forecasts": [{"away": "A", "home": "B", "market": "ML", "home_p": 0.5}]}), encoding="utf-8")
            comparison = root / "comparison.csv"
            with comparison.open("w", newline="", encoding="utf-8") as stream:
                writer = csv.DictWriter(stream, fieldnames=["market", "puckcast_status", "puckcast_ev", "momentum_status", "momentum_ev", "quote_status", "production_authorized"])
                writer.writeheader(); writer.writerow({"market": "PL", "puckcast_status": "UNAVAILABLE_EXACT_CONTRACT_OR_DATE", "puckcast_ev": "", "momentum_status": "MOMENTUM_NUMERIC_PROBABILITIES_NOT_VERIFIED", "momentum_ev": "", "quote_status": "SAVED_INPUT_UNVERIFIED", "production_authorized": "False"})
            result = audit.audit([puckcast], comparison)
            self.assertEqual(result["puckcast"][0]["markets"], ["ML"])
            self.assertEqual(result["comparison"]["puckcast_ev_rows"], 0)
            self.assertEqual(result["comparison"]["markets"]["PL"], 1)

    def test_in_progress_official_snapshot_blocks_outcome_evaluation(self):
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            puckcast = root / "puckcast.json"
            puckcast.write_text(json.dumps({"forecasts": []}), encoding="utf-8")
            comparison = root / "comparison.csv"
            with comparison.open("w", newline="", encoding="utf-8") as stream:
                writer = csv.DictWriter(stream, fieldnames=["market", "puckcast_status", "puckcast_ev", "momentum_status", "momentum_ev", "quote_status", "production_authorized"])
                writer.writeheader()
            score = root / "score.json"
            score.write_text(json.dumps({"games": [{"gameState": "LIVE"}, {"gameState": "PRE"}]}), encoding="utf-8")
            result = audit.audit([puckcast], comparison, official_score=score)
            self.assertEqual(result["official_score_snapshot"]["final_games"], 0)
            self.assertFalse(result["official_score_snapshot"]["eligible_for_outcome_evaluation"])


if __name__ == "__main__":
    unittest.main()
