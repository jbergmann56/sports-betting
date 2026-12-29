"""Focused synthetic tests for the historical label audit. No private inputs."""
import unittest

from scripts.research.ncaafb_original_training_audit import grades


class TrainingAuditTest(unittest.TestCase):
    def setUp(self):
        row = {"year": "2025", "week": "1", "Away": "A", "Home": "B",
               "Away Line": "3", "Away Score": "10", "Home Score": "13",
               "Away SWin": "1", "DIFF VS SPREAD": "0"}
        self.original = [row.copy(), row.copy()]
        self.repaired = [row.copy(), row.copy()]
        self.ledger = [{"game_key": "2025|1|A|B", "side": "Away", "return": "1"}
                       for _ in range(2)]

    def run_check(self):
        return grades(self.original, self.repaired, self.ledger)

    def test_push_counts_once(self):
        self.assertEqual(self.run_check()["old_W_to_WLP"], [0, 0, 1])

    def test_label_reversal(self):
        for row in self.original + self.repaired:
            row.update({"Home Score": "14", "DIFF VS SPREAD": "-1"})
        self.assertEqual(self.run_check()["old_W_to_WLP"], [0, 1, 0])

    def test_conflicting_line(self):
        self.repaired[1]["Away Line"] = "2"
        with self.assertRaises(ValueError):
            self.run_check()

    def test_missing_repeat(self):
        self.ledger.pop()
        with self.assertRaises(ValueError):
            self.run_check()

    def test_flag_change(self):
        self.original[0]["Away SWin"] = "0"
        with self.assertRaises(ValueError):
            self.run_check()

    def test_inconsistent_margin(self):
        for row in self.repaired:
            row["DIFF VS SPREAD"] = "1"
        with self.assertRaises(ValueError):
            self.run_check()
