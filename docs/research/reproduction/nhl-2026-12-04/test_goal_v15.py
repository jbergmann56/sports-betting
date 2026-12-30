import unittest
from decimal import Decimal as D
import goal_v15 as v


class TestIssuedMeans(unittest.TestCase):
    def setUp(self):
        self.game = dict(day="2026-12-30",game_id="1",away="A",home="H",
                         start_utc="2026-12-30T21:00:00Z",p_total="6",m_total="6.2")
        self.pair = dict(id="1",date=self.game["day"],cutoff=self.game["day"],away="A",home="H",
                         start_utc=self.game["start_utc"],line="6",day0_release=v.native.D0,
                         v15_release=v.native.V15,v15_over=".35",v15_push=".15",v15_under=".5")
        self.sides = [dict(game_id="NHL:2026-12-30:A@H",game="A @ H",date=self.game["day"],
                           market="OU",model_version=v.native.V15,line="6",selection=side,
                           model_p_win=w,model_p_push=".15",model_p_loss=l,expected_goals="5.99")
                      for side,w,l in [("Over",".35",".5"),("Under",".5",".35")]]
        self.src = dict(day=self.game["day"],received="2026-12-30T16:00:00Z",
                        m_received="2026-12-30T18:00:00Z")

    def check(self,t="2026-12-30T17:00:00Z"):
        return list(v.join([self.game],[self.pair],self.sides,self.src,t,"sha"))

    def test_one_game_and_clocks(self):
        row, = self.check()
        self.assertEqual((row["p_gap"],row["m_gap"]),(D("-.01"),D("-.21")))
        self.assertEqual((row["p_v_lag_seconds"],row["m_v_lag_seconds"]),(3600,-3600))

    def test_no_inversion(self):
        self.sides[0].pop("expected_goals")
        with self.assertRaises(KeyError):
            self.check()

    def test_disagreement(self):
        self.sides[0]["expected_goals"]="6"
        with self.assertRaises(ValueError):
            self.check()

    def test_wrong_side_or_edition(self):
        first = self.sides[0]
        for k,t in [("selection","Under"),("line","6.5"),("model_version","other"),
                    ("date","2026-12-29"),("game","H @ A"),("model_p_win",".34")]:
            self.sides[0] = dict(first,**{k:t})
            with self.subTest(k=k), self.assertRaises(AssertionError):
                self.check()

    def test_changed_vector(self):
        self.pair["v15_under"]=".49"
        with self.assertRaises(AssertionError):
            self.check()

    def test_late(self):
        with self.assertRaises(AssertionError):
            self.check(self.game["start_utc"])
        self.src["m_received"]="2026-12-30T21:01:00Z"
        with self.assertRaises(AssertionError):
            self.check()

    def test_missing(self):
        self.sides.pop()
        with self.assertRaises(AssertionError):
            self.check()

    def test_offset_is_within_slate(self):
        rows = [dict(day=d,v=D(6),p=D(6-x),p_gap=D(x)) for d,x in [("a",1),("a",-2),("b",1)]]
        stats = v.compare(rows,"p")
        self.assertEqual((stats["gap"],stats["abs_slate_sum"],stats["within_share"]),(0,2,D(".5")))
        self.assertEqual(v.compare(rows,"p","a")["game_mean"],1)
