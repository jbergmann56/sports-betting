"""Day-0 sampling sensitivity, historical regular-season rolls only. No live cohort."""
from collections import Counter, defaultdict
from datetime import date
from math import fsum, isclose, log, log1p, sqrt
from pathlib import Path
from statistics import fmean

from scipy.stats import t

import day0_forward as f
from slate_composition import monday, write_once

PLAN = "5f1eedfeb1e18fb31862729ca4a83b554ecf5351832cc55d2f3a551b7afa7a2b"
BOARDS = "28a90d0740a4acd18985b40ea5c6c55ca007dbf9092d5f57a81562471a707851"
MARKETS = "f4b0cf68bd78b04eb68a5cd3cf6182dd9aef4487470958b241ec200afba3fc96"
METRICS = "faaf440e3c2428ba34b3a9a386a47e819af1c9ac5fe20d5dec39db647fa952c7"
OCT = "2024-10-07"


def blocks(links):
    # Weeks sharing even one receipt form a single connected component.
    root = {}
    def find(w):
        root.setdefault(w,w)
        while w!=root[w]:
            w = root[w]
        return w
    for weeks in links.values():
        names = {find(w) for w in weeks}
        for w in names:
            root[w] = min(names)
    return {w:find(w) for w in root}


def coverage():
    boards = f.records(f.local(f.HERE/"early_quotes_boards.csv",BOARDS))
    selected = {b["game_id"]:b for b in boards if b["edition"]=="selected"}
    assert len(selected)==sum(b["edition"]=="selected" for b in boards)==218
    links = defaultdict(set)
    for b in boards:
        ref = selected[b["game_id"]]
        assert all(ref[k]==b[k] for k in ("date","season","away","home"))
        links[b["response_sha256"]].add(monday(date.fromisoformat(b["date"])))
    assert len(links)==41 and len(boards)==272
    market = f.records(f.local(f.HERE/"market_coverage_games.csv",MARKETS))
    assert len(market)==12594
    assert {(r["game_id"],r["market"]) for r in market if r["left_quote"]=="PAIRED"}=={
        (g,k) for g in selected for k in f.MARKETS}
    return selected,blocks(links)


def loss(y,p):
    assert y in (0,1) and 0<p<1
    return -log(p) if y else -log1p(-p)


def prepare(db,home):
    if not __debug__:
        raise RuntimeError("Assertions required")
    f.local(f.HERE.parents[1]/"decisions/2026-12-29-nhl-day0-coverage-protocol.md",PLAN)
    tables = f.inputs(db,home/"Downloads",home/"Documents/ChatGPT/Gambling/outputs/NHL_RESEARCH_20261205_RECOVERED")
    counts,sample = f.replay(*tables)
    for name,table in f.render(counts,sample).items():
        assert table==(f.HERE/name).read_text(encoding="utf8")
    ref = f.records(f.local(f.HERE/"day0_forward_metrics.csv",METRICS))
    chosen,components = coverage()
    master = tables[-2]
    for r in sample:
        gid = r["gid"]
        m = master[gid]
        if gid in chosen:
            b = chosen[gid]
            assert (b["date"],b["away"],b["home"])==(r["day"].isoformat(),m["away_abbr"],m["home_abbr"])
        w = r["week"].isoformat()
        r.update(week=w,block=components.get(w,w),covered=int(gid in chosen),
                 source=m[f.source.SOURCES[r["market"]]],book=m["ml_direct_selected_book"] if r["market"]=="ML" else "")
        if not r["push"]:
            a,b = loss(r["y"],r["model"]),loss(r["y"],r["baseline"])
            r.update(model_loss=a,market_loss=b,delta=a-b)
    assert Counter((r["year"],r["market"]) for r in sample if r["covered"])=={
        (2023,"ML"):20,(2023,"PL"):2,(2023,"OU"):2,(2024,"ML"):85,(2025,"ML"):99,(2025,"OU"):22}
    for saved in ref:
        rows = [r for r in sample if saved["market"]==r["market"] and
                (r["year"]>=2024 if saved["season"]=="2024+2025" else str(r["year"])==saved["season"])]
        decisive = [r["delta"] for r in rows if not r["push"]]
        assert len(rows)==int(saved["games"]) and len(decisive)==int(saved["decisive"])
        if decisive:
            assert isclose(fmean(decisive),float(saved["difference"]),abs_tol=1e-10)
    return sample


def split(rows):
    return [[r for r in rows if r["covered"]==c] for c in (1,0)]


def difference(rows):
    yes,no = split(rows)
    if yes and no:
        return fmean(r["delta"] for r in yes)-fmean(r["delta"] for r in no)


def clustered(rows):
    assert len({r["gid"] for r in rows})==len(rows)
    assert all(r["market"]=="ML" and not r["push"] and r["year"] in (2024,2025) for r in rows)
    groups = split(rows)
    assert all(groups)
    out = dict(games=len(rows),gap=difference(rows))
    influence = defaultdict(float)
    for sign,name,part in zip((1,-1),("covered","other"),groups,strict=True):
        out[name] = len(part)
        out[name+"_blocks"] = len({r["block"] for r in part})
        avg = fmean(r["delta"] for r in part)
        for r in part:
            influence[r["block"]] += sign*(r["delta"]-avg)/len(part)
    g = len(influence)
    out["blocks"] = g
    assert abs(fsum(influence.values()))<1e-12
    if min(out["covered_blocks"],out["other_blocks"])<12:
        return out
    se = sqrt(g/(g-1)*fsum(x*x for x in influence.values()))
    if se>1e-15:
        half = t.ppf(.975,g-1)*se
        out.update(se=se,df=g-1,low=out["gap"]-half,high=out["gap"]+half,
                   p=2*t.sf(abs(out["gap"]/se),g-1))
    return out


def stats(rows,denominator):
    keep = [r for r in rows if not r["push"]]
    out = dict(games=len(rows),pushes=len(rows)-len(keep),decisive=len(keep),
               dates=len({r["day"] for r in rows}),weeks=len({r["week"] for r in keep}),
               blocks=len({r["block"] for r in keep}))
    if keep:
        mean = lambda k:fmean(r[k] for r in keep)
        out.update(observed=mean("y"),day0_loss=mean("model_loss"),market_loss=mean("market_loss"),
                   excess=mean("delta"),contribution=fsum(r["delta"] for r in keep)/denominator,
                   day0_bias=mean("model")-mean("y"),market_bias=mean("baseline")-mean("y"))
    return out


def weekly(rows):
    by_week = defaultdict(list)
    for r in rows:
        by_week[r["week"]].append(r)
    table = []
    for w,part in sorted(by_week.items()):
        block, = {r["block"] for r in part}
        a,b = split(part)
        table.append(dict(week=w,block=block,covered=len(a),other=len(b),gap=difference(part),
                          omit_gap=difference([r for r in rows if r["week"]!=w]),
                          pooled_contribution=fsum(r["delta"] for r in part)/len(rows)))
    shared = [r for r in table if r["gap"] is not None]
    out = dict(shared_weeks=len(shared),shared_covered=sum(r["covered"] for r in shared),
               shared_other=sum(r["other"] for r in shared))
    if shared:
        out["within_week"] = fsum(r["gap"]*r["covered"] for r in shared)/out["shared_covered"]
    return table,out


def render(sample):
    metrics,ledger = [],[]
    for k in f.MARKETS:
        for y in (*f.YEARS,"2024+2025"):
            rows = [r for r in sample if r["market"]==k and
                    (r["year"]>=2024 if y=="2024+2025" else r["year"]==y)]
            denom = sum(not r["push"] for r in rows)
            for c,part in zip((1,0),split(rows),strict=True):
                metrics.append(dict(market=k,season_end=y,covered=c,**stats(part,denom)))
    primary = [r for r in sample if r["year"]>=2024 and r["market"]=="ML"]
    assert len(primary)==2622 and all(r["source"]=="SportsbookReview dated multi-book page" and r["book"]
                                      for r in primary)
    result = clustered(primary)
    weeks,sub = weekly(primary)
    assert len(weeks)==56 and OCT in {r["week"] for r in weeks}
    result.update(sub)
    result.update(without_oct=difference([r for r in primary if r["week"]!=OCT]),
                  omit_min=min(r["omit_gap"] for r in weeks),omit_max=max(r["omit_gap"] for r in weeks))
    for r in sample:
        ledger.append(dict(game_id=r["gid"],date=r["day"],week=r["week"],block=r["block"],year=r["year"],
                           role=r["role"],market=r["market"],source=r["source"],ml_book=r["book"],
                           covered=r["covered"],push=r["push"],excess=r.get("delta")))
    return {"groups":metrics,"primary":[result],"weeks":weeks,"games":ledger}


if __name__=="__main__":
    groups = prepare(Path("C:/Github/Sports-Betting/data/gambling.sqlite"),Path.home())
    for name,rows in render(groups).items():
        write_once("day0_coverage_"+name,f.csv_report(rows))
