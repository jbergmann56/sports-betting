"""Independent integer arithmetic for every archived version of the 13 V13 dates."""
import csv
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from math import log, prod
from pathlib import Path

import gs_v13_bovada as study

# Retain original published precision of the four earlier historical spread replays.
COVERS = {"2024-10-09": "47.35", "2024-12-12": "42.62",
          "2024-12-27": "55.30", "2025-01-16": "50.85"}


def histograms(games):
    """Return whole-number weights for each home margin, before normalization."""
    grouped = defaultdict(Counter)
    for g in games:
        if g["status"] == "TRAIN":
            m = int(g["home_goals"])-int(g["away_goals"])
            assert abs(m) <= 12
            grouped[g["bucket"]][m] += 1
    pooled = sum(grouped.values(), Counter())
    n = sum(pooled.values())
    assert n == 2621
    hist = {k: {x: n*counts[x]+100*pooled[x] for x in pooled} for k, counts in grouped.items()}
    hist[None] = pooled
    return hist


def exact(distributions):
    weights = {0: 1}
    for pmf in distributions:
        updated = defaultdict(int)
        for margin, count in weights.items():
            for change, weight in pmf.items():
                updated[margin+change] += count*weight
        weights = updated
    n = prod(sum(p.values()) for p in distributions)
    assert sum(weights.values()) == n
    return {m: Fraction(w, n) for m, w in weights.items()}


def evaluate(p, outcome):
    home = sum(value for m, value in p.items() if m > 0)
    away = sum(value for m, value in p.items() if m < 0)
    tie = 1-home-away
    mean = sum(m*q for m, q in p.items())
    assert tie == p.get(0, 0)
    cdf, rps = 0, 0
    for x in range(min(min(p), outcome), max(max(p), outcome)):
        cdf += p.get(x, 0)
        rps += (cdf-int(x >= outcome))**2
    win = home if outcome > 0 else away if outcome < 0 else tie
    brier = home**2+away**2+tie**2 + 1 - 2*win
    loss = -log(win/(1-tie)) if outcome else None
    return dict(home=home, away=away, tie=tie, mean=mean, rps=rps, brier=brier, decisive_log=loss)


def decimal_price(s):
    n = 100 if s == "EVEN" else int(s)
    return 1 + (Fraction(n, 100) if n > 0 else Fraction(-100, n))


def check(games, tables):
    trace, editions, dates, losses = tables
    h = histograms(games)
    groups = defaultdict(list)
    for r in trace:
        dec = [decimal_price(r["ml_"+s+"_american"]) for s in "AH"]
        p = dec[1]/sum(dec)
        assert str(p) == r["bovada_p_exact"]
        assert sum(100*p >= v for v in (35, 45, 55, 65)) == r["bovada_bucket"]
        groups[r["date"], r["response_sha256"]].append(r)
    with (study.v.HERE/"grand_salami_archived_slate_scope.csv").open() as f:
        archived = {r["slate_date"]: r for r in csv.DictReader(f) if r["slate_date"] in COVERS}
    with (study.v.HERE/"grand_salami_archived_market_sides.csv").open() as f:
        handicaps = {r["book_event_id"]: Fraction(r["handicap"]) for r in csv.DictReader(f)
                     if r["market"] == "Puck Line" and r["side"] == "H"}
    verified, totals = {}, defaultdict(list)
    for r in editions:
        day = r["date"]
        rows = groups[day, r["response_sha256"]]
        assert len(rows) == r["games"]
        distributions = {}
        for model in ("sbr", "bovada", "pooled"):
            pmf = exact([h[None if model == "pooled" else item[model+"_bucket"]] for item in rows])
            distributions[model] = pmf
            for k, val in evaluate(pmf, r["margin"]).items():
                other = r[model+"_"+k]
                assert val == other or abs(float(val)-other) < 1e-11
                if r["primary"] and val is not None:
                    totals[model, k].append(val)
        a, b = distributions["sbr"], distributions["bovada"]
        tv = sum(abs(a.get(x, 0)-b.get(x, 0)) for x in a.keys() | b.keys())/2
        assert abs(float(tv)-r["tv"]) < 1e-11
        if r["primary"] and day in COVERS:
            old = archived[day]
            assert (old["capture_utc"], old["response_sha256"], old["original_url"]) == (
                r["capture_utc"], r["response_sha256"], rows[0]["original_url"])
            assert set(old["scheduled_game_ids"].split("|")) == {item["game_id"] for item in rows}
            handicap = handicaps[old["book_event_id"]]
            prob = sum(q for m, q in b.items() if m+handicap > 0)
            verified[day] = f"{100*float(prob):.2f}"
    assert verified == COVERS
    for row in losses:
        for model in ("sbr", "bovada", "pooled"):
            vals = totals[model, row["loss"]]
            assert len(vals) == row["dates"]
            assert abs(float(sum(vals)/len(vals))-row[model]) < 1e-11
    print("Verified", len(editions)*3, "distributions and losses,", len(dates), "dates and four prior covers")


if __name__ == "__main__":
    data = study.data(Path(sys.argv[1]), Path.home()/"Downloads")
    results = study.evaluate(*data)
    check(data[0], results)
    for name, text in study.render(results).items():
        assert (study.v.HERE/name).read_text(encoding="utf8") == text
    print("All four reports reproduced")
