import unittest
from kelly_margin import fair, vector, summarize, reports, SOURCES


def game(i, week, cell, pair, year="2023-24"):
    return dict(game=i, week=week, cell=cell, season=year,
                **{k:vector(*pair) for k in SOURCES})


class TestMargins(unittest.TestCase):
    def test_price_sides(self):
        self.assertEqual(fair("-150", "EVEN"), 6/11)
        self.assertEqual(fair("EVEN", "+100"), 0.5)
        self.assertEqual(fair("+150", "-150"), 0.4)
        with self.assertRaises(AssertionError):
            fair("99","-120")

    def test_partition(self):
        self.assertEqual(vector(.75,.25), ("valid",(.25,.50,.25,.0625)))
        self.assertEqual(vector(1,1), ("valid",(0,0,1,0)))
        self.assertEqual(vector(0,0), ("valid",(1,0,0,0)))

    def test_invalid(self):
        for raw in ("nan", "inf", "-inf", "bad", -.01, 1.01):
            self.assertEqual(vector(raw,.5),("invalid",None))
        self.assertEqual(vector(.1,.2),("inverted",None))
        self.assertEqual(vector(None,.5),("missing",None))
        self.assertEqual(vector(.5,""),("missing",None))

    def test_no_clipping_or_imputation(self):
        rows = [game(1,"a",1,(.25,.75)),game(2,"b",0,(None,.5)),game(3,"c",2,(2,.5))]
        s = summarize(rows,"2023-24","prior")
        self.assertEqual([s[k] for k in ("valid","missing","invalid","inverted")],[0,1,1,1])
        self.assertIsNone(s["one_gap_pp"])
        self.assertIsNone(s["impossible_independent"])

    def test_group_and_week(self):
        games = [game(1,"a",1,(.75,.25)),game(2,"a",2,(.5,.5)),
                 game(3,"b",0,(.5,0)),game(4,"b",1,(.25,.5)),
                 game(5,"a",1,(.25,.25),"2024-25")]
        row = summarize(games,"2023-24","anchor")
        self.assertEqual(row["valid"],3)
        self.assertAlmostEqual(row["one_gap_pp"],0)
        self.assertAlmostEqual(row["multi_gap_pp"],-25/3)
        self.assertAlmostEqual(row["impossible_independent"],.3125/3)
        cut = summarize(games,"2023-24","anchor","a")
        self.assertEqual((cut["valid"],cut["loss_count"],cut["loss_gap_pp"]),(1,1,-50))
        self.assertEqual(len(reports(games)["kelly_margin_weeks"].splitlines()),13)

    def test_duplicate_invalid(self):
        g = game(1,"a",1,(.5,.25))
        for rows in ([g,g],[dict(g,cell=3)],[dict(g,week="")],[dict(g,season="unknown")]):
            with self.assertRaises(AssertionError):
                reports(rows)
