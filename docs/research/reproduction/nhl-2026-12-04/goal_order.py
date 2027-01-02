"""Forecast concordance by enrolled line, excluding all outcomes."""
from collections import Counter
from decimal import Decimal as D
from itertools import combinations
from pathlib import Path
import sys

from count_forward import HERE, local, table
from november_linkage import write_once
import goal_v15

PLAN = "ae883e17cad256dda71ac6fab83e05589d3d39133b149edb806ed462120db39a"
PINS = {
    "coverage":"5a7c185469637a98afc0df87e6a76264b366b8472d6626573befc16d685da9dd",
    "games":"aef06e980620e91599603e8e8e070d41eedcdaf23e86e5d0d731d0f82572869c",
    "summary":"60a6e1e7c7da49e26758775686433bdb9ef1ca33a9ab5c9c08862908e958a1c9",
}
MODELS = ("vp","vm","pm")


def pairs(games):
    assert len(set(g["game_id"] for g in games))==len(games)
    for a,b in combinations(sorted(games,key=lambda g:g["game_id"]),2):
        if a["day"]!=b["day"]:
            continue
        line = "equal" if D(a["line"])==D(b["line"]) else "different"
        row = dict(day=a["day"],first=a["game_id"],second=b["game_id"],
                   line1=a["line"],line2=b["line"],group=line)
        for k in "vpm":
            x,y = D(a[k]),D(b[k])
            assert x.is_finite() and y.is_finite() and min(x,y)>0
            row[k] = int(x>y)-int(x<y)
        for name in MODELS:
            l,r = (row[k] for k in name)
            if l and r:
                row[name] = "agree" if l==r else "reverse"
            elif not (l or r):
                row[name] = "both_tie"
            else:
                row[name] = "left_tie" if not l else "right_tie"
        yield row


def counts(rows,name):
    c = Counter(r[name] for r in rows)
    n = len(rows)
    out = {k:c[k] for k in ("agree","reverse","left_tie","right_tie","both_tie")}
    assert sum(out.values())==n
    return dict(n=n,**out,score=D(c["agree"]-c["reverse"])/n if n else None,
                status="OK" if n else "UNDEFINED_EMPTY")


def summarize(rows,days,omit=""):
    kept = [r for r in rows if omit not in (r["first"],r["second"])]
    for group in ("equal","different"):
        part = [r for r in kept if r["group"]==group]
        for name in MODELS:
            key = dict(omit=omit,group=group,models=name)
            scores = []
            for day in days:
                daily = counts([r for r in part if r["day"]==day],name)
                scores.append(daily["score"])
                yield dict(**key,day=day,**daily,date_average=None,date_status="DAILY")
            avg = sum(scores)/len(days) if days and None not in scores else None
            yield dict(**key,day="pooled",**counts(part,name),date_average=avg,
                       date_status="OK" if avg is not None else "UNDEFINED_DATE")


def run(root,data):
    local(HERE/"../../decisions/2026-12-30-nhl-goal-order-protocol.md",PLAN)
    parent = goal_v15.run(root,data)
    for key,digest in PINS.items():
        assert table(parent[key]).encode()==local(HERE/("goal_v15_"+key+".csv"),digest)
    games = parent["games"]
    assert Counter(g["day"] for g in games)=={"2026-12-29":11,"2026-12-30":5}
    days = sorted(set(g["day"] for g in games))
    ledger = list(pairs(games))
    full = list(summarize(ledger,days))
    exclusions = []
    for g in games:
        trial = list(summarize(ledger,days,g["game_id"]))
        for r,b in zip(trial,full,strict=True):
            assert all(r[k]==b[k] for k in ("day","group","models"))
            for key in ("score","date_average"):
                r[key+"_change"] = r[key]-b[key] if None not in (r[key],b[key]) else None
        exclusions.extend(trial)
    return dict(pairs=ledger,summary=full,omissions=exclusions)


if __name__=="__main__":
    for name,rows in run(Path(sys.argv[1]),Path(sys.argv[2])).items():
        print(name,len(rows))
        if "--save" in sys.argv:
            write_once("goal_order_"+name,table(rows))
