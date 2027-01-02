"""Attribute the fixed NHL same-date forecast gaps. No new contracts or market comparisons."""
from collections import defaultdict
from datetime import datetime, timezone
from hashlib import sha256
from math import fsum
import sys

import anchor_coverage as coverage
from count_forward import HERE, local, records, table
from november_linkage import write_once
from structural_calibration import CONTRACTS

PLAN = "f4f0c30f8037ee1eb8dbb502d7fff6373023be9385458c5e94904d67291e65ce"
PINS = dict(edition_market_pairs="c01d044e0fd7a91fc0f2ea065faea65f1b85bf35bd840b3ddb80929848b227fb",
            historical_market_recovery_index="604a13e8975fc72729fded2796e6bb439f95ecf2be4606d22f7d0dd3da3a0861",
            edition_blocks_blocks="0857ac786cd811ff28b19088aa2885134c9ae1bca716f873015db8b41863cf51",
            anchor_coverage_cohorts="f4f78b84bbca76d03a6fbc3506cfe962d088708be57d8aa67d23e89115080fa5",
            anchor_coverage_comparisons="ec19f19ce2ecb4df9c24b4b714bea70a175e2ce522e85d60e6cb1feb857f8ff4",
            anchor_coverage_dates="5b7aee430a7597457366dd5bece0f42ae8ab73e99d0af42c3a65cddd724186cc")
REASONS = ("no_pair","clock","line")
SCORES = ("log_loss","brier","bias")
FIELDS = ("capture_utc","event_id","market_id","price_id","other_price_id","response_sha256",
          "handicap","other_handicap","missing_team","pending_league")


def read(k):
    return local(HERE/(k+".csv"),PINS[k])


def classify(game,market,q):
    if q is None:
        return "no_pair",None,None
    assert q["market"]==market and q["edition"]=="selected"
    assert (q["game_id"],q["date"],q["start_utc"],q["away"],q["home"])==tuple(
        game[k] for k in ("game_id","date","start_time_utc","away_abbr","home_abbr"))
    assert q["selected_utc"]==q["capture_utc"] and q["event_id"]==q["selected_event"]
    cap = datetime.strptime(q["capture_utc"],"%Y%m%d%H%M%S").replace(tzinfo=timezone.utc)
    assert cap<datetime.fromisoformat(q["cutoff_utc"])<=datetime.fromisoformat(q["start_utc"])
    assert cap.timestamp()*1000<int(q["book_start_ms"])
    assert all(q[f] for f in FIELDS[:6]) and q["price_id"]!=q["other_price_id"]
    assert q["forecast_issuance"]=="UNVERIFIED" and q["replay"]=="BLOCKED"
    contract = CONTRACTS[market]
    assert (q["side"],q["other"],q["forecast_line"])==contract[:3]
    terms = (q["handicap"],q["other_handicap"])
    if market=="PL":
        assert set(terms)=={"1.5","-1.5"}
    elif market=="OU":
        assert terms[0]==terms[1] and float(terms[0])>0
    else:
        assert terms==("","")
    line = terms!=contract[2:]
    clock = bool(q["missing_team"] or (market!="OU" and q["pending_league"]))
    assert q["team_clock"]==str(int(not q["missing_team"]))
    assert q["contract_match"]==str(int(not line))
    assert q["structural_candidate"]==str(int(not (clock or line)))
    return ("clock" if clock else "line" if line else "matched"),clock,line


def ledger():
    master = {r["game_id"]:r for r in records(read("historical_market_recovery_index"))}
    selected = {(r["game_id"],r["market"]):r for r in records(read("edition_market_pairs"))
                if r["edition"]=="selected"}
    assert len(master)==4198 and len(selected)==654
    exact,_ = coverage.club.inputs()
    eligible = {(r["game_id"],r["market"]):r for r in exact}
    active = {(r["date"],r["market"]) for r in exact}
    blocks = {d:r["block"] for r in records(read("edition_blocks_blocks")) for d in r["days"].split("|")}
    result = []
    for f in records(local(HERE/"anchor_season_games.csv",coverage.GAMES)):
        day,m = f["date"],f["market"]
        if (day,m) not in active:
            continue
        key = f["game_id"],m
        game,q = master[key[0]],selected.get(key)
        assert game["date"]==day
        reason,clock,line = classify(game,m,q)
        assert (reason=="matched")== (key in eligible)
        if key in eligible:
            assert all(eligible[key][k]==q[k] for k in FIELDS[:6])
            assert eligible[key]["block"]==blocks[day]
        result.append(dict(**f,away=game["away_abbr"],home=game["home_abbr"],block=blocks[day],
                           reason=reason,clock_failed=clock,other_line=line,
                           overlap=None if q is None else clock and line,
                           **{k:q[k] if q else None for k in FIELDS}))
    assert sum(r["reason"]=="matched" for r in result)==326
    return result


def decompose(rows,name,prior):
    matched = [r for r in rows if r["reason"]=="matched"]
    n = len(rows)-len(matched)
    assert n==prior["same_date"] and len(matched)==prior["matched"] and n
    base = coverage.metrics(matched,name)
    result = []
    for reason in REASONS:
        group = [r for r in rows if r["reason"]==reason]
        stats = coverage.metrics(group,name)
        share = len(group)/n
        result.append(dict(reason=reason,games=len(group),unmatched=n,share=share,
                           **{k:share*(base[k]-stats[k]) if group else 0. for k in SCORES}))
    assert sum(r["games"] for r in result)==n
    for k in SCORES:
        assert abs(fsum(r[k] for r in result)-prior[k])<1e-12
    return result


def run():
    if not __debug__:
        raise RuntimeError("Assertions required")
    local(HERE/"../../decisions/2026-12-29-nhl-anchor-eligibility-protocol.md",PLAN)
    parent = coverage.run()
    for k,rows in parent.items():
        assert table(rows).encode()==read("anchor_coverage_"+k)
    data = ledger()
    cohorts,days,effects = [],[],[]
    for c in parent["comparisons"]:
        base = {k:c[k] for k in ("year","market","model")}
        name, = [k for k,v in coverage.NAMES.items() if v==base["model"]]
        group = [r for r in data if r["year"]==base["year"] and r["market"]==base["market"]]
        assert len(group)==c["matched"]+c["shared_others"]
        for reason in (*REASONS,"matched"):
            sub = [r for r in group if r["reason"]==reason]
            cohorts.append(dict(**base,reason=reason,groups=len({r["block"] for r in sub}),
                                overlap=sum(bool(r["overlap"]) for r in sub),**coverage.metrics(sub,name)))
        by_day = defaultdict(list)
        for r in group:
            by_day[r["date"]].append(r)
        shared = {d for d,v in by_day.items() if any(x["reason"]!="matched" for x in v)}
        prior = {r["date"]:r for r in parent["dates"] if all(r[k]==v for k,v in base.items())}
        assert shared==set(prior) and len(shared)==c["shared_dates"]
        parts = defaultdict(list)
        for day in sorted(shared):
            for v in decompose(by_day[day],name,prior[day]):
                days.append(dict(**base,date=day,**v))
                parts[v["reason"]].append(v)
        totals = defaultdict(list)
        for reason,values in parts.items():
            effect = dict(**base,reason=reason,dates=len(values),support=sum(v["games"]>0 for v in values),
                          games=sum(v["games"] for v in values))
            for k in SCORES:
                avg,lo,hi = coverage.spread([v[k] for v in values])
                effect.update({k:avg,"omit_min_"+k:lo,"omit_max_"+k:hi})
                totals[k].append(avg)
            effects.append(effect)
        for k in SCORES:
            assert abs(fsum(totals[k])-c["shared_"+k])<1e-12
    assert (len(cohorts),len(days),len(effects))==(72,450,54)
    return dict(ledger=data,cohorts=cohorts,dates=days,effects=effects)


if __name__=="__main__":
    for name,rows in run().items():
        body = table(rows)
        print(name,len(rows),sha256(body.encode()).hexdigest())
        if "--save" in sys.argv:
            write_once("anchor_eligibility_"+name,body)
