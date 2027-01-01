"""Decompose Anchor minus normalized Bovada cross-game error products."""
from collections import defaultdict
from itertools import combinations
from math import fsum

from kelly_cross_game import HERE, local, prepare, records, table
from kelly_pair_weights import weigh

PLAN = "99590a2b3b340fd2161f72d9b62231a0114ed8550588643b7470ff5d2ef65014"
PREVIOUS = ("1590a6de5d690517f50ed0469dffaa17e130b1efe5c2f759fc482e88ce76bcca",
            "260767261d65e8f10ebf30f5e1e99cbf2ce01ab0ef3f99d187162a962a566a1f",
            "18999cde9f583b65481183d7d65b860d1039abbc30c31831cde4272930bc87c3")
TERMS = ("market", "cross", "disagreement", "difference", "anchor")


def terms(a, b):
    x, y = a["market_fair"], b["market_fair"]
    p, q = a["anchor"]-x, b["anchor"]-y
    market, anchor = x*y, a["anchor"]*b["anchor"]
    result = dict(market=market, cross=x*q+y*p, disagreement=p*q,
                  difference=anchor-market, anchor=anchor)
    check(result)
    return result


def check(row, suffix=""):
    m, c, d, delta, a = [row[k+suffix] for k in TERMS]
    if not (abs(c+d-delta) < 1e-12 and abs(m+delta-a) < 1e-12):
        raise ValueError("Product reconciliation failed")


def decompose(games, scope="all", omitted=""):
    prior, days = weigh(games, scope, omitted)
    groups = defaultdict(list)
    for g in games:
        if g["component"] != omitted and (scope == "all" or g["phase"] == "R"):
            groups[g["date"], g["response_sha256"]].append(g)
    products = defaultdict(list)
    for (day, _), group in groups.items():
        products[day].extend(terms(a, b) for a, b in combinations(group, 2))
    ledger = []
    for d in days:
        rows = products[d["date"]]
        assert len(rows) == d["pairs"]
        if not rows:
            continue
        item = {k: d[k] for k in ("season", "scope", "date", "component", "phase", "pairs")}
        item.update({k: fsum(r[k] for r in rows)/len(rows) for k in TERMS})
        check(item)
        assert abs(item["market"]-d["market_fair_raw"]) < 1e-12
        assert abs(item["anchor"]-d["anchor_raw"]) < 1e-12
        ledger.append(item)
    summary = {k: prior[k] for k in ("season", "role", "fit_through", "scope", "omitted",
                                      "eligible", "dates", "groups", "pairs")}
    for mode, weight in (("date", lambda r: 1/prior["dates"]),
                         ("pair", lambda r: r["pairs"]/prior["pairs"])):
        for k in TERMS:
            summary[k+"_"+mode] = fsum(weight(d)*d[k] for d in ledger)
        check(summary, "_"+mode)
        for k, base in (("anchor", "anchor"), ("market", "market_fair")):
            assert abs(summary[k+"_"+mode]-prior[base+"_raw_"+mode]) < 1e-12
    return summary, ledger


def reports(root):
    if not __debug__:
        raise RuntimeError("Assertions required")
    local(HERE/"../../decisions/2027-01-01-nhl-kelly-pair-weights.md", PLAN)
    games = prepare(root)
    full, daily, cuts = [], [], []
    for suffix, digest in zip(("", "_days", "_cuts"), PREVIOUS):
        pinned = records(local(HERE/("kelly_pair_weights"+suffix+".csv"), digest))
        if suffix == "_days":
            assert len(daily) == len(pinned)
            for d, r in zip(daily, pinned):
                assert all(str(d[k]) == r[k] for k in ("date", "scope", "pairs", "component"))
                assert abs(d["difference"]-(float(r["anchor_raw"])-float(r["market_fair_raw"]))) < 1e-12
            continue
        for r in pinned:
            cohort = [g for g in games if g["season"] == r["season"]]
            row, days = decompose(cohort, r["scope"], r["omitted"])
            for k in ("role", "fit_through", "eligible", "dates", "groups", "pairs"):
                assert str(row[k]) == r[k]
            for mode in ("date", "pair"):
                assert abs(row["anchor_"+mode]-float(r["anchor_raw_"+mode])) < 1e-12
                assert abs(row["market_"+mode]-float(r["market_fair_raw_"+mode])) < 1e-12
            if suffix:
                cuts.append(row)
            else:
                full.append(row)
                daily.extend(days)
    assert (len(full), len(daily), len(cuts)) == (4, 34, 31)
    return {"kelly_ml_difference": table(full), "kelly_ml_difference_days": table(daily),
            "kelly_ml_difference_cuts": table(cuts)}
