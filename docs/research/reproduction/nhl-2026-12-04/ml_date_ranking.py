"""Within-date concordance on locked historical home moneylines."""
from collections import defaultdict
from fractions import Fraction
from itertools import product
from pathlib import Path
import sys

from ml_brier_dates import (HERE, LABELS, MARKET, MODELS, local, records, reports as previous,
                            sample, table, write_once)

PLAN = "0ee0047df9727556e423bbd4439ed754d27a5d659d19745cdab9a632f4f2fba6"
INPUTS = {
    "ml_brier_dates": "3e3fe48f4254a7202e3b228d73529c776efe396862b520f09d652092e86109cc",
    "ml_brier_dates_blocks": "63ec98452b4a18e27f115eaee4a9cf983627dcaae3d56fc53676e3a2086f7dcd",
}
KEYS = ("season", "role", "sample", "home_line", "model")
EMPTY = "NO_OPPOSITE_OUTCOMES"


def by_date(games, model):
    assert model in MODELS and len({g["game"] for g in games}) == len(games)
    days = defaultdict(list)
    for g in games:
        assert g["date"] and g["won"] in (0, 1)
        assert all(0 < g[k] < 1 for k in (model, MARKET))
        days[g["date"]].append(g)
    rows = []
    for day, group in sorted(days.items()):
        block, = {g["block"] for g in group}
        wins = [g for g in group if g["won"]]
        losses = [g for g in group if not g["won"]]
        pairs = list(product(wins, losses))
        row = dict(date=day, block=block, n=len(group), home_wins=len(wins), pairs=len(pairs),
                   status="OK" if pairs else EMPTY)
        for source, k in (("model", model), ("market", MARKET)):
            row[source+"_correct"] = sum(w[k] > l[k] for w, l in pairs)
            row[source+"_ties"] = sum(w[k] == l[k] for w, l in pairs)
        rows.append(row)
    return rows


def points(row, source):
    return row[source+"_correct"] + Fraction(row[source+"_ties"], 2)


def aggregate(days):
    eligible = [d for d in days if d["pairs"]]
    pairs = sum(d["pairs"] for d in eligible)
    row = dict(n=sum(d["n"] for d in days), home_wins=sum(d["home_wins"] for d in days),
               dates=len(days), eligible_dates=len(eligible), excluded_dates=len(days)-len(eligible),
               games_used=sum(d["n"] for d in eligible), pairs=pairs,
               eligible_blocks=len({d["block"] for d in eligible}), status="OK" if pairs else EMPTY)
    for source in ("model", "market"):
        for k in ("_correct", "_ties"):
            row[source+k] = sum(d[source+k] for d in eligible)
    for weighting in ("pair", "date"):
        scores = []
        for source in ("model", "market"):
            if pairs:
                if weighting == "pair":
                    score = points(row, source)/pairs
                else:
                    score = sum(points(d, source)/d["pairs"] for d in eligible)/len(eligible)
                scores.append(score)
            row[weighting+"_"+source] = float(score) if pairs else ""
        row[weighting+"_gap"] = float(scores[0]-scores[1]) if pairs else ""
    return row


def reports(root):
    local(HERE/"../../decisions/2026-12-31-nhl-ml-brier-dates-results.md", PLAN)
    games = sample(root)
    pinned = previous(root)
    outputs, detail = [[], []], []
    for index, (name, digest) in enumerate(INPUTS.items()):
        refs = records(local(HERE/(name+".csv"), digest))
        assert refs == records(pinned[name].encode())
        for r in refs:
            key = {k: r[k] for k in KEYS}
            assert LABELS[r["sample"]] == r["home_line"] and bool(r["omitted"]) == bool(index)
            keep = [g for g in games if g["season"] == r["season"] and g["block"] != r["omitted"]
                    and (r["sample"] == "all" or g["paired"] == (r["sample"] == "paired"))]
            days = by_date(keep, r["model"])
            row = aggregate(days)
            assert all(row[k] == int(r[k]) for k in ("n", "dates", "home_wins"))
            assert len({d["block"] for d in days}) == int(r["blocks"])
            if not index:
                detail.extend({**key, **d} for d in days)
            outputs[index].append(dict(**key, omitted=r["omitted"], **row))
    summary, cuts = outputs
    assert len(summary) == 18 and len(cuts) == 162
    for r in summary:
        group = [c for c in cuts if all(c[k] == r[k] for k in KEYS)]
        assert sum(r["n"]-c["n"] for c in group) == r["n"]
        assert sum(r["pairs"]-c["pairs"] for c in group) == r["pairs"]
        changed = [c for c in group if c["pairs"] < r["pairs"]]
        assert len(changed) == r["eligible_blocks"]
        r["empty_cuts"] = sum(not c["pairs"] for c in changed)
        for k in ("pair_gap", "date_gap"):
            gaps = [c[k] for c in changed if c["pairs"]]
            r[k+"_min"] = min(gaps, default="")
            r[k+"_max"] = max(gaps, default="")
            r[k+"_positive"] = sum(x > 0 for x in gaps)
    return {"ml_date_ranking": table(summary), "ml_date_ranking_blocks": table(cuts),
            "ml_date_ranking_days": table(detail)}


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Assertions required")
    assert len(sys.argv) == 2 or (len(sys.argv) == 3 and sys.argv[2] == "--save")
    for name, body in reports(Path(sys.argv[1])).items():
        print(name, len(body.splitlines())-1)
        if len(sys.argv) == 3:
            write_once(name, body)
