"""Paired errors, 7-day block sensitivity and exhaustive block bootstrap."""
from csv import DictReader
from datetime import date
from itertools import product
from statistics import mean

from scripts.research.nba.lac import METRICS


def summarize(path):
    with path.open(encoding="utf8") as f:
        rows = list(DictReader(f))
    lac = [r for r in rows if r["lac"] == "True"]
    others = [r for r in rows if r["lac"] == "False"]
    groups = dict(all_lac=lac, reconstructed=[r for r in lac if r["archived"] == "False"],
                  pinned=[r for r in lac if r["archived"] == "True"], controls=others)
    results = {}
    for label, games in groups.items():
        results[label] = {"n": len(games)}
        for metric in METRICS:
            a, b = [[float(r[arm+"_"+metric]) for r in games] for arm in ("split", "unified")]
            diff = [y-x for x, y in zip(a, b)]
            stats = dict(split=mean(a), unified=mean(b), delta=mean(diff),
                         improved=sum(d < 0 for d in diff))
            if label == "all_lac":
                blocks = {}
                for r, d in zip(games, diff):
                    week = (date.fromisoformat(r["day"])-date(2026, 11, 13)).days // 7
                    blocks.setdefault(week, []).append(d)
                draws = sorted(mean(d for i in sample for d in blocks[i])
                               for sample in product(blocks, repeat=len(blocks)))
                stats["block_sizes"] = list(map(len, blocks.values()))
                stats["bootstrap_95"] = [draws[int(p*len(draws))] for p in (.025, .975)]
                stats["omit_one_block"] = [mean(d for j in blocks if i != j for d in blocks[j])
                                           for i in blocks]
            results[label][metric] = stats
    results["max_control_shift"] = {
        k: max(abs(float(r["unified_"+k])-float(r["split_"+k])) for r in others)
        for k in ("Model_Home_Margin", "Predicted_Total", "Structural_Home_Win_P")}
    return results
