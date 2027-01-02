"""A9-S3 descriptive checks on the December 19 opening cohort."""
import hashlib

import numpy as np
import pandas as pd

from scripts.research.ncaabb.week8_spread import cohort, matched, check, estimate, summarize


def subsets(m):
    yield "nonneutral", m[~m.neutral_site]
    yield "days50_56", m[m.day50_56]
    yield "later", m[~m.day50_56]
    yield "complete_prices", m[m.spread_price_complete]
    for book in sorted(m.spread_bookmaker.unique()):
        yield "omit_" + book, m[m.spread_bookmaker.ne(book)]


def analyze(package):
    m = matched(cohort(package))
    digest = hashlib.sha256(("\n".join(sorted(m.game_id))+"\n").encode()).hexdigest()
    check(digest == "3fd3df3fffe346c536c3b9a6500e63413e8547467c36d858e3dbb74fdb2d4765",
          "opening sample changed")
    check(m.spread_bookmaker.notna().all() and m.spread_price_complete.isin([True, False]).all(),
          "unknown source or coverage")
    coverage = m.groupby(["season", "spread_bookmaker"], as_index=False).agg(
        games=("game_id", "size"), dates=("game_date", "nunique"), neutral=("neutral_site", "sum"),
        complete=("spread_price_complete", "sum"), days50_56=("day50_56", "sum"),
        median_seconds=("lead", "median"))
    rows = []
    for name, g in subsets(m):
        # Keep all games for errors. Recompute eligible dates and centers after filtering.
        row = estimate(g, name, True)
        raw = summarize(g, name, np.random.default_rng(27052025))
        market = summarize(g.assign(prior=g.market), name, np.random.default_rng(27052025))
        row.update(error_games=len(g), error_dates=g.game_date.nunique(), neutral=raw["neutral"],
                   pushes=int(g.y.eq(0).sum()), complete=int(g.spread_price_complete.sum()))
        for metric in ("bias", "mae", "rmse"):
            row["prior_"+metric] = raw["prior_"+metric]
            row["current_"+metric] = raw["current_"+metric]
            row["market_"+metric] = market["prior_"+metric]
        for ref, table in [("prior", raw), ("market", market)]:
            for key, value in table.items():
                if key.startswith("delta_"):
                    row["vs_"+ref+"_"+key] = value
        rows.append(row)
    return pd.DataFrame(rows), coverage
