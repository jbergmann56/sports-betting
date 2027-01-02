"""Historical D1 exposure at two candidate calendar boundaries. No forecast fits."""
import hashlib
import io
import json
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research.ncaabb.historical_slope_replay import _dated_srs
from scripts.research.ncaabb.november_chronology import check


def boundaries(opening):
    """Sensitivity rules only. Opening is the first archived D1 game date."""
    thanksgiving = pd.date_range(f"{opening.year}-11-01", periods=4, freq="W-THU")[3]
    return opening+pd.Timedelta(days=49), thanksgiving+pd.Timedelta(days=45)


def depth(package, repo=Path(".")):
    pins = json.loads((repo / "tests/golden/fixtures/NCAABB_V4_20261101/MANIFEST.json").read_text())
    check(hashlib.sha256(package.read_bytes()).hexdigest() == pins["external_package"]["sha256"], "zip")
    with zipfile.ZipFile(package) as archive:
        for item in pins["external_inputs"]:
            data = archive.read(package.stem+"/"+item["package_path"])
            check(hashlib.sha256(data).hexdigest() == item["sha256"], "member")
            if item["package_path"].endswith("REBUILT_2021_2025.csv"):
                master = data
    cols = "game_id game_date season model_week model_week_source d1_vs_d1 slope_reference_date".split()
    for side in ["away", "home"]:
        cols += [side+"_"+k for k in ("id", "score", "prior_srs", "games_before",
                                      "srs_pregame", "srs_model_input", "srs_slope_28d")]
    x = pd.read_csv(io.BytesIO(master), usecols=cols, parse_dates=["game_date", "slope_reference_date"])
    x = x[x.d1_vs_d1]
    check(len(x) == 26627 and x.game_id.is_unique, "D1 population")
    check(set(x.loc[x.model_week.eq(8), "season"]) == set(range(2022, 2026)), "week coverage")
    rows = []
    for year, g in x[x.season.ge(2022)].groupby("season"):
        opening = g.game_date.min()
        candidate, thanksgiving_rule = boundaries(opening)
        stored = g.loc[g.model_week.eq(8), "game_date"].min()
        check(stored == thanksgiving_rule, "calendar check")
        dates = sorted(g.game_date.unique())
        cache = {}

        def snapshot(day):
            if day not in cache:
                history = g[g.game_date < day]
                check(history[["away_score", "home_score"]].notna().all().all(), "incomplete history")
                counts = pd.concat([history.away_id, history.home_id]).value_counts()
                cache[day] = counts, _dated_srs(history)
            return cache[day]

        for date, games in g[g.game_date.ge(candidate) &
                             (g.game_date.lt(stored) | g.model_week.eq(8))].groupby("game_date"):
            counts, current = snapshot(date)
            ref = max(t for t in dates if t <= date-pd.Timedelta(days=28))
            lag_counts, lag = snapshot(ref)
            check(games.slope_reference_date.eq(ref).all(), "lag date")
            period = ("stored8" if date >= stored else
                      "day50_56" if date < candidate+pd.Timedelta(days=7) else "intervening")
            for game in games.itertuples():
                check((game.model_week == 8) == (period == "stored8"), "boundary")
                for side in ["away", "home"]:
                    def field(k):
                        return getattr(game, side+"_"+k)
                    team = field("id")
                    n = counts.get(team, 0)
                    prior = field("prior_srs")
                    now = current.get(team, prior)
                    slope = now-lag.get(team, prior)
                    routed = now if period == "stored8" else prior
                    check(field("games_before") == n, "prior count")
                    check(max(abs(now-field("srs_pregame")), abs(slope-field("srs_slope_28d")),
                              abs(routed-field("srs_model_input"))) <= 1e-9 and
                          np.isfinite([field("srs_pregame"), field("srs_slope_28d"),
                                       field("srs_model_input")]).all(), "feature check")
                    rows.append(dict(season=year, window=period, date=date, team=team, earlier=n,
                                     lag_games=lag_counts.get(team, 0), change=abs(now-prior),
                                     observed=game.model_week_source == "Observed source WEEK",
                                     delay=(stored-candidate).days))
    d = pd.DataFrame(rows)
    result = []
    for season, part in [*d.groupby("season"), ("pooled", d)]:
        for window, frame in [*part.groupby("window"), ("before_stored8", part[part.window != "stored8"])]:
            result.append(dict(season=season, window=window, first=frame.date.min().date(),
                               last=frame.date.max().date(), games=len(frame)//2, slots=len(frame),
                               observed_week_games=int(frame.observed.sum())//2,
                               offset_days=frame.delay.min() if season != "pooled" else None,
                               min_prior=frame.earlier.min(), median_prior=frame.earlier.median(),
                               max_prior=frame.earlier.max(), below10=int((frame.earlier < 10).sum()),
                               median_lag=frame.lag_games.median(), empty_lag=int((frame.lag_games == 0).sum()),
                               median_abs_srs_change=frame.change.median(),
                               changed=int((frame.change > 1e-9).sum())))
    return pd.DataFrame(result)
