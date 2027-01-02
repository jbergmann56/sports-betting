"""Independent checks of M9a-h from the saved weekly aggregates, without model code."""
from pathlib import Path
import unittest

import numpy as np
import pandas as pd


def read(slot, kind):
    prefix = "2026-12-31" if slot >= 22 else "2027-01-01"
    path = f"{prefix}-ncaabb-{slot:02}-{kind}.csv"
    return pd.read_csv(Path(__file__).resolve().parents[3]/"docs/research/implementations"/path,
                       float_precision="round_trip")


def check(actual, expected):
    np.testing.assert_allclose(actual, expected, rtol=0, atol=1e-12, equal_nan=False)


def series(num, den, ix):
    """Direct draw indexing and complementary sums instead of frequency matrices."""
    return np.r_[num.sum()/den.sum(), num[ix].sum(1)/den[ix].sum(1),
                 (num.sum()-num)/(den.sum()-den)]


class NightChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rng = np.random.default_rng(27052025)
        cls.ix = {y: rng.integers(21, size=(10000, 21)) for y in range(2022, 2026)}
        cls.v = {}
        for slot in (22, 23, 0, 1):
            score = "log" if slot == 23 else "brier"
            for y, w in read(slot, "weeks").groupby("year"):
                den = (w.n_t*w.n_a/(w.n_t+w.n_a).clip(lower=1)).to_numpy()
                check(den, w.mass)
                for name in ("linear", "total", "squared", "remainder", "start",
                             "outcome", "means", "covariance"):
                    if name+"_t" not in w:
                        continue
                    for group in ("t", "a", "contrast"):
                        col = w[name+"_t"]-w[name+"_a"] if group == "contrast" else w[name+"_"+group]
                        key = y, score, group, name
                        v = series(col.to_numpy()*den, den, cls.ix[y])
                        if key in cls.v:
                            check(v, cls.v[key])
                        cls.v[key] = v

    def test_m9abcd(self):
        for slot in (22, 23, 0, 1):
            score = "log" if slot == 23 else "brier"
            omit = read(slot, "omissions")
            for r in read(slot, "effects").itertuples():
                x = self.v[r.year, score, r.group, r.term]
                check([x[0], *np.quantile(x[1:-21], [.025, .975])], [r.estimate, r.low, r.high])
                check(x[-21:], omit.loc[omit.year == r.year, r.group+"_"+r.term])
        for (y, score, group, term), x in self.v.items():
            if term == "total":
                other = "squared" if score == "brier" else "remainder"
                check(x, self.v[y, score, group, "linear"] + self.v[y, score, group, other])
            if term == "linear" and score == "brier":
                check(x, self.v[y, score, group, "start"] + self.v[y, score, group, "outcome"])
            if term == "outcome":
                check(x, self.v[y, score, group, "means"] + self.v[y, score, group, "covariance"])

    def test_m9efg(self):
        def get(y, score, term):
            a, _, b = term.partition("_minus_")
            x = self.v[y, score, "contrast", a]
            return x-self.v[y, score, "contrast", b] if b else x

        def select(df, r):
            return df[(df.base == r.base) & (df.score == r.score) & (df.term == r.term)]

        ranked, summary = read(4, "weeks"), read(4, "summary")
        seen = set()
        for slot in (2, 3):
            omit = read(slot, "omissions")
            for r in read(slot, "effects").itertuples():
                a, b = get(2025, r.score, r.term), get(r.base, r.score, r.term)
                d = a-b
                draws = d[1:-21]
                check([d[0], *np.quantile(draws, [.0125, .025, .975, .9875]), (draws <= 0).sum()],
                      [r.shift, r.low_adj, r.low, r.high, r.high_adj, r.nonpositive])
                dropped = np.r_[a[-21:]-b[0], a[0]-b[-21:]]
                old = select(omit, r)
                check(dropped, old["shift"])
                weeks = old[old.informative].week
                val = pd.Series(dropped[old.informative], index=weeks)
                impact = (val-d[0]).abs()
                g = select(ranked, r).sort_values("position")
                check(val.loc[g.week], g.omitted)
                check(g.removal+g.redistribution, g.omitted-d[0])
                check(g.share, np.sort(impact)[::-1]/impact.sum())
                s = select(summary, r).iloc[0]
                self.assertEqual(s.peak, impact.idxmax())
                check([s["shift"], s.minimum, s.maximum, s.same, s.active],
                      [d[0], val.min(), val.max(), (val*d[0] > 0).sum(), len(val)])
                seen.add((r.base, r.score, r.term))
        self.assertEqual((len(seen), len(summary), len(ranked)), (28, 28, 560))

    def test_m9h(self):
        w, e = read(5, "weeks"), read(5, "effects")
        self.assertEqual((len(w), len(e)), (336, 104))
        for r in e.itertuples():
            g = w[(w.score == r.score) & (w.part == r.part)]
            den = g.mass.to_numpy()
            x = series(g[r.term].to_numpy(), den, self.ix[2025])
            active = x[-21:][den > 0]
            check([x[0], *np.quantile(x[1:-21], [.025, .975]), active.min(), active.max(),
                   (active*x[0] > 0).sum(), g.games.sum()],
                  [r.estimate, r.low, r.high, r.minimum, r.maximum, r.same_sign, r.games])
            if r.part == "full" and r.term != "outcome_minus_other":
                check(x, self.v[2025, r.score, "contrast", r.term.removeprefix("alt_")])
        for score, g in w.groupby("score"):
            check(g.total, g.linear+(g.squared if score == "brier" else g.remainder))
            if score == "brier":
                check(g.linear, g.start+g.outcome)
                check(g.outcome, g.means+g.covariance)
                check(g.outcome, g.alt_means+g.alt_covariance)
            for key in ["games", *e[e.score == score].term.unique()]:
                h = g.pivot(index="week", columns="part", values=key)
                check(h.full, h.union+h.retained)
                check(h.union, h.week+h.profile-h.overlap)
                check(h.union, h.week_only+h.profile_only+h.overlap)
