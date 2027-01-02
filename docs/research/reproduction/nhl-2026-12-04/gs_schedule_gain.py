"""Partition the locked historical Grand Salami Brier comparison by scheduled starts."""
from collections import defaultdict
from datetime import datetime, timezone
from math import fsum

import gs_v13_margin as source
from gs_prior_rate import HERE, PINS, local, records, table

PLAN = "e3270fa6b1268fbd1dbb8cdbf10419af82315fc3f75764e455b581efa4c389cd"
RATES = "6a622dca49b2f2f2c41b66e5b02acb2a2abaf32e422fcfc489a4b1ad4ea627f6"
CUTS = "7e25d9f628a789c3a8762c6a6b17f0d7235cead6fbdddf3ef38764b03a26dedd"
CLASSES = ("single", "simultaneous", "staggered")
METHODS = ("constant", "grouped", "pooled")


def classify(stamps):
    times = [datetime.fromisoformat(s) for s in stamps]
    if not times or any(t.utcoffset() is None for t in times):
        raise ValueError("Require an offset on every scheduled start")
    first = min(times)
    later = sum(t > first for t in times)
    label = "single" if len(times) == 1 else "staggered" if later else "simultaneous"
    return dict(schedule=label, games=len(times), later=later, starts=len(set(times)),
                first_utc=first.astimezone(timezone.utc).isoformat(),
                last_utc=max(times).astimezone(timezone.utc).isoformat())


def contribution(days, ref):
    kept = [r for r in days if r["week"] != ref["omitted"]]
    n = len(kept)
    assert n > 0 and n == len({r["date"] for r in kept}) == int(ref["dates"])
    out = []
    for label in CLASSES:
        rows = [r for r in kept if r["schedule"] == label]
        count = len(rows)
        sums = {k: fsum(r[k+"_error"] for r in rows) for k in METHODS}
        gain = sums["constant"]-sums["grouped"]
        row = dict(year=ref["year"], omitted=ref["omitted"], schedule=label, dates=count,
                   all_dates=n, games=sum(r["games"] for r in rows), later=sum(r["later"] for r in rows),
                   share=count/n, weighted_gain=gain/n, mean_gain=gain/count if count else "")
        row.update({k+"_brier": v/count if count else "" for k, v in sums.items()})
        out.append(row)
    assert sum(r["dates"] for r in out) == n
    assert abs(fsum(r["weighted_gain"] for r in out)+float(ref["grouped_brier_gap"])) < 1e-12
    for k in METHODS:
        total = fsum(r[k+"_brier"]*r["dates"] for r in out if r["dates"])
        assert abs(total/n-float(ref[k+"_brier"])) < 1e-12
    return out


def reports(home):
    if not __debug__:
        raise RuntimeError("Assertions required")
    local(HERE/"../../decisions/2026-12-31-nhl-gs-prior-rate.md", PLAN)
    full = records(local(HERE/"gs_prior_rate.csv", RATES))
    weeks = records(local(HERE/"gs_prior_rate_weeks.csv", CUTS))
    actual = records(local(HERE/"gs_winner_calibration_days.csv", PINS["_days"]))
    rates = {r["year"]: r for r in full}
    games = source.load(home/"Downloads", home/"Documents/ChatGPT/Gambling/outputs/NHL_RESEARCH_20261205_RECOVERED")
    slates = defaultdict(list)
    for g in games:
        slates[g["date"]].append(g)
    ledger, summary, omissions = [], [], []
    for r in actual:
        day, year = r["date"], r["year"]
        group = slates.pop(day)
        assert len(group) == int(r["games"]) and r["cutoff"] == rates[year]["cutoff"] < day
        assert all(g["season_end"] == year and r["role"] == g["role"] and
                   g["status"] != "BLOCKED_MISSING_ML" for g in group)
        margin = sum(g["margin"] for g in group)
        assert margin and int(r["home_win"]) == (margin > 0)
        row = dict(year=year, date=day, week=r["week"], role=r["role"], cutoff=r["cutoff"],
                   **classify([g["start_utc"] for g in group]), home_win=int(r["home_win"]))
        for k in METHODS:
            p = float(rates[year]["rate"] if k == "constant" else r[k])
            assert 0 <= p <= 1
            row[k] = p
            row[k+"_error"] = (p-row["home_win"])**2
        ledger.append(row)
    blocked = {d for d, group in slates.items() if any(g["status"] == "BLOCKED_MISSING_ML" for g in group)}
    assert blocked == {"2022-12-17", "2024-01-18", "2024-03-29"}
    assert len(slates) == 32 and all(sum(g["margin"] for g in group) == 0
                                     for d, group in slates.items() if d not in blocked)
    assert len(ledger) == 507 and len(rates) == 3 and len(weeks) == 84
    for year, ref in rates.items():
        days = [r for r in ledger if r["year"] == year]
        summary.extend(contribution(days, ref))
        cuts = [r for r in weeks if r["year"] == year]
        assert len(cuts) == 28 and {r["omitted"] for r in cuts} == {r["week"] for r in days}
        for cut in cuts:
            assert cut["rate"] == ref["rate"]
            omissions.extend(contribution(days, cut))
    return {"gs_schedule_gain": table(summary), "gs_schedule_gain_days": table(ledger),
            "gs_schedule_gain_weeks": table(omissions)}
