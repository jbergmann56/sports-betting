"""A7/A9 historical paired SRS margin errors. No production forecasts."""
import hashlib
import io
import json
from pathlib import Path
import zipfile

import numpy as np
import pandas as pd

from scripts.research.ncaabb.historical_slope_replay import _dated_srs
from scripts.research.ncaabb.november_chronology import check
from scripts.research.ncaabb.week8_depth import boundaries


COHORT = "708cab438548ed946ab2dde1710737dd42d1db9596a87a4740e2e1506d6610eb"


def paired_games(package, repo=Path(".")):
    pins = json.loads((repo / "tests/golden/fixtures/NCAABB_V4_20261101/MANIFEST.json").read_text())
    check(hashlib.sha256(package.read_bytes()).hexdigest() == pins["external_package"]["sha256"], "zip")
    with zipfile.ZipFile(package) as archive:
        for item in pins["external_inputs"]:
            data = archive.read(package.stem+"/"+item["package_path"])
            check(hashlib.sha256(data).hexdigest() == item["sha256"], "source")
            if item["package_path"].endswith("REBUILT_2021_2025.csv"):
                master = data
    cols = ("game_id game_date season d1_vs_d1 model_week neutral_site rating_asof_date "
            "rating_max_result_date pregame_no_future_results actual_away_margin").split()
    for side in ("away", "home"):
        cols += [side+"_"+k for k in ("id", "score", "prior_srs", "srs_pregame", "srs_model_input")]
    d = pd.read_csv(io.BytesIO(master), usecols=cols, dtype={"game_id": str}, low_memory=False,
                    parse_dates=["game_date", "rating_asof_date", "rating_max_result_date"])
    d = d[d.d1_vs_d1 & d.season.ge(2022)]
    groups = []
    for season, g in d.groupby("season"):
        start, end = boundaries(g.game_date.min())
        check(g.loc[g.model_week.eq(8), "game_date"].min() == end, "stored boundary")
        t = g[(g.game_date >= start) & (g.game_date < end)].copy()
        t["day50_56"] = t.game_date < start+pd.Timedelta(days=7)
        groups.append(t)
    x = pd.concat(groups)
    keys = sorted(f"{r.season},{r.game_date.date()},{r.game_id}" for r in x.itertuples())
    check(hashlib.sha256(("\n".join(keys)+"\n").encode()).hexdigest() == COHORT, "cohort")
    check(x.game_id.is_unique and x.model_week.lt(8).all() and x.pregame_no_future_results.all()
          and x.neutral_site.isin([True, False]).all(), "eligibility")
    check(x.rating_asof_date.eq(x.game_date).all() and
          x.rating_max_result_date.lt(x.game_date).all(), "as of")
    x["prior"] = x.away_prior_srs-x.home_prior_srs
    for (year, day), block in x.groupby(["season", "game_date"]):
        h = d[d.season.eq(year) & d.game_date.lt(day)]
        check(block.rating_max_result_date.eq(h.game_date.max()).all(), "maximum date")
        ratings = _dated_srs(h)
        for side in ("away", "home"):
            now = block[side+"_id"].map(ratings)
            check(np.allclose(now, block[side+"_srs_pregame"], atol=1e-9, rtol=0), "current")
            check(np.allclose(block[side+"_prior_srs"], block[side+"_srs_model_input"],
                              atol=1e-9, rtol=0), "prior")
            x.loc[block.index, side+"_now"] = now
    x["current"] = x.away_now-x.home_now
    x["margin"] = x.away_score-x.home_score
    check(x.margin.eq(x.actual_away_margin).all() and
          np.isfinite(x[["margin", "prior", "current"]]).all().all(), "targets")
    return x


def summarize(g, label, rng):
    err = g[["prior", "current"]].sub(g.margin, axis=0)
    values = pd.DataFrame({"n": 1, "ap": err.prior.abs(), "ac": err.current.abs(),
                           "sp": err.prior**2, "sc": err.current**2})
    days = values.groupby(g.game_date).sum().to_numpy()

    def metrics(totals):
        n, ap, ac, sp, sc = totals.T
        p, c = np.sqrt(sp/n), np.sqrt(sc/n)
        return np.column_stack([ap/n, ac/n, (ac-ap)/n, p, c, c-p])

    row = dict(group=label, first=g.game_date.min().date(), last=g.game_date.max().date(),
               games=len(g), dates=len(days), neutral=int(g.neutral_site.sum()),
               current_closer=int((values.ac < values.ap).sum()),
               prior_closer=int((values.ap < values.ac).sum()),
               prior_bias=err.prior.mean(), current_bias=err.current.mean())
    names = ["prior_mae", "current_mae", "delta_mae", "prior_rmse", "current_rmse", "delta_rmse"]
    row.update(zip(names, metrics(days.sum(axis=0, keepdims=True))[0]))
    if len(days) > 1:
        draws = []
        for _ in range(100):
            indices = rng.integers(0, len(days), size=(100, len(days)))
            draws.append(metrics(days[indices].sum(axis=1))[:, [2, 5]])
        lo, hi = np.quantile(np.vstack(draws), [0.025, 0.975], axis=0)
        omit = metrics(days.sum(axis=0)-days)
        for j, k in enumerate([2, 5]):
            name = names[k]
            row[name+"_low"], row[name+"_high"] = lo[j], hi[j]
            row[name+"_omit_date_min"] = omit[:, k].min()
            row[name+"_omit_date_max"] = omit[:, k].max()
    return row


def compare(x):
    rng = np.random.default_rng(27052025)
    groups = [("pooled", x), ("neutral", x[x.neutral_site]), ("nonneutral", x[~x.neutral_site])]
    for year, g in x.groupby("season"):
        groups += [(str(year), g), ("omit_"+str(year), x[x.season.ne(year)])]
    groups += [("day50_56", x[x.day50_56]), ("intervening", x[~x.day50_56])]
    return pd.DataFrame([summarize(g, name, rng) for name, g in groups if len(g)])
