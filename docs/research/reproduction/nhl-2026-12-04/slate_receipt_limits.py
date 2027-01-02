"""Descriptive timing sensitivity. Keep schedule, actual start and feature clocks separate."""
from collections import defaultdict
from datetime import datetime
from pathlib import Path
import sys

import market_coverage as m
from slate_receipt import HERE,local,records,csv_report,write_once,utc,WINDOWS,MARKETS


def maximum_lead(leads,h):
    if not leads or min(leads)<=0:
        return False
    return h is None or max(leads)<=3600*h


def candidates(part,field):
    out = set()
    for r in part:
        out.update(r[field].split())
    return len(out)


def summarize(rows):
    for h in WINDOWS:
        first = [r for r in rows if maximum_lead([r["first"]],h)]
        for basis in ("first","last_scheduled","last_reported"):
            valid = [r for r in first if maximum_lead([r[basis]],h)]
            ready = [r for r in valid if r["all_inputs"]]
            dates = {r["date"]:r["n"] for r in valid}
            common = {r["date"]:r["n"] for r in ready}
            yield dict(hours=h or "any",clock=basis,date_received=len(valid),
                       dates=len(dates),games=sum(dates.values()),sources=len({r["response_sha256"] for r in valid}),
                       all_inputs_dates=len(common),all_inputs_games=sum(common.values()),
                       dates_lost=" ".join(sorted({r["date"] for r in first}-dates.keys())),
                       **{k+"_price_matches":candidates(valid,k) for k in MARKETS.values()},
                       ou_matches_all_inputs=candidates(ready,"OU"),verified_issue_time=0)


def study(home):
    local(HERE/"market_coverage.py","0baa85ebfb51079fae2458b25fcc14a6fb4983d63a03a2f580b946645f8ea791")
    _,editions,_,_ = m.build(home)
    assert csv_report(editions).encode()==local(HERE/"market_coverage_editions.csv",
        "2aa1b68619ddc2e388079ead57aa7b0e0ceb7cdc8aa0e69b2186836b1671d2de")
    raw = records(local(HERE/"early_quotes_leads.csv","9c03d6d7873326c341e3443497cdf3035fb0b2b3915f580ca49bf468668c220f"))
    receipts = records(local(HERE/"slate_receipt_receipts.csv",
        "a8b7706a34fec5f95999a7441942a04f3d84997826a1d7cf30b57185a7791dc0"))
    def identity(r):
        return r["game_id"],r["capture_utc"],r["response_sha256"]
    times = {identity(r):r for r in raw}
    assert len(raw)==len(times)==272
    stages = defaultdict(dict)
    for r in editions:
        k = identity(r)
        assert r["market"] not in stages[k] and r["issuance"]=="UNVERIFIED"
        assert int(r["clock"])==int(times[k]["common_clock"])
        stages[k][r["market"]] = r["price_first"]
    assert stages.keys()==times.keys()
    result = []
    for r in receipts:
        if r["full"]!="1":
            continue
        members = [(g,r["capture_utc"],r["response_sha256"]) for g in r["game_ids"].split()]
        assert len(members)==len(set(members))==int(r["scheduled"])
        first = int((datetime.fromisoformat(r["first_start_utc"])-utc(r["capture_utc"])).total_seconds())
        assert first==int(r["lead_seconds"])==min(int(times[k]["scheduled"]) for k in members)
        for k in members:
            t = times[k]
            assert t["date"]==r["date"] and int(t["first_scheduled"])==first
            assert min(int(t[f]) for f in ("first_reported","book","scheduled","reported"))>0
            assert stages[k].keys()==set(MARKETS.values())
        match = {market:" ".join(k[0] for k in members if stages[k][market]=="issuance")
                 for market in MARKETS.values()}
        result.append(dict(date=r["date"],season=r["season"],n=len(members),capture_utc=r["capture_utc"],
                           response_sha256=r["response_sha256"],first=first,
                           last_scheduled=max(int(times[k]["scheduled"]) for k in members),
                           last_reported=max(int(times[k]["reported"]) for k in members),
                           all_inputs=int(all(int(times[k]["common_clock"]) for k in members)),
                           missing_inputs=" ".join(k[0] for k in members if times[k]["common_clock"]=="0"),
                           **match,issuance="UNVERIFIED"))
    assert len(result)==44
    return result,list(summarize(result))


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Assertions required")
    rows,summary = study(Path.home())
    for r in summary:
        print(*r.values())
    if "--save" in sys.argv:
        write_once("slate_receipt_clocks",csv_report(rows))
        write_once("slate_receipt_limits",csv_report(summary))
