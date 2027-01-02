"""Synthetic tests for M9c, including orientation and shared-week weights."""
import unittest

import numpy as np
import pandas as pd

from scripts.research.ncaabb import spread_calendar_start_outcome as m


class StartOutcomeTests(unittest.TestCase):
    def setUp(self):
        self.z = pd.DataFrame(dict(v4=[.75, .75, .3, .3], broader=[.6, .9, .4, .2],
                                   y=[1, 0, 0, 1], week=[1, 1, 2, 2],
                                   reduced=[True, False, True, False]))
        self.grid = pd.Index([1, 2, 3])

    def test_known_terms(self):
        a = m.terms(self.z)
        m.brier.check(a.start, [-.075, .075, -.04, .04])
        m.brier.check(a.outcome, [.15, .15, .1, .1])

    def test_complement(self):
        z = self.z
        other = z.assign(v4=1-z.v4, broader=1-z.broader, y=1-z.y)
        m.brier.check(m.terms(z), m.terms(other))

    def test_flip_outcomes(self):
        a = m.terms(self.z)
        b = m.terms(self.z.assign(y=1-self.z.y))
        m.brier.check(a.start, b.start)
        m.brier.check(a.outcome, -b.outcome)

    def test_unequal_weights(self):
        z = pd.concat([self.z, self.z.iloc[[0]].assign(y=0)], ignore_index=True)
        w = m.blocks(z, self.grid)
        v = m.estimates(w, np.array([[3, 1, 2], [0, 1, 1]]))
        m.brier.check(w.mass, [2/3, .5, 0])
        m.brier.check(v["contrast", "start"], [-.136, -.08])
        m.brier.check(v["contrast", "outcome"], [-.12, 0])

    def test_reject_switch_or_tie(self):
        for p in [.5, .4]:
            with self.assertRaises(ValueError):
                m.terms(self.z.iloc[[0]].assign(broader=p))

    def test_missing_support(self):
        with self.assertRaises(ValueError):
            m.blocks(self.z.iloc[1:], self.grid)
        with self.assertRaises(ValueError):
            m.estimates(m.blocks(self.z, self.grid), np.array([[0, 0, 1]]))
