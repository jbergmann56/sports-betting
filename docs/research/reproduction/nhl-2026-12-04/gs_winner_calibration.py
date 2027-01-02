"""Conditional home-win calibration for the fixed two-season historical GS replay."""
from math import fsum, log
from pathlib import Path

import gs_tie_seasons as prior
from gs_tie_seasons import HERE, local, records, table, w

PLAN = "2ed9f342d51534da5cce79a15d4967728df767d931d766bfe2f6d6945451bb0b"
PINS = {
    "": "47e5429f36f72c4c0ba67bc59165a310e2bbd720317304a57d7f880054773392",
    "_weeks": "ec7a7fe966b6b367718876f3e97a7b232bc56c354ee11d5eec0e697d5bead55b",
    "_days": "03e2d8288a2dd52697bd46fb954bd38cd758c6a5dbc84b7016de2e6267340bed",
}
METHODS = ("grouped", "pooled")


def conditional(distributions):
    # Positive margins are home wins. Use integer counts before conditioning.
    mass = {0: 1}
    for dist in distributions:
        if not dist or any(v < 0 for v in dist.values()):
            raise ValueError("Invalid margin weights")
        nxt = {}
        for a, n in mass.items():
            for b, count in dist.items():
                nxt[a+b] = nxt.get(a+b, 0) + n*int(count)
        mass = nxt
    home = sum(n for m, n in mass.items() if m > 0)
    away = sum(n for m, n in mass.items() if m < 0)
    if not home+away:
        raise ValueError("No decisive mass")
    return home/(home+away), mass.get(0, 0)/sum(mass.values())


def errors(probs, outcomes):
    diffs = [p-y for p, y in zip(probs, outcomes, strict=True)]
    if not diffs or any(y not in (0, 1) for y in outcomes) or not all(0 <= p <= 1 for p in probs):
        raise ValueError("Invalid probability or outcome")
    n = len(diffs)
    bias = fsum(diffs)/n
    brier = fsum(d*d for d in diffs)/n
    centered = fsum((d-bias)**2 for d in diffs)/n
    assert abs(brier-bias**2-centered) < 1e-12
    return dict(mean=fsum(probs)/n, bias=bias, squared_bias=bias**2, centered=centered, brier=brier,
                log_loss=-fsum(log(p if y else 1-p) for p, y in zip(probs, outcomes, strict=True))/n)


def summary(days, ref):
    used = [d for d in days if d["week"] != ref["omitted"]]
    n = len(used)
    assert n == int(ref["decisive"]) == len({d["date"] for d in used})
    truth = [r["home_win"] for r in used]
    row = {k: ref[k] for k in ("year", "model", "cutoff", "omitted")}
    row.update(dates=n, home_wins=sum(truth), observed=sum(truth)/n)
    for method in METHODS:
        metrics = errors([r[method] for r in used], truth)
        assert abs(metrics["log_loss"]-float(ref[method+"_conditional_log"])) < 1e-12
        row.update({method+"_"+k: v for k, v in metrics.items()})
    for k in ("brier", "squared_bias", "centered", "log_loss"):
        row[k+"_gap"] = row["grouped_"+k]-row["pooled_"+k]
    assert abs(row["brier_gap"]-row["squared_bias_gap"]-row["centered_gap"]) < 1e-12
    return row


def reports(home):
    if not __debug__:
        raise RuntimeError("Assertions required")
    local(HERE/"../../decisions/2026-12-31-nhl-gs-tie-seasons-results.md", PLAN)
    refs = {k: records(local(HERE/("gs_tie_seasons"+k+".csv"), h)) for k, h in PINS.items()}
    daily = {r["date"]: r for r in refs["_days"]}
    assert len(daily) == len(refs["_days"]) == 536
    fits = {r["target"]: r for r in records(local(HERE/"gs_window_fits.csv", prior.FITS)) if r["mode"] == "stored"}
    extra = records(local(HERE/"earlier_ml_derived.csv", w.g.PRIOR["earlier_ml_derived"]))
    data, _, _ = w.g.games(home, extra)
    seasons, cuts, ledger = [], [], []
    for target in sorted(w.TARGETS):
        year = str(target)
        fit = fits[year]
        train, slates = w.partition(data, target, "stored")
        assert len(train) == int(fit["two_games"]) and max(r["date"] for r in train) == fit["cutoff"]
        _, _, weights, sizes = w.two_year(train, target)
        assert sizes == tuple(map(int, fit["two_bins"].split()))
        days, skip, weeks = [], set(), set()
        for day, group in sorted(slates.items()):
            if w.yr.verify_day(group, year, fit["cutoff"]):
                skip.add(day)
                continue
            ref = daily.pop(day)
            assert ref["year"] == year and ref["cutoff"] == fit["cutoff"] < day
            assert ref["model"] == w.VERSION and int(ref["games"]) == len(group)
            margin = sum(r["home_goals"]-r["away_goals"] for r in group)
            assert int(ref["margin"]) == margin
            weeks.add(ref["week"])
            row = dict(year=year, date=day, week=ref["week"], cutoff=fit["cutoff"],
                       role=group[0]["role"], games=len(group), home_win=int(margin > 0))
            for method in METHODS:
                p, tie = conditional([weights[r["bucket"] if method == "grouped" else None] for r in group])
                assert abs(tie-float(ref[method+"_tie_probability"])) < 1e-12
                if margin:
                    assert abs(log(p if margin > 0 else 1-p)+float(ref[method+"_conditional_log"])) < 1e-12
                    row[method] = p
            if margin:
                days.append(row)
        assert skip == w.EXCLUSIONS[year] and len(weeks) == 28
        full, = [r for r in refs[""] if r["year"] == year]
        omissions = [r for r in refs["_weeks"] if r["year"] == year]
        assert len(omissions) == 28 and {r["omitted"] for r in omissions} == weeks
        seasons.append(summary(days, full))
        cuts.extend(summary(days, ref) for ref in omissions)
        ledger.extend(days)
    assert not daily and len(ledger) == 507 and len(cuts) == 84
    return {"gs_winner_calibration"+k: table(v) for k, v in zip(PINS, (seasons, cuts, ledger), strict=True)}
