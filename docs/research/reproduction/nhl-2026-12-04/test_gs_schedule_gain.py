"""Synthetic clock and contribution fixtures."""
from unittest import TestCase
from gs_schedule_gain import classify, contribution


class Timing(TestCase):
    first = "2025-01-01T23:00:00Z"
    second = "2025-01-02T01:00:00Z"

    def test_single(self):
        self.assertEqual(classify([self.first])["schedule"], "single")

    def test_simultaneous_offsets(self):
        self.assertEqual(classify([self.first, "2025-01-01T18:00:00-05:00"])["schedule"], "simultaneous")

    def test_midnight_and_repeated_starts(self):
        r = classify([self.second, self.first, self.first, self.second, self.second])
        self.assertEqual((r["schedule"], r["starts"], r["later"]), ("staggered", 2, 3))

    def test_missing_clock(self):
        for times in ([], ["2026-01-01T19:00:00"]):
            with self.assertRaises(ValueError):
                classify(times)

    def test_empty_class_has_no_mean(self):
        row = dict(date="d", week="w", schedule="single", games=1, later=0,
                   constant_error=0.25, grouped_error=0.09, pooled_error=0.16)
        ref = dict(year="y", dates=1, omitted="", grouped_brier_gap=-0.16,
                   constant_brier=0.25, grouped_brier=0.09, pooled_brier=0.16)
        one, same, later = contribution([row], ref)
        self.assertAlmostEqual(one["weighted_gain"], 0.16)
        self.assertEqual((same["mean_gain"], later["weighted_gain"]), ("", 0))
