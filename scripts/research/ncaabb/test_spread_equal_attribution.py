"""Check M6f against explicit changes in centered squared error."""
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research.ncaabb import spread_equal_attribution as m


class Attribution(unittest.TestCase):
    def test_two_orders_agree_with_midpoint(self):
        s, t, r, q, y = .08, .03, -.2, .31, .48

        def loss(sd, corr):
            return sd**2+y**2-2*sd*y*corr

        a = m.midpoint(s, t, r, q, y)
        first = loss(t, r)-loss(s, r)
        last = loss(t, q)-loss(s, q)
        m.match(a["dispersion"], (first+last)/2)
        m.match(a["within"], loss(t, q)-loss(s, r))
        m.match(a["dispersion_minus_correlation"], loss(t, r)-loss(s, q))
        b = m.midpoint(t, s, q, r, y)
        for key in a:
            m.match(a[key], -b[key])

    def test_pure_scale(self):
        a = m.midpoint(.1, .05, .2, .2, .5)
        m.match(a["correlation"], 0)
        m.match(a["variance"], -.0075)
        m.match(a["scale_in_covariance"], .01)
        m.match(a["dispersion"], .0025)

    def test_pure_correlation(self):
        a = m.midpoint(.1, .1, -.1, .2, .4)
        m.match(a["dispersion"], 0)
        m.match(a["correlation"], -.024)

    def test_invalid_inputs(self):
        for args in [(0, .04, .2, .3, .5), (.1, .04, 1.2, .3, .5),
                     (.1, .04, .2, np.nan, .5), (.1, .04, .2, .3, 0)]:
            with self.assertRaises(ValueError):
                m.midpoint(*args)

    def test_paired_outcome_required(self):
        pair = np.ones((2, 1, 10))
        pair[0, 0, 3] = .2
        with self.assertRaises(AssertionError):
            m.attribute(pair)

    def test_saved_omissions(self):
        root = Path(__file__).resolve().parents[3]/"docs/research/implementations"
        o = pd.read_csv(root/"2026-12-29-ncaabb-01-omissions.csv")
        ref = pd.read_csv(root/"2026-12-29-ncaabb-00-omissions.csv")
        self.assertEqual(len(o), 42)
        m.match(o[["changed_games", "bovada_changed"]].sum(), [1950, 1883])
        for k in ("fixed_", "bovada_"):
            d, c = o[k+"dispersion"], o[k+"correlation"]
            m.match(d+c, o[k+"within"])
            m.match(d-c, o[k+"dispersion_minus_correlation"])
            m.match(d+c+o[k+"weekly_means"], ref[k+"paired_gap"])
