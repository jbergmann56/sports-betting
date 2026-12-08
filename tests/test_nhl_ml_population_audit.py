"""Offline tests for the later ML population audit."""

import csv
import importlib.util
import tempfile
import unittest
from pathlib import Path


SOURCE = (Path(__file__).resolve().parents[1] /
          "docs/research/reproduction/nhl-2026-12-04/ml_population_audit.py")
spec = importlib.util.spec_from_file_location("nhl_ml_population_audit", SOURCE)
audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)


FIELDS = [
    "game_id", "season_end", "ml_away", "ml_home", "anchor", "ml_snapshot",
    "ml_direct_selected_book", "ml_direct_observation_id", "model_observation_id",
    "outcome_used_for_market_selection", "evaluation_status", "wager_id",
]


class TestNHLMLPopulationAudit(unittest.TestCase):
    def test_target_direct_rows_have_explicit_snapshot_status(self):
        with tempfile.TemporaryDirectory() as raw:
            path = Path(raw) / "population.csv"
            with path.open("w", newline="", encoding="utf-8") as stream:
                writer = csv.DictWriter(stream, fieldnames=FIELDS)
                writer.writeheader()
                for game_id, season, snapshot in (("1", "2023", "historical_latest_pregame_consistent"),
                                                   ("2", "2024", "opening_fallback"),
                                                   ("3", "2025", "capture_time_unknown")):
                    writer.writerow({
                        "game_id": game_id, "season_end": season, "ml_away": "100",
                        "ml_home": "-120", "anchor": "0.55", "ml_snapshot": snapshot,
                        "ml_direct_selected_book": "book", "ml_direct_observation_id": "obs-" + game_id,
                        "model_observation_id": "model-" + game_id,
                        "outcome_used_for_market_selection": "0", "evaluation_status": "Forward",
                        "wager_id": "",
                    })
            result = audit.audit(path)
            self.assertEqual(result["target_rows"], 3)
            self.assertEqual(result["target_direct_selected_rows"], 3)
            self.assertEqual(result["target_capture_time_unknown_rows"], 1)
            self.assertEqual(result["invalid_price_rows"], [])
            self.assertFalse(result["production_authority_changed"])

    def test_duplicate_and_inferred_rows_are_explicit(self):
        with tempfile.TemporaryDirectory() as raw:
            path = Path(raw) / "population.csv"
            row = {
                "game_id": "1", "season_end": "2023", "ml_away": "bad", "ml_home": "-120",
                "anchor": "0.55", "ml_snapshot": "historical_latest_pregame_consistent",
                "ml_direct_selected_book": "book", "ml_direct_observation_id": "obs",
                "model_observation_id": "model", "outcome_used_for_market_selection": "1",
                "evaluation_status": "Forward", "wager_id": "",
            }
            with path.open("w", newline="", encoding="utf-8") as stream:
                writer = csv.DictWriter(stream, fieldnames=FIELDS)
                writer.writeheader(); writer.writerow(row); writer.writerow(row)
            result = audit.audit(path)
            self.assertEqual(result["duplicate_game_rows"], 1)
            self.assertEqual(result["duplicate_observation_rows"], 1)
            self.assertEqual(result["target_inferred_outcome_rows"], 2)
            self.assertEqual(result["invalid_price_rows"], [2, 3])


if __name__ == "__main__":
    unittest.main()
