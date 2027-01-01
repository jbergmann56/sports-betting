"""Historical Grand Salami attribution by first and later scheduled games."""
from datetime import datetime

import numpy as np

from gs_first_start import VERSION as FIRST
from gs_schedule_gain import METHODS, classify
from gs_winner_calibration import HERE, local, records, table, w, prior, conditional, errors

VERSION = "NHL-GS-LATER-ONLY-2Y-v1"
PLAN = "c9f3e3ab92ad7ed9655784242190a37f44743e0d1d3779d648273a3dc493b15f"
DAYS = "c36664dc659d9511f1b44d56f58752e9ef28e96dd01b7b4e2e49a53f1ecc434b"
RATES = "fe12069c57b3b4cc683fa1cea0a5dd7f90683888af1af057b55fa41740425dc9"
CUTS = "deb470ab392a9c53dae9113dd594c11cafa6ea1297a9e695ab57967da8e515e0"


def later_only(group, weights):
    starts = [g["start_utc"] for g in group]
    info = classify(starts)
    first = datetime.fromisoformat(info["first_utc"])
    dists = [weights[g["bucket"]] if datetime.fromisoformat(g["start_utc"]) > first
             else weights[None] for g in group]
    return info, conditional(dists)


def check_mass(group, bins, pool):
    ordered = sorted(group, key=lambda g: datetime.fromisoformat(g["start_utc"]))
    earliest = datetime.fromisoformat(ordered[0]["start_utc"])
    mass = np.ones(1)
    for g in ordered:
        early = datetime.fromisoformat(g["start_utc"]) == earliest
        mass = np.convolve(mass, pool if early else bins[g["bucket"]])
    mid = 12*len(group)
    assert abs(mass.sum()-1) < 1e-12
    return mass[:mid].sum()/(1-mass[mid]), mass[mid]


def attribute(pooled, first_only, later_only, grouped):
    """Average each reduction in loss over both orders of adding the groups."""
    first = ((pooled-first_only)+(later_only-grouped))/2
    later = ((pooled-later_only)+(first_only-grouped))/2
    assert abs(first+later-(pooled-grouped)) < 1e-12
    return first, later


def summary(days, ref):
    used = [r for r in days if r["week"] != ref["omitted"]]
    n = len(used)
    assert n == int(ref["dates"]) == len({r["date"] for r in used})
    assert all(r["year"] == ref["year"] and r["cutoff"] == ref["cutoff"] for r in used)
    truth = [r["home_win"] for r in used]
    games, later = (sum(r[k] for r in used) for k in ("games", "later"))
    assert games == int(ref["games"]) and later == int(ref["later"])
    out = dict(year=ref["year"], model=VERSION, cutoff=ref["cutoff"], omitted=ref["omitted"],
               dates=n, first=games-later, later=later)
    methods = METHODS + ("first_only", "later_only")
    scores = {k: errors([r[k] for r in used], truth) for k in methods}
    for m in ("brier", "log_loss"):
        for k in methods:
            key = k+"_"+m
            out[key] = scores[k][m]
            if k != "later_only":
                assert abs(out[key]-float(ref[key])) < 1e-12
        gains = attribute(*(scores[k][m] for k in ("pooled", "first_only", "later_only", "grouped")))
        out["gain_"+m] = scores["pooled"][m]-scores["grouped"][m]
        for name, gain in zip(("first", "later"), gains, strict=True):
            out[name+"_gain_"+m] = gain
            out[name+"_per_game_"+m] = gain*n/out[name] if out[name] else ""
    return out


def reports(home):
    if not __debug__:
        raise RuntimeError("Assertions required")
    local(HERE/"../../decisions/2026-12-31-nhl-gs-first-start.md", PLAN)
    refs = records(local(HERE/"gs_first_start_days.csv", DAYS))
    full = records(local(HERE/"gs_first_start.csv", RATES))
    cuts = records(local(HERE/"gs_first_start_weeks.csv", CUTS))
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
            assert r["model"] == FIRST
            info, (p, tie) = later_only(group, weights)
            assert all(str(v) == r[k] for k, v in info.items())
            np.testing.assert_allclose((p, tie), check_mass(group, bins, pool), atol=1e-12, rtol=0)
            if not info["later"]:
                assert p == float(r["pooled"]) and r["first_only"] == r["grouped"]
            margin = sum(g["home_goals"]-g["away_goals"] for g in group)
            assert margin and int(r["home_win"]) == (margin > 0)
            day = {k: r[k] for k in ("year", "date", "week", "role", "cutoff")}
            day.update(info, model=VERSION, later_only=p, tie=tie, first_only=float(r['first_only']), home_win=int(margin > 0))
            day.update({k: float(r[k]) for k in METHODS})
            days.append(day)
        omissions = [r for r in cuts if r["year"] == year]
        assert len(omissions) == 28 and {r["omitted"] for r in omissions} == {d["week"] for d in days}
        seasons.append(summary(days, rate))
        weeks.extend(summary(days, ref) for ref in omissions)
        ledger.extend(days)
    assert len(ledger) == len(refs) == 507 and sum(not r["later"] for r in ledger) == 28
    assert len(weeks) == 84 and sum(r["later"] for r in ledger) == 2553
    return {"gs_later_only": table(seasons), "gs_later_only_days": table(ledger),
            "gs_later_only_weeks": table(weeks)}
