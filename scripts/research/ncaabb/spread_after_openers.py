"""M4b. Remove both opening weeks before comparing historical V4 seasons."""
from hashlib import sha256
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research.ncaabb.spread_known_correlation import weekly
from scripts.research.ncaabb.spread_market_midpoint import match
from scripts.research.ncaabb.spread_price_mix import WEIGHTS, require

TERMS = ["correlation", "brier", "forecast_sd", "outcome_sd", "midpoint_brier",
         "v4_minus_midpoint", "v4_minus_half"]
PIN = "6aa8019c2b6ca0c4986cf9357cbe5e8553482293b610adae12b6857978faf6b4"


def samples(t, draws):
    require(t.equal.tolist() == [True, False]*21 and t.week.nunique() == 21
            and not t.duplicated(["week", "equal"]).any(), "week grid")
    data = t[["games", "cross", "pp", "yy", "loss", "mid_loss"]].to_numpy().reshape(21, 2, 6)
    total = data.sum(axis=0)
    sums = np.concatenate([total[None], data[draws].sum(axis=1), total-data])
    n, z = sums[:, :, :1], sums[:, :, 1:]
    require((n > 0).all(), "empty price group")
    mixes = dict(observed=z.sum(axis=1)/n.sum(axis=1),
                 fixed=((z/n)*WEIGHTS[None, :, None]).sum(axis=1))
    result = {}
    for mix, v in mixes.items():
        cov, vp, vy, loss, mid = v.T
        require((vp > 0).all() and (vy > 0).all(), "zero variance")
        r = cov/np.sqrt(vp*vy)
        require((abs(r) <= 1+1e-12).all(), "correlation range")
        result[mix] = np.column_stack([r, loss, np.sqrt(vp), np.sqrt(vy), mid,
                                       loss-mid, loss-.25])
    return result


def analyze(x, repo=Path(".")):
    source = repo/"docs/research/implementations/2026-12-27-ncaabb-01-weekly.csv"
    require(sha256(source.read_bytes()).hexdigest() == PIN, "M4a weekly digest")
    old = pd.read_csv(source, parse_dates=["week"])
    require(x.index.is_unique and len(x) == 10233 and x.missing_max.sum() == 226,
            "population")
    annual, weeks, coverage = {}, [], []
    rng = np.random.default_rng(27052025)
    for year, size, start in [(2022, 4555, "2021-11-08"), (2023, 5130, "2022-11-07")]:
        g = x[x.season == year]
        first = pd.Timestamp(start)
        z = g[g.week > first]
        known = g[~g.missing_max]
        require(g.week.min() == known.week.min() == first and len(z) == size
                and z.equals(known[known.week > first]), "membership")
        t = weekly(g).iloc[2:].reset_index(drop=True)
        ref = old[(old.season == year) & (old.week > first)].reset_index(drop=True)
        keys = ["week", "equal"]
        require(t[keys].equals(ref[keys]) and ref.games.equals(ref.retained), "M4a grid")
        match(t.iloc[:, 2:], ref[t.columns[2:]])
        losses = z[keys].assign(loss=(z.v4-z.y)**2, mid_loss=((z.v4+.5)/2-z.y)**2)
        t = t.join(losses.groupby(keys).sum(), on=keys).fillna(0)
        require(t.games.sum() == size, "counts")
        match(t.loss.sum()/size, ((z.v4-z.y)**2).mean())
        annual[year] = samples(t, rng.integers(21, size=(10000, 21)))
        weeks.append(t.assign(season=year))
        coverage.append(dict(season=year, removed=len(g)-size, removed_known=len(known)-size,
                             games=size, covers=int(z.y.sum()), equal=int(z.equal.sum()),
                             dates=z.game_date.nunique(), first=z.game_date.min(), last=z.game_date.max(),
                             books=z.book.nunique(), min_lead=z.lead.min(), median_lead=z.lead.median(),
                             max_lead=z.lead.max(),
                             id_sha256=sha256("\n".join(sorted(z.index)).encode()).hexdigest()))
    blocks = pd.concat(weeks, ignore_index=True)
    effects, omissions = [], []
    for mix, a in annual[2022].items():
        b = annual[2023][mix]
        diff = np.vstack([b[:10001]-a[:10001], b[0]-a[10001:], b[10001:]-a[0]])
        out = blocks.loc[blocks.equal, ["season", "week"]].copy()
        out[TERMS] = diff[10001:]
        omissions.append(out.assign(mix=mix))
        for j, term in enumerate(TERMS):
            row = dict(mix=mix, term=term)
            for name, arr in [("s2022", a), ("s2023", b), ("change", diff)]:
                row[name] = arr[0, j]
                row[name+"_lo"], row[name+"_hi"] = np.quantile(arr[1:10001, j], [.025, .975])
            d = diff[10001:, j]
            effects.append(dict(**row, negative=(d < 0).sum(), positive=(d > 0).sum(),
                                omit_min=d.min(), omit_max=d.max()))
    return pd.DataFrame(effects), pd.concat(omissions, ignore_index=True), blocks, pd.DataFrame(coverage)
