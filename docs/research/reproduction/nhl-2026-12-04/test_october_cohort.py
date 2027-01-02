import csv
import math
import unittest
from pathlib import Path

from october_cohort import DAY0, JOINT, grade, normalize, paired, proper, summaries


class Cohort(unittest.TestCase):
    def test_push_is_a_third_outcome(self):
        teams = ("ABC", "DEF")
        for side in ("Over", "Under"):
            self.assertEqual(grade(teams, (2, 4), "OU", side, 6), "P")
        brier, log = proper((.4, .45, .15), "P")
        self.assertAlmostEqual(brier, .4**2+.45**2+.85**2)
        self.assertAlmostEqual(log, -math.log(.15))
        with self.assertRaises(AssertionError):
            proper((.5, .5, .15), "P")

    def test_orientation(self):
        teams = ("ABC", "DEF")
        self.assertEqual(grade(teams, (2, 3), "PL", "ABC +1.5", 1.5), "W")
        self.assertEqual(grade(teams, (2, 3), "PL", "DEF -1.5", -1.5), "L")
        self.assertEqual(grade(teams, (2, 3), "ML", "ABC", 0), "L")
        with self.assertRaises(AssertionError):
            grade(teams, (2, 3), "PL", "ABC +1.5", -1.5)

    def test_missing_id_recovery_is_scoped(self):
        row = dict(date="2026-10-28", game_id="", game="ABC@DEF", market="ML", selection="ABC",
                   model=JOINT[28], start_utc="", line="", model_p_win=".6", model_p_loss=".4",
                   model_p_push="0")
        official = {("ABC", "DEF"): ("101", (4, 2), "2026-10-29T00:00:00Z")}
        data = normalize(28, [row], official)
        self.assertEqual(next(iter(data))[0], "101")
        for bad in (dict(row, game_id="999"), dict(row, model=DAY0.format("ML"))):
            with self.assertRaises(AssertionError):
                normalize(28, [bad], official)
        with self.assertRaises(KeyError):
            normalize(28, [dict(row, game="DEF@ABC")], official)
        with self.assertRaises(AssertionError):
            normalize(28, [row, row], official)

    def test_both_sides_required(self):
        data = {}
        for role in ("base", "alternative"):
            data["1","ML","ABC",0,role] = ("W", (.6,.4,0), (.32,.51))
        with self.assertRaises(AssertionError):
            paired(28, data)
        for role in ("base", "alternative"):
            data["1","ML","DEF",0,role] = ("L", (.4,.6,0), (.32,.51))
        self.assertEqual(len(paired(28, data)), 1)
        data["1","ML","DEF",0,"alternative"] = ("L", (.3,.7,0), (.18,.36))
        with self.assertRaises(AssertionError):
            paired(28, data)

    def test_published_cohort(self):
        folder = Path(__file__).parent
        with (folder/"october_cohort_games.csv").open() as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 42)
        self.assertEqual(sum(int(r["push"]) for r in rows), 1)
        for r in rows:
            for field in ("brier", "log"):
                for key in ("baseline_"+field, "challenger_"+field, field+"_gain"):
                    r[key] = float(r[key])
                self.assertAlmostEqual(r["baseline_"+field]-r["challenger_"+field], r[field+"_gain"])
        results = summaries(rows)
        self.assertEqual(len(results), 6)
        for r in results:
            self.assertLess(r["oct27_gain"]*r["oct28_gain"], 0)
            self.assertEqual(r["sign_p"], 1)
        self.assertAlmostEqual(results[4]["gain"], .02322915)
        self.assertAlmostEqual(results[4]["date_balanced_gain"], .00291251)
        with self.assertRaises(AssertionError):
            summaries(rows+[rows[0]])
