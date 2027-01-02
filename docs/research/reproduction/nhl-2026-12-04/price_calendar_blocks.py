"""Delete one occupied date, calendar week or season. Fixed archive groups only."""
from collections import Counter, defaultdict
from datetime import date
from hashlib import sha256
from pathlib import Path
import sys

import price_group_support as ps
from slate_composition import HERE, local, csv_report, write_once, monday

PLAN = "d883cc159655a96e0be07bdcbb6f632938cf5ad5aa58f7fb6974b00ec39ec798"
PINS = {
    "summary":"a1f54db65ab1bc041475923d00d6660ce81e877a055d66696203df7a72482dea",
    "groups":"a0bb03bb224ed018cf28154fc7ea8e39fa4882e08060fdcafb3281bd42684fae",
    "years":"4b1a5aac126dc2261fdc23742bc9f289c689b9fae4395196abb9f746ae8c9519",
    "records":"ec047f6cbface7b916a27de8866827b7083e061e6cd828bc7c9378d499655562",
    "flags":"9bd8a2913c3ac42b202db37f420657b92a7b1d7155fce950bf74813dc304766f",
}
BLOCKS = ("date","week","season")


def remove(counts):
    n = sum(counts.values())
    assert n and all(x>0 for x in counts.values())
    worst = max(counts.values())
    losses = [str(k) for k,v in counts.items() if ps.crossed(n,n-v)]
    return dict(blocks=len(counts),largest=worst,minimum=n-worst,empty_cases=sum(v==n for v in counts.values()),
                worst_blocks=" ".join(sorted(str(k) for k,v in counts.items() if v==worst)),
                crossing_cases=len(losses),crossing_blocks=" ".join(sorted(losses)),
                equivalent=round(n*n/sum(v*v for v in counts.values()),5))


def labels(r):
    d = date.fromisoformat(r["date"])
    return dict(date=d.isoformat(),week=monday(d),season=r["season_end"])


def audit_market(m,context,prior):
    ids,members,tests = ps.verify_track(m,context)
    clock = {r["game_id"]:labels(r) for r in context[1][ps.reg.BASE] if r["game_id"] in ids}
    chosen = defaultdict(set)
    for y,gid,key,n in tests:
        if y==2025:
            assert gid not in chosen[key]
            chosen[key].add(gid)
    table = {x["group"]:x for x in prior if x["market"]==m and x["scenario"]=="union"}
    assert len(table)==len(members)
    detail,summary,exposures = [],[],[]
    for scenario in ("original","union"):
        omitted = {gid for gid,(y,key,f) in ids.items() if scenario=="union" and f["union"]}
        for block in BLOCKS:
            layer = []
            for key,group in sorted(members.items()):
                name = " | ".join(key)
                ref = table[name]
                retained = group-omitted
                assert len(retained)==int(ref["before" if scenario=="original" else "remaining"])
                assert len(chosen[key])==int(ref["test_records"])
                counts = Counter(clock[i][block] for i in retained)
                item = remove(counts)
                if block=="season":
                    assert len(counts)==int(ref["seasons_before" if scenario=="original" else "seasons_after"])
                layer.append(dict(market=m,sample=scenario,block=block,group=name,n=len(retained),
                                  qualified=int(len(retained)>=ps.reg.LIMIT),test_records=len(chosen[key]),**item))
                if item["crossing_cases"]:
                    for gid in sorted(chosen[key]):
                        exposures.append(dict(market=m,sample=scenario,block=block,game_id=gid,group=name,
                                              n=len(retained),minimum=item["minimum"],cases=item["crossing_cases"]))
            assert sum(x["test_records"] for x in layer)==sum(y==2025 for y,*_ in tests)
            assert sum(x["n"] for x in layer)==3*(len(ids)-len(omitted))
            detail.extend(layer)
            valid = [x for x in layer if x["qualified"]]
            exposed = [x for x in valid if x["crossing_cases"]]
            summary.append(dict(market=m,sample=scenario,block=block,qualified=len(valid),
                                groups_at_risk=len(exposed),single_block=sum(x["blocks"]==1 for x in valid),
                                deletion_cases=sum(x["blocks"] for x in valid),
                                crossings=sum(x["crossing_cases"] for x in exposed),
                                historical_games=sum(x["test_records"] for x in exposed),
                                smallest_remaining=min(x["minimum"] for x in valid),
                                smallest_used_remaining=min(x["minimum"] for x in valid if x["test_records"])))
    return detail,summary,exposures


def run(home):
    if not __debug__:
        raise RuntimeError("Assertions required")
    local(HERE/"../../decisions/2026-12-29-nhl-price-block-protocol.md",PLAN)
    context = ps.load(home)
    original = defaultdict(list)
    for m in ps.PREFIX:
        for k,values in ps.summarize(m,*ps.verify_track(m,context)).items():
            original[k].extend(values)
    for k,h in PINS.items():
        assert csv_report(original[k]).encode()==local(HERE/("price_group_support_"+k+".csv"),h)
    result = defaultdict(list)
    for m in ps.PREFIX:
        detail,summary,exposures = audit_market(m,context,original["groups"])
        result["groups"].extend(detail)
        result["summary"].extend(summary)
        result["exposures"].extend(exposures)
    assert len(result["groups"])==94*6
    return dict(result)


if __name__=="__main__":
    for name,rows in run(Path.home()).items():
        data = csv_report(rows)
        print(name,len(rows),sha256(data.encode()).hexdigest())
        if "--save" in sys.argv:
            write_once("price_calendar_"+name,data)
