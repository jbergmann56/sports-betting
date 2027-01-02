"""Partition locked historical ML Brier differences by official game date."""
from collections import defaultdict
from math import fsum
from pathlib import Path
import sys

from ml_brier_parts import (HERE, LABELS, MARKET, MODELS, local, records, reports as prior,
                            sample, table, write_once)

PLAN = "3d291c8ce3f088210827f08322b78ea709f5a49a0c5e60d2d428f0cba6709142"
INPUTS = {
    "ml_brier_parts": "8fa232299b2ffe041b50b1de50a96f47f49970486be937c070c58a8a2e38c7d2",
    "ml_brier_parts_blocks": "ad9bb3654203b932d70a650d77cea20557641709741d7a78335644f474c4fa70",
}
TERMS = ("variance_term", "covariance_term", "centered_gap")


def partition(games, model):
    n = len(games)
    assert n and len({g["game"] for g in games}) == n and model in MODELS
    days = defaultdict(list)
    for g in games:
        assert g["date"] and g["won"] in (0, 1)
        assert all(0 < g[k] < 1 for k in (model, MARKET))
        days[g["date"]].append(g)
    singles = sum(len(v) == 1 for v in days.values())
    row = dict(dates=len(days), singleton_dates=singles, games_multi=n-singles)
    actual = fsum(g["won"] for g in games)/n
    for name, key in (("model", model), ("market", MARKET)):
        mean = fsum(g[key] for g in games)/n
        within, between = [], []
        for day in days.values():
            a = fsum(g[key] for g in day)/len(day)
            b = fsum(g["won"] for g in day)/len(day)
            within.extend((g[key]-a, g["won"]-b) for g in day)
            between.extend([(a-mean, b-actual)]*len(day))
        for level, points in (("within", within), ("between", between)):
            prefix = level+"_"+name+"_"
            row[prefix+"variance"] = fsum(p*p for p, y in points)/n
            row[prefix+"covariance"] = fsum(p*y for p, y in points)/n
            row[prefix+"centered"] = fsum((p-y)**2 for p, y in points)/n
    for level in ("within_", "between_"):
        for term, moment, weight in zip(TERMS, ("variance", "covariance", "centered"), (1, -2, 1)):
            row[level+term] = weight*(row[level+"model_"+moment]-row[level+"market_"+moment])
        assert abs(row[level+TERMS[0]]+row[level+TERMS[1]]-row[level+TERMS[2]]) < 1e-12
    return row


def rebuild(games, ref):
    label = ref["sample"]
    assert LABELS[label] == ref["home_line"]
    keep = [g for g in games if g["season"] == ref["season"] and g["block"] != ref["omitted"]
            and (label == "all" or g["paired"] == (label == "paired"))]
    assert len(keep) == int(ref["n"]) and sum(g["won"] for g in keep) == int(ref["home_wins"])
    assert len({g["block"] for g in keep}) == int(ref["blocks"])
    parts = partition(keep, ref["model"])
    for k in parts:
        if k.startswith("within_"):
            other = k.removeprefix("within_")
            assert abs(parts[k]+parts["between_"+other]-float(ref[other])) < 1e-12
    assert abs(float(ref["gap"])-float(ref["mean_term"])-parts["within_centered_gap"]
               -parts["between_centered_gap"]) < 1e-12
    keys = ("season", "role", "sample", "home_line", "model", "omitted", "n", "home_wins",
            "blocks", "mean_term", "centered_gap", "gap")
    return {**{k: ref[k] for k in keys}, **parts}


def reports(root):
    local(HERE/"../../decisions/2026-12-31-nhl-ml-brier-parts-results.md", PLAN)
    games = sample(root)
    base = prior(root)
    outputs = []
    for name, digest in INPUTS.items():
        refs = records(local(HERE/(name+".csv"), digest))
        assert refs == records(base[name].encode())
        outputs.append([rebuild(games, r) for r in refs])
    summary, cuts = outputs
    assert len(summary) == 18 and len(cuts) == 162
    for row in summary:
        changed = [r for r in cuts if all(r[k] == row[k] for k in ("season", "sample", "model"))
                   and int(r["n"]) < int(row["n"])]
        assert len(changed) == int(row["blocks"])
        for level in ("within_", "between_"):
            for term in TERMS:
                k = level+term
                values = [r[k] for r in changed]
                row[k+"_min"] = min(values)
                row[k+"_max"] = max(values)
                row[k+"_negative"] = sum(v < 0 for v in values)
    return {"ml_brier_dates": table(summary), "ml_brier_dates_blocks": table(cuts)}


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Assertions required")
    assert len(sys.argv) == 2 or (len(sys.argv) == 3 and sys.argv[2] == "--save")
    for name, body in reports(Path(sys.argv[1])).items():
        print(name, len(body.splitlines())-1)
        if len(sys.argv) == 3:
            write_once(name, body)
