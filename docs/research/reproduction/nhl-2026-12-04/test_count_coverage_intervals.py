import unittest
import count_coverage_intervals as c


def game(i,p,y=1,day="d"):
    return dict(game_id=i,date=day,week="w",observed=y,**{k:p for k in c.parent.MODELS})


class IntervalTests(unittest.TestCase):
    def test_singleton(self):
        row, = c.contributions([game(1,.44)])
        self.assertTrue(all(row[k]==0 for k in (*c.parent.MODELS,*c.PAIRED)))

    def test_paired(self):
        a,b = game(1,.5,0),game(2,.5)
        a["STRUCT_ONE"],b["STRUCT_ONE"] = .3,.7
        for row in c.contributions([a,b]):
            self.assertAlmostEqual(row["STRUCT_ONE_MINUS_EXP"],-.16)
            self.assertEqual(row["TIE_ONE_MINUS_EXP"],0)

    def test_no_cross_dates(self):
        with self.assertRaises(AssertionError):
            list(c.contributions([game(1,.4),game(2,.6,day="e")]))

    def test_duplicate_game(self):
        with self.assertRaises(AssertionError):
            list(c.contributions([game(1,.4),game(1,.6)]))

    def test_game_weighted(self):
        r,s = c.estimate({"week1":[0.,0.],"week2":[3.]})
        self.assertEqual((r["games"],r["estimate"],r["df"]),(3,1,1))
        self.assertEqual(s,{"week1":-2,"week2":2})
        self.assertAlmostEqual(r["se"],4/3)
        self.assertAlmostEqual(r["point_t"],12.706204736,places=6)
        self.assertLess(r["joint_low"],r["point_low"])

    def test_undefined(self):
        for v in ({},{"one":[.1]}):
            r,_ = c.estimate(v)
            self.assertEqual(r["status"],"UNDEFINED_WEEKS")
            self.assertIsNone(r["joint_high"])

    def test_constant(self):
        r,_ = c.estimate({"a":[1.],"b":[1.,1.]})
        self.assertEqual((r["se"],r["joint_low"],r["point_high"]),(0,1,1))

    def test_missing(self):
        with self.assertRaises(AssertionError):
            c.estimate({"a":[float("nan")],"b":[1.]})
