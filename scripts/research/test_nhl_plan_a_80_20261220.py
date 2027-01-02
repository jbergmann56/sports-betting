"""Synthetic checks with no private fixture dependency."""
import math
import unittest

from nhl_plan_a_80_20261220 import SIZES, blocks, intervals, outcome, pinned, score


class PlanAUpdate(unittest.TestCase):
    def test_final(self):
        self.assertEqual([outcome(m,l,2,1) for m,l in
                          [("ML",None),("PL",-1.5),("OU",6.5)]], [0,2,2])

    def test_push(self):
        self.assertEqual(outcome("OU", 6, 4, 2), 1)
        self.assertAlmostEqual(score([.5,.2,.3],1)[1], -math.log(.2))

    def test_score(self):
        self.assertAlmostEqual(score([.4,0,.6],2)[0], .32)
        with self.assertRaises(ValueError):
            score([.2,.2,.2],1)

    def test_tampered(self):
        with self.assertRaises(ValueError):
            pinned("results.json", b"changed")

    def test_block_recovery(self):
        r = {"full":{"delta":[.1,-.05]}, "leave_date_out":{d:[.1,-.05] for d in SIZES}}
        sums = blocks(r,[.5,.6])
        out = intervals(sums)
        self.assertAlmostEqual(out["delta"][0],8.4/80)
        self.assertAlmostEqual(out["omit"]["2026-12-19"][1],-.05)
        r["leave_date_out"]["2026-12-02"] = [0,0]
        with self.assertRaises(ValueError):
            blocks(r,[.5,.6])
