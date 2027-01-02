from math import log
import unittest

from gs_v13_tie import detail, split, summarize


def fixture(i, margin, week, games=2):
    row = dict(date=str(i), margin=margin, week=week, games=games)
    for src, h, a in (("v13", .6, .2), ("pooled", .4, .4)):
        row[src+"_home"] = h
        row[src+"_tie"] = .2
        row[src+"_away"] = a
        row[src+"_decisive_log"] = -log((h if margin > 0 else a)/.8) if margin else None
    return row


class TieScore(unittest.TestCase):
    def test_tie(self):
        r = split(.6,.2,.2,0,2)
        self.assertAlmostEqual(r["tie_brier"], .64)
        self.assertAlmostEqual(r["three_log"], -log(.2))
        self.assertIsNone(r["conditional_log"])
        self.assertEqual(r["winner_term"], 0)

    def test_winner(self):
        for margin, p in ((1,.6),(-2,.2)):
            r = split(.6,.2,.2,margin,3)
            self.assertAlmostEqual(r["conditional_log"], -log(p/.8))
            self.assertAlmostEqual(r["tie_log"], -log(.8))
            self.assertAlmostEqual(r["three_log"], -log(p))

    def test_single(self):
        r = split(.5,0,.5,2,1)
        self.assertEqual(r["tie_log"], 0)
        self.assertEqual(r["tie_brier"], 0)
        with self.assertRaises(AssertionError):
            split(.4,.2,.4,2,1)

    def test_no_clipping(self):
        for values in ((0,.5,.5,1,2), (.4,0,.6,0,2), (1,0,0,-1,1)):
            with self.assertRaisesRegex(ValueError, "ZERO_OBSERVED_PROBABILITY"):
                split(*values)
        with self.assertRaises(AssertionError):
            split(.3,.2,.4,1,2)

    def test_whole_week_and_denominators(self):
        rows = [detail(fixture(i, x, w)) for i,(x,w) in enumerate(((0,"A"),(1,"A"),(-1,"B")))]
        r = summarize(rows)
        self.assertEqual((r["decisive"], r["ties"]), (2,1))
        self.assertAlmostEqual(r["three_log_gap"], r["conditional_log_gap"]*2/3)
        self.assertEqual(summarize(rows, "A")["dates"], 1)
        self.assertEqual(summarize(rows, "B")["observed_tie"], .5)
        with self.assertRaises(AssertionError):
            summarize(rows*2)

    def test_reject_changed_decisive_reference(self):
        with self.assertRaises(AssertionError):
            detail(dict(fixture(1, 2, "A"), v13_decisive_log=.3))
