"""Checks for missing follow-ups on the December 31 slate."""
import unittest
from dec31_later import exclusion
from dec31_starts import reported, utc


class Later(unittest.TestCase):
    first = dict(line="6.0", delivery_received="2026-12-31T13:18:03Z", start_utc="2026-12-31T23:00:00Z")
    times = ("2026-12-31T22:15:52Z", "2026-12-31T22:32:04Z", "2026-12-31T23:25:00Z", "2027-01-01T03:19:53Z")

    def test_exclude_both(self):
        self.assertEqual(exclusion(self.first, *self.times, 6), "EXCLUDED_LATER_SAME_LINE")
        self.assertEqual(exclusion(self.first, *self.times, 6.5), "EXCLUDED_LATER_CHANGED_LINE")

    def test_registration_must_precede_schedule(self):
        with self.assertRaises(AssertionError):
            exclusion(self.first, self.times[0], self.first["start_utc"], *self.times[2:], 6)

    def test_no_invented_missed_recheck(self):
        with self.assertRaises(AssertionError):
            exclusion(self.first, *self.times[:3], self.times[1], 6)

    def test_calgary_abt(self):
        body = b"WINNIPEG JETS December 31, 2026 Start 7:08 ABT Game 0648 CALGARY FLAMES"
        row = dict(away="WPG", home="CGY", id="2026020648", start_utc="2027-01-01T01:00:00Z")
        self.assertEqual(reported(body, row, "-06:00"), utc("2027-01-01T01:08:00Z"))
        with self.assertRaises(AssertionError):
            reported(body, row, "-07:00")
