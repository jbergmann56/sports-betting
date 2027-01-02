"""Synthetic checks for sensitivity grids and paired missingness."""
import unittest

import numpy as np
import pandas as pd

from scripts.research.ncaabb import spread_calendar_bin_sensitivity as m


class Sensitivity(unittest.TestCase):
    def setUp(self):
        self.z = pd.DataFrame(dict(week=[1]*5, start=[.5, .6, 1., 1.1, 1.2], move=[.3]*5,
                                   reduced=[True, False, False, True, True], y=[0, 1, 0, 1, 0],
                                   v4=[.6]*5, broader=[.56, .64, .64, .56, .56]))
        self.grid = pd.Index([1, 2])
        self.freq = np.array([[1, 1], [0, 2], [2, 0]])

    def test_two_cells(self):
        z = m.cells.assign(self.z)
        for score in ("log", "brier"):
            v = m.direct(z, self.grid, self.freq, score)
            ref = m.loss.compare(z, self.grid, score, self.freq)[0]
            np.testing.assert_allclose(v, ref["cells_contrast"], atol=1e-12)
            self.assertTrue(np.isnan(v[1]))
            self.assertNotAlmostEqual(v[0], ref["restricted_contrast"][0])

    def test_same_count_different_members(self):
        z = self.z.assign(weight=[1, 1, 0, 0, 0])
        frames = {m.REFERENCE: z, 1: z.iloc[::-1], 2: z.assign(weight=[0, 1, 1, 0, 0])}
        x = m.membership(frames)
        self.assertEqual(x[1], x[m.REFERENCE])
        self.assertNotEqual(x[1]["group"], x[2]["group"])
        self.assertEqual((x[2]["union"], x[2]["shared_reference"]), (3, 1))

    def test_empty_grid(self):
        z = m.cells.assign(self.z.assign(reduced=False))
        self.assertEqual(m.membership({m.REFERENCE: z})[m.REFERENCE]["union"], 0)
        self.assertTrue(np.isnan(m.direct(z, self.grid, self.freq, "log")).all())
        self.assertFalse(m.describe(np.full(10022, np.nan))["supported"])

    def test_shift_both_axes(self):
        z = m.cells.assign(self.z.assign(start=[0, .25, .5, .75, 1.], move=[.25]*5), .5, .25)
        self.assertEqual(z.start_bin.tolist(), [-1, 0, 0, 1, 1])
        self.assertEqual(z.move_bin.tolist(), [0]*5)
        self.assertEqual(len(set(m.GRIDS)), 6)

    def test_bound_violation(self):
        peers = pd.DataFrame(dict(nt=[3], na=[2], pairs=[1], peer_t=[3], peer_a=[2]), index=[1])
        with self.assertRaises((ValueError, AssertionError)):
            m.bounds(m.cells.tabulate(m.cells.assign(self.z)), peers)
