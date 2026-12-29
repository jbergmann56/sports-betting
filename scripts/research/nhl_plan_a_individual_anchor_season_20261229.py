"""Reproduce the locked retrospective NHL anchor recalibration protocol."""
from collections import Counter, defaultdict
from datetime import date, timedelta
from math import fsum
from pathlib import Path
from zipfile import ZipFile

import numpy as np
from scipy.optimize import brentq
from scipy.special import expit, logit

from nhl_plan_a_individual_historical_calibration_20261229 import (
    DIGESTS, PREDICTIONS, calibration_metrics, check, csv_rows, logloss,
    original_finals, unique_index, verified, week_test,
)
from nhl_plan_a_individual_anchor_replay_20261229 import (
    ANCHOR_FIELD, BASE, BASE_SHA, SCHEMA, base_record, targets,
)

GAME_LEDGER_SHA = "62cb4891bef695b15355da6ba5cd6d1eb697d682a79d5e5b1a041ae5f066e237"
PRIOR = "NHL-ANCHOR-PRIOR-v1"
UPDATE = "NHL-ANCHOR-UPDATE-v1"
COUNT = {2023:1400, 2024:1400, 2025:1398}
LAG = timedelta(days=7)
PRIOR_WEIGHT = 100


def verified_anchor_rows(paths):
    p = {k:Path(v) for k,v in paths.items()}
    verified(p["predictions_zip"].read_bytes(), DIGESTS["predictions_zip"])
    verified(p["official_zip"].read_bytes(), DIGESTS["official_zip"])
    with ZipFile(p["predictions_zip"]) as z:
        original = csv_rows(verified(z.read(PREDICTIONS),DIGESTS["predictions_csv"]))
        base = csv_rows(verified(z.read(BASE),BASE_SHA))
    base_by_id = unique_index(base,lambda r:r["game_id"])
    outcome = [r for r in original if r["track"].endswith("_outcome")]
    check(Counter((int(r["season_end"]), r["track"]) for r in outcome) ==
          {(year,market+"_outcome"):n for year,n in COUNT.items() for market in SCHEMA},
          "Unexpected archive cohort")
    published = csv_rows(verified(p["games_csv"].read_bytes(),GAME_LEDGER_SHA))
    saved = unique_index(published,lambda r:(r["game_id"],r["market"]))
    check(len(saved) == (COUNT[2024]+COUNT[2025])*3,"Published comparison count differs")
    ids = {r["game_id"] for r in outcome}
    official = original_finals(p["official_zip"],p["official_receipts"].read_bytes(),ids)
    rows = defaultdict(list)
    replay_max = projection_max = 0.0
    for r in outcome:
        gid, track = r["game_id"],r["track"]
        market = track.split("_")[0]
        year = int(r["season_end"])
        init = base_by_id[gid]
        day, start, a, h, ag, hg, phase, period = official[gid]
        check((r["date"],r["start_time_utc"],r["away_abbr"],r["home_abbr"])
              == (day,start,a,h),"Official forecast identity differs")
        check((int(r["away_goals"]),int(r["home_goals"]),r["game_type"])
              == (ag,hg,{2:"R",3:"P"}[phase]),"Original final or phase differs")
        label = "holdout_2025" if year == 2025 else "development"
        check(r["validation_role"] == label and init["validation_role"] == label,
              "Archive classification differs")
        check(r["champion_schema"] == SCHEMA[market][0] and r["champion_schema_selected_in"] == "2023",
              "Schema identity differs")
        fields = ("base_fit_through_season","prediction_fit_through_season",
                  "base_calibration_through_season")
        check(all(int(r[k]) == year-1 for k in fields), "Original forecast fit extends into target season")
        check(day == r["feature_cutoff_exclusive"] == init["feature_cutoff_exclusive"],
              "Exclusive date cutoff differs")
        for k in ("away_history_through","home_history_through"):
            check(r[k] == init[k] and (not r[k] or r[k] < day),"Original team history differs")
        y = targets(ag,hg)[market]
        line = {"ML":"","PL":"-1.5","OU":"6.5"}[market]
        check(r["line"] == line and float(r["push_probability"]) == 0 and int(r["target"]) == y,
              "Wrong contract or settlement target")
        base_y, _, reconstructed = base_record(init,market)
        check(y == base_y, "Pseudo history outcome differs")
        anchor = float(r["Anchor_probability"])
        check(0 < anchor < 1,"Anchor probability is not interior")
        replay_max = max(replay_max,abs(anchor-reconstructed),abs(float(r[ANCHOR_FIELD[market]])-reconstructed))
        check(replay_max < 1e-8,"Original anchor cannot be reproduced")
        league_date = date.fromisoformat(day)
        week = (league_date-timedelta(days=league_date.weekday())).isoformat()
        if year > 2023:
            q = saved.pop((gid,market))
            check((q["date"],q["week"],q["year"],q["schema"],q["fit_through"],q["observed"])
                  == (day,week,str(year),SCHEMA[market][0],str(year-1),str(y)),
                  "Published ledger does not match the archive")
            projection_max = max(projection_max,abs(float(q["anchor"])-anchor))
        rows[(year,market)].append({"game_id":gid,"date":league_date,"week":week,"y":y,
                                    "logit":float(logit(anchor)),"original":anchor,"phase":phase})
    check(not saved and projection_max < 1e-10,"Published archive has additional or changed rows")
    return rows, {"original_anchor_error":replay_max,"published_ledger_error":projection_max,
                  "verified_games":len(ids),"unpriced_anchor_contracts":len(outcome)}


def offsets(prior_rows, target_rows):
    prior_x = np.array([r["logit"] for r in prior_rows])
    prior_y = np.array([r["y"] for r in prior_rows])
    prior_n = len(prior_rows)
    def prior_score(a):
        return float(np.sum(prior_y-expit(prior_x+a)))
    prior = brentq(prior_score,-100,100)
    check(abs(prior_score(prior)) < 1e-8,"Prior fit did not converge")
    dated = defaultdict(list)
    for r in target_rows:
        dated[r["date"]].append(r)
    days = sorted(dated)
    result, adjusted = {}, []
    for day in days:
        cutoff = day-LAG
        included = [r for before in days if before <= cutoff for r in dated[before]]
        xs = np.array([r["logit"] for r in included])
        ys = np.array([r["y"] for r in included])
        def update_score(a):
            return PRIOR_WEIGHT/prior_n*prior_score(a) + float(np.sum(ys-expit(xs+a)))
        a = brentq(update_score,-100,100)
        check(abs(update_score(a)) < 1e-8,"Rolling correction did not converge")
        if not included:
            check(abs(prior-a) < 1e-12,"Opening correction differs before current results")
        last = max((r["date"] for r in included),default=None)
        check(last is None or last <= cutoff < day,"Same-season data is too recent")
        result[day.isoformat()] = {"prior_intercept":prior,"update_intercept":a,
                                   "latest_eligible_current_date":last.isoformat() if last else None,
                                   "current_games":len(included),"prior_games":prior_n,
                                   "prior_total_weight":PRIOR_WEIGHT}
        for row in dated[day]:
            p = float(expit(row["logit"]+prior))
            u = float(expit(row["logit"]+a))
            check(0 < p < 1 and 0 < u < 1,"Recalibrated probability is not interior")
            adjusted.append({**row,PRIOR:p,UPDATE:u})
    return adjusted,result


def compare(rows):
    model_keys = ("original",PRIOR,UPDATE)
    y = [r["y"] for r in rows]
    observed = fsum(y)/len(y)
    metrics = {key:calibration_metrics([r[key] for r in rows],y) for key in model_keys}
    for v in metrics.values():
        v["forecast_minus_observed"] = v["mean"]-observed
    return observed,metrics


def analyze(paths):
    rows, validation = verified_anchor_rows(paths)
    results, forecasts = {}, {}
    contrasts = ((PRIOR,"original"),(UPDATE,"original"),(UPDATE,PRIOR))
    for year in (2024,2025):
        for family in ("ML","PL","OU"):
            keyed = f"{year}|{family}"
            fitted, dates = offsets(rows[(year-1,family)],rows[(year,family)])
            # Flip every still ineligible outcome at one middle-date cutoff and re-estimate.
            probe_day = list(dates)[len(dates)//2]
            probe_cutoff = date.fromisoformat(probe_day)-LAG
            hostile = [{**r,"y":1-r["y"]} if r["date"] > probe_cutoff else r
                       for r in rows[(year,family)] if r["date"] <= date.fromisoformat(probe_day)]
            _, edited = offsets(rows[(year-1,family)],hostile)
            check(edited[probe_day] == dates[probe_day],"Late outcomes affect the current fit")
            check(len(fitted) == COUNT[year],"Recalibration changed the cohort")
            observed, metrics = compare(fitted)
            part = {}
            for first, second in contrasts:
                values = [logloss(r[first],r["y"])-logloss(r[second],r["y"]) for r in fitted]
                part[f"{first}|{second}"] = {"difference":fsum(values)/len(values),
                                            "test":week_test(fitted,values) if year == 2025 else None}
            adjust = [q["update_intercept"] for q in dates.values()]
            results[keyed] = {"games":len(fitted),"weeks":len({r["week"] for r in fitted}),
                              "dates":len(dates),"observed":observed,"metrics":metrics,
                              "contrasts":part,"start":next(iter(dates)),"last":next(reversed(dates)),
                              "phase_counts":dict(Counter(r["phase"] for r in fitted)),
                              "prior_intercept":dates[next(iter(dates))]["prior_intercept"],
                              "update_intercept_range":[min(adjust),max(adjust)],
                              "opening_dates_no_current_games":sum(not r["current_games"] for r in dates.values()),
                              "max_current_games":max(r["current_games"] for r in dates.values()),
                              "invariance_checked_on":probe_day}
            forecasts[keyed] = {"dates":dates,"rows":[{"game_id":r["game_id"],"date":r["date"].isoformat(),
                "week":r["week"],"y":r["y"],"original":r["original"],PRIOR:r[PRIOR],UPDATE:r[UPDATE]}
                for r in fitted]}
    ranked = sorted((v["test"]["p"] if v["test"]["p"] is not None else 1.0,k,label)
                    for k,p in results.items() for label,v in p["contrasts"].items() if v["test"])
    likelihood = 0.0
    for rank,(p,k,label) in enumerate(ranked):
        likelihood = max(likelihood,min(1.0,(len(ranked)-rank)*p))
        results[k]["contrasts"][label]["test"]["holm_p"] = likelihood
    return {"summary":results,"diagnostics":validation,"forecasts":forecasts}

