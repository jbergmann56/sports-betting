import unittest
from datetime import datetime
from decimal import Decimal

import oct27_delivery as delivery
import momentum_dec29 as momentum


class DeliveryChecks(unittest.TestCase):
    SAMPLE = ("-1.5\n+214\n+1.5\n-252\nWin\n-116\nEVEN\nTotal\no 6.5\n-112\nu 6.5\n-108\n")
    TEAMS = "Columbus Blue Jackets\nPhiladelphia Flyers\n"

    def test_complementary_line_is_not_a_new_game(self):
        boards, missing = delivery.transcribed(self.SAMPLE+self.TEAMS)
        self.assertEqual((len(boards), missing), (1, 0))
        board = boards["CBJ", "PHI"]
        self.assertEqual(sum(map(len, board.values())), 6)
        self.assertIn(("PHI", None, 100), board["ML"])
        self.assertIn(("CBJ", Decimal("-1.5"), 214), board["PL"])

    def test_unnamed_and_next_day_do_not_join(self):
        self.assertEqual(delivery.transcribed(self.SAMPLE), ({}, 1))
        self.assertEqual(delivery.transcribed("10/28/2026\n"+self.SAMPLE+self.TEAMS), ({}, 0))

    def test_invalid_prices_and_conflicting_lines(self):
        for bad in ("0", "115", "-99", "N/A"):
            with self.assertRaises(ValueError):
                delivery.price(bad)
        with self.assertRaises(AssertionError):
            delivery.transcribed(self.SAMPLE.replace("u 6.5", "u 6")+self.TEAMS)

    def test_each_display_column_and_cutoff(self):
        board, _ = delivery.transcribed(self.SAMPLE+self.TEAMS)
        displayed = delivery.displayed("| CBJ \\@ PHI | Under 6.5 (\u2212108) | a | b | Over 6.5 (-110) | c | d |")
        self.assertEqual(list(delivery.match(board, displayed, 1, 2).values()), [True, False])
        for time in (2, 3):
            with self.assertRaises(ValueError):
                delivery.match(board, displayed, time, 2)


class PublisherChecks(unittest.TestCase):
    def setUp(self):
        start = "2026-12-30T00:00:00Z"
        self.g = dict(gameState="FUT", gameScheduleState="OK", gameDate=momentum.DAY, id=1,
                      startTimeUTC=start, awayTeam={"abbrev": "AAA"}, homeTeam={"abbrev": "BBB"})
        self.pc = dict(game_id="1", start_utc=start, away="AAA", home="BBB", p_home=".52", p_away=".48")
        self.item = dict(live={"state": "pre"}, projection=dict(
            game_id="1", game_date=momentum.DAY, as_of="2026-12-28T17:01:00Z", start_date=start,
            model_version="nhl-poisson-v2.2", missing_input_count=0, market_home_prob=None, market_total=None,
            home_team_abbr="BBB", away_team_abbr="AAA", home_win_prob=Decimal(".5451"),
            pure_home_win_prob=Decimal(".5451"), away_win_prob=Decimal(".4549"), model_total=Decimal("6.00"),
            pure_model_total=Decimal("6.00"), home_lambda=Decimal("3.20"), away_lambda=Decimal("2.80")))
        self.card = ("4:00 PM", "2.80", "3.20", "AAA", "45.5", "BBB", "54.5")
        self.now = datetime.fromisoformat("2026-12-29T08:01:12Z")

    def test_keep_display_and_raw_distinct(self):
        r = momentum.verify_game(self.g, self.item, self.card, self.pc, self.now)
        self.assertEqual(r["momentum_p_home"], Decimal(".545"))
        self.assertEqual(r["raw_p_home"], Decimal(".5451"))

    def test_no_live_or_late_snapshot(self):
        for stamp in (self.g["startTimeUTC"], "2026-12-28T16:00:00Z"):
            with self.assertRaises(AssertionError):
                momentum.verify_game(self.g, self.item, self.card, self.pc, datetime.fromisoformat(stamp))
        self.item["live"]["state"] = "live"
        with self.assertRaises(AssertionError):
            momentum.verify_game(self.g, self.item, self.card, self.pc, self.now)

    def test_reject_swapped_teams_and_rounding_drift(self):
        with self.assertRaises(AssertionError):
            momentum.verify_game(self.g, self.item, self.card, dict(self.pc, home="AAA"), self.now)
        with self.assertRaises(AssertionError):
            momentum.verify_game(self.g, self.item, self.card[:-1]+("54.6",), self.pc, self.now)
