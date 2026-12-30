import unittest
from decimal import Decimal as D
import goal_order as go


def game(i,v,p,m,line="6",day="a"):
    return dict(game_id=str(i),day=day,v=v,p=p,m=m,line=line)


class OrderTests(unittest.TestCase):
    def setUp(self):
        self.a = game(1,"6","6","6")
        self.b = game(2,"6.0000000000000001","6.00","5","6.0")
        self.c = game(3,"5","5","5","6.5")

    def test_precision_and_orientation(self):
        r, = go.pairs([self.b,self.a])
        self.assertEqual((r["group"],r["v"],r["p"],r["m"]),("equal",-1,0,1))
        self.assertEqual((r["vp"],r["vm"],r["pm"]),("right_tie","reverse","left_tie"))

    def test_both_tie(self):
        r, = go.pairs([self.a,game(4,6,6,6)])
        self.assertEqual(go.counts([r],"vp")["both_tie"],1)
        self.assertEqual(go.counts([r],"pm")["score"],0)

    def test_unique(self):
        with self.assertRaises(AssertionError):
            list(go.pairs([self.a,self.a]))

    def test_nonpositive(self):
        with self.assertRaises(AssertionError):
            list(go.pairs([self.a,game(2,0,4,5)]))

    def test_date_boundary(self):
        rows = list(go.pairs([self.a,self.b,self.c,game(5,4,4,4,day="b")]))
        self.assertEqual([r["group"] for r in rows],["equal","different","different"])
        self.assertEqual(go.counts(rows,"vp")["score"],D(2)/3)

    def test_omit_all_incident_pairs(self):
        rows = list(go.pairs([self.a,self.b,self.c]))
        by = list(go.summarize(rows,["a"],"1"))
        self.assertEqual(sum(r["n"] for r in by if r["day"]=="a" and r["models"]=="vp"),1)
        self.assertEqual(by[0]["status"],"UNDEFINED_EMPTY")
        self.assertIsNone(by[1]["date_average"])

    def test_weighting(self):
        rows = list(go.pairs([self.a,self.b,self.c,game(4,5,5,5,day="b"),
                              game(5,4,6,6,line="5.5",day="b")]))
        by = list(go.summarize(rows,["a","b"]))
        r, = [r for r in by if (r["group"],r["models"],r["day"])==("different","vp","pooled")]
        self.assertEqual((r["score"],r["date_average"]),(D(1)/3,0))
        self.assertEqual(by[2]["date_status"],"UNDEFINED_DATE")
        self.assertEqual(by[2]["score"],0)
