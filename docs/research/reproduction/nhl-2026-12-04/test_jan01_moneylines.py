import unittest
from jan01_moneylines import timing, validate_pair, quote


class TestMoneylineArchive(unittest.TestCase):
    def times(self, *values):
        return timing(*(f"2027-01-01T{t}:00Z" for t in values))

    def test_last_source(self):
        self.assertEqual(self.times("19:00", "13:10", "13:24", "13:25", "17:50", "17:55"), 3900)

    def test_bad_chronology(self):
        for read, scored, last in (("13:24", "13:25", "19:00"), ("13:24", "13:21", "17:55"),
                                  ("13:09", "13:24", "17:55")):
            with self.assertRaises(ValueError):
                self.times("19:00", "13:10", read, scored, "17:50", last)

    def test_observed_sides(self):
        pair = dict(away=(".6", "0", ".4"), home=(".4", "0", ".6"))
        validate_pair(pair)
        for bad in (dict(home=pair["home"]), dict(pair, home=pair["away"]),
                    dict(pair, away=(".6", ".1", ".3"))):
            with self.assertRaises(ValueError):
                validate_pair(bad)

    def test_wrong_period(self):
        event = {"displayGroups": [{"description": "Game Lines", "markets": [
            {"description": "Moneyline", "period": {"main": False}}]}]}
        with self.assertRaises(ValueError):
            quote(event, {}, "home")
