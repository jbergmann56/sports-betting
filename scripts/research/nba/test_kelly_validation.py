"""Synthetic research checks. No operational model output is changed."""
import math
import unittest
from scripts.research.nba.kelly_validation import grade, interval, log_score, slope, summarize


class KellyDiagnostics(unittest.TestCase):
    def test_settlement(self):
        self.assertEqual(grade(dict(market="Spread", side="Home", line="3"), 103, 100), 0)
        self.assertEqual(grade(dict(market="Total", side="Under", line="203.5"), 103, 100), 1)
        self.assertEqual(grade(dict(market="Moneyline", side="Home", line=""), 103, 100), -1)

    def test_no_double_scaling(self):
        row = dict(full=.08, payoff=-1)
        self.assertAlmostEqual(log_score(row, .25), math.log(.98))
        self.assertEqual(log_score(row, 0), 0)
        self.assertEqual(log_score(dict(row, payoff=0), 1), 0)

    def test_same_date_not_independent(self):
        rows = [dict(day="a", v=1), dict(day="a", v=-1)]
        self.assertIsNone(interval(rows, lambda x:x["v"]))
        self.assertEqual(interval(rows+[dict(day="b", v=1)], lambda x:x["v"]), [0,1])

    def test_unidentified_slope(self):
        self.assertIsNone(slope([dict(p=.55,book=.55,y=1)]))
        self.assertAlmostEqual(slope([dict(p=.6,book=.5,y=1)]),5)

    def test_empty_signal_set(self):
        rows = [dict(day="d",game="g",p=.6,book=.55,y=1,market=m)
                for m in ("Moneyline","Spread","Total")]
        report = summarize(rows, [])
        self.assertEqual(report["mean_log_growth"], {})
        self.assertIsNone(report["quarter_interval"])
