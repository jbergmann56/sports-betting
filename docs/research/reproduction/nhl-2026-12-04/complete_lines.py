"""Comparison at the actual posted totals on whole, time-qualified dates."""
from collections import defaultdict
from datetime import datetime
from math import log
from pathlib import Path

import numpy as np
from threadpoolctl import threadpool_limits

import mean_attribution as a
import mean_ratio as m
import slate_starts as s
import tie_offset as t
from count_forward import HERE, calibration, holm, local, price, records, table
from november_linkage import write_once

PINS = {"reports":"c21ccafaeefb2692aecb577e34584d7ddb4a47c0eb204455d57f606d0729b656",
        "dates":"693ed06351668e9c60540abb45b2be47623088adbd12cf73e0bec2f7000cf5e8",
        "games":"b76b72f3ed8b8080294cdf4de03b98f2da3058cb222f63276ab641428ef8d958"}


def inventory(root):
    data = s.audit(root)
    for k,rows in zip(PINS,data,strict=True):
        assert table(rows).encode()==local(HERE/("slate_starts_"+k+".csv"),PINS[k])
    _,dates,boards = data
    primary = {(r["game_id"],r["capture"],r["response"]):r for r in boards if r["primary"]}
    out = []
    seen = set()
    for q in s.ed.read("edition_market_pairs"):
        key = s.key(q)
        if key not in primary:
            continue
        g = primary[key]
        assert g["event"]==q["event_id"] and g["feature_ready"] and g["before_both"]
        assert (g["game_id"],q["market"]) not in seen
        seen.add((g["game_id"],q["market"]))
        out.append(dict(**q,first_scheduled=g["first_scheduled"],first_reported=g["first_reported"],
                        seconds_to_first=g["lead_to_first"],seconds_to_start=g["reported_lead"],
                        input_ready=g["feature_ready"]))
    assert len(out)==390 and len(primary)==130
    for d in dates:
        chosen = [q for q in out if q["date"]==d["date"]]
        assert len(chosen)==d["primary_games"]*3
        if chosen:
            assert len({(q["response_sha256"],q["capture_utc"]) for q in chosen})==1
            assert len({q["game_id"] for q in chosen})==d["scheduled"]
    return out


def models(root):
    local(HERE/"../../decisions/2026-12-29-nhl-mean-ratio-protocol.md",m.PLAN)
    local(HERE/"../../decisions/2026-12-29-nhl-tie-offset-protocol.md",t.PROTOCOL)
    fits,rows,parent = t.project(root)
    assert table(rows).encode()==local(HERE/"tie_offset_forecasts.csv",m.shape.FORECAST)
    source = t.market_rows(root,parent)
    assert table(source).encode()==local(HERE/"tie_offset_quotes.csv",m.shape.QUOTE)
    _,games,projected = m.compute(fits,rows,parent)
    quotes,_,_,_ = m.market(source,projected)
    assert table(games).encode()==local(HERE/"mean_ratio_forecasts.csv",a.ROWS)
    assert table(quotes).encode()==local(HERE/"mean_ratio_quotes.csv",a.QUOTES)
    return projected,quotes


def connect(pairs,projected,quotes):
    original = {q["game_id"]:q for q in quotes}
    result = []
    for p in pairs:
        if p["market"]!="OU" or p["season"]=="2022-23":
            continue
        i = int(p["game_id"])
        old = original[i]
        assert (p["side"],p["other"])==("O","U")
        line = float(p["handicap"])
        assert line==float(p["other_handicap"])==old["line"]
        o,u = price(p["american"]),price(p["other_american"])
        cutoff,base,mass,y,_ = projected[i]
        assert cutoff<s.utc(p["capture_utc"])<min(datetime.fromisoformat(p[k]) for k in
                                                ("first_scheduled","first_reported","cutoff_utc"))
        assert (p["event_id"],p["market_id"],p["price_id"],p["other_price_id"])==tuple(
            old[k] for k in ("event","market_id","over_id","under_id"))
        assert p["date"]==old["date"] and abs(o/(o+u)-old["market"])<1e-12
        rec = dict(game_id=i,year=old["year"],date=p["date"],week=old["week"],role=p["role"],
                   response=p["response_sha256"],capture=p["capture_utc"],original_capture=old["capture"],
                   cutoff=cutoff.isoformat(),seconds=p["seconds_to_first"],event=p["event_id"],
                   market_id=p["market_id"],over_id=p["price_id"],under_id=p["other_price_id"],
                   line=line,market=o/(o+u),issuance=p["forecast_issuance"],total=y,
                   outcome="push" if y==line else "over" if y>line else "under")
        for k,dist in (("offset",base),("ratio",mass)):
            for suffix,value in zip(("_over","_under","_push",""),t.market.sides(dist,line),strict=True):
                assert abs(value-old[k+suffix])<1e-12
                rec[k+suffix] = value
        assert rec["issuance"]=="UNVERIFIED" and rec["seconds"]>0
        result.append(rec)
    assert len(result)==len({r["game_id"] for r in result})==126
    assert [r["game_id"] for r in result if r["capture"]!=r["original_capture"]]==[2024020564]
    return result


def loss(r,k,three=False):
    if three:
        return -log(r[k+"_"+r["outcome"]])
    if r["outcome"]=="push":
        raise ValueError("Push has no binary loss")
    return a.binary(r["outcome"]=="over",r[k])


def metrics(label,rows):
    d = [r for r in rows if r["outcome"]!="push"]
    n = len(d)
    actual = np.array([int(r["outcome"]=="over") for r in d])
    for k in ("market","offset","ratio"):
        prob = np.array([r[k] for r in d])
        avg = lambda x:float(np.mean(x)) if len(x) else None
        cond = [loss(r,k) for r in d]
        daily = defaultdict(list)
        for r,v in zip(d,cond,strict=True):
            daily[r["date"]].append(v)
        stats = calibration(actual,prob) if n else (None,None)
        yield dict(group=label,model=k,games=len(rows),dates=len({r["date"] for r in rows}),
                   blocks=len(set(t.blocks(rows))),decisive=n,decision_dates=len(daily),pushes=len(rows)-n,
                   expected_pushes=sum(r[k+"_push"] for r in rows) if k!="market" else None,
                   observed=avg(actual),estimated=avg(prob),intercept=stats[0],slope=stats[1],
                   brier=avg((prob-actual)**2),conditional=avg(cond),
                   equal_date=avg([avg(x) for x in daily.values()]),
                   three=avg([loss(r,k,True) for r in rows]) if k!="market" else None)


def analyze(rows,reference):
    ledger = list(metrics("original",reference))
    groups = {"primary":rows}
    for y in (2024,2025):
        groups[str(y)] = [r for r in rows if r["year"]==y]
    for h in (6,24):
        groups["within_"+str(h)+"h"] = [r for r in rows if r["seconds"]<=h*3600]
    groups["over_24h"] = [r for r in rows if r["seconds"]>86400]
    for label,group in groups.items():
        ledger.extend(metrics(label,group))
    tests = []
    keys = t.blocks(rows)
    for lhs,rhs,three in (("ratio","offset",True),("ratio","offset",False),
                          ("ratio","market",False),("offset","market",False)):
        mask = np.array([three or r["outcome"]!="push" for r in rows])
        delta = [loss(r,lhs,three)-loss(r,rhs,three) for r,keep in zip(rows,mask,strict=True) if keep]
        tests.append(t.test_pair(("three_" if three else "conditional_")+lhs+"_vs_"+rhs,
                                 np.array(delta),keys[mask]))
    adj = holm({r["pair"]:r["p_raw"] if r["p_raw"] is not None else 1. for r in tests})
    for r in tests:
        r["holm"] = adj[r["pair"]] if r["p_raw"] is not None else None
    return ledger,tests


def run(root):
    if not __debug__:
        raise RuntimeError("Assertions required")
    pairs = inventory(root)
    with threadpool_limits(limits=1):
        projected,quotes = models(root)
        rows = connect(pairs,projected,quotes)
        reference = []
        for q in quotes:
            y = projected[q["game_id"]][3]
            reference.append(dict(**q,outcome="push" if y==q["line"] else "over" if y>q["line"] else "under"))
        ledger,tests = analyze(rows,reference)
    for k,group in (("pairs",pairs),("forecasts",rows),("metrics",ledger),("tests",tests)):
        write_once("complete_lines_"+k,table(group))


if __name__=="__main__":
    run(Path.home()/"Documents/ChatGPT/Gambling/outputs")
