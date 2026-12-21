"""Offline reconstruction checks on the pinned NFL training archive. No live scoring."""
from contextlib import closing
from hashlib import sha256
from pathlib import Path
import io
import json
import sqlite3
import zipfile

import numpy as np
import pandas as pd

from scripts.research.nfl_phase6 import ARCHIVE, ID, require
from scripts.research.nfl_phase6_champion import champion
from scripts.research.nfl_phase6_overlap import COEFFICIENTS

CALIBRATION = "ae07d6a896b595a0815d8b23882dbf527af690b6d5402751ac5ff2131c0e275b"
CONFIG = "eba7e74904c17f0695f31afdc8965bf4d7de90b81f74e68def87332a46c05506"
MARKETS = {"Spread": "relative_positive__underdog", "Moneyline": "relative_positive__dog_large",
           "Total": None}


def ranking(history, year):
    """Use only completed inner seasons. Recheck the stored ranking, not the raw returns."""
    eligible = history[history.season < year]
    scores = []
    for name, group in eligible.groupby("rule"):
        require(sorted(group.season) == list(range(2019, year)), "inner seasons")
        if all(group[k].sum() > 0 for k in ("profit", "growth", "growth_delta")):
            scores.append((group.growth.sum() / group.games.sum(), name))
    return [name for _, name in sorted(scores, reverse=True)[:3]]


def design(data, market):
    """Canonical home outcomes. The two selected contexts each permit at most one side."""
    require(market in ("Moneyline", "Spread"), "no selected model")
    require(data.feature_cutoff_week.lt(data.week).all() and data.week.between(8, 18).all()
            and data.season.between(2018, 2025).all(), "training boundary")
    require(not data.duplicated(["game_id", "sign"]).any() and data.sign.isin([-1, 1]).all(),
            "invalid side identity")
    home, away = (data[data.sign == sign].set_index("game_id").sort_index() for sign in (1, -1))
    require(home.index.equals(away.index) and home.canonical_y.equals(away.canonical_y)
            and home.canonical_anchor.equals(away.canonical_anchor), "unmatched sides")
    active = data.line > 0 if market == "Spread" else data.odds >= 400
    dogs = data[active].set_index("game_id")
    require(dogs.index.is_unique, "multiple underdogs")
    valid = home[home.canonical_y.notna()]
    p = valid.canonical_anchor.to_numpy()
    require(valid.canonical_y.isin([0, 1]).all() and ((0 < p) & (p < 1)).all(), "binary sample")
    context = dogs.sign.reindex(valid.index, fill_value=0)
    slope = dogs[dogs.rel > 0].sign.reindex(valid.index, fill_value=0)
    return np.column_stack([np.ones(len(valid)), context, slope]), np.log(p / (1-p)), valid.canonical_y.to_numpy()


def check_fit(x, offset, y, frozen):
    """Solve the regularized offset score equations by Newton iteration instead of archived BFGS."""
    require(frozen["train_n"] == len(y), "training count")
    penalty = 4 * np.eye(x.shape[1])
    beta = np.zeros(x.shape[1])
    for _ in range(40):
        p = 1 / (1 + np.exp(-offset - x @ beta))
        gradient = x.T @ (p - y) + penalty @ beta
        hessian = x.T @ (x * (p * (1-p))[:, None]) + penalty
        if np.max(np.abs(gradient)) < 1e-9:
            break
        beta -= np.linalg.solve(hessian, gradient)
    else:
        raise ValueError("no convergence")
    errors = {}
    for label, actual in (("beta", beta), ("covariance", np.linalg.inv(hessian))):
        target = np.asarray(frozen[label])
        require(target.shape == actual.shape, "parameter dimensions")
        error = float(np.max(np.abs(actual - target)))
        require(error <= 1e-6, f"{label} mismatch {error}")
        errors[label] = error
    return errors


def review(data):
    uri = (Path(data).resolve() / "gambling.sqlite").as_uri() + "?mode=ro"
    with closing(sqlite3.connect(uri, uri=True)) as db:
        db.execute("BEGIN")
        for role, kind, expected in [("CHALLENGER", "COEFFICIENTS", COEFFICIENTS), ("CHAMPION", "CONFIG", CONFIG)]:
            rows = db.execute("SELECT sha256 FROM model_release_artifacts WHERE release_id=? AND artifact_role=?",
                              (ID[role], kind)).fetchall()
            require(rows == [(expected,)], "registry artifact")
        require(db.execute("SELECT 1 FROM model_release_artifacts WHERE release_id=? AND artifact_role='CODE' "
                           "AND sha256=?", (ID["CHAMPION"], CALIBRATION)).fetchone(), "calibration source")
        raw = b"".join(row[0] for row in db.execute(
            "SELECT data FROM md_source_file_chunks WHERE sha256=? ORDER BY chunk_no", (ARCHIVE,)))
    require(sha256(raw).hexdigest() == ARCHIVE, "archive drift")
    prefix = "results/primary2018__reconstructed__"
    hashes = {}
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        def read(name):
            content = z.read("nfl_week8_full_slope/" + name)
            hashes[name] = sha256(content).hexdigest()
            return content

        read("src/production_calibration.py")
        require(hashes["src/production_calibration.py"] == CALIBRATION, "calibration source drift")
        config = json.loads(read("data/champion_config_preserved.json"))
        frozen = json.loads(read(prefix + "frozen_models.json"))
        require(hashes["data/champion_config_preserved.json"] == CONFIG and
                hashes[prefix + "frozen_models.json"] == COEFFICIENTS, "release mismatch")
        sides = pd.read_csv(io.BytesIO(read("data/reconstructed_sides.csv")))
        early = pd.read_csv(io.BytesIO(read("data/champion_early_context.csv")))
        schedule = pd.read_csv(io.BytesIO(read("data/nflverse_games.csv")), low_memory=False)
        history = pd.read_csv(io.BytesIO(read(prefix + "inner_selection_history.csv")))
        folds = json.loads(read(prefix + "fold_selection.json"))
    sample = sides[sides.season >= 2018]
    require(len(folds) == 15 and sample.game_id.nunique() == 1273 and len(sample) == 1273 * 6,
            "archive population")
    require(set(history.season) == set(range(2019, 2026)) and len(history) == 539, "inner history")
    results = {}
    for market, rule in MARKETS.items():
        block = history[history.market == market]
        for year in range(2021, 2026):
            fold, = [f for f in folds if f["market"] == market and f["year"] == year]
            require(fold["train_start"] == 2018 and fold["train_max"] == year - 1 and
                    fold["selected_rules"] == ranking(block, year), "fold mismatch")
        record = frozen[market]
        selected = ranking(block, 2026)
        require(record["through_season"] == 2025 and record["scope"] == "primary2018"
                and record["lineage"] == "reconstructed" and selected == record["selected_rules"]
                and selected == ([rule] if rule else []), "release selection")
        results[market] = dict(selected=selected)
        if rule:
            x, offset, y = design(sample[sample.market == market], market)
            model = record["models"][rule]
            errors = {name: check_fit(matrix, offset, y, model[name]) for name, matrix in
                      [("slope", x), ("structural", x[:, :2]), ("global_market", x[:, :2] * [1, 0])]}
            results[market].update(decisive=len(y), max_errors=errors)
    return dict(champion=champion(config, early, schedule, sides), inputs=hashes, archive=ARCHIVE, markets=results, config_as_of=config["as_of"],
                prospective_admission=False, authority_change=False)
