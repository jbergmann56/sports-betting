"""Synthetic moments and saved checkpoint invariants for M6d."""
from pathlib import Path
import unittest

import numpy as np
import pandas as pd

from scripts.research.ncaabb import spread_equal_book_sensitivity as s


class BookSensitivity(unittest.TestCase):
    def test_shares_follow_replicate_counts(self):
        a, b = np.ones((3, 2)), np.zeros((3, 2))
        x = s.mix(a, b, np.array([1, 3, 2]), np.array([3, 1, 2]))
        s.ws.match(x, [[.25, .25], [.75, .75], [.5, .5]])

    def test_unsupported_draw(self):
        with self.assertRaises(ValueError):
            s.mix(None, None, np.array([1, 1]), np.array([1, 0]))

    def test_calendar_padding_and_centering(self):
        g = pd.DataFrame(dict(v4=[.25, .75, .25], y=[0, 1, 1], week=[1, 1, 3]))
        a = s.weekly(g, [1, 2, 3])
        s.ws.match(a[1], np.zeros(6))
        v = s.ws.metrics(s.ws.split(a, np.ones((1, 3))))[0]
        s.ws.match(v[0], -1/6)
        s.ws.match(v[-1], ((g.v4-g.y)**2).mean()-.25)
        with self.assertRaises(AssertionError):
            s.weekly(g, [1])

    def test_paired_contrasts(self):
        root = Path(__file__).resolve().parents[3]/"docs/research/implementations"
        e = pd.read_csv(root/"2026-12-28-ncaabb-23-effects.csv").set_index(["method", "term"])
        o = pd.read_csv(root/"2026-12-28-ncaabb-23-omissions.csv")
        self.assertEqual((len(e), len(o)), (42, 42))
        for k in s.METHODS[1:]:
            for t in s.TERMS:
                ref = e.loc[(k+"_minus_fixed", t)]
                s.ws.match(ref.change, e.loc[(k, t)].change-e.loc[("fixed", t)].change)
                v = o[k+"_"+t]-o["fixed_"+t]
                s.ws.match(v, o[k+"_minus_fixed_"+t])
                s.ws.match([v.min(), v.max()], [ref.omit_min, ref.omit_max])

    def test_pinned_single_book_membership(self):
        root = Path(__file__).resolve().parents[3]/"docs/research/implementations"
        c = pd.read_csv(root/"2026-12-28-ncaabb-23-coverage.csv")
        b = c[c.group == "bovada"].sort_values("season")
        s.ws.match(b.games, [1230, 2322])
        s.ws.match(b.covers, [652, 1161])
        s.ws.match(b.active, [11, 12])
        self.assertTrue((c.min_draw > 0).all())
