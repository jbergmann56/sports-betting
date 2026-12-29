"""Exploratory NHL V3 input sensitivity. Frozen 2023-24 comparison only."""
import csv
import io
import json
from datetime import date
from zipfile import ZipFile

import numpy as np
import pandas as pd
from scipy.special import logit
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from threadpoolctl import threadpool_limits

from v3_full_replay import BOOST, boosted
from v3_history_inputs import components
from v3_ml_validation_check import holm, paired
from v3_offset_replay import (MANIFEST, PINS, RAW, ROOT, SIMPLE, V3, V3_HASH, WALK, digest,
                              historical_features, implied, offset, verify_dates)

PROTOCOL = "981e91e59f9a5dc62779cd8ba00942facf7c9dce9338ada5ac1b945c13b4be8e"
MODELS = ("BaseStructural", "OffsetLinear", *BOOST)
VERSIONS = ("HIST", "S1", "S2", "S3", "S4")
VALIDATION = 2024
EXPOSURE = 2020020682


def protocol():
    path = ROOT.parents[1] / "decisions" / "2026-12-29-nhl-v3-training-protocol.md"
    if digest(path.read_bytes().replace(b"\r\n", b"\n")) != PROTOCOL:
        raise ValueError("Training protocol changed")


def prior_groups(schedule):
    games = [g for g in schedule if g["season"] == 2021 and g["game_type"] == "R"
             and g["game_state"] in {"OFF", "FINAL"}]
    teams = {g[s + "_team_abbr"] for g in games for s in ("away", "home")}
    groups = components(games, teams)
    assert len(games) == 868 and len(groups) == 4 and len(teams) == 31
    return {team: group for group in groups for team in group}


def intervention(m, version, groups):
    if version not in VERSIONS:
        raise ValueError(version)
    earlier = m.season_end < VALIDATION
    regular = m.game_type.eq("R")
    removed = set()
    copy = m.copy()
    if version == "S1":
        removed = {EXPOSURE}
    elif version in ("S2", "S3"):
        selected = earlier & regular
        if version == "S2":
            selected &= m.season_end.eq(2021)
        copy.loc[selected, "analysis_week"] = m.loc[selected, "season_week"]
    elif version == "S4":
        mask = earlier & regular & m.season_end.eq(2022) & m.analysis_week.between(1, 7)
        for g in m.loc[mask].itertuples():
            if (g.home_abbr in groups and g.away_abbr in groups
                    and groups[g.home_abbr] != groups[g.away_abbr]):
                removed.add(g.game_id)
    assert removed.issubset(set(m.loc[earlier, "game_id"]))
    switched = m.analysis_week.between(1, 7) != copy.analysis_week.between(1, 7)
    assert not (switched & ~earlier).any()
    return copy, removed, set(m.loc[switched, "game_id"])


def structural(predictors, years, labels, removed):
    """Rebuild out-of-season probabilities for downstream training after each intervention."""
    assert predictors.index.is_unique and predictors.index.equals(years.index)
    assert set(labels.index) == set(years[years < VALIDATION].index)
    result = pd.Series(index=years.index[years > 2020], dtype=float)
    sizes = []
    for year in range(2021, VALIDATION + 1):
        prior = predictors.loc[(years < year) & ~years.index.isin(removed), SIMPLE]
        test = predictors.loc[years == year, SIMPLE]
        assert prior.index.intersection(test.index).empty and years.loc[prior.index].max() < year
        sizes.append(len(prior))
        scaler = StandardScaler()
        model = LogisticRegression(C=.1, max_iter=2000)
        model.fit(scaler.fit_transform(prior), labels.loc[prior.index])
        result.loc[test.index] = model.predict_proba(scaler.transform(test))[:, 1]
    assert result.notna().all()
    return result, sizes


def forecast(z, labels, removed):
    train = z[(z.year < VALIDATION) & ~z.index.isin(removed)]
    test = z[z.year == VALIDATION]
    assert set(train.index).issubset(labels.index) and set(test.index).isdisjoint(labels.index)
    assert train.year.max() == 2023 and train.index.is_unique and test.index.is_unique
    p, _ = offset(train, labels.loc[train.index].to_numpy(), test)
    values = {"BaseStructural": test.base_home_probability.to_numpy(), "OffsetLinear": p,
              **boosted(train, test, labels)}
    return pd.DataFrame(values, index=test.index), len(train)


def prepare(folder, direct, package, controls=False):
    protocol()
    for filename in (MANIFEST, WALK):
        assert digest((folder / filename).read_bytes()) == PINS[filename]
    manifest = json.loads((folder / MANIFEST).read_text())
    with ZipFile(direct) as archive:
        raw = archive.read(V3)
    assert digest(raw) == manifest["master_sha256"] == V3_HASH
    data = pd.read_csv(io.BytesIO(raw), low_memory=False)
    m = data[data.season_end <= VALIDATION].sort_values(["date", "game_id"]).reset_index(drop=True)
    assert m.game_id.is_unique and len(m) == 5153
    verify_dates(m)
    with ZipFile(package) as archive:
        schedule = archive.read(RAW)
        assert digest(schedule) == manifest["raw_sha256"]
        groups = prior_groups(json.loads(schedule))
    inputs = m.drop(columns=["home_win", "home_goals", "away_goals", "home_goal_margin", "total_goals"])
    meta = m.set_index("game_id")
    cohort = meta[(meta.season_end == VALIDATION) & (meta.ml_eligible == 1)]
    ref = pd.read_csv(folder / WALK, usecols=["game_id", "date", "evaluation_status", "season_end",
                      "prediction_fit_through_season", "MarketAnchor_probability",
                      *[name + "_probability" for name in MODELS]])
    ref = ref[ref.season_end == VALIDATION].set_index("game_id", verify_integrity=True)
    assert set(ref.index) == set(cohort.index) and len(cohort) == 1398
    assert (ref.prediction_fit_through_season == 2023).all()
    assert (ref.evaluation_status == "Forward validation").all()
    assert ref.loc[cohort.index, "date"].equals(cohort.date)
    baseline, forecasts, logs = None, {}, []
    variants = VERSIONS
    if controls:
        slate = meta[meta.date.eq("2021-04-15")]
        assert len(slate) == 9 and (slate.ml_eligible == 1).all() and EXPOSURE in slate.index
        variants = ("HIST", *sorted(slate.index))
    for variant in variants:
        if controls and variant != "HIST":
            frame, removed, switches = inputs, {variant}, set()
        else:
            frame, removed, switches = intervention(inputs, variant, groups)
        assert (len(removed), len(switches)) == dict(HIST=(0, 0), S1=(1, 0), S2=(0, 339),
                                                      S3=(0, 370), S4=(225, 0)).get(variant, (1, 0))
        if variant in ("HIST", "S2", "S3"):
            warm, wx, x = historical_features(package, manifest, frame)
            if variant == "HIST":
                baseline = x.copy()
        else:
            x = baseline.copy()
        assert x.loc[cohort.index].equals(baseline.loc[cohort.index])
        assert set(x.index[(x != baseline).any(axis=1)]) == switches
        years = pd.concat([warm.season_end, meta.season_end])
        labels = pd.concat([warm.home_win, meta.loc[meta.season_end < VALIDATION, "home_win"]])
        base, sizes = structural(pd.concat([wx, x]), years, labels, removed)
        z = x[meta.ml_eligible == 1].copy()
        z["year"] = meta.season_end
        z["base_home_probability"] = base
        home = meta.loc[z.index, "ml_home"].map(implied)
        away = meta.loc[z.index, "ml_away"].map(implied)
        z["anchor"] = home / (home + away)
        z["market_disagreement"] = z.base_home_probability - z.anchor
        z["anchor_logit"] = logit(z.anchor)
        test_anchor = z.loc[cohort.index, "anchor"].to_numpy()
        current, paired_n = forecast(z, labels, removed)
        assert current.index.equals(cohort.index)
        assert sizes[-1] == 4953 - len(removed) and paired_n == 3749 - len(removed)
        if variant == "HIST":
            anchor = test_anchor
            for name, p in [("MarketAnchor", anchor), *current.items()]:
                error = np.abs(np.asarray(p) - ref.loc[cohort.index, name + "_probability"].to_numpy())
                if not np.all(error < 1e-8):
                    raise ValueError((name, "historical reproduction failed", np.max(error)))
        assert np.array_equal(test_anchor, anchor)
        assert np.isfinite(current.to_numpy()).all() and ((current > 0) & (current < 1)).all().all()
        forecasts[variant] = current
        logs.append(dict(version=variant, dropped=len(removed), switches=len(switches),
                         structural_counts=sizes, paired_training=paired_n,
                         input_change_sha256=digest(json.dumps(sorted(switches | removed)).encode()),
                         forecasts_sha256=digest(current.to_csv(float_format="%.10f", lineterminator="\n").encode())))
    return cohort, anchor, forecasts, logs

def score(y, p):
    assert len(p) == len(y) and np.all((p > 0) & (p < 1))
    return -np.where(y == 1, np.log(p), np.log1p(-p))


def comparisons(cohort, anchor, forecasts):
    assert cohort.index.is_unique and set(cohort.season_end) == {VALIDATION}
    assert all(group.index.equals(cohort.index) for group in forecasts.values())
    y = cohort.home_win.to_numpy()
    assert set(y) == {0, 1}
    dates = [date.fromisoformat(d) for d in cohort.date]
    start = min(dates).toordinal() - min(dates).weekday()
    weeks = [(d.toordinal() - start) // 7 for d in dates]
    blocks = [w // 2 for w in weeks]
    assert len(set(weeks)) == 38
    losses = {"MarketAnchor": score(y, anchor)}
    stats, contrasts = [], []
    for version, model, p in [("HIST", "MarketAnchor", anchor)] + [
            (v, name, frame[name].to_numpy()) for v, frame in forecasts.items() for name in MODELS]:
        loss = score(y, p)
        history = anchor if model == "MarketAnchor" else forecasts["HIST"][model].to_numpy()
        movement = 100 * np.abs(p - history)
        stats.append(dict(version=version, model=model, n=len(y), observed=float(y.mean()), mean_p=float(p.mean()),
                          bias_pp=float(100 * (p - y).mean()), brier=float(((p-y)**2).mean()),
                          log_loss=float(loss.mean()), mean_move_pp=float(movement.mean()),
                          max_move_pp=float(movement.max()), flips=int(((p >= .5) != (history >= .5)).sum())))
        if model == "MarketAnchor":
            continue
        if version == "HIST":
            losses[model] = loss
        for baseline in (["MarketAnchor"] if version == "HIST" else [model, "MarketAnchor"]):
            diff = loss - losses[baseline]
            record = dict(version=version, model=model, baseline=baseline, delta=float(diff.mean()))
            for label, keys in (("week", weeks), ("fortnight", blocks)):
                point, low, high, prob = paired(diff, keys)
                assert abs(point - record["delta"]) < 1e-12
                record.update({label + "_clusters": len(set(keys)), label + "_low": low, label + "_high": high,
                               label + "_p": prob})
            contrasts.append(record)
    assert len(contrasts) == 36
    for label in ("week", "fortnight"):
        adj = holm({i: r[label + "_p"] for i, r in enumerate(contrasts)})
        for i, r in enumerate(contrasts):
            r[label + "_holm"] = adj[i]
    return stats, contrasts


def analyze(folder, direct, package):
    with threadpool_limits(limits=1):
        cohort, anchor, predictions, provenance = prepare(folder, direct, package)
    stats, contrasts = comparisons(cohort, anchor, predictions)
    return dict(provenance=provenance, metrics=stats, comparisons=contrasts)


def same_date_controls(folder, direct, package):
    """Post hoc model stability diagnostic. Never score the validation outcomes here."""
    with threadpool_limits(limits=1):
        _, _, versions, logs = prepare(folder, direct, package, controls=True)
    original = versions["HIST"]
    result = []
    for record in logs[1:]:
        gid = record["version"]
        current = versions[gid]
        for model in MODELS:
            movement = 100 * np.abs(current[model] - original[model])
            result.append(dict(game_id=gid, model=model, flagged=int(gid == EXPOSURE),
                               mean_move_pp=float(movement.mean()), max_move_pp=float(movement.max()),
                               flips=int(((current[model] >= .5) != (original[model] >= .5)).sum()),
                               forecasts_sha256=record["forecasts_sha256"]))
    return result


def ledgers(folder, direct, package):
    """Produce canonical CSV text in memory for byte comparison with the committed files."""
    data = analyze(folder, direct, package)
    data["controls"] = same_date_controls(folder, direct, package)
    s1 = data["provenance"][1]["forecasts_sha256"]
    assert all(r["forecasts_sha256"] == s1 for r in data["controls"] if r["flagged"])
    for name, rows in data.items():
        stream = io.StringIO()
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({k: v if isinstance(v, (str, int, list)) else round(float(v), 12)
                             for k, v in row.items()})
        yield f"v3_training_sensitivity_{name}.csv", stream.getvalue()
