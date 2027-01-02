"""A9/A11 paired structural totals, separate from HGB prediction and calibration."""
import hashlib
import io
import json
from pathlib import Path
import zipfile

import numpy as np
import pandas as pd
from scipy.sparse import bmat, csc_matrix, diags
from scipy.sparse.linalg import spsolve

from legacy_models.ncaabb_v4.ncaabb_models import rating_input, verified
from scripts.research.ncaabb.week8_margin import COHORT, boundaries, check, summarize


def solve(history, baseline):
    """Coupled offense and allowance system, archived weight five."""
    teams = pd.Index(sorted(set(history.away_id) | set(history.home_id)))
    sides = []
    for side, opponent in [("away", "home"), ("home", "away")]:
        sides.append(pd.DataFrame(dict(team=history[side+"_id"], other=history[opponent+"_id"],
                                       scored=history[side+"_score"], allowed=history[opponent+"_score"],
                                       offense=history[side+"_prior_osrs"],
                                       allowance=history[side+"_prior_def_allowance"])))
    pairs = pd.concat(sides, ignore_index=True)
    check(not pairs.isna().any().any(), "missing solver input")
    by_team = pairs.groupby("team")
    check(by_team[["offense", "allowance"]].nunique().eq(1).all().all(), "inconsistent prior")
    n = len(teams)
    graph = csc_matrix((np.ones(len(pairs)), (teams.get_indexer(pairs.team),
                                              teams.get_indexer(pairs.other))), shape=(n, n))
    count = by_team.size().loc[teams].to_numpy()
    diag = diags(count+5.)
    rhs = [by_team[score].sum().loc[teams].to_numpy()-baseline*count +
           5*by_team[prior].first().loc[teams].to_numpy()
           for score, prior in [("scored", "offense"), ("allowed", "allowance")]]
    solution = spsolve(bmat([[diag, graph], [graph.T, diag]], format="csc"), np.concatenate(rhs))
    return pd.DataFrame(dict(osrs=solution[:n], def_allowance=solution[n:]), index=teams)


def inputs(package, repo=Path(".")):
    fixture = repo / "tests/golden/fixtures/NCAABB_V4_20261101"
    pins = json.loads((fixture / "MANIFEST.json").read_text())
    check(hashlib.sha256(package.read_bytes()).hexdigest() == pins["external_package"]["sha256"], "zip")
    common = "season away_id home_id away_score home_score neutral_site".split()
    with zipfile.ZipFile(package) as z:
        for pin in pins["external_inputs"]:
            raw = z.read(package.stem+"/"+pin["package_path"])
            check(hashlib.sha256(raw).hexdigest() == pin["sha256"], "member")
            if pin["package_path"].endswith("REBUILT_2021_2025.csv"):
                cols = ("game_id game_date d1_vs_d1 model_week model_early_season prior_scoring_baseline_per_team "
                        "total_off_feature actual_total total_time_status total_snapshot_utc start_time_utc "
                        "total_line total_bookmaker total_price_complete rating_asof_date rating_max_result_date "
                        "pregame_no_future_results").split()
                for side in ("away", "home"):
                    cols += [side+"_"+k for k in ("prior_osrs", "prior_def_allowance", "osrs_pregame",
                                                  "def_allowance_pregame", "osrs_model_input")]
                master = pd.read_csv(io.BytesIO(raw), usecols=common+cols, low_memory=False,
                                     dtype={"game_id": str}, parse_dates=["game_date", "rating_asof_date",
                                                                          "rating_max_result_date"])
            else:
                cols = "id date away_conference_id home_conference_id status_type_name".split()
                sched = pd.read_csv(io.BytesIO(raw), usecols=common+cols, low_memory=False)
    master = master[master.d1_vs_d1]
    check(len(master) == 26627 and master.game_id.is_unique, "master")
    bases = master.groupby("season").actual_total.mean()/2
    prior = solve(master[master.season.eq(2025)], bases[2024])
    d = sched[sched.status_type_name.eq("STATUS_FINAL") & sched.away_conference_id.notna() &
              sched.home_conference_id.notna()].drop_duplicates("id").copy()
    check(len(d) == 5752 and d.season.eq(2026).all(), "schedule")
    d["game_date"] = pd.to_datetime(d.date, utc=True).dt.tz_convert("America/Chicago").dt.tz_localize(None).dt.normalize()
    for side in ("away", "home"):
        for k in prior:
            d[side+"_prior_"+k] = d[side+"_id"].map(prior[k]).fillna(0.)
    frames = []
    for year, games in [*master[master.season.ge(2022)].groupby("season"), (2026, d)]:
        start, end = boundaries(games.game_date.min())
        x = games[games.game_date.between(start, end, inclusive="left")].copy()
        base = bases[year-1]
        if year != 2026:
            check(x.model_early_season.all() and x.model_week.lt(8).all() and
                  x.pregame_no_future_results.all() and x.rating_asof_date.eq(x.game_date).all()
                  and x.rating_max_result_date.lt(x.game_date).all(), "timing")
            check(np.allclose(base, x.prior_scoring_baseline_per_team, rtol=0, atol=1e-9), "base")
            for side in ("away", "home"):
                check(np.allclose(rating_input(x, side, "osrs"), x[side+"_osrs_model_input"],
                                  rtol=0, atol=1e-9), "routing")
            lead = (pd.to_datetime(x.start_time_utc, format="mixed", utc=True) -
                    pd.to_datetime(x.total_snapshot_utc, format="mixed", utc=True)).dt.total_seconds()
            x["market"] = x.total_line.where(verified(x, "Total") & lead.gt(0))
            x["lead"] = lead.where(x.market.notna())
        x["prior"] = 2*base + x.away_prior_osrs + x.home_prior_osrs
        x["day50_56"] = x.game_date < start+pd.Timedelta(days=7)
        for day, block in x.groupby("game_date"):
            history = games[games.game_date.lt(day)]
            ratings = solve(history, base)
            for side in ("away", "home"):
                for k in ratings:
                    values = block[side+"_id"].map(ratings[k]).fillna(block[side+"_prior_"+k])
                    if year != 2026:
                        saved = block[side+"_"+k+"_pregame"]
                        check(np.allclose(values, saved, atol=1e-9, rtol=0), "stored rating")
                        x.loc[block.index, side+"_err_"+k] = (values-saved).abs()
                    if k == "osrs":
                        x.loc[block.index, side+"_now"] = values
        x["current"] = 2*base+x.away_now+x.home_now
        x["actual"] = x.away_score+x.home_score
        check(np.isfinite(x[["actual", "prior", "current"]]).all().all(), "paired data")
        if year != 2026:
            check(x.actual.eq(x.actual_total).all() and
                  np.allclose(x.current, x.total_off_feature, rtol=0, atol=1e-9), "feature")
        frames.append(x)
    hist, later = pd.concat(frames[:-1]), frames[-1]
    for rows, pin in [([f"{r.season},{r.game_date.date()},{r.game_id}" for r in hist.itertuples()], COHORT),
                      ([f"{r.game_date.date()},{r.id}" for r in later.itertuples()],
                       "57f8871cd3957058f76825acbf2a1da509d7549ec6316f887137b19b2dd5af9c")]:
        check(hashlib.sha256(("\n".join(sorted(rows))+"\n").encode()).hexdigest() == pin, "cohort")
    final = solve(d, bases[2025])
    gold = pd.read_csv(fixture / "expected/prior_2026_ratings.csv")
    check(len(final) == len(gold) == 365, "fixture size")
    for k in final:
        check(np.allclose(gold.team_id.map(final[k]), gold[k], rtol=0, atol=1e-9), "final check")
    return hist, later


def comparisons(hist, later):
    rng = np.random.default_rng(27052025)
    groups = [("historical", hist), ("replication", later)]
    for year, g in hist.groupby("season"):
        groups += [(str(year), g), ("omit_"+str(year), hist[hist.season.ne(year)])]
    for label, data in [("historical", hist), ("replication", later)]:
        groups += [(label+"_days50_56", data[data.day50_56]), (label+"_later", data[~data.day50_56])]
    matched = hist[hist.market.notna()]
    pairs = [(name, g, "prior", "current") for name, g in groups]
    benchmarks = [("matched", matched)]
    benchmarks.extend((f"matched_{y}", s) for y, s in matched.groupby("season"))
    benchmarks.append(("matched_prices", matched[matched.total_price_complete]))
    for name, g in benchmarks:
        pairs += [(name, g, "prior", "current"), (name, g, "market", "prior"), (name, g, "market", "current")]
    rows = []
    for name, g, ref, test in pairs:
        data = pd.DataFrame(dict(game_date=g.game_date, neutral_site=g.neutral_site,
                                 margin=g.actual, prior=g[ref], current=g[test]))
        stats = summarize(data, name, rng)
        row = dict(reference=ref, comparison=test)
        row.update({k.replace("prior_", "reference_").replace("current_", "comparison_"): v
                    for k, v in stats.items()})
        rows.append(row)
    return pd.DataFrame(rows)
