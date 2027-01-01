"""How much within-date disagreement remains if home forecasts have the same order?"""
import csv
from collections import defaultdict
from decimal import Decimal as D

import publisher_by_date as prior
from momentum_editions import HERE, checked, index, render

PLAN = "b2fad163b400d0c2955ecad80e60fea04bae53e47738da20b3ac2703285cd872"
PINS = {"": "30d19418a833151b824a3ad13e4ffcc41fb0357b75c0be810236db2b4c9372c1",
        "_days": "8c73f937a04a254a667716d642ecce0ded2377d14d5002a07e00f76f8ec7ddb3",
        "_cuts": "b743d8595e710d0c15554ea40c344274e1c2f079aac404443d42703aa01ed060"}


def pinned(name, digest):
    return checked((HERE/name).read_text(encoding="utf8").encode(), digest)


def split(pairs):
    """Keep both entries attached to their event until the sorted comparison."""
    if not pairs:
        raise ValueError("Empty date")
    n = len(pairs)
    x, y = zip(*pairs)
    # Center with a common denominator to avoid rounding intermediate means.
    def center(values):
        total = sum(values)
        return [n*v-total for v in values]

    def cost(a, b):
        return sum((i-j)**2 for i, j in zip(a, b, strict=True))/D(n**3)

    a, b = center(x), center(y)
    actual = cost(a, b)
    minimum = cost(sorted(a), sorted(b))
    return result(actual, minimum)


def result(actual, minimum):
    if not 0 <= minimum <= actual:
        raise ValueError("Invalid sorted comparison")
    excess = actual-minimum
    return dict(within=actual, shape=minimum, ordering=excess,
                order_share=excess/actual if actual else "")


def combine(rows, weight, omitted=""):
    if weight not in ("game", "date") or (omitted and not any(r["day"] == omitted for r in rows)):
        raise ValueError("Invalid date or weight")
    kept = [r for r in rows if r["day"] != omitted]
    if not kept:
        raise ValueError("No dates left")
    source, = {r["source"] for r in kept}
    weights = [r["games"] if weight == "game" else 1 for r in kept]

    def average(key):
        return sum(w*r[key] for w, r in zip(weights, kept, strict=True))/sum(weights)

    return dict(source=source, weight=weight, omitted=omitted, dates=len(kept),
                games=sum(r["games"] for r in kept), market=sum(r["market"] for r in kept),
                **result(average("within"), average("shape")))


def reports(root):
    pinned("../../decisions/2027-01-01-nhl-publisher-by-date.md", PLAN)
    replay = prior.reports(root)
    ledgers = {}
    for suffix, digest in PINS.items():
        key = "publisher_by_date"+suffix
        body = pinned(key+".csv", digest)
        assert replay[key].encode() == body
        ledgers[suffix] = list(csv.DictReader(body.decode().splitlines()))

    def read(name):
        return list(csv.DictReader(pinned(name, prior.PINS[name]).decode().splitlines()))

    first, second = read("momentum_editions.csv"), read("puckcast_edition_audit.csv")
    games = prior.match(first, second)
    right = index([g for g in second if g["edition"] == "GAME_DAY"], lambda g: g["game_id"])
    output = {suffix: [] for suffix in PINS}
    for source in ("display", "pure"):
        groups, market = defaultdict(list), defaultdict(int)
        for g in games:
            day = g["day"]
            p = D(right[g["game_id"]]["p_home"])*100
            groups[day].append((p+g[source], p))
            market[day] += g["market"]
        days = [dict(source=source, day=d, games=len(rows), market=market[d], **split(rows))
                for d, rows in sorted(groups.items())]
        output["_days"].extend(days)
        for w in ("game", "date"):
            output[""].append(combine(days, w))
            output["_cuts"].extend(combine(days, w, r["day"]) for r in days)
    for suffix, rows in output.items():
        for r, prev in zip(rows, ledgers[suffix], strict=True):
            for k in ("source", "day", "weight", "omitted", "dates", "games", "market"):
                if k in prev:
                    assert str(r[k]) == prev[k]
            assert abs(r["within"]-D(prev["within"])) < D("1e-20")
    return {"publisher_ranks"+suffix: render(rows) for suffix, rows in output.items()}
