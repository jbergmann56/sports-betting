"""Frozen research candidates. Run from repo root as python -m scripts.research.bowl_candidates."""

import argparse
import json
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import minimize
from scipy.special import expit

from gambling.betsheets.ncaafb.bowl_inputs import save, sides, stamp
from gambling.betsheets.ncaafb.bowls import ARCHIVE, ARCHIVE_SHA, sha, verified_members

from .bowl_history import SEASONS, read

FBS = {"1", "12", "15", "151", "17", "18", "37", "4", "5", "8", "9"}
VERSION = "NCAAFB_BOWLS_SRS_PFPA_20261218_R1"
HOLDOUT = 2023


def schedule(root, year):
    games, actual, played = [], {}, set()
    for week in [*range(1, 16), "post"]:
        for e in sorted(read(root, year, week), key=lambda g: (g["date"], g["id"])):
            a, h = sides(e)
            if not all(t["team"].get("conferenceId") in FBS for t in (a, h)):
                continue
            status = e["status"]["type"]
            if status["name"] != "STATUS_FINAL" or not status["completed"]:
                continue
            aid, hid = ("t" + t["team"]["id"] for t in (a, h))
            neutral = e["competitions"][0]["neutralSite"]
            if type(neutral) is not bool:
                raise ValueError("Neutral status missing")
            post = week == "post"
            ap, hp = int(a["score"]), int(h["score"])
            if post:
                # No later playoff rounds in the standardization set or in evaluation.
                repeat = bool(played.intersection((aid, hid)))
                played.update((aid, hid))
                if repeat:
                    continue
                actual[e["id"]] = (ap, hp)
            elif e["week"]["number"] != week:
                raise ValueError("Unexpected regular week")
            games.append(
                dict(
                    game_id=e["id"],
                    season=year,
                    week=16 if post else week,
                    season_type="regular",
                    actual_phase="postseason" if post else "regular",
                    start_date=e["date"],
                    completed=not post,
                    neutral_site=neutral,
                    away_division="fbs",
                    home_division="fbs",
                    a=aid,
                    h=hid,
                    away_points=None if post else ap,
                    home_points=None if post else hp,
                )
            )
    return pd.DataFrame(games), actual


def features(frame, actual, out, compute):
    regular, target = frame[frame.completed], frame[~frame.completed]
    first = min(stamp(x) for x in target.start_date)
    last = max(stamp(x) for x in regular.start_date)
    if (first - last).total_seconds() < 24 * 3600:
        raise ValueError("Insufficient result lag")
    cutoff = last + (first - last) / 2
    year = int(frame.season.iloc[0])
    path = out / f"schedule_{year}.csv"
    frame.to_csv(path, index=False)
    # Observed after the season. Only prior outcomes enter the frozen W16 computation.
    computed, _ = compute(
        path, 16, cutoff.isoformat(), datetime.now(timezone.utc).isoformat(), retrospective=True
    )
    index = {str(r.game_id): r for r in computed[computed.week == 16].itertuples()}
    teams = sorted(set(regular.a) | set(regular.h))
    ix = {t: i for i, t in enumerate(teams)}
    design = np.zeros((len(regular) + 1, len(ix)))
    y = np.zeros(len(design))
    for i, r in enumerate(regular.itertuples()):
        design[i, ix[r.a]], design[i, ix[r.h]] = 1, -1
        y[i] = r.away_points - r.home_points + (0 if r.neutral_site else 2.5)
    design[-1] = 1
    ratings = np.linalg.lstsq(design, y, rcond=None)[0]
    for g in target.itertuples():
        a, h = actual[g.game_id]
        f = index[g.game_id]
        yield dict(
            year=year,
            id=g.game_id,
            start=g.start_date,
            cutoff=cutoff.isoformat(),
            srs=ratings[ix[g.a]] - ratings[ix[g.h]] - (0 if g.neutral_site else 2.5),
            slope=f.slope_diff,
            z=f.z,
            pfpa=f.pfpa,
            total=a + h,
            margin=a - h,
        )


def fit(train):
    if train.year.max() >= HOLDOUT or train.empty:
        raise ValueError("Held-out season in fitting")
    x = train[["srs", "slope"]].to_numpy()
    target = (train.margin > 0).astype(float).to_numpy()

    def objective(b):
        return np.logaddexp(0.0, x @ b).sum() - target @ (x @ b) + 0.5 * b @ b

    logistic = minimize(objective, np.zeros(2), method="BFGS", tol=1e-5)
    if not logistic.success:
        raise ValueError(logistic.message)
    return dict(
        version=VERSION,
        production="NO",
        years=sorted(map(int, train.year.unique())),
        rows=len(train),
        margin=np.linalg.lstsq(x, train.margin, rcond=None)[0].tolist(),
        win=logistic.x.tolist(),
        total=np.linalg.lstsq(np.column_stack((np.ones(len(x)), train.pfpa)), train.total, rcond=None)[
            0
        ].tolist(),
        constant_win=float(target.mean()),
        constant_total=float(train.total.mean()),
    )


def evaluate(rows, params):
    if rows.year.min() < HOLDOUT or set(rows.year) & set(params["years"]):
        raise ValueError("Not an independent season split")
    d = rows.copy()
    x = d[["srs", "slope"]].to_numpy()
    d["pred_margin"] = x @ params["margin"]
    d["pred_win"] = expit(x @ params["win"])
    d["pred_total"] = params["total"][0] + params["total"][1] * d.pfpa
    d["win"] = (d.margin > 0).astype(int)
    for name, base, new in [
        ("margin", d.srs, d.pred_margin),
        ("total", d.pfpa, d.pred_total),
        ("win", params["constant_win"], d.pred_win),
    ]:
        for label, prediction in [("baseline", base), ("candidate", new)]:
            err = abs(d[name] - prediction)
            d[name + "_" + label] = err**2 if name == "win" else err
    return d


def summarize(d):
    errors = [k for k in d if k.endswith(("_baseline", "_candidate"))]

    def metrics(frame):
        return dict(
            n=len(frame),
            mean_p=frame.pred_win.mean(),
            win_rate=frame.win.mean(),
            **frame[errors].mean().to_dict(),
        )

    by_year = {str(year): metrics(g) for year, g in d.groupby("year")}
    thresholds = {}
    for threshold in (0.0, 0.75, 1.0, 1.243, 1.75):
        subset = d[abs(d.z) >= threshold]
        thresholds[str(threshold)] = dict(
            n=len(subset),
            positive_residual=int(((subset.margin - subset.srs) * np.sign(subset.z) > 0).sum()),
        )
    return dict(
        holdout=metrics(d),
        seasons=by_year,
        threshold_diagnostics=thresholds,
        scope="OUTCOME_ONLY_RETROSPECTIVE_NO_HISTORICAL_BOVADA_PRICES",
    )


def run(root, out):
    out.mkdir(parents=True, exist_ok=False)
    with tempfile.TemporaryDirectory() as tmp:
        for name, content in verified_members(ARCHIVE).items():
            if name.startswith("src/"):
                dest = Path(tmp) / name
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_bytes(content)
        sys.path.insert(0, str(Path(tmp) / "src"))
        from sports_platform.models.cfb_features import compute

        def population(years):
            return pd.DataFrame(
                row for y in years for row in features(*schedule(root, y), out, compute)
            )

        train = population(y for y in SEASONS if y < HOLDOUT)
        train.to_csv(out / "training.csv", index=False)
        save(out / "parameters.json", fit(train))
        model = (out / "parameters.json").read_bytes()
        test = population(y for y in SEASONS if y >= HOLDOUT)
        predictions = evaluate(test, json.loads(model))
        predictions.to_csv(out / "holdout.csv", index=False)
    result = summarize(predictions)
    result.update(
        training_rows=len(train),
        model_sha256=sha(model),
        archive_sha256=ARCHIVE_SHA,
        finished=datetime.now(timezone.utc).isoformat(),
        script_sha256=sha(Path(__file__).read_bytes()),
        sources={
            p.name: sha(p.read_bytes())
            for p in sorted(root.glob("*.receipt"))
            if int(p.name[:4]) in SEASONS
        },
        files={p.name: sha(p.read_bytes()) for p in sorted(out.iterdir())},
    )
    save(out / "research_receipt.json", result)
    print(result["holdout"], result["threshold_diagnostics"], result["model_sha256"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    run(args.root, args.out)
