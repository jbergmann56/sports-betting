import unittest
from decimal import Decimal as D

from publisher_by_date import match, summarize, combine


def event():
    return dict(game_id="1", day="2026-12-29", away="A", home="H", role="PREGAME", edition="GAME_DAY",
                received="2026-12-29T10:00:00Z", start_utc="2026-12-29T11:00:00Z", market_home_status="MATCH",
                display_home=".4", momentum_home=".4", pure_home=".6", p_home=".5")


class PublisherTests(unittest.TestCase):
    def test_editions(self):
        g = event()
        a, = match([g, dict(g, role="REVISION_ONLY")], [dict(g, edition="PRELIMINARY"), g])
        self.assertEqual((a["display"], a["pure"]), (-10, 10))

    def test_exact_start(self):
        g = event()
        for side in (0, 1):
            rows = [g.copy(), g.copy()]
            rows[side]["received"] = g["start_utc"]
            with self.assertRaises(ValueError):
                match([rows[0]], [rows[1]])

    def test_wrong_event_or_duplicate(self):
        g = event()
        for rows in ([g, g], [dict(g, home="X")], [dict(g, game_id="2")]):
            with self.assertRaises(ValueError):
                match([g], rows)

    def test_population(self):
        rows = [dict(day="a", market=0, display=D(x)) for x in (1, 3)]
        d, = summarize(rows, "display")
        self.assertEqual((d["mean_square"], d["daily_square"], d["within"]), (5, 4, 1))

    def test_weights_and_omission(self):
        games = [dict(day=d, market=int(d == "b"), display=D(x)) for d, x in (("a", 1), ("a", -1), ("b", 2))]
        rows = summarize(games, "display")
        self.assertEqual(combine(rows, "game")["mean_square"], 2)
        self.assertEqual(combine(rows, "date")["mean_square"], D("2.5"))
        self.assertEqual(combine(rows, "date", "b")["within_share"], 1)
        self.assertEqual(combine(rows, "game", "b")["market"], 0)

    def test_zero(self):
        rows = summarize([dict(day="a", market=0, display=D(0))], "display")
        self.assertEqual(combine(rows, "date")["within_share"], "")
        with self.assertRaises(ValueError):
            combine(rows, "date", "a")
