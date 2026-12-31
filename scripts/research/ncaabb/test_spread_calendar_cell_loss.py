"""Synthetic checks for the M8c paired loss decomposition."""
import unittest

import numpy as np
import pandas as pd

from scripts.research.ncaabb import spread_calendar_cell_loss as m


class PairedLoss(unittest.TestCase):
    def setUp(self):
        self.grid = pd.Index([1, 2, 3])
        self.freq = np.array([[1, 1, 1], [2, 1, 0], [0, 0, 3]])
        x = pd.DataFrame(dict(week=[1, 1, 1, 2, 2], y=[1, 0, 1, 1, 0],
                              v4=[.54]*5, broader=[.537, .537, .543, .537, .543]))
        self.z = m.cells.assign(m.cells.a.features(x)).join(x.drop(columns="week"))

    def run_score(self, score="brier"):
        return m.compare(self.z, self.grid, score, self.freq)[0]

    def test_direct_losses_and_multiplicity(self):
        for score in ("brier", "log"):
            v = self.run_score(score)
            def loss(p):
                return (1-p)**2 if score == "brier" else -np.log(p)
            r, a = loss(.537)-loss(.54), loss(.543)-loss(.54)
            s, b = loss(.463)-loss(.46), loss(.457)-loss(.46)
            for i, count in enumerate((1, 2)):
                mass = count*2/3
                expected = (mass*((r+s)/2-a)+.5*(r-b))/(mass+.5)
                self.assertAlmostEqual(v["cells_contrast"][i], expected)
                self.assertEqual(v["weighting_contrast"][i], 0)

    def test_empty_draw(self):
        self.assertTrue(all(np.isnan(v[-1]) for v in self.run_score().values()))

    def test_no_cells(self):
        self.z = m.cells.assign(self.z.assign(move=self.z.reduced.astype(float)))
        v = self.run_score()
        self.assertTrue(np.isnan(v["cells_contrast"]).all())
        self.assertTrue(np.isfinite(v["full_contrast"][0]))

    def test_restriction(self):
        self.z.loc[0, "move"] = 1.
        self.z = m.cells.assign(self.z)
        v = self.run_score()
        self.assertNotEqual(v["restriction_contrast"][0], 0)
        self.assertEqual(v["weighting_contrast"][0], 0)

    def test_invalid(self):
        for col, bad in (("y", 2), ("week", 4), ("v4", np.nan), ("broader", 1.)):
            with self.assertRaises((ValueError, AssertionError)):
                m.blocks(self.z.assign(**{col: bad}), self.grid, "log", True)
