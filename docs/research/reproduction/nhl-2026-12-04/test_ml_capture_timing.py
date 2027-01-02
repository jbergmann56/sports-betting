import unittest
from datetime import datetime
from ml_capture_timing import clock, daily, summary


def game(gid, cap, start="20", cutoff="20", digest="a"):
    first = datetime.fromisoformat("2024-01-01T20:00Z")
    q = dict(capture_utc="20240101"+cap+"0000", start_utc="2024-01-01T"+start+":00Z",
             cutoff_utc="2024-01-01T"+cutoff+":00Z", book_start_ms="1704153600000")
    return dict(game_id=gid, date="d", season="s", phase="R", response_sha256=digest,
                first_utc=first.isoformat(), capture_utc=q["capture_utc"], **clock(q, first))


class TimingTests(unittest.TestCase):
    def test_same_response(self):
        row = daily([game(1, "19"), game(2, "19", "23")])
        self.assertEqual((row["common"], row["lead_delta_s"]), (1, 10800))

    def test_same_instant_distinct_hash(self):
        self.assertEqual(daily([game(1, "19"), game(2, "19", "21", digest="b")])["common"], 0)

    def test_game_only(self):
        later = game(2, "21", "22", "22", "b")
        self.assertEqual(later["before_first"], 0)
        row = daily([game(1, "18"), later])
        self.assertEqual((row["capture_delta_s"], row["lead_delta_s"]), (10800, -3600))

    def test_strict_cutoff(self):
        with self.assertRaises(ValueError):
            game(1, "20", "22", "20")

    def test_dates_weighted_equally(self):
        a = [game(1, "19"), game(2, "19", "21")]
        b = [dict(game(i, "19", t), date="e") for i, t in enumerate(("20", "23", "23"), 3)]
        out = summary([daily(a), daily(b)], a+b)
        self.assertEqual(out["lead_delta_s"], 7200)
        self.assertEqual(out["later_median_s"], 14400)

    def test_no_unmatched_date(self):
        with self.assertRaises(ValueError):
            daily([game(1, "19")])
