"""Historical aggregate home-win sensitivity to withdrawing later game buckets."""
from datetime import datetime

import numpy as np

from gs_schedule_gain import RATES, CUTS, METHODS, classify
from gs_winner_calibration import HERE, local, records, table, w, prior, conditional, errors

VERSION = "NHL-GS-FIRST-START-2Y-v1"
PLAN = "62d15a0c4990b9871c04ec0a49c875b76675af31c12f606839cb2a66d4d6d007"
DAYS = "1244ca1809a82b8e9aae8aa2af9cbac1d97c0c33b68ced208aaa33ba580261f6"


def first_only(group, weights):
    starts = [g["start_utc"] for g in group]
    info = classify(starts)
    first = datetime.fromisoformat(info["first_utc"])
    dists = [weights[g["bucket"]] if datetime.fromisoformat(g["start_utc"]) == first
             else weights[None] for g in group]
    return info, conditional(dists)


def crosscheck(group, bins, pool):
    # Independent floating-point convolution, reversed index 12 - home margin.
    ordered = sorted(group, key=lambda g: datetime.fromisoformat(g["start_utc"]))
    earliest = datetime.fromisoformat(ordered[0]["start_utc"])
    mass = np.ones(1)
    for g in ordered:
        later = datetime.fromisoformat(g["start_utc"]) > earliest
        mass = np.convolve(mass, pool if later else bins[g["bucket"]])
    mid = 12*len(group)
    assert abs(mass.sum()-1) < 1e-12
    return mass[:mid].sum()/(1-mass[mid]), mass[mid]


def summary(days, ref):
    used = [r for r in days if r["week"] != ref["omitted"]]
    n = len(used)
    assert n == int(ref["dates"]) == len({r["date"] for r in used})
    truth = [r["home_win"] for r in used]
    assert sum(truth) == int(ref["home_wins"])
    out = dict(year=ref["year"], model=VERSION, cutoff=ref["cutoff"], omitted=ref["omitted"],
               dates=n, games=sum(r["games"] for r in used), later=sum(r["later"] for r in used))
    new = errors([r["first_only"] for r in used], truth)
    for metric in ("brier", "log_loss"):
        out["first_only_"+metric] = new[metric]
        for method in METHODS:
            value = errors([r[method] for r in used], truth)[metric]
            key = method+"_"+metric
            assert abs(value-float(ref[key])) < 1e-12
            out[key] = value
            out["delta_"+key] = new[metric]-value
    return out


def reports(home):
    if not __debug__:
        raise RuntimeError("Assertions required")
    local(HERE/"../../decisions/2026-12-31-nhl-gs-scheduled-starts.md", PLAN)
    refs = records(local(HERE/"gs_schedule_gain_days.csv", DAYS))
    full = records(local(HERE/"gs_prior_rate.csv", RATES))
    cuts = records(local(HERE/"gs_prior_rate_weeks.csv", CUTS))
    fits = records(local(HERE/"gs_window_fits.csv", prior.FITS))
    extra = records(local(HERE/"earlier_ml_derived.csv", w.g.PRIOR["earlier_ml_derived"]))
    data, _, _ = w.g.games(home, extra)
    seasons, weeks, ledger = [], [], []
    for target in sorted(w.TARGETS):
        year = str(target)
        fit, = [r for r in fits if r["target"] == year and r["mode"] == "stored"]
        rate, = [r for r in full if r["year"] == year]
        train, slates = w.partition(data, target, "stored")
        assert len(train) == int(fit["two_games"])
        assert max(r["date"] for r in train) == fit["cutoff"] == rate["cutoff"]
        bins, pool, weights, sizes = w.two_year(train, target)
        assert sizes == tuple(map(int, fit["two_bins"].split()))
        days = []
        for r in (row for row in refs if row["year"] == year):
            group = slates.pop(r["date"])
            assert r["cutoff"] == fit["cutoff"] < r["date"]
            assert all(g["role"] == r["role"] and g["status"] != "BLOCKED_MISSING_ML" for g in group)
            info, (p, tie) = first_only(group, weights)
            assert all(str(v) == r[k] for k, v in info.items())
            np.testing.assert_allclose((p, tie), crosscheck(group, bins, pool), atol=1e-12, rtol=0)
            for k in ("grouped", "pooled"):
                base, _ = conditional([weights[g["bucket"] if k == "grouped" else None] for g in group])
                assert base == float(r[k])
            if not info["later"]:
                assert p == float(r["grouped"])
            margin = sum(g["home_goals"]-g["away_goals"] for g in group)
            assert margin and int(r["home_win"]) == (margin > 0)
            day = {k: r[k] for k in ("year", "date", "week", "role", "cutoff")}
            day.update(info, model=VERSION, first_only=p, tie=tie, home_win=int(margin > 0))
            day.update({k: float(r[k]) for k in METHODS})
            days.append(day)
        omissions = [r for r in cuts if r["year"] == year]
        assert len(omissions) == 28 and {r["omitted"] for r in omissions} == {d["week"] for d in days}
        seasons.append(summary(days, rate))
        weeks.extend(summary(days, ref) for ref in omissions)
        ledger.extend(days)
    assert len(ledger) == len(refs) == 507 and sum(not r["later"] for r in ledger) == 28
    assert len(weeks) == 84 and sum(r["later"] for r in ledger) == 2553
    return {"gs_first_start": table(seasons), "gs_first_start_days": table(ledger),
            "gs_first_start_weeks": table(weeks)}
