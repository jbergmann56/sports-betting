"""Fixed-sample NHL single-club influence diagnostics. No fitting or new tests of significance."""
from collections import defaultdict
from hashlib import sha256
from math import fsum, log
import sys

import anchor_margin as margin
from count_forward import HERE, local, table
from november_linkage import write_once

PLAN = "103fadbea394d6b64be70560011d27cd1992e9f8d3bb9741c597f6b8ec0c073b"
PINS = dict(pairs="eb1b97c7a075d85f348e9815994ae296a219694ab4a06aefa74bd5be2a1defef",
            summary="d4973128eecd53e9641940fbbb5c0847ee550223b752f63ede161a2138c9d277",
            comparisons="3090a2f302c04a31ca3523cb35a095f9ddcc4beefc554c8ffced020f440ed3f0")
METRICS = ("log_loss","brier","model_bias","reference_bias")


def inputs():
    local(HERE/"../../decisions/2026-12-29-nhl-anchor-club-protocol.md",PLAN)
    reports = margin.run()
    for k,pin in PINS.items():
        assert table(reports[k]).encode()==local(HERE/f"anchor_margin_{k}.csv",pin)
    return reports["pairs"],reports["comparisons"]


def scores(r,model,reference):
    p,q,y = float(r[model]),float(r[reference]),int(r["observed"])
    assert 0<p<1 and 0<q<1 and y in (0,1)
    diff = log(q)-log(p) if y else log(1-q)-log(1-p)
    return dict(log_loss=diff,brier=(p-y)**2-(q-y)**2,model_bias=p-y,reference_bias=q-y)


def groups(rows):
    teams,blocks = defaultdict(set),defaultdict(set)
    assert len(rows)==len({r["game_id"] for r in rows})>1
    for i,r in enumerate(rows):
        assert r["away"] and r["home"] and r["home"]!=r["away"] and r["block"]
        for t in (r["away"],r["home"]):
            teams[t].add(i)
        blocks[r["block"]].add(i)
    assert sum(map(len,teams.values()))==2*len(rows)
    return teams,blocks


def avg(values,idx,k):
    assert idx
    return fsum(values[i][k] for i in idx)/len(idx)


def audit(rows,c):
    model, = [k for k,v in margin.am.anchor_season.NAMES.items() if v==c["model"]]
    key = {k:c[k] for k in ("year","market","model","method","games","groups")}
    teams,blocks = groups(rows)
    assert len(rows)==c["games"] and len(blocks)==c["groups"]
    values = [scores(r,model,c["method"]) for r in rows]
    all_ids = set(range(len(rows)))
    base = {k:avg(values,all_ids,k) for k in METRICS}
    assert abs(base["log_loss"]-c["mean"])<1e-14
    linked = [avg(values,all_ids-idx,"log_loss") for idx in blocks.values()]
    if c["year"]==2025:
        assert abs(min(linked)-c["omit_min"])<1e-14 and abs(max(linked)-c["omit_max"])<1e-14
    detail = []
    for team,idx in sorted(teams.items()):
        left = all_ids-idx
        result = dict(**key,omitted=team,removed=len(idx),retained=len(left),
                      retained_groups=sum(bool(b & left) for b in blocks.values()))
        for k,full in base.items():
            keep,excluded = avg(values,left,k),avg(values,idx,k)
            assert abs((keep*len(left)+excluded*len(idx))/len(values)-full)<1e-14
            result.update({f"full_{k}":full,f"retained_{k}":keep,f"excluded_{k}":excluded})
        detail.append(result)
    assert sum(d["removed"] for d in detail)==2*len(rows)
    summary = dict(**key,clubs=len(detail),min_games=min(d["retained"] for d in detail),
                   min_groups=min(d["retained_groups"] for d in detail),
                   block_low=min(linked),block_high=max(linked),
                   block_stable=all(x*base["log_loss"]>0 for x in linked))
    for k,full in base.items():
        v = [d["retained_"+k] for d in detail]
        summary.update({f"full_{k}":full,f"min_{k}":min(v),f"max_{k}":max(v),
                        f"max_shift_{k}":max(abs(x-full) for x in v),
                        f"reversals_{k}":sum(x*full<0 for x in v),f"ties_{k}":v.count(0.)})
    summary["club_stable"] = all(d["retained_log_loss"]*base["log_loss"]>0 for d in detail)
    return detail,summary


def run():
    if not __debug__:
        raise RuntimeError("Assertions required")
    rows,contrasts = inputs()
    details,summary = [],[]
    for c in contrasts:
        subset = [r for r in rows if int(r["year"])==c["year"] and r["market"]==c["market"]]
        data,stats = audit(subset,c)
        details.extend(data)
        summary.append(stats)
    assert len(summary)==54 and sum(d["removed"] for d in details)==326*2*9
    return dict(detail=details,summary=summary)


if __name__=="__main__":
    for name,rows in run().items():
        body = table(rows)
        print(name,len(rows),sha256(body.encode()).hexdigest())
        if "--save" in sys.argv:
            write_once("anchor_club_"+name,body)
