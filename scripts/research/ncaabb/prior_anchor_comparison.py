"""A7 research. Compare the pinned main estimator with the November 1 prior fixture."""
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pandas as pd

MAIN = "edb663dbff9bcea5e622a70fb1c55ed3590050a2"
SOURCE = "3c1e3f3eb3ffc15e0a9669da0c530049dc9ab4a19a3e736ee0cab14366742053"
PACKAGE = "77d7637777806501e8bf47b62003e7d48864d85bf0a4cd63ee5e23287f2ac46a"
FIELDS = ["srs", "osrs", "def_allowance"]


def check(ok, message):
    if not ok:
        raise ValueError(message)


def inputs(archive, repo):
    fixture = repo/"tests/golden/fixtures/NCAABB_V4_20261101"
    manifest = (fixture/"MANIFEST.json").read_text()
    check(sha256(archive.read_bytes()).hexdigest() == PACKAGE and PACKAGE in manifest, "archive")
    with ZipFile(archive) as z:
        def member(path):
            data = z.read("GAMBLING_DAILY_FEATURE_SOURCE_REPRO_20261112/NCAABB/"+path)
            check(sha256(data).hexdigest() in manifest, path)
            return data
        master = member("basketball_audit/v4/NCAABB_DB_CLEAN_REBUILT_2021_2025.csv")
        schedule = member("nov01_v4_inputs/mbb_schedule_2026.csv")
        prior = member("nov01_v4_inputs/prior_2026_ratings.csv")
    check(prior == (fixture/"expected/prior_2026_ratings.csv").read_bytes(), "fixture")
    return [pd.read_csv(BytesIO(b), low_memory=False) for b in (master, schedule, prior)]


def average(g):
    return (g.away_score.sum()+g.home_score.sum())/(2*len(g))


def analyze(archive, estimator, repo=Path(".")):
    """Supply the reviewed gambling/features/ncaabb_current_srs.py at MAIN as estimator."""
    master, schedule, prior = inputs(archive, repo)
    old = master[master.d1_vs_d1]
    g24, g25 = (old[old.season == season] for season in (2024, 2025))
    initial = {}
    for side in ("away", "home"):
        for row in g25.itertuples():
            initial[getattr(row, side+"_id")] = tuple(getattr(row, side+"_prior_"+k) for k in FIELDS)
    anchor = estimator.solve_season(g25, initial, average(g24))
    games = estimator.d1_final_games(schedule)
    check(len(games) == 5752 and games.season.eq(2026).all(), "game cohort")
    golden = prior.set_index("team_id", verify_integrity=True).sort_index()
    check(len(golden) == 365 and golden.rating_season.eq(2026).all(), "team cohort")
    target = golden[FIELDS].to_numpy()
    live = estimator.season_end_ratings(schedule)
    check(set(live.ratings) == set(golden.index), "main coverage")
    check(np.max(abs(golden.league_baseline_per_team-live.baseline_per_team)) <= 1e-9, "reported mean")
    rows, arrays = [], {}
    for name, seed in (("reconstructed", anchor), ("zero", {})):
        for year, g in ((2025, g25), (2026, games)):
            ratings = estimator.solve_season(games, seed, average(g))
            check(set(ratings) == set(golden.index), "team coverage")
            vals = np.array([ratings[t] for t in golden.index])
            check(np.isfinite(vals).all() and np.isfinite(target).all(), "nonfinite")
            arrays[name, year] = vals
            for key, err in zip(FIELDS, (vals-target).T, strict=True):
                rows.append(dict(anchor=name, mean_year=year, solve_mean=average(g), field=key,
                                 teams=len(err), outside=int((abs(err)>1e-9).sum()),
                                 mae=abs(err).mean(), rmse=np.sqrt(np.mean(err**2)), maximum=abs(err).max()))
    actual = np.array([[getattr(live.ratings[t], k) for k in FIELDS] for t in golden.index])
    check(np.array_equal(arrays["zero", 2026], actual), "direct main call")
    a, b, c, d = arrays.values()
    check(np.max(abs(a-target)) <= 1e-9, "reconstruction")
    check(np.max(abs(d-c-b+a)) <= 1e-9, "additivity")
    check(np.array_equal(a[:, 0], b[:, 0]) and np.array_equal(c[:, 0], d[:, 0]), "SRS mean")
    return pd.DataFrame(rows), (len(g24), len(g25), len(schedule), len(games), games.date.min(), games.date.max())
