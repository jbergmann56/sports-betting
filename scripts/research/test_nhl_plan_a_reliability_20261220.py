"""No private artifacts required."""
import math
import unittest

from nhl_plan_a_reliability_20261220 import binary, checked, contrast, summarize


class ReliabilityTests(unittest.TestCase):
    def test_one_event_per_contract(self):
        rows = [("a",1,*binary(.2,1),"A"),("a",0,*binary(.3,0),"B")]
        r = summarize(rows)
        self.assertEqual((r["dates"],r["n"],r["events"]),(1,2,1))
        self.assertAlmostEqual(r["expected"],.5)
        self.assertAlmostEqual(r["brier"],(.64+.09)/2)

    def test_push_decomposition(self):
        p,u = .45,.15
        for y in (0,1,2):
            value = binary(u,y==1)[2]
            if y != 1:
                value += binary(p/(1-u),y==0)[2]
            self.assertAlmostEqual(value,-math.log([p,u,1-p-u][y]))

    def test_tampering(self):
        with self.assertRaises(ValueError):
            checked(b"wrong","0"*64)

    def test_wrong_game(self):
        with self.assertRaises(ValueError):
            contrast([("a",1,*binary(.2,1),"A")],[("a",1,*binary(.2,1),"B")])

    def test_date_blocks_game_weight(self):
        sample = [("a",1,*binary(.8,1),"A"),("a",1,*binary(.8,1),"B"),
                  ("b",1,*binary(.5,1),"C"),("c",1,*binary(.5,1),"D")]
        base = [(d,y,*binary(.5,y),g) for d,y,_,_,_,g in sample]
        r = contrast(sample,base)
        self.assertAlmostEqual(r["delta"][0],-.105)
        self.assertEqual(r["omit"]["a"],[0,0])
        self.assertAlmostEqual(r["omit"]["b"][0],-.14)
        self.assertAlmostEqual(r["nominal95"][0][0],-.21)
        self.assertAlmostEqual(r["nominal95"][0][1],0)

    def test_two_dates_no_interval(self):
        s = [("a",1,*binary(.1,1),"A"),("b",0,*binary(.2,0),"B")]
        self.assertNotIn("nominal95",contrast(s,s))
