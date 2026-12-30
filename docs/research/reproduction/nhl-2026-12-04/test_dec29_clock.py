"""Game report time boundaries, without scores."""
import unittest

from dec29_clock import start


class Starts(unittest.TestCase):
    def setUp(self):
        self.game = dict(venueUTCOffset="-06:00",startTimeUTC="2026-12-30T01:00:00Z",
                         homeTeam=dict(abbrev="CGY"))
        self.report = b"Game 0632< Start 7:11 ABT<"

    def test_venue_clock(self):
        self.assertEqual(start(self.report,"2026020632",self.game),"2026-12-30T01:11:00+00:00")
        self.game["homeTeam"]["abbrev"] = "CHI"
        with self.assertRaises(AssertionError):
            start(self.report,"2026020632",self.game)

    def test_wrong_event_or_offset(self):
        for key,g in (("2026020631",self.game),("2026020632",dict(self.game,venueUTCOffset="-07:00"))):
            with self.assertRaises(AssertionError):
                start(self.report,key,g)

    def test_unresolved(self):
        for raw in (b"Game 0632<",self.report*2):
            with self.assertRaises(ValueError):
                start(raw,"2026020632",self.game)
