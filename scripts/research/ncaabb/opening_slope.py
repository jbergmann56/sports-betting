"""Retrospective opening-window sensitivity to absent SRS endpoints."""
import hashlib
import io
import json
import zipfile

import numpy as np
import pandas as pd

from .historical_slope_replay import _dated_srs


def opening(package, manifest, year=2025):
    """Compare first 42 calendar days to exact-lag, prior-filled estimates."""
    pins = json.loads(manifest.read_text())
    if hashlib.sha256(package.read_bytes()).hexdigest() != pins["external_package"]["sha256"]:
        raise ValueError("Package mismatch")
    with zipfile.ZipFile(package) as archive:
        source = next(s for s in pins["external_inputs"]
                      if s["package_path"].endswith("REBUILT_2021_2025.csv"))
        raw = archive.read(package.stem + "/" + source["package_path"])
        if hashlib.sha256(raw).hexdigest() != source["sha256"]:
            raise ValueError("Master mismatch")
    fields = ["season", "game_id", "game_date", "d1_vs_d1", "slope_reference_date"]
    for side in ("away", "home"):
        fields.extend(side + "_" + k for k in
                      ("id", "score", "prior_srs", "srs_pregame", "srs_slope_28d"))
    df = pd.read_csv(io.BytesIO(raw), usecols=fields,
                     parse_dates=["game_date", "slope_reference_date"])
    season = df[df.d1_vs_d1 & df.season.eq(year)]
    start = season.game_date.min()
    cohort = season[season.game_date < start + pd.Timedelta(days=42)]
    if cohort.empty or not cohort.game_id.is_unique:
        raise ValueError("Invalid cohort")
    dates = set(cohort.game_date)
    lag = pd.Timedelta(days=28)
    endpoints = dates | {d - lag for d in dates if d - lag >= start}
    graph = {d: _dated_srs(cohort[cohort.game_date < d]) if d > start else {}
             for d in endpoints}
    rows = []
    for g in cohort.itertuples():
        d = g.game_date
        ref = d - lag
        eligible = ref >= start
        ref_ok = (g.slope_reference_date == ref if eligible
                  else pd.isna(g.slope_reference_date))
        for side in ("away", "home"):
            team = getattr(g, side + "_id")
            prior = getattr(g, side + "_prior_srs")
            now = graph[d].get(team, prior)
            saved = getattr(g, side + "_srs_slope_28d")
            group = ("early" if not eligible else
                     "rated" if team in graph[ref] else "prior")
            change = now - graph[ref].get(team, prior) if eligible else np.nan
            current_error = abs(now - getattr(g, side + "_srs_pregame"))
            rows.append((d, team, group, ref_ok, team not in graph[d], current_error,
                         saved, change, abs(saved - change), abs(saved - now)))
    return pd.DataFrame(rows, columns=["date", "team", "group", "ref_ok", "debut",
                                       "current_error", "saved", "change", "error",
                                       "zero_lag_error"])


def verify_windows(package, manifest):
    """Check archived windows and the zero-lag-rating comparison at 1e-9."""
    counts = {}
    for year in range(2021, 2026):
        rows = opening(package, manifest, year)
        active = rows.group.ne("early")
        fallback = rows.group.eq("prior")
        if not (rows.ref_ok.all() and rows.saved.notna().equals(active)
                and rows.change.notna().equals(active)
                and rows.current_error.le(1e-9).all()
                and rows.loc[active, "error"].le(1e-9).all()):
            raise ValueError(f"Opening replay mismatch in {year}")
        counts[year] = (len(rows) // 2, int((~active).sum()), int(fallback.sum()),
                        int(rows.group.eq("rated").sum()),
                        int(rows.loc[fallback, "zero_lag_error"].le(1e-9).sum()))
    if tuple(map(sum, zip(*counts.values()))) != (8375, 12432, 670, 3648, 8):
        raise ValueError("Opening sample or baseline changed")
    return counts
