"""Only synthetic clocks and pregame checks. No game results."""
import unittest
from jan01_starts import advance, reported, utc


class JanuaryClocks(unittest.TestCase):
    row = dict(id="2026020650", away="FLA", home="NSH", start_utc="2027-01-01T19:00:00Z",
               state="PRE", last_check="2027-01-01T18:53:28.978505+00:00",
               last_pregame_check="2027-01-01T18:53:28.978505+00:00")
    text = "FLORIDA PANTHERS January 1, 2027 Start&nbsp;1:09 CST Game 0650 NASHVILLE PREDATORS"

    def test_preserve_pregame_receipt_after_start(self):
        actual = reported(self.text.encode(), self.row, "-06:00")
        self.assertEqual(actual, utc("2027-01-01T19:09:00Z"))
        row = advance(self.row, "LIVE", "2027-01-01T19:23:29Z", actual)
        self.assertEqual(row["status"], "START_CONFIRMED_SETTLEMENT_SEALED")
        self.assertEqual(row["last_pregame_check"], self.row["last_pregame_check"])

    def test_no_retroactive_enrollment(self):
        with self.assertRaises(AssertionError):
            advance(self.row, "LIVE", "2027-01-01T19:23:29Z", utc(self.row["last_pregame_check"]))

    def test_bad_metadata(self):
        for a, b in (("0650", "0651"), ("1:09", "1:66"), ("CST", "PST"), ("January", "December"),
                     ("PANTHERS", "OTHER")):
            with self.subTest(field=a), self.assertRaises((AssertionError, ValueError)):
                reported(self.text.replace(a, b).encode(), self.row, "-06:00")

    def test_missing_or_duplicate(self):
        for text in (self.text*2, self.text.replace("Start", "Missing")):
            with self.assertRaises(ValueError):
                reported(text.encode(), self.row, "-06:00")

    def test_pacific_afternoon(self):
        row = dict(id="2026020652", away="NJD", home="ANA", start_utc="2027-01-01T21:00:00Z")
        text = b"NEW JERSEY DEVILS January 1, 2027 Start 1:08 PST; End 3:32 PST Game 0652 ANAHEIM DUCKS"
        self.assertEqual(reported(text, row, "-08:00"), utc("2027-01-01T21:08:00Z"))
