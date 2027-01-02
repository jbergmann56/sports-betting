import csv
import unittest

import ml_omissions as study


class TestOmissions(unittest.TestCase):
    def setUp(self):
        self.rows = list(csv.DictReader(study.pinned(
            "side_audit.csv", study.INPUTS["side_audit.csv"]).decode().splitlines()))
        for r in self.rows:
            for key in ("away_brier", "away_log"):
                r[key] = float(r[key])

    def test_strict_reversal(self):
        values = {"a": 4, "b": -1, "c": 1}
        self.assertEqual(study.compare(values, {"a", "c"})["reversal"], 1)
        tied = study.compare(values, {"a"})
        self.assertEqual((tied["tie"], tied["reversal"]), (1, 0))

    def test_reject_bad_omissions(self):
        for omit in (set(), {"c"}, {"a", "b"}):
            with self.assertRaises(ValueError):
                study.compare({"a": 1, "b": -2}, omit)

    def test_reject_changed_panel(self):
        for rows in (self.rows[1:], self.rows + self.rows[:1],
                     [dict(self.rows[0], home="XXX")] + self.rows[1:]):
            with self.assertRaises(ValueError):
                study.groups(rows)

    def test_team_removes_both_venues(self):
        details, summaries = study.analyze(self.rows)
        self.assertEqual(len(summaries), 12)
        for r in details:
            if r["unit"] == "team":
                expected = {v["game_id"] for v in self.rows if r["omit"] in (v["home"], v["away"])}
                self.assertEqual(expected, set(r["removed"].split("|")))
                self.assertEqual(r["n"], 22-len(expected))
