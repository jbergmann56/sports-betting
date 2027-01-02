"""M6e routing, centering, and matched contrast checks."""
from pathlib import Path
import unittest

import numpy as np
import pandas as pd

from scripts.research.ncaabb import spread_equal_broader as m


class Broader(unittest.TestCase):
    def setUp(self):
        self.g = pd.DataFrame(dict(week=[1, 1, 2], v4=[.4, .6, .7], y=[0, 1, 1],
                                   broader=[.5, .6, .7+1e-16],
                                   fallback_level=["full_segment", "Global", "Global"],
                                   level=["context_segment", "Global", "Global"]))

    def test_unchanged(self):
        g = m.checked(self.g)
        self.assertEqual(g.changed.sum(), 1)
        self.assertEqual(g.broader[2], g.v4[2])
        self.g.loc[1, "broader"] = .61
        with self.assertRaises(ValueError):
            m.checked(self.g)

    def test_routing(self):
        self.g.loc[0, "level"] = "Global"
        with self.assertRaises(ValueError):
            m.checked(self.g)

    def test_weighted_changes(self):
        v, b = m.parts(m.checked(self.g), [1, 2], np.array([[1, 1], [2, 1], [0, 1]]))
        d = m.values(b)-m.values(v)
        m.ws.match(d[:, 0], [.09/3, .18/5, 0])
        m.ws.match(d[:, 1], [.1/3, .2/5, 0])

    def test_draw_pairing(self):
        season = np.repeat([2022, 2023], 21)
        w = m.draw_weights(np.random.default_rng(1), season, 2023)
        m.ws.match(w[:10001].sum(axis=1), 21)
        m.ws.match(w[-42:-21], 1)
        m.ws.match(w[-21:], 1-np.eye(21))

    def test_saved_effects(self):
        root = Path(__file__).resolve().parents[3]/"docs/research/implementations"
        e = pd.read_csv(root/"2026-12-29-ncaabb-00-effects.csv")
        o = pd.read_csv(root/"2026-12-29-ncaabb-00-omissions.csv")
        self.assertEqual((len(e), len(o)), (54, 42))
        for (method, term), frame in e.groupby(["method", "term"]):
            ref = frame.set_index("model")
            m.ws.match(ref.loc["paired", "baseline"], 0)
            m.ws.match(ref.loc["paired", "change"], ref.loc["broader", "later"]-ref.loc["v4", "later"])
            a, b, c = [o["_".join((method, model, term))] for model in ("v4", "broader", "paired")]
            m.ws.match(b-a, c)
            m.ws.match([c.min(), c.max()], ref.loc["paired", ["omit_min", "omit_max"]].to_numpy(float))
