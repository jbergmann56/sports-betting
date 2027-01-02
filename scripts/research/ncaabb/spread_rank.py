"""December 19 P3. Rank conditional away-cover probabilities on the same date."""
import hashlib

import numpy as np
import pandas as pd

from scripts.research.ncaabb.hgb_rank import placements
from scripts.research.ncaabb.spread_probability import forecasts, require


def daily_scores(x):
    require(x.groupby("game_date").season.nunique().eq(1).all(), "overlapping seasons")
    rows = []
    for (year, date), g in x.groupby(["season", "game_date"]):
        y, p = g.y.to_numpy(), g.v4.to_numpy()
        diff = p[y == 1, None] - p[y == 0]
        pairs = diff.size
        wins, ties = int((diff > 0).sum()), int((diff == 0).sum())
        auc = (wins + ties/2)/pairs if pairs else np.nan
        if pairs:
            require(abs(placements(y, p)[0]-auc) < 1e-12, "daily AUC")
        rows.append(dict(season=year, game_date=date, games=len(g), covers=int(y.sum()),
                         pairs=pairs, concordant=wins, ties=ties, auc=auc))
    return pd.DataFrame(rows)


def summarize(g, days, label):
    keep = days[days.pairs.gt(0)]
    z = g[g.game_date.isin(keep.game_date)]
    require(len(z) == keep.games.sum() and len(keep) > 1, "date coverage")
    row = dict(sample=label, eligible=len(g), total_dates=len(days), games=len(z), dates=len(keep),
               first=z.game_date.min(), last=z.game_date.max(), covers=int(z.y.sum()),
               excluded_covers=int(g.y.sum()-z.y.sum()), pairs=int(keep.pairs.sum()),
               concordant=int(keep.concordant.sum()), tied=int(keep.ties.sum()),
               missing_max=int(z.missing_max.sum()), complete_price=int(z.complete_price.sum()),
               lead_min=z.lead.min(), lead_median=z.lead.median(), lead_max=z.lead.max(),
               id_sha256=hashlib.sha256(("\n".join(sorted(z.index))+"\n").encode()).hexdigest())
    # Compare across dates only within the same season on identical supported games.
    row["within_season"] = sum(len(t)*placements(t.y.to_numpy(), t.v4.to_numpy())[0]
                               for _, t in z.groupby("season"))/len(z)
    weights = np.column_stack([keep.games, np.ones(len(keep)), keep.pairs])
    weighted = weights*keep.auc.to_numpy()[:, None]
    auc = weighted.sum(axis=0)/weights.sum(axis=0)
    rng = np.random.default_rng(27052025)
    samples = []
    for _ in range(100):
        idx = rng.integers(len(keep), size=(100, len(keep)))
        samples.append(weighted[idx].sum(axis=1)/weights[idx].sum(axis=1))
    low, high = np.quantile(np.vstack(samples), [0.025, 0.975], axis=0)
    for i, name in enumerate(["game", "date", "pair"]):
        row[name+"_auc"] = auc[i]
        row[name+"_lo"] = low[i]
        row[name+"_hi"] = high[i]
    return row


def analyze(package):
    x = forecasts(package)[0]
    require((len(x), x.game_date.nunique(), x.y.sum()) == (21197, 580, 10575), "P1 cohort")
    days = daily_scores(x)
    rows = [summarize(x, days, "all")]
    for year, g in x.groupby("season"):
        rows.append(summarize(g, days[days.season.eq(year)], str(year)))
        rows.append(summarize(x[x.season.ne(year)], days[days.season.ne(year)], f"omit_{year}"))
    # Additional chronology sensitivity. Recompute eligibility after dropping missing dates.
    known = x[~x.missing_max]
    rows.append(summarize(known, daily_scores(known), "known_max"))
    return pd.DataFrame(rows)
