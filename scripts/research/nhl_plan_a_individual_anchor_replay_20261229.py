"""Replay original unpriced NHL anchors and fixed historical comparisons."""
from collections import Counter, defaultdict
from datetime import date, timedelta
import json
from math import fsum
from pathlib import Path
from zipfile import ZipFile

import numpy as np
from scipy.special import ndtr

from nhl_plan_a_individual_historical_calibration_20261229 import (
    DIGESTS, PREDICTIONS, calibration_metrics, check, csv_rows, logloss,
    original_finals, unique_index, verified, week_test,
)

BASE = "outputs/nhl_segments_2025/NHL_BASE_OOS_PSEUDO_HISTORY_2021_2025.csv"
BASE_SHA = "efbe22cf54d97d5c88ae32f216ab5df22988371716290c650eb4f64d9b22289b"
SEASON_ROWS = {2021: 952, 2022: 1401, 2023: 1400, 2024: 1400, 2025: 1398}
SCHEMA = {"ML": ("1", ("phase", "rating_direction", "strength_gap_band")),
          "PL": ("0", ("phase", "forecast_gap_band")),
          "OU": ("0", ("phase", "forecast_gap_band"))}
RATE_FIELD = {"ML": "prior_home_rate", "PL": "prior_home_minus1_5_rate",
              "OU": "prior_over6_5_rate"}
ANCHOR_FIELD = {"ML": "base_home_probability", "PL": "base_home_minus1_5",
                "OU": "base_over6_5"}


def targets(away, home):
    return {"ML": int(home > away), "PL": int(home - away >= 2),
            "OU": int(away + home >= 7)}


def probability_mass(mean, sd, support):
    top = ndtr((support + .5 - mean) / sd)
    bottom = ndtr((support - .5 - mean) / sd)
    mass = np.maximum(top - bottom, 1e-15)
    return mass / mass.sum()


def base_model(row, market):
    p_home = float(row["base_home_probability"])
    if market == "ML":
        return p_home
    if market == "PL":
        support = np.array([x for x in range(-30, 31) if x])
        mass = probability_mass(float(row["margin_forecast"]), float(row["margin_sd"]), support)
        return float(p_home * mass[support >= 2].sum() / mass[support > 0].sum())
    support = np.arange(41)
    mass = probability_mass(float(row["total_forecast"]), float(row["total_sd"]), support)
    return float(mass[support >= 7].sum())


def base_record(row, market):
    year = int(row["season_end"])
    checks = ["away_history_through", "home_history_through"]
    check(all(not row[k] or row[k] < row["date"] for k in checks), "Team history overlaps forecast date")
    check(row["base_fit_through_season"] == str(year - 1), "Base fit crosses forecast season")
    if year >= 2022:
        check(row["base_calibration_through_season"] == str(year - 1),
              "Base calibration crosses forecast season")
    away, home = int(row["away_goals"]), int(row["home_goals"])
    y = targets(away, home)[market]
    week = int(row["analysis_week"] or row["season_week"])
    phase = "Playoffs" if row["game_type"] == "P" or week > 90 else (
        "Weeks 1-7" if week <= 7 else "Week 8+ regular")
    strength = float(row["strength_diff"])
    rating = "Home weaker" if strength < -.25 else "Home stronger" if strength > .25 else "Near equal"
    strength_band = "<0.5" if abs(strength) < .5 else "0.5-<1" if abs(strength) < 1 else ">=1"
    gap = (float(row["margin_forecast"]) - 1.5 if market == "PL" else
           float(row["total_forecast"]) - 6.5)
    gap_band = ("<-1" if gap < -1 else "-1 to <-0.5" if gap < -.5 else
                "-0.5 to <0.5" if gap < .5 else "0.5 to <1" if gap < 1 else ">=1")
    group = (phase, rating, strength_band) if market == "ML" else (phase, gap_band)
    anchor = base_model(row, market)
    check(0 < anchor < 1, "Invalid base probability")
    return y, group, anchor


def residual_levels(training):
    residuals = defaultdict(list)
    for y, group, p in training:
        for width in range(len(group) + 1):
            residuals[group[:width]].append(y-p)
    shifts = {}
    for key in sorted(residuals, key=len):
        residual = residuals[key]
        prior = shifts[key[:-1]][0] if key else 0.0
        shifts[key] = ((fsum(residual) + 100 * prior)/(len(residual)+100), len(residual))
    return shifts


def winner_adjusted(anchor, groups, shifts):
    for width in range(len(groups), 0, -1):
        group = groups[:width]
        if group in shifts and shifts[group][1] >= 50:
            return min(.99, max(.01, anchor + shifts[group][0]))
    return min(.99, max(.01, anchor + shifts[()][0]))


def analyze(paths):
    p = {k: Path(v) for k,v in paths.items()}
    verified(p["predictions_zip"].read_bytes(), DIGESTS["predictions_zip"])
    verified(p["official_zip"].read_bytes(), DIGESTS["official_zip"])
    with ZipFile(p["predictions_zip"]) as z:
        base = csv_rows(verified(z.read(BASE), BASE_SHA))
        predictions = csv_rows(verified(z.read(PREDICTIONS), DIGESTS["predictions_csv"]))
    by_id = unique_index(base,lambda r:r["game_id"])
    check(Counter(int(r["season_end"]) for r in base) == SEASON_ROWS,"Base season coverage changed")
    post = [r for r in predictions if r["track"].endswith("_outcome")
            and int(r["season_end"]) in (2024, 2025)]
    check(len(post) == (1400+1398)*3,"Archived outcome cohort size changed")
    by_key = unique_index(post,lambda r:(r["game_id"],r["track"]))
    ids = {r["game_id"] for r in base if int(r["season_end"]) >= 2023}
    finals = original_finals(p["official_zip"], p["official_receipts"].read_bytes(),ids)
    rates = defaultdict(list)
    for gid, game in finals.items():
        day, start, away_team, home_team, away, home, phase, period = game
        r = by_id[gid]
        check((r["date"],r["start_time_utc"],r["away_abbr"],r["home_abbr"])
              == (day,start,away_team,home_team), "Official base identity differs")
        check((int(r["away_goals"]),int(r["home_goals"])) == (away,home),
              "Official archived base result differs")
        check(r["game_type"] == {2:"R",3:"P"}[phase], "Official phase differs")
        rates[int(r["season_end"])].append(targets(away,home))
    rates = {year:{k:fsum(v[k] for v in vals)/len(vals) for k in SCHEMA}
             for year,vals in rates.items()}
    output = {}
    for market,(schema,fields) in SCHEMA.items():
        records = {gid: base_record(r,market) for gid,r in by_id.items()}
        for year in (2024,2025):
            training = [records[gid] for gid,r in by_id.items() if int(r["season_end"]) < year]
            shifts = residual_levels(training)
            rows = []
            errors = defaultdict(float)
            for gid,r in by_id.items():
                if int(r["season_end"]) != year:
                    continue
                saved = by_key[gid,market+"_outcome"]
                y, groups, anchor = records[gid]
                rate = rates[year-1][market]
                corrected = winner_adjusted(anchor,groups,shifts)
                check(saved["champion_schema"] == schema and saved["champion_schema_selected_in"] == "2023",
                      "Selected schema changed")
                check(tuple(saved[k] for k in fields) == groups, "Training key differs")
                check(saved["validation_role"] == ("holdout_2025" if year == 2025 else "development"),
                      "Historical label differs")
                for k in ("prediction_fit_through_season","base_fit_through_season",
                          "base_calibration_through_season"):
                    check(int(saved[k]) == year-1,"Fit extends into evaluation period")
                day, start, away, home, ag, hg, phase, period = finals[gid]
                check((saved["date"],saved["start_time_utc"],saved["away_abbr"],saved["home_abbr"])
                      == (day,start,away,home), "Official prediction identity differs")
                check((int(saved["away_goals"]),int(saved["home_goals"])) == (ag,hg)
                      and saved["game_type"] == {2:"R",3:"P"}[phase], "Prediction official final differs")
                check(saved["feature_cutoff_exclusive"] == day and
                      all(saved[k] == r[k] for k in ("away_history_through","home_history_through")),
                      "Original feature chronology differs")
                check(int(saved["target"]) == y and float(saved["push_probability"]) == 0,
                      "Target or push mismatch")
                check(saved["line"] == {"ML":"","PL":"-1.5","OU":"6.5"}[market], "Original line differs")
                for name, computed in {
                    "Anchor_probability": anchor, ANCHOR_FIELD[market]: anchor,
                    "RateBenchmark_probability": rate, RATE_FIELD[market]: rate,
                    "SegmentChampion_probability": corrected,
                    "SegmentSchema"+schema+"_probability": corrected,
                }.items():
                    errors[name] = max(errors[name], abs(float(saved[name])-computed))
                check(max(errors.values()) < 1e-8, "Original outcome probability did not reproduce")
                probs = {k:float(saved[col+"_probability"]) for k,col in (
                    ("structural","SegmentChampion"),("anchor","Anchor"),("rate","RateBenchmark"))}
                check(all(0 < q < 1 for q in probs.values()),"Invalid native probability")
                match_date = date.fromisoformat(day)
                rows.append({"game_id":gid,"week":(match_date-timedelta(days=match_date.weekday())).isoformat(),
                             "observed":y,**probs})
            n = len(rows)
            check(n == SEASON_ROWS[year],"Evaluated case count differs")
            y = [r["observed"] for r in rows]
            models = {k:calibration_metrics([r[k] for r in rows], y) for k in ("structural","anchor","rate")}
            observed = fsum(y)/n
            for v in models.values():
                v["forecast_minus_observed"] = v["mean"]-observed
            comparisons = {}
            for ref in ("anchor","rate"):
                diffs = [logloss(r["structural"],r["observed"])-logloss(r[ref],r["observed"]) for r in rows]
                comparisons[ref] = {"delta_log":fsum(diffs)/n,
                                    "delta_brier":models["structural"]["brier"]-models[ref]["brier"],
                                    "test":week_test(rows,diffs) if year == 2025 else None}
            output[f"{year}|{market}"] = {"rows":n,"unique_weeks":len({r["week"] for r in rows}),
                                         "observed":observed,"models":models,"replay_errors":errors,
                                         "contrasts":comparisons,"training_games":len(training)}
    ranked = sorted((v["test"]["p"] if v["test"]["p"] is not None else 1.0,k,ref)
                    for k,row in output.items() for ref,v in row["contrasts"].items() if v["test"])
    running = 0.0
    for i,(p,k,ref) in enumerate(ranked):
        running = max(running, min(1., (len(ranked)-i)*p))
        output[k]["contrasts"][ref]["test"]["holm_p"] = running
    return {"results":output,"official_previous_season_rates":rates,
            "verified_unique_official_games":len(finals)}

