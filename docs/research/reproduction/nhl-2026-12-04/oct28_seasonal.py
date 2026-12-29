"""Reproduce frozen October 28 seasonal probabilities without executing serialized code."""
import json
import math
import re
import struct
from datetime import date, datetime
from statistics import mean

from october_cohort import (COUNT, DAY0, V15, digest, freeze, grade, official,
                            proper, read_csv, render)

HISTORY = "NHL_OCT28_HISTORY_20261229T083502Z"
PIN = "850ee8688d72eccf2cbdab8ba9f71621326175aa4c9135107a24ca9e2d9b3d8b"
DAY = "2026-10-28"
FEATURES = ("raw10_env", "scoring_accel", "home_match_env", "away_match_env",
            "srs_sum", "abs_srs_diff", "rest_diff", "b2b_count", "week1_7",
            "postseason", "market_total_line", "market_no_vig_over_p")
MODELS = ("T0_V15_CLONE", "T1_GLOBAL_SCALE", "T4_YEAR_TREND",
          "T5_SEASON_TREND_EARLY30", "T6_SEASON_TREND_EARLY30_MU")


def unique(rows, key):
    result = {key(r): r for r in rows}
    assert len(result) == len(rows) > 0
    return result


def check_history(root, files):
    folder = root/HISTORY
    receipt = (folder/"receipts.json").read_bytes()
    assert digest(receipt) == PIN
    league = []
    sources = []
    for start, meta in json.loads(receipt).items():
        body = (folder/(start+".json")).read_bytes()
        assert meta["status"] == 200 and digest(body) == meta["sha256"]
        assert meta["url"] == "https://api-web.nhle.com/v1/schedule/"+start
        days = json.loads(body)["gameWeek"]
        assert len(days) == 7 and days[0]["date"] == start
        batch = [(day["date"], g) for day in days for g in day["games"]]
        league.extend(batch)
        sources.append(dict(first=start, last=days[-1]["date"], games=len(batch),
                            url=meta["url"], received_or_processed=meta["received"], sha256=meta["sha256"]))
    raw = files["OFFICIAL_NHL_SCORE_RAW.json"]
    meta = json.loads(files["OFFICIAL_INGEST_MANIFEST.json"])
    assert digest(raw) == meta["official_response_sha256"]
    batch = [(g["gameDate"], g) for g in json.loads(raw)["games"]]
    league.extend(batch)
    sources.append(dict(first="2026-10-27", last="2026-10-27", games=len(batch),
                        url=meta["source_url"], received_or_processed=meta["fetched_or_processed_at_utc"],
                        sha256=digest(raw)))
    h = read_csv(files["CURRENT_SEASON_RESULTS_THROUGH_OCT27.csv"])
    index = unique(h, lambda r: (r["date"], r["away"], r["home"]))
    assert len(index) == len(league) == len({g["id"] for _, g in league}) == 198
    for day, g in league:
        assert g["gameType"] == 2 and g["gameState"] in ("OFF", "FINAL") and day < DAY
        a, b = g["awayTeam"], g["homeTeam"]
        row = index.pop((day, a["abbrev"], b["abbrev"]))
        assert (int(row["away_goals"]), int(row["home_goals"])) == (a["score"], b["score"])
        assert row["outcome"] == g["gameOutcome"]["lastPeriodType"]
        assert int(row["total_goals"]) == a["score"]+b["score"]
    assert not index
    return sorted(h, key=lambda r: (r["date"], r["away"], r["home"])), sources


def team_state(history, team):
    matches = []
    for row in history:
        assert row["date"] < DAY
        for side, opp in (("home", "away"), ("away", "home")):
            if row[side] == team:
                matches.append((row["date"], int(row[side+"_goals"]), int(row[opp+"_goals"])))
    assert len(matches) >= 10 and matches == sorted(matches)
    rest = (date.fromisoformat(DAY)-date.fromisoformat(matches[-1][0])).days
    return dict(n=len(matches), rest=rest, gf=mean(r[1] for r in matches[-10:]),
                ga=mean(r[2] for r in matches[-10:]), recent=mean(r[1]+r[2] for r in matches[-5:]))


def vector(pair, h, priors, frozen):
    a, b = (team_state(h, t) for t in pair)
    sa, sb = (float(priors[t]["srs"]) for t in pair)
    env = (a["gf"]+b["gf"]+a["ga"]+b["ga"])/2
    for side, t in (("away", a), ("home", b)):
        for label, field in (("history", "n"), ("rest", "rest"), ("GF10", "gf"), ("GA10", "ga")):
            assert float(frozen[side+"_"+label]) == t[field]
    elapsed = (date.fromisoformat(DAY)-date.fromisoformat(h[0]["date"])).days
    assert elapsed == 29
    computed = (env, (a["recent"]+b["recent"])/2-env, (b["gf"]+a["ga"])/2,
                (a["gf"]+b["ga"])/2, sa+sb, abs(sa-sb), b["rest"]-a["rest"],
                int(b["rest"] == 1)+int(a["rest"] == 1), int(elapsed < 49), 0)
    assert all(abs(x-float(frozen[key])) < 1e-12 for key, x in zip(FEATURES[:10], computed, strict=True))
    # Reuse only the two original stored model covariates. No book-price inference.
    line, over = (float(frozen[k]) for k in FEATURES[-2:])
    assert 0 < over < 1 and line in (6., 6.5)
    return computed+(line, over)


def reconstruct(binary, features):
    # Offsets apply only to the pinned little-endian V6 joblib. No unpickling.
    if digest(binary) != COUNT:
        raise ValueError("unexpected Count binary")
    assert b"NHL-OU-CONDITIONAL-COUNT-AUTH-V6-2026-10-22" in binary
    names = binary.split(b"feature_names", 1)[1].split(b"poisson_regularization_alpha", 1)[0]
    assert tuple(x.decode() for x in re.findall(rb"\x8c.([a-z0-9_]+)\x94", names, re.S)) == FEATURES
    center, variance, scale, beta = [struct.unpack_from("<12d", binary, i)
                                     for i in (992, 1152, 1312, 2032)]
    assert all(s > 0 and abs(s*s-v) < 1e-12 for s,v in zip(scale, variance))
    intercept, = struct.unpack_from("<d", binary, binary.index(b"intercept_")+17)
    assert all(math.isfinite(x) for x in features)
    return math.exp(intercept+sum((x-c)/s*b for x,c,s,b in zip(features,center,scale,beta,strict=True)))


def means(mu, old, seasonal):
    # T3 has separate coefficients per line and was outside this five-model freeze.
    wanted = {"T1_GLOBAL_MEAN_SCALE", "T4_TEMPORAL_TREND"}
    pars = unique([r for r in old["totals"] if r["model"] in wanted], lambda r: r["model"])
    assert pars.keys() == wanted
    t4 = pars["T4_TEMPORAL_TREND"]
    assert t4["fit_success"]
    values = {"season_trend": 2027-2023, "mu_center": mu-6, "early30": 1}

    def adjust(order, coef, scaling):
        assert tuple(scaling) == order and len(coef) == 1+len(order)
        z = [(values[k]-scaling[k][0])/scaling[k][1] for k in order]
        return mu*math.exp(coef[0]+sum(b*x for b,x in zip(coef[1:], z, strict=True)))

    out = {MODELS[0]: mu, MODELS[1]: mu*pars["T1_GLOBAL_MEAN_SCALE"]["scale"],
           MODELS[2]: adjust(("mu_center","season_trend"), t4["coef"], t4["scaling"])}
    fitted = unique(seasonal["fits"], lambda r:r["model"])
    assert fitted.keys() == set(MODELS[3:])
    for fit in fitted.values():
        assert fit["trained"] == [2023, 2024] and fit["tested"] == 2025
        assert fit["success"] and fit["mode"] == "POST_HOC_EXPLORATORY"
        order = ("season_trend","early30")
        if fit["model"] == MODELS[4]:
            order = ("mu_center",)+order
        out[fit["model"]] = adjust(order, fit["coefficients"], fit["scaling"])
    assert set(out) == set(MODELS)
    return out


def probabilities(mu, line):
    assert math.isfinite(mu) and mu > 0 and line > 0 and (2.*line).is_integer()
    mass = [math.exp(-mu)]
    for i in range(1, math.floor(line)+1):
        mass.append(mass[-1]*mu/i)
    push = mass[-1] if line == int(line) else 0.
    return 1-sum(mass), sum(mass)-push, push


def trend_terms(old, seasonal):
    t4, = [r for r in old["totals"] if r["model"] == "T4_TEMPORAL_TREND"]
    fits = {MODELS[2]: (t4["coef"], t4["scaling"])}
    for r in seasonal["fits"]:
        fits[r["model"]] = r["coefficients"], r["scaling"]
    out = []
    for name in MODELS[2:]:
        beta, scale = fits[name]
        center, sd = scale["season_trend"]
        assert sd > 0 and 0 < center < 1
        coefficient = beta[1+list(scale).index("season_trend")]
        z = (2027-2023-center)/sd
        out.append(dict(model=name,center=center,sd=sd,season_end=2027,
                        encoded_year=4,standardized=z,coefficient=coefficient,
                        year_factor=math.exp(z*coefficient)))
    return out


def delivery(raw, info, vectors):
    assert digest(raw) == "43649a7d58ff61fcd8c532dd1679fa6b455ac7c387a3dfd3f01749dad7ed7cc5"
    message = json.loads(raw)
    assert message["id"] == "7b135cd6-4639-545a-8ed9-7c4ece1f2752"
    assert (datetime.fromisoformat(info["frozen_at_utc"]) < datetime.fromisoformat(message["end"])
            < datetime.fromisoformat(info["first_game_start_utc"]))
    labels = ("V15 original","T1 global scale","T4 scoring trend","T5 seasonal adjustment",
              "T6 seasonal + matchup")
    for label, model in zip(labels, MODELS, strict=True):
        mu = [v[2] for v in vectors if v[1] == model]
        assert len(mu) == 4 and f"| {label} | {mean(mu):.2f} |" in message["s"]

def replay(root):
    if not __debug__:
        raise RuntimeError("assertions required")
    files, _, _, ledger = freeze(root)
    h, sources = check_history(root, files)
    freeze_info = json.loads(files["OCT28_SEASONAL_SHADOW_FREEZE_MANIFEST.json"])
    assert freeze_info["status"] == "FROZEN_BEFORE_ALL_GAMES"
    assert not freeze_info["bookmaker_quote_time_verified"] and freeze_info["models"] == list(MODELS)
    stamp = freeze_info["frozen_at_utc"]
    assert datetime.fromisoformat(stamp) < datetime.fromisoformat(freeze_info["first_game_start_utc"])
    priors = unique(read_csv(files["PRIOR_SRS_FROZEN.csv"]), lambda r:r["team_abbr"])
    assert len(priors) == 32 and all(r["season_end_source"] == "2026" and r["target_season"] == "2027"
                                     for r in priors.values())
    features = unique(read_csv(files["matchup_feature_audit.csv"]), lambda r:r["game"])
    refs = unique(read_csv(files["OCT28_FROZEN_SEASONAL_TOTALS_SHADOWS.csv"]),
                  lambda r:(r["game"], r["model"], r["selection"]))
    original = unique([r for r in ledger if r["market"] == "OU" and r["model"] in (DAY0.format("OU"), V15)],
                      lambda r:(r["game"].replace(" ", ""), r["model"], r["selection"]))
    old = json.loads(files["FITTED_PARAMETERS_RESEARCH.json"])
    seasonal = json.loads(files["SEASONAL_SHADOW_PARAMETERS.json"])
    vectors = []
    for game, f in features.items():
        assert f["date"] == DAY
        pair = tuple(game.split("@"))
        x = vector(pair, h, priors, f)
        raw = reconstruct(files["V15_CONDITIONAL_COUNT_V6.joblib"], x)
        assert abs(raw-float(f["mean_goals"])) < 1e-12
        line = x[-2]
        for model, mu in means(raw, old, seasonal).items():
            p = probabilities(mu, line)
            for side, pred in (("Over",p), ("Under",(p[1],p[0],p[2]))):
                ref = refs.pop((game,model,side))
                assert ref["date"] == DAY and ref["market"] == "OU" and float(ref["line"]) == line
                assert float(ref["authorized_stake_usd"]) == 0 and ref["status"].startswith("PRE_GAME_FROZEN")
                assert abs(mu-float(ref["expected_goals"])) < 1e-12
                assert all(abs(v-float(ref[k])) < 1e-12 for v,k in zip(pred,("p_win","p_loss","p_push")))
                if model == MODELS[0]:
                    baseline = original.pop((game,V15,side))
                    assert float(baseline["line"]) == line
                    assert all(abs(v-float(baseline["model_p_"+k])) < 1e-12
                               for v,k in zip(pred, ("win","loss","push")))
            vectors.append((pair,model,mu,line,p))
        over, under = [original.pop((game,DAY0.format("OU"),side)) for side in ("Over","Under")]
        assert float(over["line"]) == line == float(under["line"])
        base = tuple(float(over["model_p_"+k]) for k in ("win","loss","push"))
        assert all(abs(v-float(under["model_p_"+k])) < 1e-12 for v,k in zip(base,("loss","win","push")))
        vectors.append((pair, "DAY0", None, line, base))
    assert not refs and not original and len(vectors) == 24
    delivery((root/HISTORY/"message.json").read_bytes(), freeze_info, vectors)
    # Only now consult the target outcomes, once per physical game.
    games = official(root, 28, stamp)
    assert set(games) == {v[0] for v in vectors}
    out = []
    for pair, model, mu, line, p in vectors:
        gid, score, _ = games[pair]
        outcome = grade(pair,score,"OU","Over",line)
        brier, log = proper(p, outcome)
        out.append(dict(game_id=gid,game="@".join(pair),model=model,mean_goals=mu,
                        total_line=line,over=p[0],under=p[1],push=p[2],final_total=sum(score),
                        brier=brier,log_loss=log))
    return out, sources, trend_terms(old, seasonal)


def summarize(rows):
    groups = {m: unique([r for r in rows if r["model"] == m], lambda r:r["game_id"])
              for m in ("DAY0",)+MODELS}
    base = groups[MODELS[0]]
    assert len(rows) == 24 and len(base) == 4
    summary = []
    for m, g in groups.items():
        assert g.keys() == base.keys()
        assert all(g[k]["final_total"] == base[k]["final_total"] for k in g)
        diff = [base[k]["brier"]-g[k]["brier"] for k in base]
        loo = [mean(diff[:i]+diff[i+1:]) for i in range(len(diff))]
        summary.append(dict(model=m,games=len(g),
                            mean_goals=mean(r["mean_goals"] for r in g.values()) if m!="DAY0" else None,
                            brier=mean(r["brier"] for r in g.values()),
                            log_loss=mean(r["log_loss"] for r in g.values()),brier_gain_vs_t0=mean(diff),
                            games_better_than_t0=sum(d>0 for d in diff),
                            omit_one_gain_min=min(loo),omit_one_gain_max=max(loo)))
    return summary


def reports(root):
    rows, sources, terms = replay(root)
    return {"oct28_seasonal_games.csv": render(rows), "oct28_seasonal_summary.csv": render(summarize(rows)),
            "oct28_history_sources.csv": render(sources), "oct28_trend_terms.csv": render(terms)}
