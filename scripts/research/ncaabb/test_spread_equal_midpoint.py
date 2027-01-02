"""M6g. Synthetic probability checks and historical paired output identities."""
from pathlib import Path
import unittest

import numpy as np
import pandas as pd

from scripts.research.ncaabb import spread_equal_midpoint as m


class Midpoint(unittest.TestCase):
    def setUp(self):
        self.g = pd.DataFrame(dict(v4=[.2, .8, .8], broader=[.3, .6, .7],
                                   y=[0, 1, 0], week=[1, 1, 2]))

    def test_order_and_ties(self):
        m.match(m.forecasts(self.g).midpoint, [.35, .65, .65])

    def test_invalid_inputs(self):
        for col, value in (("broader", np.nan), ("v4", 1), ("y", 2)):
            with self.assertRaises(ValueError):
                m.forecasts(self.g.assign(**{col: value}))
        with self.assertRaises(ValueError):
            m.forecasts(pd.concat([self.g, self.g]))

    def test_within_and_means(self):
        scores = m.scores(self.g, [1, 2, 3], np.array([[1, 1, 1], [2, 1, 0]]))
        m.validate(scores)
        m.match(scores[3, :, 2], [.35**2*2/3, .35**2*4/5])
        m.match(scores[3, :, 3], [.65**2/3, .65**2/5])
        m.match(scores[3, 0, 1], -(2*np.log(.65)+np.log(.35))/3)

    def test_unsupported(self):
        with self.assertRaises(ValueError):
            m.scores(self.g, [1, 2, 3], np.array([[0, 0, 2]]))
        with self.assertRaises(ValueError):
            m.validate(m.scores(self.g, [1, 2], np.array([[0, 1]])))

    def test_criteria(self):
        x = -np.ones(21)
        self.assertTrue(m.superior(-.001, x))
        self.assertFalse(m.superior(0., x))
        self.assertFalse(m.superior(-.001, x[:-1]))
        x[-1] = 0
        self.assertFalse(m.superior(-.001, x))

    def test_paired_tables(self):
        root = Path(__file__).resolve().parents[3]/"docs/research/implementations"
        e, o, c = [pd.read_csv(root/f"2026-12-29-ncaabb-02-{k}.csv") for k in m.KEYS]
        self.assertEqual((len(e), len(o), len(c)), (48, 42, 24))
        for r in c.itertuples():
            col = "_".join([r.method, r.reference, r.term])
            d = e[(e.method == r.method) & (e.reference == r.reference)
                  & (e.term == r.term)].set_index("season").delta
            m.match(r.change, d[2023]-d[2022])
            leave = np.where(o.season == 2022, d[2023]-o[col], o[col]-d[2022])
            m.match([leave.min(), leave.max()], [r.omit_min, r.omit_max])
            self.assertEqual(int((leave < 0).sum()), r.negative)
