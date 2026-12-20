import math
import unittest
from datetime import datetime, timedelta, timezone

from nhl_gs_paired_cohort_audit_20261219 import (
    poisson_over,
    probability_score,
    readiness,
    within_window,
)


class PairedCohortWindow(unittest.TestCase):
    def setUp(self):
        self.base = datetime(2026, 12, 20, tzinfo=timezone.utc)
        self.puck = (self.base + timedelta(minutes=10)).isoformat()

    def test_inclusive_boundary(self):
        self.assertTrue(within_window([
            self.base.isoformat(),
            (self.base + timedelta(minutes=5)).isoformat(),
        ], self.puck))

    def test_stale(self):
        self.assertFalse(within_window([
            self.base.isoformat(),
            (self.base + timedelta(minutes=5, seconds=1)).isoformat(),
        ], self.puck))

    def test_first_puck_is_too_late(self):
        self.assertFalse(within_window([self.base.isoformat(), self.puck], self.puck))

    def test_missing(self):
        self.assertFalse(within_window([self.base.isoformat(), None], self.puck))

    def test_naive_timestamp_fails_closed(self):
        self.assertFalse(within_window([
            self.base.replace(tzinfo=None).isoformat(),
        ], self.puck))

    def test_window_controls_readiness(self):
        for seconds, eligible in ((299, True), (300, True), (301, False)):
            captures = [
                self.base.isoformat(),
                (self.base + timedelta(seconds=seconds)).isoformat(),
            ]
            result = readiness([], captures, self.puck)
            self.assertEqual(result["eligible"], eligible)
        blocked = readiness(["source_unverified"], [self.base.isoformat()], self.puck)
        self.assertFalse(blocked["eligible"])
        self.assertIn("source_unverified", blocked["blocked_reasons"])

    def test_missing_window_is_explicit_blocker(self):
        result = readiness([], [self.base.isoformat(), None], self.puck)
        self.assertFalse(result["eligible"])
        self.assertIn("five_minute_prepuck_window_unverified", result["blocked_reasons"])

    def test_half_goal_probability_score(self):
        score = probability_score(0.63, True)
        self.assertAlmostEqual(score[0], 2 * 0.37 ** 2)
        self.assertAlmostEqual(score[1], -math.log(0.63))

    def test_market_sum_poisson_control(self):
        self.assertAlmostEqual(poisson_over(55.5, 53.5), 0.5977553044094014)


if __name__ == "__main__":
    unittest.main()
