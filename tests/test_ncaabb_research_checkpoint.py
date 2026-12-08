"""Regression checks on recovered observations, not model parity certification."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]


class NcaabbResearchCheckpointTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = json.loads((ROOT / "tests/fixtures/research/ncaabb_plan_a_checkpoint.json").read_text())
        cls.archive = ROOT / cls.manifest["archive"]

    def test_source_archive_is_frozen(self):
        self.assertEqual(hashlib.sha256(self.archive.read_bytes()).hexdigest(), self.manifest["sha256"])

    def test_recovered_cohorts_and_feature_limitations(self):
        with zipfile.ZipFile(self.archive) as archive:
            for expected in self.manifest["batches"]:
                with self.subTest(cohort=expected["entry"]):
                    data = json.loads(archive.read(expected["entry"]))
                    self.assertEqual(len(data["events"]), expected["events"])
                    self.assertEqual(len(data["market_quotes"]), expected["quotes"])
                    self.assertEqual(len(data["model_scores"]), expected["scores"])
                    self.assertEqual(dict(Counter(row["model_version"] for row in data["model_scores"])), expected["models"])
                    boards = [json.loads(row["raw_board_json"]) if isinstance(row["raw_board_json"], str)
                              else row["raw_board_json"] for row in data["events"]]
                    self.assertEqual({str(row["season_week"]) for row in boards}, {str(expected["season_week"])})
                    self.assertEqual({row["model_week_source"] for row in boards}, {expected["week_source"]})
                    for side in ("away", "home"):
                        present = lambda field: sum(row.get(field) not in (None, "") for row in boards)
                        self.assertEqual(present(side + "_prior_srs"), expected["prior_srs_present"])
                        self.assertEqual(present(side + "_srs_slope_28d"), expected["slopes_present"])

    def test_checkpoint_does_not_certify_predictions_or_promote(self):
        self.assertEqual(self.manifest["prediction_parity"], "NOT_RUN")
        self.assertFalse(self.manifest["promotion"])


if __name__ == "__main__":
    unittest.main()

