"""Exploratory V13 residual decomposition, one observation per league date."""
import math
from collections import defaultdict
from itertools import combinations
from statistics import fmean

import numpy as np
from scipy.stats import t

import gs_v13_margin as prior
from gs_v13_crosscheck import check

PROTOCOL = "46672cd0a350bd4f7b7f525a2e35b802f12a75e8db42b18ad434d73d1bbfa32a"
TESTS = ("bias", "relative_error_minus_one", "cross")
MODELS = ("v13", "pooled")


def replay(downloads, recovered):
    prior.local(prior.HERE.parents[1] / "decisions/2026-12-29-nhl-gs-dependence-protocol.md", PROTOCOL)
    games = prior.load(downloads, recovered)
    dates, tests = prior.evaluate(games)
    check(games, dates, tests)
    for name, body in prior.render(games).items():
        assert (prior.HERE / name).read_text(encoding="utf8") == body
    return games, dates


def decompose(errors, variances):
    if not errors or len(errors) != len(variances) or not all(math.isfinite(x) for x in errors):
        raise ValueError("incomplete game errors")
    if not all(math.isfinite(v) and v > 0 for v in variances):
        raise ValueError("invalid variance")
    variance = math.fsum(variances)
    bias = math.fsum(errors)
    squares = math.fsum(e*e for e in errors)
    cross = (bias*bias-squares)/variance
    pairs = 2*math.fsum(x*y for x, y in combinations(errors, 2))/variance
    assert abs(cross-pairs) < 1e-11
    total = bias*bias/variance
    assert abs(squares/variance + pairs - total) < 1e-11
    return dict(bias=bias, variance=variance, individual=squares/variance, cross=cross,
                relative_error=total, relative_error_minus_one=total-1)


def moments(games, distributions, reference):
    assert len(games) == len(distributions) == reference["games"]
    assert len({g["game_id"] for g in games}) == len(games)
    assert all(g["date"] == reference["date"] and g["status"] == "EVALUATION" for g in games)
    assert sum(g["margin"] for g in games) == reference["margin"]
    means = [-float(p @ prior.AXIS) for p in distributions]
    variances = [float(p @ (prior.AXIS + mu)**2) for p, mu in zip(distributions, means)]
    errors = [g["margin"]-mu for g, mu in zip(games, means)]
    parts = decompose(errors, variances)
    dist = prior.distribution(distributions)
    axis = np.arange(len(dist)) - len(dist)//2
    mu = float(dist @ axis)
    assert abs(mu-math.fsum(means)) < 1e-10
    assert abs(mu + parts["bias"]-reference["margin"]) < 1e-10
    assert abs(float(dist @ (axis**2))-mu**2-parts["variance"]) < 1e-9
    return dict(mean=mu, **parts)


def cluster(metric, rows):
    values = [r["v13_"+metric] for r in rows]
    if not values or not all(math.isfinite(v) for v in values):
        return dict(metric=metric, status="NO_FINITE_COMPARISON")
    groups = defaultdict(list)
    for row, x in zip(rows, values):
        groups[row["week"]].append(x)
    n, g, avg = len(values), len(groups), fmean(values)
    result = dict(metric=metric, dates=n, weeks=g, mean=avg)
    if g > 1:
        loo = [(math.fsum(values)-math.fsum(block))/(n-len(block)) for block in groups.values()]
        result.update(omit_week_min=min(loo), omit_week_max=max(loo))
    if g < 12:
        return dict(result, status="FEW_WEEKS")
    ss = math.fsum(math.fsum(x-avg for x in block)**2 for block in groups.values())
    if ss == 0 or min(values) == max(values):
        return dict(result, status="ZERO_VARIANCE")
    se = math.sqrt(g/(g-1)*ss)/n
    half = t.ppf(.975, g-1)*se
    return dict(result, se=se, low=avg-half, high=avg+half, p=2*t.sf(abs(avg)/se, g-1), status="OK")


def family(rows):
    results = [cluster(m, rows) for m in TESTS]
    adjusted = prior.holm({r["metric"]: r.get("p", 1.) for r in results})
    for r in results:
        if "p" in r:
            r["holm"] = adjusted[r["metric"]]
    return results


def evaluate(ledger, dates):
    bins, pooled = prior.fit([g for g in ledger if g["status"] == "TRAIN"])
    members = defaultdict(list)
    for g in ledger:
        if g["status"] == "EVALUATION":
            members[g["date"]].append(g)
    assert set(members) == {d["date"] for d in dates} and len(dates) == len(members) == 178
    assert len({r["week"] for r in dates}) == 28
    results = []
    for d in dates:
        games = members[d["date"]]
        n = len(games)
        row = {k: d[k] for k in ("date", "week", "games", "margin")}
        row["pairs"] = n*(n-1)//2
        for model, pmfs in zip(MODELS, ([bins[g["bucket"]] for g in games], [pooled]*n)):
            parts = moments(games, pmfs, d)
            assert abs(parts["mean"]-d[model+"_mean"]) < 1e-10
            row.update({model+"_"+name: value for name, value in parts.items()})
        results.append(row)
    assert sum(r["games"] for r in results) == 1312 and sum(r["pairs"] for r in results) == 5563
    summary = []
    for model in MODELS:
        s = {k: fmean(r[model+"_"+k] for r in results) for k in
             ("mean", "bias", "variance", "individual", "cross", "relative_error", "relative_error_minus_one")}
        assert abs(s["relative_error"]-s["individual"]-s["cross"]) < 1e-11
        summary.append(dict(model=model, dates=len(results), **s))
    return results, summary, family(results)


def render(ledger, dates):
    tables = evaluate(ledger, dates)
    return {"gs_v13_dependence_"+name+".csv": prior.csv_report(rows)
            for name, rows in zip(("dates", "summary", "tests"), tables)}
