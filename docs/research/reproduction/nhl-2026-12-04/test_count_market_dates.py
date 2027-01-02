import unittest
import count_market_dates as m


def game(i,p,y,date="a",week="w"):
    return dict(game_id=i,market=p,observed=y,date=date,week=week)


class MarketDates(unittest.TestCase):
    def test_singleton(self):
        r = m.pool([m.day_result([game(1,.4,1)],"market")])
        self.assertEqual(r["within"],0)
        self.assertEqual(r["singleton_games"],1)
        self.assertEqual(r["brier"],r["daily"])
        self.assertEqual(r["status"],"NO_OPPOSITE_PAIRS")
        self.assertIsNone(r["rank"])

    def test_game_weights(self):
        a = m.day_result([game(1,.5,0),game(2,.5,1)],"market")
        b = m.day_result([game(3,.2,1,"b")],"market")
        r = m.pool([a,b])
        self.assertAlmostEqual(r["daily"],.64/3)
        self.assertAlmostEqual(r["within"],.5/3)
        self.assertAlmostEqual(r["brier"],1.14/3)
        self.assertEqual((r["rank"],r["tied"]),(.5,1))

    def test_order(self):
        g = [game(1,.4,0),game(2,.5,1),game(3,.6,0),game(4,.5,0)]
        for rows in (g,g[::-1]):
            r = m.day_result(rows,"market")
            self.assertEqual((r["correct"],r["wrong"],r["tied"]),(1,1,1))

    def test_no_cross_day(self):
        groups = m.by_date([game(1,.2,0),game(2,.8,1,"b")])
        r = m.pool([m.day_result(g,"market") for g in groups.values()])
        self.assertEqual(r["pairs"],0)

    def test_no_rows(self):
        r = m.pool([])
        self.assertEqual(r["status"],"NO_GAMES")
        self.assertIsNone(r["brier"])

    def test_identity_and_week(self):
        for g in (game(1,.3,1,"b"),game(2,.3,1,week="other")):
            with self.assertRaises(AssertionError):
                m.by_date([game(1,.5,0),g])

    def test_missing_probability(self):
        with self.assertRaises(AssertionError):
            m.day_result([game(1,float("nan"),1)],"market")

    def test_reversal_excludes_zeros(self):
        r = m.parent.limits([-.1,.1,-.2,0,None])
        self.assertEqual((r["reversals"],r["missing"]),(1,1))
