"""Alternative arithmetic checks for the V13 replay. Run on the same verified game ledger."""
from collections import defaultdict
from math import log

import numpy as np
from scipy.stats import t


def check(ledger, dates, tests):
    train = [g for g in ledger if g["status"] == "TRAIN"]
    samples = [np.clip(g["margin"], -12, 12) for g in train]
    pooled = np.bincount(np.array(samples)+12, minlength=25) / len(train)
    probs = []
    for j in range(5):
        values = [m for m, g in zip(samples, train) if g["bucket"] == j]
        w = len(values) / (len(values)+100)
        probs.append(w*np.bincount(np.array(values)+12, minlength=25)/len(values) + (1-w)*pooled)
    slates = defaultdict(list)
    for g in ledger:
        if g["status"] == "EVALUATION":
            slates[g["date"]].append(g)
    assert len(dates) == len(slates) == 178
    for r in dates:
        games = slates[r["date"]]
        y = sum(g["home_goals"] for g in games) - sum(g["away_goals"] for g in games)
        assert y == r["margin"] and len(games) == r["games"]
        for label in ("v13", "pooled"):
            distributions = [probs[g["bucket"]] if label == "v13" else pooled for g in games]
            # Polynomial product by FFT in home coordinates, then the energy form of ranked probability score.
            n = 24*len(games)+1
            product = np.prod(np.fft.rfft(distributions, n=n, axis=1), axis=0)
            p = np.fft.irfft(product, n=n)
            x = np.arange(n)-n//2
            rps = p @ abs(x-y) - .5 * (p @ abs(x[:, None]-x) @ p)
            three = np.array([p[x < 0].sum(), p[x == 0].sum(), p[x > 0].sum()])
            j = int(np.sign(y))+1
            brier = 1 - 2*three[j] + three@three
            np.testing.assert_allclose([rps, brier, *three], [r[label+"_"+k] for k in
                                       ("rps", "brier", "away", "tie", "home")], rtol=0, atol=1e-10)
            if y:
                assert abs(log((1-three[1])/three[j])-r[label+"_decisive_log"]) < 1e-10
            else:
                assert r[label+"_decisive_log"] is None
    for stat in tests:
        metric = stat["metric"]
        rows = [r for r in dates if r["margin"] or metric != "decisive_log"]
        diffs = np.array([r["v13_"+metric]-r["pooled_"+metric] for r in rows])
        w = np.array([r["week"] for r in rows])
        membership = (w[:, None] == w[None, :]).astype(float)
        g = len(set(w))
        residuals = diffs - np.average(diffs)
        se = np.sqrt((residuals @ membership @ residuals)*g/(g-1))/len(diffs)
        assert abs(se-stat["se"]) < 1e-12
        assert abs(2*t.cdf(-abs(diffs.mean()/se), g-1)-stat["p"]) < 1e-12
        if metric == "rps":
            loo = [diffs[w != week].mean() for week in set(w)]
            assert abs(min(loo)-stat["omit_week_min"]) < 1e-12 and abs(max(loo)-stat["omit_week_max"]) < 1e-12
    a, b, c = sorted(tests, key=lambda r: r["p"])
    np.testing.assert_allclose([a["holm"], b["holm"], c["holm"]],
                               np.minimum(1., np.maximum.accumulate([3*a["p"], 2*b["p"], c["p"]])),
                               atol=1e-12, rtol=0)
