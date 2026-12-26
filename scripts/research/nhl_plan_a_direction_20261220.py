"""A3 retrospective conditional direction decomposition. No refit or pricing."""
import json
from math import log
from pathlib import Path
from random import Random
from statistics import fmean

import nhl_plan_a_reliability_20261220 as prior

LOCK = "daaa517903f0a58a63d753f7df7d45810d4b21998349779a0376516e9c71fa50"
READER = "4e626ea08c6f771d28b3a085336ef2fae477d173147d2b6bb5bf854143f2bcc5"
MODELS = (prior.DAY, "Week 8 Structural", "V15 Conditional Count")


def parts(rows):
    """Population moments for paired (observed, probability) rows."""
    y, p = zip(*rows)
    a, b = fmean(y), fmean(p)
    v = fmean((q-b)**2 for q in p)
    association = -2*fmean((q-b)*(r-a) for r, q in rows)
    bias = (b-a)**2
    bs = fmean((q-r)**2 for r, q in rows)
    prior.require(abs(bs - (a*(1-a)+bias+v+association)) < 1e-12, "identity")
    return dict(brier=bs, squared_bias=bias, variance=v, minus_twice_cov=association,
                centered=v+association, log_loss=-fmean(log(q if r else 1-q) for r,q in rows))


def paired(blocks, dates):
    rows = [r for d in dates for r in blocks[d]]
    base, alt = [parts([(r[0],r[i]) for r in rows]) for i in (1,2)]
    return {k:0.0 if abs(alt[k]-base[k]) < 1e-12 else alt[k]-base[k] for k in base}


def shifts(rows):
    differences = [b-a for _,a,b in rows]
    changes = 0
    def order(x):
        return int(x>1e-12)-int(x< -1e-12)
    for i,(_,a,b) in enumerate(rows):
        changes += sum(order(a-c)!=order(b-d) for _,c,d in rows[:i])
    return dict(minimum=min(differences),maximum=max(differences),
                pairs=len(rows)*(len(rows)-1)//2, changed_order_or_tie=changes)


def compare(blocks):
    dates = sorted(blocks)
    rng = Random(20261219)
    point = paired(blocks, dates)
    loo = [paired(blocks, [x for x in dates if x != d]) for d in dates]
    draws = [paired(blocks, rng.choices(dates,k=len(dates))) for _ in range(10000)]
    result = {}
    for k, delta in point.items():
        values = sorted(row[k] for row in draws)
        omissions = [row[k] for row in loo]
        result[k] = dict(delta=delta, nominal95=[values[249],values[9749]],
                         omit_range=[min(omissions),max(omissions)],
                         negative_omissions=sum(x<0 for x in omissions))
    return result


def selected(panel, line):
    rows = []
    for (d,g,t),(l,p,y) in sorted(panel.items()):
        if t != "OU "+prior.DAY or l != line or y == 1:
            continue
        probs = []
        for model in MODELS:
            other,q,z = panel[d,g,"OU "+model]
            prior.require((other,z)==(line,y) and 0 <= q[1] < 1, "pair")
            probs.append(q[0]/(1-q[1]))
        rows.append((d,int(y==0),*probs))
    return rows


def analyze(private, results):
    root = Path(results)
    prior.checked(Path(prior.__file__).read_bytes(), READER)
    lock = json.loads(prior.checked((root/"2026-12-20-nhl-plan-a-reliability.json").read_bytes(),LOCK))
    panel,_,meta = prior.forecasts(Path(private),root)
    prior.require(all(meta[k]==lock[k] for k in meta), "panel or provenance")
    out = dict(**meta, lock_sha256=LOCK, reader_sha256=READER,
               method="Retrospective conditional Over, equal games, paired whole dates, 10000 draws seed 20261219",
               lines={})
    for line in (6.0,6.5):
        rows = selected(panel,line)
        detail = dict(n=len(rows),overs=sum(r[1] for r in rows),dates=len(set(r[0] for r in rows)))
        for i,m in enumerate(MODELS,2):
            ref = lock["diagnostics"][f"direction_{line}"][m]
            sample = [(r[1],r[i]) for r in rows]
            stats = parts(sample)
            prior.require((detail["n"],detail["overs"],detail["dates"]) ==
                          (ref["n"],ref["events"],ref["dates"]), "coverage")
            prior.require(abs(stats["brier"]-ref["brier"])<1e-12 and
                          abs(stats["log_loss"]-ref["log"])<1e-12, "loss")
            stats["mean_error"] = fmean(q-y for y,q in sample)
            if i>2:
                blocks = {}
                for r in rows:
                    blocks.setdefault(r[0],[]).append((r[1],r[2],r[i]))
                stats["vs_day0"] = compare(blocks)
                stats["shift"] = shifts([r for block in blocks.values() for r in block])
            detail[m] = stats
        out["lines"][str(line)] = detail
    return out
