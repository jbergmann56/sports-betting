"""Offline tests for chronological champion-independent discovery controls."""

import importlib.util
import unittest
from pathlib import Path


SOURCE = (Path(__file__).resolve().parents[1] /
          "docs/research/reproduction/nhl-2026-12-04/ml_champion_independent_discovery.py")
spec = importlib.util.spec_from_file_location("nhl_ml_champion_independent_discovery", SOURCE)
research = importlib.util.module_from_spec(spec)
spec.loader.exec_module(research)


def row(season: str, week: int, value: str, target: int, candidate: float, anchor: float) -> dict[str, str]:
    return {
        "season_end": season,
        "season_week": str(week),
        "phase": value,
        "market_role": "Home favorite",
        "odds_band": "Near pickem",
        "disagreement_band": "Within 2pp",
        "srs_alignment": "SRS agrees",
        "rest_regime": "Neither B2B",
        "target": str(target),
        "MarketAnchor_probability": str(anchor),
        "OffsetLinear_probability": str(candidate),
        "ml_direct_match_status": "direct_observation_selected",
    }


class TestNHLMLChampionIndependentDiscovery(unittest.TestCase):
    def test_multiple_testing_adjustments_preserve_order(self):
        self.assertEqual(research.holm_adjust([0.01, 0.02, 0.5]), [0.03, 0.04, 0.5])
        self.assertEqual(research.benjamini_hochberg([0.01, 0.02, 0.5]), [0.03, 0.03, 0.5])

    def test_holdout_is_not_used_for_discovery_selection(self):
        records = []
        for week in range(1, 11):
            for index in range(4):
                target = index % 2
                records.append(row("2022", week, "Weeks 1-7", target, 0.9 if target else 0.1, 0.5))
                records.append(row("2023", week, "Weeks 1-7", target, 0.9 if target else 0.1, 0.5))
                # The selected discovery pattern reverses in the holdout.
                records.append(row("2024", week, "Weeks 1-7", target, 0.1 if target else 0.9, 0.5))
                records.append(row("2025", week, "Weeks 1-7", target, 0.1 if target else 0.9, 0.5))
        result = research.run(records, minimum_discovery_games=30, minimum_holdout_games=30)
        selected = [hypothesis for hypothesis in result["hypotheses"] if hypothesis["discovery_selected"]]
        self.assertTrue(selected)
        self.assertTrue(all(hypothesis["research_tier"] == "Pass" for hypothesis in selected))
        self.assertFalse(result["production_promotion"])

    def test_missing_probability_rows_are_excluded(self):
        records = [row("2022", 1, "Weeks 1-7", 1, 0.6, 0.5)]
        records[0]["OffsetLinear_probability"] = ""
        self.assertIsNone(research._metric(records, "OffsetLinear"))


if __name__ == "__main__":
    unittest.main()
