"""A9/A11 retrospective market residual diagnostic. No forecasts or fitted weights."""
import hashlib

import numpy as np
import pandas as pd

from scripts.research.ncaabb.week8_totals import check, inputs


def matched(package):
    hist, _ = inputs(package)
    g = hist.loc[hist.market.notna()].copy()
    check(g.groupby("season").size().to_dict() == {2022: 340, 2023: 606, 2024: 461, 2025: 710},
          "matched population")
    check(g.game_id.is_unique and g.game_date.nunique() == 53 and g.lead.gt(0).all(),
          "identity or timing")
    g["x"] = g.current - g.prior
    g["y"] = g.actual - g.market
    check(np.isfinite(g[["x", "y"]]).all().all(), "nonfinite differences")
    return g


def estimate(g, label, centered):
    # A date contributes its entire numerator and denominator on every draw.
    if centered:
        g = g[g.groupby("game_date").game_id.transform("size").gt(1)]
    # Descriptive identity only. These contrasts share the prior term.
    xy = g[["x", "y"]].assign(result_gap=g.actual-g.prior, line_gap=g.market-g.prior)
    if centered:
        xy = xy - xy.groupby(g.game_date).transform("mean")
    daily = pd.DataFrame({"xx": xy.x**2, "xy": xy.x*xy.y, "yy": xy.y**2})
    days = daily.groupby(g.game_date, sort=True).sum().to_numpy()
    check(len(days) > 1, "too few dates")
    xx, cross, yy = days.sum(axis=0)
    check(xx > 0 and yy > 0, "zero variation")
    omit = days.sum(axis=0) - days
    check((omit[:, 0] > 0).all(), "undefined date omission")
    sensitivity = omit[:, 1] / omit[:, 0]
    rng = np.random.default_rng(27052025)
    draws = rng.integers(len(days), size=(10000, len(days)))
    boot = days[draws].sum(axis=1)
    check((boot[:, 0] > 0).all(), "undefined bootstrap")
    low, high = np.quantile(boot[:, 1]/boot[:, 0], [.025, .975])
    result = xy.x.dot(xy.result_gap) / xx
    line = xy.x.dot(xy.line_gap) / xx
    check(abs(result-line-cross/xx) < 1e-12, "slope decomposition")
    digest = hashlib.sha256(("\n".join(sorted(g.game_id))+"\n").encode()).hexdigest()
    return dict(sample=label, method="within_date" if centered else "through_zero",
                games=len(g), dates=len(days), first=g.game_date.min().date(),
                last=g.game_date.max().date(), slope=cross/xx, low=low, high=high,
                omit_date_min=sensitivity.min(), omit_date_max=sensitivity.max(),
                result_minus_prior_slope=result, line_minus_prior_slope=line,
                sum_xx=xx, sum_xy=cross, sum_yy=yy, sorted_ids_sha256=digest)


def compare(g):
    groups = [("all", g)]
    for year, part in g.groupby("season"):
        groups.extend([(str(year), part), (f"omit_{year}", g[g.season.ne(year)])])
    # Exploratory check only. Price completeness was not a primary inclusion rule.
    groups.append(("complete_prices", g[g.total_price_complete]))
    return pd.DataFrame([estimate(part, name, centered) for name, part in groups
                         for centered in (True, False)])
