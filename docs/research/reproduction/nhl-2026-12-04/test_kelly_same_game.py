import unittest
from kelly_same_game import frequency, compare, reports

ML_PL = ("ML", "PL")
ML_OU = ("ML", "OU")


def game(i, week, year="2023-24", **sides):
    role = "development" if year == "2023-24" else "holdout_2025"
    return dict(game_id=i, week=week, season=year, role=role), sides


class TestDependence(unittest.TestCase):
    def test_nesting(self):
        s = frequency([(1,"a",1,1),(2,"b",0,0)], ML_PL)
        self.assertEqual(s["gap_pp"], 25)
        self.assertEqual(s["impossible_under_independence_pp"], 25)
        self.assertEqual((s["structural_zero"],s["sample_zeros"]), ("01","10"))
        self.assertEqual(s["phi"], 1)
        with self.assertRaises(AssertionError):
            frequency([(1,"a",0,1)], ML_PL)

    def test_no_nesting(self):
        s = frequency([(1,"a",1,0),(2,"b",0,1)], ML_OU)
        self.assertIsNone(s["impossible_under_independence_pp"])
        self.assertEqual((s["gap_pp"],s["phi"],s["sample_zeros"]), (-25,-1,"11|00"))

    def test_independence(self):
        s = frequency([(i,"a",i//2,i%2) for i in range(4)], ML_OU)
        self.assertEqual((s["direction"],s["phi"],s["joint_rate"]), ("zero",0,0.25))
        self.assertEqual(s["independent_joint"],s["joint_rate"])

    def test_constant_empty(self):
        row, cuts = compare([game(1,"a",ML=0,OU=1)],"2023-24",ML_OU)
        self.assertIsNone(row["phi"])
        self.assertEqual((row["status"],row["gap_pp"]), ("CONSTANT_MARGIN",0))
        self.assertEqual(row["omit_undefined"],1)
        self.assertIsNone(row["min_gap_pp"])
        self.assertEqual(cuts[0]["status"],"EMPTY")
        for k in ("gap_pp","joint_rate","independent_joint","phi"):
            self.assertIsNone(cuts[0][k])

    def test_selection(self):
        games = [game(1,"a",ML=1,PL=1,OU=0),game(2,"b",ML=0,OU=0),
                 game(3,"b",ML=1,OU=1),game(4,"c",ML=1),game(5,"d",OU=1),
                 game(6,"e",PL=1),game(7,"a","2024-25",ML=1,OU=1)]
        row, cuts = compare(games,"2023-24",ML_OU)
        self.assertEqual((row["n"],row["a_only"],row["b_only"],row["neither"]), (3,1,1,1))
        self.assertEqual([c["removed"] for c in cuts],[1,2])
        self.assertEqual([c["n"] for c in cuts],[2,1])
        self.assertEqual(row["omit_phi_undefined"],1)
        self.assertEqual(len(reports(games)["kelly_same_game"].splitlines()),7)

    def test_invalid_metadata(self):
        g = game(1,"a",ML=1,OU=1)
        for sample in ([g,g], [game(1,"a",ML=2,OU=0)], [game(1,"",ML=1,OU=0)]):
            with self.assertRaises(AssertionError):
                compare(sample,"2023-24",ML_OU)
        g[0]["role"] = "holdout_2025"
        with self.assertRaises(AssertionError):
            reports([g])
