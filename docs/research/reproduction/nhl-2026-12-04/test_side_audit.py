import unittest

from side_audit import losses, record, hb


class TestSides(unittest.TestCase):
    def test_away_winner(self):
        values = losses(.7, .3, 0)
        self.assertAlmostEqual(values["away_brier"], .09)
        self.assertAlmostEqual(values["away_log"], values["home_log"])

    def test_incoherent_or_invalid(self):
        for args in ((.6, .41, 1), (0, 1, 1), (.7, .3, 2), (.5, float("nan"), 0)):
            with self.assertRaises(ValueError):
                losses(*args)

    def sample(self, model, values=(.2, 0, .8), time="10"):
        g = dict(game_id="sample", day="2026-12-19", home="A", away="B",
                 start="2026-12-19T11:00:00Z", observed=1)
        g[model] = .8
        return record(g, model, values, f"2026-12-19T{time}:00:00Z", "received", "test", "test", "test")

    def test_lineage(self):
        self.assertEqual(self.sample(hb.DAY)["home_source"], "away loss")
        self.assertEqual(self.sample("MomentumNHL")["home_source"], "home win")

    def test_reject_push_late_or_swapped(self):
        for args in [((.2, .01, .8), "10"), ((.2, 0, .8), "11"), ((.8, 0, .2), "10")]:
            with self.assertRaises(ValueError):
                self.sample(hb.WEEK, *args)
