"""Clock-only fixtures for the December 31 pregame watch."""
import unittest

from dec31_starts import reported, utc


class Starts(unittest.TestCase):
    row = dict(id="2026020644", away="MTL", home="TBL", start_utc="2026-12-31T19:00:00Z")
    text = "MONTR\u00c9AL CANADIENS December 31, 2026 Start 2:09 EST Game 0644 TAMPA BAY LIGHTNING"

    def test_accented_names_and_minute(self):
        self.assertEqual(reported(self.text.encode(), self.row, "-05:00"), utc("2026-12-31T19:09:00Z"))

    def test_bad_metadata(self):
        for key, replacement in (("0644", "0643"), ("31,", "30,"), ("EST", "MST"),
                                 ("2:09", "2:65"), ("TAMPA BAY", "OTHER")):
            with self.subTest(key=key), self.assertRaises((ValueError, AssertionError)):
                reported(self.text.replace(key, replacement).encode(), self.row, "-05:00")

    def test_duplicate_or_absent_start(self):
        for raw in (self.text * 2, self.text.replace("Start", "Missing")):
            with self.assertRaises(ValueError):
                reported(raw.encode(), self.row, "-05:00")

    def test_noon(self):
        row = dict(id="2026020646", away="STL", home="VGK", start_utc="2026-12-31T20:00:00Z")
        body = b"ST. LOUIS BLUES December 31, 2026 Start 12:12 PST Game 0646 VEGAS GOLDEN KNIGHTS"
        self.assertEqual(reported(body, row, "-08:00"), utc("2026-12-31T20:12Z"))

    def test_calgary_rollover(self):
        row = dict(id="2026020648", away="WPG", home="CGY", start_utc="2027-01-01T01:00:00Z")
        body = b"WINNIPEG JETS December 31, 2026 Start 7:11 MDT; End 9:30 MDT Game 0648 CALGARY FLAMES"
        self.assertEqual(reported(body, row, "-06:00"), utc("2027-01-01T01:11Z"))
