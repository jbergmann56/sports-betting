import csv
import unittest
from datetime import datetime as dt
from decimal import Decimal as D
from statistics import mean

from puckcast_editions import HERE, embedded, projections, forecast


def read(name):
    with (HERE/name).open(encoding="utf8") as f:
        return list(csv.DictReader(f))


class PuckCastEditions(unittest.TestCase):
    def test_one_array_only(self):
        self.assertEqual(embedded('{"a":[0.23]}', "a"), [D(".23")])
        for text in ('{}', '{"a":[],"a":[]}'):
            with self.assertRaises(ValueError):
                embedded(text, "a")

    def test_display_distinct_from_embedded(self):
        extra = {"totals": dict(expectedAwayGoals=D("3.14"), expectedHomeGoals=D("3.09"),
                                expectedTotal=D("6.23")), "market": None, "goalies": "$undefined"}
        row = projections(extra, None, D(".6137"))
        self.assertEqual((row["goals_visible"], row["direction_conflict"]), (0, 1))
        self.assertEqual((row["display_home"], row["total"]), ("", D("6.23")))
        self.assertEqual(row["goalies_present"], 0)
        with self.assertRaises(AssertionError):
            projections(extra, ("STL", "3.2", "3.1", "WSH"), D(".6137"))

    def test_unavailable_does_not_imply_zero(self):
        r = projections({"totals": None}, None, D(".4"))
        self.assertEqual((r["total"], r["direction_conflict"]), ("", ""))

    def test_receipt_and_identity(self):
        start = "2026-12-29T00:00:00Z"
        x = dict(id="1", gameDate="2026-12-28", startTimeUtc=start, coldStart=False,
                 awayTeam={"abbrev": "ABC"}, homeTeam={"abbrev": "DEF"}, modelFavorite="away",
                 awayWinProb=D(".52"), homeWinProb=D(".48"), lens_prob_home=D(".51"),
                 lens_favorite="home")
        g = dict(x, gameScheduleState="OK", gameState="FUT", startTimeUTC=start)
        m = dict(game_id="1", start_utc=start, away="ABC", home="DEF")
        info = dict(day=g["gameDate"], received="2026-12-28T17:00:00Z",
                    league_received="2026-12-28T17:00:03Z")
        card = ("ABC", "DEF", "ABC", "52.0")
        self.assertEqual(forecast(x, g, m, info, card)["p_home"], D(".48"))
        for key in ("received", "league_received"):
            with self.assertRaises(AssertionError):
                forecast(x, g, m, dict(info, **{key: start}), card)
        with self.assertRaises(AssertionError):
            forecast(x, g, m, info, ("ABC", "DEF", "DEF", "51.0"))
        with self.assertRaises(AssertionError):
            forecast(x, g, dict(m, home="GHI"), info, card)

    def test_horizons_never_pooled(self):
        rows = read("puckcast_edition_audit.csv")
        gd = [r for r in rows if r["edition"] == "GAME_DAY"]
        early = [r for r in rows if r["edition"] == "PRELIMINARY"]
        self.assertEqual((len(rows), len(gd), len({r["game_id"] for r in gd}), len(early)),
                         (52, 41, 41, 11))
        self.assertTrue(all(dt.fromisoformat(r["received"]) < dt.fromisoformat(r["start_utc"])
                            for r in rows))
        self.assertEqual(sum(int(r["goals_visible"]) for r in gd), 34)
        self.assertTrue(all(r["direction_conflict"] == "1" for r in gd if r["goals_visible"] == "0"))
        self.assertEqual(sum(int(r["direction_conflict"]) for r in gd), 9)
        self.assertEqual(sum(int(r["compatible_rounding"]) for r in gd), 0)
        self.assertAlmostEqual(mean(float(r["poisson_gap_pp"]) for r in gd), 8.375139718)
        self.assertEqual(sum(int(r["favorite_diff"]) for r in gd), 2)
        self.assertTrue(all(not r["total"] for r in early))

    def test_new_edition(self):
        first = {r["game_id"]: D(r["p_home"]) for r in read("puckcast_dec29_pregame_ml.csv")}
        new = {r["game_id"]: D(r["p_home"]) for r in read("puckcast_dec29_gameday_ml.csv")}
        self.assertEqual(first.keys(), new.keys())
        self.assertEqual(len(first), 11)
        self.assertTrue(all(new[k] != first[k] and (new[k] > D(".5")) == (first[k] > D(".5"))
                            for k in first))
        self.assertAlmostEqual(float(mean(abs(new[k]-first[k]) for k in first)), .041072727)
