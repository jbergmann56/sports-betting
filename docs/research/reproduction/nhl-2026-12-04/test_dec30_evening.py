from datetime import datetime as dt
import unittest

from dec30_evening import reported
from dec30_first_start import advance

GID = "2026020638"
GAME = dict(startTimeUTC="2026-12-31T00:00:00Z", venueUTCOffset="-05:00")
REPORT = b"BUFFALO SABRES December 30, 2026 Start&nbsp;7:08 EST Game 0638 FLORIDA PANTHERS"
START = dt.fromisoformat("2026-12-31T00:08:00Z")


class TestEvening(unittest.TestCase):
    def test_vancouver_report(self):
        body = b"SEATTLE KRAKEN December 30, 2026 Start&nbsp;7:38&nbsp;PCT Game 0640 VANCOUVER CANUCKS"
        game = dict(startTimeUTC="2026-12-31T02:30:00Z", venueUTCOffset="-07:00",
                    venueTimezone="America/Vancouver")
        self.assertEqual(reported(body, "2026020640", game), dt.fromisoformat("2026-12-31T02:38:00Z"))
        for change in (dict(venueUTCOffset="-08:00"), dict(venueTimezone="America/Los_Angeles")):
            with self.assertRaises(AssertionError):
                reported(body, "2026020640", dict(game, **change))

    def test_pct_is_not_generic(self):
        with self.assertRaises(AssertionError):
            reported(REPORT.replace(b"EST", b"PCT"), GID, dict(GAME, venueUTCOffset="-07:00",
                                                               venueTimezone="America/Vancouver"))

    def test_utc_rollover(self):
        self.assertEqual(reported(REPORT, GID, GAME), START)

    def test_final_layout(self):
        final = REPORT.replace(b"EST Game", b"EST; End 9:36 EST Game")
        self.assertEqual(reported(final, GID, GAME), START)

    def test_wrong_report(self):
        for key in [b"BUFFALO", b"PANTHERS", b"December 30", b"0638", b"EST"]:
            with self.assertRaises((ValueError, AssertionError)):
                reported(REPORT.replace(key,b"INVALID"), GID, GAME)

    def test_ambiguous(self):
        with self.assertRaises(ValueError):
            reported(REPORT + REPORT, GID, GAME)

    def test_invalid_time(self):
        for value in (b"0:08", b"7:75", b"11:00", b"19:08"):
            with self.assertRaises((ValueError, AssertionError)):
                reported(REPORT.replace(b"7:08",value), GID, GAME)

    def test_no_new_pregame_check(self):
        last = "2026-12-30T23:45:40Z"
        row = dict(last_check=last, last_pregame_check=last, state="PRE")
        result = advance(row, "LIVE", "2026-12-31T00:15:40Z", reported(REPORT,GID,GAME))
        self.assertEqual(result["last_pregame_check"], last)
        self.assertEqual(result["status"], "START_CONFIRMED_SETTLEMENT_SEALED")

    def test_after_check_rejected(self):
        last = "2026-12-30T23:45:40Z"
        row = dict(last_check=last, last_pregame_check=last, state="PRE")
        with self.assertRaises(AssertionError):
            advance(row, "LIVE", "2026-12-31T00:05:00Z", START)
