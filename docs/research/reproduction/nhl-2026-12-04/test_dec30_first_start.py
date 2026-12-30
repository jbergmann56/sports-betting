from datetime import datetime as dt
import unittest

from dec30_first_start import start,advance

TIME = "2026-12-30T21:00:00Z"
REPORT = b"WASHINGTON CAPITALS December 30, 2026 Start&nbsp;4:08&nbsp;EST Game 0637 NEW YORK ISLANDERS"
ROW = dict(state="FUT",first_check="2026-12-30T02:00:00Z",last_check="2026-12-30T12:42:22Z",
           last_pregame_check="2026-12-30T12:42:22Z",start_utc=TIME,status="pending")


class TestStart(unittest.TestCase):
    def test_pm(self):
        self.assertEqual(start(REPORT,TIME),dt.fromisoformat("2026-12-30T21:08:00Z"))

    def test_wrong_report(self):
        for key in (b"WASHINGTON",b"ISLANDERS",b"0637",b"EST",b"December"):
            with self.assertRaises((AssertionError,ValueError)):
                start(REPORT.replace(key,b"other"),TIME)

    def test_ambiguous(self):
        with self.assertRaises(ValueError):
            start(REPORT+REPORT,TIME)

    def test_missing_report(self):
        r = advance(ROW,"LIVE","2026-12-30T21:45:00Z")
        self.assertEqual(r["last_pregame_check"],ROW["last_pregame_check"])
        self.assertIn("PENDING",r["status"])

    def test_first_check(self):
        r = advance(ROW,"PRE","2026-12-30T20:57:00Z")
        self.assertEqual(r["first_check"],ROW["first_check"])
        self.assertEqual(r["last_pregame_check"],r["last_check"])

    def test_no_retroactive_check(self):
        r = advance(ROW,"LIVE","2026-12-30T21:45:00Z",start(REPORT,TIME))
        self.assertEqual(r["last_pregame_check"],ROW["last_pregame_check"])
        self.assertIn("SEALED",r["status"])

    def test_after_schedule(self):
        self.assertEqual(advance(ROW,"PRE",TIME)["last_pregame_check"],ROW["last_pregame_check"])

    def test_out_of_order(self):
        with self.assertRaises(AssertionError):
            advance(ROW,"FUT",ROW["first_check"])
