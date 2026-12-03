"""Synthetic offline tests for the NHL GS integer-lattice research module."""
import importlib.util
import math
import unittest
from pathlib import Path

SCRIPT = (Path(__file__).resolve().parents[1] /
          "docs/research/reproduction/nhl-gs-2026-12-03/compare_integer_lattice.py")
spec = importlib.util.spec_from_file_location("nhl_gs_lattice_research", SCRIPT)
gs = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gs)


class TestNHLGSIntegerLatticeResearch(unittest.TestCase):
    def test_halfpoint_never_pushes(self):
        for line in (5.5, 30.5, 87.5):
            for probs in (gs.poisson(line), gs.lattice_normal(line, 1, 40)):
                self.assertEqual(probs[1], 0)
                self.assertAlmostEqual(sum(probs), 1)

    def test_integer_line_may_push(self):
        for probs in (gs.poisson(6.0), gs.lattice_normal(6.0, 0, 6)):
            self.assertGreater(probs[1], 0)
            self.assertAlmostEqual(sum(probs), 1)

    def test_poisson_small_example(self):
        probs = gs.poisson(2.0)
        self.assertAlmostEqual(probs[0], math.exp(-2)*(1+2))
        self.assertAlmostEqual(probs[1], math.exp(-2)*2**2/2)

    def test_future_changes_do_not_affect_past(self):
        rows = []
        for year in range(2021, 2026):
            for i in range(3):
                r = 2*i-1
                rows.append(dict(year=year, date=f"{year}-01-0{i+1}",
                                 games=4, bucket="4-6", goals=30+r, line=30.0,
                                 residual=r, weight=0.8))
        baseline = gs.score(rows)[2]
        revised = [dict(r, residual=-r["residual"], goals=30-r["residual"])
                   if r["year"] == 2025 else r for r in rows]
        self.assertEqual(baseline, gs.score(revised)[2])

    def test_reject_non_lattice_line(self):
        with self.assertRaises(ValueError):
            gs.lattice_normal(6.2, 0, 6)
        with self.assertRaises(ValueError):
            gs.poisson(6.2)

    def test_outcome_classification(self):
        self.assertEqual(gs.outcome(87, 87.5), "under")
        self.assertEqual(gs.outcome(88, 87.5), "over")
        self.assertEqual(gs.outcome(87, 87), "push")


if __name__ == "__main__":
    unittest.main()
