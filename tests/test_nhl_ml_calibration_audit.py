"""Offline tests for chronological NHL ML calibration auditing."""

import importlib.util
import unittest
from pathlib import Path


SOURCE = (Path(__file__).resolve().parents[1] /
          "docs/research/reproduction/nhl-2026-12-04/ml_calibration_audit.py")
spec = importlib.util.spec_from_file_location("nhl_ml_calibration_audit", SOURCE)
audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)


def row(season: str, week: int, regime: str, target: int, anchor: float, candidate: float) -> dict[str, str]:
    return {
        "season_end": season,
        "season_week": str(week),
        "srs_input_regime": regime,
        "target": str(target),
        "MarketAnchor_probability": str(anchor),
        "OffsetLinear_probability": str(candidate),
    }


class TestNHLMLCalibrationAudit(unittest.TestCase):
    def test_calibration_and_reliability_are_explicit(self):
        records = [row("2025", week, "current_season_pregame", week % 2, 0.5, 0.75 if week % 2 else 0.25)
                   for week in range(1, 11)]
        result = audit.run(records)
        metrics = result["season_metrics"]["2025"]["OffsetLinear"]
        self.assertEqual(metrics["games"], 10)
        self.assertAlmostEqual(metrics["calibration_gap"], 0.0)
        self.assertGreaterEqual(metrics["ece_10"], 0.0)
        self.assertTrue(metrics["reliability"])
        self.assertFalse(result["production_promotion"])

    def test_market_relative_bootstrap_is_deterministic(self):
        records = [row("2024", week, "previous_season", week % 2, 0.5, 0.5)
                   for week in range(1, 11)]
        first = audit.run(records)["market_relative_brier_bootstrap"]["2024"]["OffsetLinear"]
        second = audit.run(records)["market_relative_brier_bootstrap"]["2024"]["OffsetLinear"]
        self.assertEqual(first, second)
        self.assertEqual(first["brier_difference_candidate_minus_anchor"], 0.0)

    def test_invalid_rows_are_not_scored(self):
        records = [row("2022", 1, "previous_season", 1, 0.5, 0.5)]
        records[0]["OffsetLinear_probability"] = ""
        self.assertIsNone(audit._metric(records, "OffsetLinear"))


if __name__ == "__main__":
    unittest.main()
