"""NHL V3 predeclared strength weighting and independent quote-clock audit."""
import csv
import io
import json
from datetime import datetime, timedelta, timezone
from zipfile import ZipFile

import numpy as np
import pandas as pd
from scipy.special import logit
from threadpoolctl import threadpool_limits

from league_srs_clock import end_report, ledger, pinned_rows
from v3_ml_validation_check import holm, paired
from v3_offset_replay import (MANIFEST, PINS, ROOT, V3, V3_HASH, WALK, digest, historical_features,
                              implied, offset, verify_dates)
from v3_training_sensitivity import score, structural

PROTOCOL = "f3370401ad836c96cb236e4e7764159516e8a1cb0e9ece8c2559ea7289fb280c"
CLOCK = "48ec025d74b04e8448101036f4e288bcf56ea53eb6c98ae21ec808c35453247b"
MODELS = ("BaseStructural", "OffsetLinear")


def protocol():
    path = ROOT.parents[1] / "decisions/2026-12-29-nhl-v3-strength-protocol.md"
    for p, expected in ((path, PROTOCOL), (ROOT / "league_srs_clock.csv", CLOCK)):
        if digest(p.read_bytes().replace(b"\r\n", b"\n")) != expected:
            raise ValueError("Changed study input: " + p.name)


def before_quote(end_minute, cutoff):
    return end_minute + timedelta(minutes=1) <= cutoff


def influence(game, history, pending):
    """Trace dependence of the home-away rating gap without loading any goals."""
    assert set(pending) <= {g["game_id"] for g in history}
    if not pending:
        return [], 0.
    def teams(g):
        return g["home_abbr"], g["away_abbr"]
    affected = set(teams(game))
    while True:
        expanded = affected | {t for g in history if affected.intersection(teams(g)) for t in teams(g)}
        if expanded == affected:
            break
        affected = expanded
    relevant = [g for g in history if affected.intersection(teams(g))]
    ids = [g["game_id"] for g in relevant if g["game_id"] in pending]
    if not ids:
        return [], 0.
    # Each game's home-minus-away score enters the normal equations with
    # coefficient +1 at home and -1 away. Centering cancels in the contrast.
    lookup = {team: i for i, team in enumerate(sorted(affected))}
    def vector(g):
        h, a = teams(g)
        row = np.zeros(len(affected))
        row[lookup[h]], row[lookup[a]] = 1., -1.
        return row
    design = np.array([vector(g) for g in relevant])
    direction = np.linalg.solve(design.T @ design + 5*np.eye(len(affected)), vector(game))
    effects = [abs(vector(g) @ direction) for g in relevant if g["game_id"] in pending]
    return sorted(ids), max(effects)


def clocks(direct, reports):
    protocol()
    boards = [r for r in ledger("league_srs_clock") if r["regime"] == "previous_season"]
    assert len(boards) == len({r["game_id"] for r in boards}) == 42
    # Only dates, teams and game identifiers can enter this audit. No prices or results.
    fields = ("game_id", "date", "start_time_utc", "season_end", "home_abbr", "away_abbr")
    games = {r["game_id"]: {k: r[k] for k in fields}
             for r in pinned_rows(direct, V3, V3_HASH) if r["game_type"] == "R"}
    evidence, results = {}, []
    for b in boards:
        game = games[b["game_id"]]
        cutoff = datetime.strptime(b["capture_utc"], "%Y%m%d%H%M%S").replace(tzinfo=timezone.utc)
        assert game["date"] == b["date"] and cutoff < datetime.fromisoformat(game["start_time_utc"])
        previous = [r for r in games.values() if r["season_end"] == game["season_end"]
                    and r["date"] < game["date"]]
        pending, checked = [], []
        for r in previous:
            if datetime.fromisoformat(r["start_time_utc"]) < cutoff - timedelta(hours=24):
                continue
            key = r["game_id"]
            if key not in evidence:
                evidence[key] = end_report(reports, r)
            checked.append(key)
            if not before_quote(datetime.fromisoformat(evidence[key]["end_minute_utc"]), cutoff):
                pending.append(key)
        # R49 is positive after opening day. A full preceding slate is needed for either path.
        linked, effect = influence(game, previous, pending)
        results.append(dict(game_id=b["game_id"], date=b["date"], capture_utc=b["capture_utc"],
                            role=b["role"], population=b["population"], matches=b["matches"],
                            team_clock_pass=int(b["team_clock_pass"]), prior_games=len(previous),
                            checked=" ".join(sorted(checked)), pending=" ".join(sorted(pending)),
                            linked_pending=" ".join(linked), max_r5_coefficient=effect,
                            league_pass=int(not pending), both_pass=int(not pending and b["team_clock_pass"] == "1")))
    return results, [evidence[k] for k in sorted(evidence)]


def weighting(games, x, version):
    assert games.index.is_unique and games.index.equals(x.index)
    dates = pd.to_datetime(games.date)
    days = (dates - dates.groupby(games.season_end).transform("min")).dt.days
    assert games.game_type.isin(["P", "R"]).all() and days.ge(0).all()
    if version == "HIST":
        weight = 1. - x.early
    elif version == "R5":
        weight = pd.Series(1., index=x.index)
    elif version == "R49":
        weight = (days / 49).clip(0, 1).where(games.game_type.eq("R"), 1.)
    else:
        raise ValueError(version)
    out = x.copy()
    for side in ("home", "away"):
        prior = games[side + "_prior_season_srs"].fillna(0)
        current = games[side + "_pregame_srs"]
        assert np.isfinite(current).all() and np.isfinite(prior).all()
        out[side + "_strength"] = prior * (1-weight) + current * weight
    out["strength_diff"] = out.home_strength - out.away_strength
    if version == "HIST":
        np.testing.assert_allclose(out, x, rtol=0, atol=1e-10)
    return out, weight


def forecasts(folder, direct, package):
    protocol()
    for name in (WALK, MANIFEST):
        assert digest((folder / name).read_bytes()) == PINS[name]
    manifest = json.loads((folder / MANIFEST).read_text())
    with ZipFile(direct) as archive:
        raw = archive.read(V3)
    assert digest(raw) == V3_HASH == manifest["master_sha256"]
    source = pd.read_csv(io.BytesIO(raw), low_memory=False)
    m = source[source.season_end <= 2024].sort_values(["date", "game_id"]).reset_index(drop=True)
    assert m.game_id.is_unique and len(m) == 5153
    verify_dates(m)
    assert (m.feature_cutoff_exclusive == m.date).all()
    inputs = m.drop(columns=["home_win", "away_goals", "home_goals", "home_goal_margin", "total_goals"])
    warm, wx, x = historical_features(package, manifest, inputs)
    meta = m.set_index("game_id")
    cols = ["season_end", "date", "game_type", "home_prior_season_srs", "away_prior_season_srs",
            "home_pregame_srs", "away_pregame_srs"]
    games = pd.concat([warm[cols], meta[cols]])
    original = pd.concat([wx, x])
    assert len(games) == 6353
    labels = pd.concat([warm.home_win, meta.loc[meta.season_end < 2024, "home_win"]])
    selected = meta[meta.ml_eligible == 1]
    home, away = (selected["ml_" + side].map(implied) for side in ("home", "away"))
    anchor = home / (home + away)
    test = selected[selected.season_end == 2024]
    assert len(test) == 1398 and test.index.is_unique
    ref = pd.read_csv(folder / WALK, usecols=["game_id", "season_end", "evaluation_status", "date",
                      "prediction_fit_through_season", "MarketAnchor_probability",
                      *[model + "_probability" for model in MODELS]])
    ref = ref[ref.season_end == 2024].set_index("game_id", verify_integrity=True)
    assert set(ref.index) == set(test.index)
    ref = ref.loc[test.index]
    assert ref.date.equals(test.date) and ref.prediction_fit_through_season.eq(2023).all()
    assert ref.evaluation_status.eq("Forward validation").all()
    market = anchor.loc[test.index].to_numpy()
    np.testing.assert_allclose(market, ref.MarketAnchor_probability, rtol=0, atol=1e-8)
    versions, log, diagnostic = {}, [], {}
    for version in ("HIST", "R5", "R49"):
        adjusted, weights = weighting(games, original, version)
        base, sizes = structural(adjusted, games.season_end, labels, set())
        assert sizes == [1200, 2152, 3553, 4953]
        z = adjusted.loc[selected.index].copy()
        z["base_home_probability"] = base
        z["anchor_logit"] = logit(anchor)
        z["market_disagreement"] = base - anchor
        train = z.loc[selected.season_end < 2024]
        assert len(train) == 3749 and train.index.intersection(test.index).empty
        p, _ = offset(train, labels.loc[train.index].to_numpy(), z.loc[test.index])
        pred = pd.DataFrame(dict(BaseStructural=base.loc[test.index], OffsetLinear=p), index=test.index)
        assert np.isfinite(pred.values).all() and ((pred > 0) & (pred < 1)).all().all()
        if version == "HIST":
            for model in MODELS:
                np.testing.assert_allclose(pred[model], ref[model + "_probability"], rtol=0, atol=1e-8)
        else:
            # Post hoc: isolate the change at prediction time. No selected games change.
            # Reuse every HIST training input, including earlier structural predictions.
            hybrid = original.copy()
            hybrid.loc[test.index] = adjusted.loc[test.index]
            current_base, _ = structural(hybrid, games.season_end, labels, set())
            current = z.loc[test.index].copy()
            current["base_home_probability"] = current_base.loc[test.index]
            current["market_disagreement"] = current_base.loc[test.index] - anchor.loc[test.index]
            current_p, _ = offset(hist_train, labels.loc[hist_train.index].to_numpy(), current)
            diagnostic[version] = pd.DataFrame(dict(BaseStructural=current_base.loc[test.index],
                                                    OffsetLinear=current_p), index=test.index)
            later = test.index[x.loc[test.index, "early"] == 0]
            np.testing.assert_allclose(diagnostic[version].loc[later], versions["HIST"].loc[later],
                                       rtol=0, atol=1e-12)
        if version == "HIST":
            hist_train = train.copy()
        versions[version] = pred
        pin = digest(pred.to_csv(float_format="%.10f", lineterminator="\n").encode())
        for season in range(2020, 2025):
            idx = games.index[games.season_end == season]
            change = abs(adjusted.loc[idx, "strength_diff"] - original.loc[idx, "strength_diff"])
            w = weights.loc[idx]
            log.append(dict(version=version, season=season, games=len(idx), prior_only=(w == 0).sum(),
                            intermediate=((w > 0) & (w < 1)).sum(), current_regularized=(w == 1).sum(),
                            changed=(change > 1e-8).sum(), mean_change=change.mean(), max_change=change.max(),
                            validation_sha256=pin))
    return test, market, versions, log, diagnostic


def compare(test, market, versions):
    assert test.index.is_unique and set(test.season_end) == {2024}
    assert all(frame.index.equals(test.index) for frame in versions.values())
    early = (test.game_type.eq("R") & test.analysis_week.between(1, 7)).to_numpy()
    assert len(early) == 1398 and early.sum() == 326
    metrics, contrasts = [], []
    for window, keep in (("season", np.ones(len(test), dtype=bool)), ("early", early)):
        y = test.home_win.to_numpy()[keep]
        assert set(y) == {0, 1}
        weeks = (pd.to_datetime(test.date[keep]).map(datetime.toordinal).to_numpy() - 1) // 7
        weeks -= weeks.min()
        losses = {}
        for version, model, values in [("HIST", "MarketAnchor", market)] + [
                (v, m, pred[m].to_numpy()) for v, pred in versions.items() for m in MODELS]:
            p = values[keep]
            original = p if version == "HIST" else versions["HIST"][model].to_numpy()[keep]
            loss = score(y, p)
            common = dict(window=window, version=version, model=model, games=len(y))
            metrics.append(dict(**common, mean_p=p.mean(), observed=y.mean(), bias_pp=100*(p-y).mean(),
                                brier=np.mean((p-y)**2), log_loss=loss.mean(),
                                movement_pp=100*np.mean(abs(p-original))))
            if version == "HIST":
                losses[model] = loss
                continue
            for reference in (model, "MarketAnchor"):
                diff = loss - losses[reference]
                row = dict(**common, baseline=reference, delta=diff.mean())
                for name, blocks in (("week", weeks), ("fortnight", weeks//2)):
                    _, low, high, prob = paired(diff, blocks)
                    row.update({name + "_count": len(set(blocks)), name + "_low": low,
                                name + "_high": high, name + "_p": prob})
                contrasts.append(row)
    assert len(contrasts) == 16
    for key in ("week", "fortnight"):
        ps = holm({i: r[key + "_p"] for i, r in enumerate(contrasts)})
        for i, r in enumerate(contrasts):
            r[key + "_holm"] = ps[i]
    return metrics, contrasts


def decompose(test, versions, diagnostic):
    """Sequential log loss decomposition. Descriptive only, no new selection tests."""
    rows = []
    early = (test.game_type.eq("R") & test.analysis_week.between(1, 7))
    for version, modified in diagnostic.items():
        for model in MODELS:
            for label, keep in (("early", early), ("remaining", ~early)):
                y = test.loc[keep, "home_win"].to_numpy()
                base, substituted, refit = [score(y, frame.loc[keep, model].to_numpy())
                                            for frame in (versions["HIST"], modified, versions[version])]
                rows.append(dict(version=version, model=model, window=label, games=len(y),
                                 input_delta=(substituted-base).mean(), refit_delta=(refit-substituted).mean(),
                                 total_delta=(refit-base).mean(), contribution=(refit-base).sum()/len(test)))
    return rows


def ledgers(folder, direct, package, reports):
    with threadpool_limits(limits=1):
        test, market, versions, provenance, diagnostic = forecasts(folder, direct, package)
        metrics, comparisons = compare(test, market, versions)
    timing, sources = clocks(direct, reports)
    tables = dict(provenance=provenance, metrics=metrics, comparisons=comparisons,
                  timing=timing, reports=sources, decomposition=decompose(test, versions, diagnostic))
    for name, rows in tables.items():
        f = io.StringIO()
        writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({k: round(float(v), 12) if isinstance(v, (float, np.floating)) else v
                             for k, v in row.items()})
        yield "v3_strength_" + name + ".csv", f.getvalue()
