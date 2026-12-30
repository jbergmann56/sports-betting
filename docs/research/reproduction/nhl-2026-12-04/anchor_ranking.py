"""Same-date retrospective concordance. No issuance claims or model fitting."""
from collections import defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
import sys

from scipy.stats import rankdata

import anchor_margin as margin
from anchor_season import NAMES
from count_forward import HERE, local, records, table
from november_linkage import write_once

PLAN = "fad8642ace65ae5b089381923670c92a2bda0ae1c51308f9d7ab051d5e25a40f"
GAMES = "d282cfe1b955ec1eb2ba4368785b56dbba49f2cb9106e9d53ee4abe9ed37136d"
REFERENCE = "market_fair"
METHODS = ("pooled","equal_date")


def inputs():
    local(HERE/"../../decisions/2026-12-29-nhl-anchor-ranking-protocol.md",PLAN)
    games = records(local(HERE/"anchor_season_games.csv",GAMES))
    quotes,_ = margin.inputs()
    original = margin.am.index(games)
    assert len(original)==8394 and len(margin.am.index(quotes))==326
    for r in quotes:
        assert all(r[k]==v for k,v in original[r["game_id"],r["market"]].items())
        assert r["price_id"] and r["other_price_id"] and r["price_id"]!=r["other_price_id"]
        assert r["block"] and r["forecast_issuance"]=="UNVERIFIED" and r["replay"]=="BLOCKED"
    return dict(full=games,matched=quotes)


def compare(x,y):
    return int(x>y)-int(x<y)


def evaluate(rows,field):
    p = [float(x[field]) for x in rows]
    y = [int(x["observed"]) for x in rows]
    assert len(rows)==len({r["game_id"] for r in rows})>0
    assert all(0<x<1 for x in p) and set(y)<={0,1}
    yes = [i for i,v in enumerate(y) if v]
    no = [i for i,v in enumerate(y) if not v]
    pairs = [compare(p[i],p[j]) for i in yes for j in no]
    n = len(yes)
    wins,ties = pairs.count(1),pairs.count(0)
    ranks = rankdata(p,method="average")
    assert 2*sum(ranks[i] for i in yes)-n*(n+1)==2*wins+ties
    return dict(positive=n,negative=len(no),pairs=len(pairs),wins=wins,losses=pairs.count(-1),
                ties=ties,score=(wins+ties/2)/len(pairs) if pairs else None)


def disagreements(rows,a,b):
    total = changed = flipped = tied = mixed = changed_mixed = 0
    for x,y in combinations(rows,2):
        u,v = [compare(float(x[k]),float(y[k])) for k in (a,b)]
        total += 1
        changed += u!=v
        flipped += u*v<0
        tied += (u==0)!=(v==0)
        if x["observed"]!=y["observed"]:
            mixed += 1
            changed_mixed += u!=v
    assert changed==flipped+tied
    return dict(first=a,second=b,all_pairs=total,disagreements=changed,flips=flipped,
                tie_changes=tied,opposite_outcomes=mixed,changed_opposite=changed_mixed)


def aggregate(days):
    eligible = [r for r in days if r["pairs"]]
    stats = {k:sum(r[k] for r in days) for k in ("games","positive","negative","pairs","wins","losses","ties")}
    assert stats["wins"]+stats["losses"]+stats["ties"]==stats["pairs"]
    out = dict(**stats,dates=len(days),eligible_dates=len(eligible),
               weeks=len({r["week"] for r in days}),eligible_weeks=len({r["week"] for r in eligible}),
               groups=len({r["block"] for r in days}),eligible_groups=len({r["block"] for r in eligible}))
    out["pooled"] = Fraction(2*stats["wins"]+stats["ties"],2*stats["pairs"]) if eligible else None
    out["equal_date"] = sum(Fraction(2*r["wins"]+r["ties"],2*r["pairs"]) for r in eligible)/len(eligible) if eligible else None
    return out


def relative(model,market):
    assert all(model[k]==market[k] for k in ("games","dates","pairs","positive","negative","eligible_dates"))
    return {k:model[k]-market[k] if model[k] is not None else None for k in METHODS}


def sensitivity(full,omitted,center):
    report = dict(omissions=len(omitted))
    for k in METHODS:
        valid = [x[k] for x in omitted if x[k] is not None]
        v = full[k]
        report.update({k:v,"min_"+k:min(valid,default=None),"max_"+k:max(valid,default=None),
                       "unavailable_"+k:len(omitted)-len(valid),
                       "reversals_"+k:sum((x-center)*(v-center)<0 for x in valid) if v is not None else None,
                       "at_center_"+k:valid.count(center)})
    return report


def numeric(r):
    return {k:float(v) if isinstance(v,Fraction) else v for k,v in r.items()}


def study(sample,scope,year,market,out):
    by_date = defaultdict(list)
    for r in sample:
        by_date[r["date"]].append(r)
    fields = list(NAMES)+([REFERENCE] if scope=="matched" else [])
    daily = defaultdict(list)
    base = dict(scope=scope,year=year,market=market)
    for day,rows in sorted(by_date.items()):
        weeks = {r["week"] for r in rows}
        blocks = {r["block"] for r in rows} if scope=="matched" else weeks
        assert len(weeks)==len(blocks)==1
        key = dict(**base,date=day,week=next(iter(weeks)),block=next(iter(blocks)),games=len(rows))
        for field in fields:
            result = dict(**key,model=field,**evaluate(rows,field))
            daily[field].append(result)
            out["dates"].append(result)
        for a,b in combinations(NAMES,2):
            out["ordering"].append(dict(**key,**disagreements(rows,a,b)))
    groups = sorted({x["block"] for x in daily["anchor"]})
    assert len(groups)==(margin.am.GROUPS[int(year)][market] if scope=="matched" else
                         {"2024":38,"2025":37}[year])
    levels = {}
    for field in fields:
        fixed = {w:aggregate([r for r in daily[field] if r["block"]!=w]) for w in [""]+groups}
        levels[field] = fixed
        for w,r in fixed.items():
            key = dict(**base,model=field)
            if not w:
                out["summary"].append(numeric(dict(**key,**r)))
            else:
                out["omissions"].append(numeric(dict(**key,omitted=w,**r)))
        out["ranges"].append(numeric(dict(**key,comparison="level",
            **sensitivity(fixed[""],[fixed[w] for w in groups],Fraction(1,2)))))
    if scope=="matched":
        for field in NAMES:
            diffs = {w:relative(v,levels[REFERENCE][w]) for w,v in levels[field].items()}
            for w,r in diffs.items():
                out["differences"].append(numeric(dict(**base,model=field,omitted=w,
                    pairs=levels[field][w]["pairs"],eligible_dates=levels[field][w]["eligible_dates"],**r)))
            out["ranges"].append(numeric(dict(**base,model=field,comparison="minus_market",
                **sensitivity(diffs[""],[diffs[w] for w in groups],0))))


def run():
    if not __debug__:
        raise RuntimeError("Assertions required")
    out = {k:[] for k in ("dates","ordering","summary","omissions","differences","ranges")}
    for scope,rows in inputs().items():
        for year in ("2024","2025"):
            for market in ("ML","PL","OU"):
                sample = [r for r in rows if r["year"]==year and r["market"]==market]
                target = margin.am.reference.COUNTS[int(year)][market] if scope=="matched" else (
                    1400 if year=="2024" else 1398)
                assert len(sample)==target
                study(sample,scope,year,market,out)
    assert len(out["summary"])==42 and len(out["ranges"])==60
    return out


if __name__=="__main__":
    for name,rows in run().items():
        body = table(rows)
        print(name,len(rows),sha256(body.encode()).hexdigest())
        if "--save" in sys.argv:
            write_once("anchor_ranking_"+name,body)
