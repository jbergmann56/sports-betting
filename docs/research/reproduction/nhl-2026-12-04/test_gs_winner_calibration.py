"""Small exact fixtures for the historical GS calibration analysis."""
import unittest
from gs_winner_calibration import conditional, errors


class WinnerCalibration(unittest.TestCase):
    def test_home_direction_and_ties(self):
        self.assertEqual(conditional([{-1: 2, 0: 1, 1: 6}]), (0.75, 1/9))

    def test_sum_before_conditioning(self):
        self.assertEqual(conditional([{-1: 1, 1: 2}, {-1: 1, 1: 2}]), (0.8, 4/9))

    def test_tie_only(self):
        with self.assertRaises(ValueError):
            conditional([{0: 1}])

    def test_signed_and_centered(self):
        out = errors([0.75, 0.75], [1, 0])
        self.assertEqual(out["bias"], 0.25)
        self.assertEqual(out["centered"], 0.25)
        self.assertEqual(out["squared_bias"], 0.0625)
        self.assertEqual(out["brier"], 0.3125)

    def test_incomplete_pair(self):
        with self.assertRaises(ValueError):
            errors([0.4], [1, 0])
