import unittest
from datetime import datetime, timezone

from nhl_club_clock import board, classify, SIDES


class ClubClockTests(unittest.TestCase):
    def setUp(self):
        self.early = ("20241227215946", "a")
        self.later = ("20241227222026", "b")
        self.start = ("20241227230000", "c")
        self.expected = {"1": {"start_time_utc": "2024-12-27T23:00:00Z"},
                         "2": {"start_time_utc": "2024-12-28T01:00:00Z"}}
        self.selected = dict(edition="selected")
        self.alt = dict(edition="additional_alt")

    def test_mixed_selections_do_not_overwrite_complete_response(self):
        groups = {self.early: {"1": self.selected, "2": self.alt}, self.later: {"2": self.selected}}
        first, selected, early, complete = classify(self.expected, groups)
        self.assertEqual(first.hour, 23)
        self.assertEqual(early, {"1", "2"})
        self.assertEqual(complete, [self.early])
        self.assertEqual(selected["2"], self.later)

    def test_separate_responses_never_make_one_complete_board(self):
        groups = {self.early: {"1": self.selected}, self.later: {"2": self.selected}}
        self.assertEqual(classify(self.expected, groups)[3], [])

    def test_exact_league_start_is_too_late(self):
        groups = {self.early: {"1": self.selected}, self.start: {"2": self.selected}}
        self.assertEqual(classify(self.expected, groups)[2], {"1"})

    def test_duplicate_and_foreign_games(self):
        for groups in ({self.early: {"1": self.selected}, self.later: {"1": self.selected}},
                       {self.early: {"3": self.selected}}):
            with self.assertRaises(AssertionError):
                classify(self.expected, groups)

    def test_latest_response_based_on_capture_not_insertion(self):
        groups = {self.later: {"1": self.selected, "2": self.selected}, self.early: {"1": self.alt, "2": self.alt}}
        self.assertEqual(classify(self.expected, groups)[3], [self.early, self.later])

    def test_complete_six_sides_and_earlier_book_start(self):
        r = dict(game_id="1", league_date="2024-12-27", away="A", home="H", book_event_id="a",
                 game_start_utc=self.expected["1"]["start_time_utc"], capture_utc=self.later[0],
                 response_sha256="b", original_url="example", request_utc="c", retrieved_utc="d",
                 book_start_ms=int(datetime(2024, 12, 27, 23, tzinfo=timezone.utc).timestamp()*1000),
                 edition="selected", population="complete_date")
        official = dict(**self.expected["1"], game_id="1", away_abbr="A", home_abbr="H", date=r["league_date"])
        rows = [dict(**r, market=m, side=s) for m, s in SIDES]
        self.assertEqual(board(rows, official)["game_id"], "1")
        for bad in (rows[1:], rows[1:]+[rows[1]], [dict(row, book_start_ms=r["book_start_ms"]-2700000)
                                                 for row in rows], [dict(rows[0], response_sha256="c")]+rows[1:]):
            with self.assertRaises(AssertionError):
                board(bad, official)
