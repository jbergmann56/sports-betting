"""Later-season replication of the unadjusted SRS point-margin comparison."""
import hashlib
import io
import json
from pathlib import Path
import zipfile

import numpy as np
import pandas as pd

from scripts.research.ncaabb.week8_margin import _dated_srs, boundaries, check, summarize


def replication(package, repo=Path(".")):
    fixture = repo / "tests/golden/fixtures/NCAABB_V4_20261101"
    pins = json.loads((fixture / "MANIFEST.json").read_text())
    check(hashlib.sha256(package.read_bytes()).hexdigest() == pins["external_package"]["sha256"], "zip")
    with zipfile.ZipFile(package) as z:
        for pin in pins["external_inputs"]:
            data = z.read(package.stem+"/"+pin["package_path"])
            check(hashlib.sha256(data).hexdigest() == pin["sha256"], "member")
            if pin["package_path"].endswith("REBUILT_2021_2025.csv"):
                cols = "season d1_vs_d1 away_id home_id away_score home_score away_prior_srs home_prior_srs"
                master = pd.read_csv(io.BytesIO(data), usecols=cols.split(), low_memory=False)
            elif pin["package_path"].endswith("mbb_schedule_2026.csv"):
                cols = ("id season date neutral_site status_type_name away_conference_id home_conference_id "
                        "away_id home_id away_score home_score")
                schedule = pd.read_csv(io.BytesIO(data), usecols=cols.split(), low_memory=False)
    base = master[master.season.eq(2025) & master.d1_vs_d1]
    check(len(base) == 5764, "prior season")
    prior = _dated_srs(base)
    season = schedule[schedule.status_type_name.eq("STATUS_FINAL") &
                      schedule.away_conference_id.notna() & schedule.home_conference_id.notna()]
    d = season.drop_duplicates("id").copy()
    check(len(d) == 5752 and d.season.eq(2026).all(), "2026 season")
    d["game_date"] = pd.to_datetime(d.date, utc=True).dt.tz_convert("America/Chicago").dt.tz_localize(None).dt.normalize()
    check(d[["game_date", "away_id", "home_id", "away_score", "home_score"]].notna().all().all(), "fields")
    start, end = boundaries(d.game_date.min())
    for side in ("away", "home"):
        d[side+"_prior_srs"] = d[side+"_id"].map(prior).fillna(0.0)
    x = d[d.game_date.between(start, end, inclusive="left")].copy()
    keys = sorted(f"{r.game_date.date()},{r.id}" for r in x.itertuples())
    check(hashlib.sha256(("\n".join(keys)+"\n").encode()).hexdigest() ==
          "57f8871cd3957058f76825acbf2a1da509d7549ec6316f887137b19b2dd5af9c", "membership")
    x["prior"] = x.away_prior_srs-x.home_prior_srs
    for day, block in x.groupby("game_date"):
        h = d[d.game_date < day]
        ratings = _dated_srs(h)
        for side in ("away", "home"):
            x.loc[block.index, side+"_now"] = block[side+"_id"].map(ratings).fillna(block[side+"_prior_srs"])
    x["current"] = x.away_now-x.home_now
    x["margin"] = x.away_score-x.home_score
    check(np.isfinite(x[["prior", "current", "margin"]]).all().all(), "nonfinite")
    # Separate end-of-season solver check after all pregame predictions are fixed.
    final = _dated_srs(d)
    gold = pd.read_csv(fixture / "expected/prior_2026_ratings.csv")
    check(len(final) == len(gold) == 365 and
          np.allclose(gold.team_id.map(final), gold.srs, rtol=0, atol=1e-9), "end-of-season check")
    x["fallback"] = ~x.away_id.isin(prior) | ~x.home_id.isin(prior)
    return x


def compare_2026(x):
    rng = np.random.default_rng(27052025)
    rows = []
    for key, g in [("2026", x), ("nonneutral", x[~x.neutral_site]), ("neutral", x[x.neutral_site]),
                   ("both_prior", x[~x.fallback])]:
        row = summarize(g, key, rng)
        row["fallback_games"] = int(g.fallback.sum())
        if len(g) <= 2:
            row = {k: v for k, v in row.items() if not k.endswith(("_low", "_high", "_min", "_max"))}
        rows.append(row)
    return pd.DataFrame(rows)
