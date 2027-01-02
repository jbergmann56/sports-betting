"""M3q. Fixed neutral midpoint versus unchanged V4 and constant 50%."""
from hashlib import sha256
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research.ncaabb import spread_neutral_midpoint as m3p
from scripts.research.ncaabb.spread_price_mix import METRICS, require

PINS = {
    "effects": "4a96d4fa37751eb1875e675c5deb6568896046ec6e4e31cf8b69ed758f574414",
    "weekly": "5a06484a1518f4483bb654a4e40dae1c495240ea20fe3e8b9059dc0293a96c87",
    "omissions": "3da7ca56bf66b911b04dc99f72cd1a1a07ff76a5d9944b90b16d486cfbf79479",
}


def analyze(x, base, repo=Path(".")):
    prior = m3p.analyze(x, base, repo)
    for (name, digest), table in zip(PINS.items(), prior, strict=True):
        data = (repo/f"docs/research/implementations/2026-12-22-ncaabb-06-{name}.csv").read_bytes()
        require(sha256(data).hexdigest() == digest and data == table.to_csv(index=False).encode(),
                "M3p "+name)
    rng = np.random.default_rng(27052025)
    effects, omissions = [], []
    for year, g in x.groupby("season"):
        draws = rng.integers(22, size=(10000, 22))
        wk = prior[1][prior[1].season == year]
        mid = m3p.m3o.resample(wk, draws)
        m3n = m3p.m3o.m3n
        refs = m3n.resample(m3n.block_sums(g), draws)
        for mix in ("observed", "fixed"):
            neutral, v4 = mid[mix], refs[mix][:, :2]
            m3p.m3o.match(neutral[:, 0], (v4[:, 0]+.25)/2-neutral[:, 2]/4)
            for label, ref in (("v4", v4), ("constant", np.broadcast_to([.25, np.log(2)], v4.shape))):
                delta = neutral[:, :2]-ref
                for k, metric in enumerate(METRICS):
                    v = delta[:, k]
                    lo, hi = np.quantile(v[1:10001], [.025, .975])
                    d = v[10001:]
                    effects.append(dict(season=year, mix=mix, reference=label, metric=metric,
                                        midpoint=neutral[0, k], control=ref[0, k], delta=v[0],
                                        lo=lo, hi=hi, negative=(d < 0).sum(),
                                        omit_min=d.min(), omit_max=d.max()))
                omissions.append(pd.DataFrame(dict(season=year, mix=mix, reference=label,
                                                   week_start=sorted(g.week.unique()),
                                                   brier=delta[10001:, 0], logloss=delta[10001:, 1])))
    return pd.DataFrame(effects), pd.concat(omissions, ignore_index=True)
