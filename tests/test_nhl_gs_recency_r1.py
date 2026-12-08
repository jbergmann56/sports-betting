"""Synthetic invariants for the isolated research-only recency candidate."""
import datetime as dt
import importlib.util
import math
from pathlib import Path
import unittest


PATH = Path(__file__).resolve().parents[1] / "docs/research/reproduction/nhl_gs_recency_r1.py"
SPEC = importlib.util.spec_from_file_location("nhl_gs_recency_r1", PATH)
mod = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(mod)


class RecencyTests(unittest.TestCase):
    def setUp(self):
        self.target = dt.date(2026, 12, 5)
        self.rows = [
            (dt.date(2023, 1, 1), 2, 12.5, 13, 0.8),
            (dt.date(2025, 1, 1), 2, 12.5, 14, 0.8),
            (dt.date(2025, 1, 2), 7, 42.5, 44, 0.7),
        ]

    def test_legal_probability_mass_and_half_line_push(self):
        pmf = mod.distribution(self.rows, self.target, 2, 12.5)
        self.assertAlmostEqual(sum(pmf.values()), 1)
        self.assertTrue(all(isinstance(g, int) and g >= 0 and p >= 0 for g, p in pmf.items()))
        over, under, push = mod.probabilities(pmf, 13.5)
        self.assertEqual(push, 0)
        self.assertAlmostEqual(over + under, 1)

    def test_recent_row_gets_more_weight_at_same_confidence(self):
        rows = self.rows[:2]
        pmf = mod.distribution(rows, self.target, 2, 12.5)
        self.assertGreater(pmf[14], pmf[13])

    def test_whole_line_push_and_cutoffs(self):
        pmf = mod.distribution(self.rows, self.target, 2, 12.5)
        self.assertGreater(mod.probabilities(pmf, 14)[2], 0)
        with self.assertRaises(ValueError):
            mod.distribution(self.rows + [(self.target, 2, 12.5, 14, 0.8)], self.target, 2, 12.5)
        with self.assertRaises(ValueError):
            mod.distribution(self.rows + [self.rows[0]], self.target, 2, 12.5)

    def test_invalid_line_rejected(self):
        pmf = mod.distribution(self.rows, self.target, 2, 12.5)
        with self.assertRaises(ValueError):
            mod.probabilities(pmf, math.nan)


if __name__ == "__main__":
    unittest.main()
