"""Compare exact-calendar and last-played pregame SRS after day 42."""
import bisect
import hashlib
import io
import json
import zipfile

import pandas as pd

from .historical_slope_replay import _dated_srs


def late_sides(package, manifest):
    """Yield one comparison per D1 team appearance, retaining all nulls."""
    pins = json.loads(manifest.read_text())
    if hashlib.sha256(package.read_bytes()).hexdigest() != pins["external_package"]["sha256"]:
        raise ValueError("Package mismatch")
    with zipfile.ZipFile(package) as archive:
        for source in pins["external_inputs"]:
            raw = archive.read(package.stem + "/" + source["package_path"])
            if hashlib.sha256(raw).hexdigest() != source["sha256"]:
                raise ValueError("Input mismatch")
            if source["package_path"].endswith("REBUILT_2021_2025.csv"):
                master = raw
    fields = ["season", "game_id", "game_date", "d1_vs_d1", "slope_reference_date", "model_early_season"]
    for side in ("away", "home"):
        fields.extend(side + "_" + k for k in
                      ("id", "score", "prior_srs", "srs_pregame", "srs_slope_28d"))
    df = pd.read_csv(io.BytesIO(master), usecols=fields,
                     parse_dates=["game_date", "slope_reference_date"])
    for year in range(2021, 2026):
        season = df[df.d1_vs_d1 & df.season.eq(year)]
        if season.empty or not season.game_id.is_unique or season.game_date.isna().any():
            raise ValueError("Invalid season")
        dates = sorted(set(season.game_date))
        targets = season[season.game_date >= dates[0] + pd.Timedelta(days=42)]
        lag = pd.Timedelta(days=28)
        endpoints = set(dates) | {d - lag for d in targets.game_date}
        graphs = {d: _dated_srs(season[season.game_date < d]) if d > dates[0] else {}
                  for d in endpoints}
        for g in targets.itertuples():
            ref = g.game_date - lag
            last = dates[bisect.bisect_right(dates, ref) - 1]
            for side in ("away", "home"):
                team = getattr(g, side + "_id")
                prior = getattr(g, side + "_prior_srs")
                now = graphs[g.game_date].get(team, prior)
                saved = getattr(g, side + "_srs_slope_28d")
                yield dict(game=g.game_id, side=side, early=g.model_early_season, saved=saved,
                           calendar=now - graphs[ref].get(team, prior),
                           played=now - graphs[last].get(team, prior), year=year, date=g.game_date, gap=(ref - last).days,
                           exact_ref=g.slope_reference_date == ref,
                           last_ref=g.slope_reference_date == last,
                           prior_used=team not in graphs[ref],
                           current=abs(now - getattr(g, side + "_srs_pregame")),
                           exact=abs(now - graphs[ref].get(team, prior) - saved),
                           last=abs(now - graphs[last].get(team, prior) - saved))


def compare(package, manifest):
    """Verify both sides and compare masked slope gaps using the frozen feature table."""
    from legacy_models.ncaabb_v4.ncaabb_models import feature_table

    a = pd.DataFrame(late_sides(package, manifest))
    if (len(a) != 36504 or not a.last_ref.all() or not a.current.le(1e-9).all()
            or not a["last"].le(1e-9).all() or a.exact.le(1e-9).sum() != 35801
            or a.gap.value_counts().to_dict() != {0: 35800, 1: 614, 2: 90}):
        raise ValueError("Late-season replay changed")
    sides = a.set_index(["year", "game", "side"]).unstack("side")
    games = sides["date"].copy()
    games = games.rename(columns={"away": "date"}).drop(columns="home")
    games["gap"] = sides["gap"]["away"]
    for col in ["saved", "calendar", "played"]:
        frame = sides[col].add_suffix("_srs_slope_28d")
        frame["model_early_season"] = sides["early"]["away"]
        games[col] = feature_table(frame, "Total", projection=True)["slope_gap"]
    if (not games.saved.isna().equals(games.played.isna())
            or not (games.saved - games.played).abs().dropna().le(1e-9).all()):
        raise ValueError("Masked feature mismatch")
    games["delta"] = (games.saved - games.calendar).abs()
    games["changed"] = games.delta.gt(1e-9)
    return a, games
