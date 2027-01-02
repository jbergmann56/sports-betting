"""Reconcile complete NHL receipts and gaps. No results, forecast grading or new odds."""
from collections import Counter, defaultdict
from datetime import datetime
from itertools import combinations
from pathlib import Path
import sys

import slate_composition as comp
import summer_coupons as summer
from nhl_club_clock import KEY, SIDES, board, index, utc
from slate_composition import HERE, local, records, csv_report, write_once

PINS = {
    "../../decisions/2026-12-29-nhl-slate-receipt-protocol.md":"144360cebf0efd7cdc6b8be13246761f4a18752de355f9d17e665e79ba62cadf",
    "slate_composition.py":"08f8c7baa6f96701358a48f93012e25bcc094086117598d1e7bb9f6b3b02098e",
    "summer_coupons.py":"bd3d32d13c408a3b7b01c76425e28cb15bcbbe99ebb19dc8b60f6095a8ab530c",
    "nhl_club_clock.py":"b9a08ce4c6f6697a187272b0d83217afd5d73385a5e3d1030162ec322df6e2ea",
    "alternate_bovada_editions.py":"ec6497f7f57c326650865a0a148077451bf7e20a2d4f8e9b13f3a299907bd0b9",
    "alternate_bovada_sides.csv":"e68c5491a42e59b2a229506f8873ea9d0801428a8adef94a85f322ce0e0cd79d",
    "alternate_bovada_blocked.csv":"7f62607cdfe937f00f86de17378bb4e464c344a16167f34f400d42023bcbf5da",
    "summer_coupons_queries.csv":"13cb6e26c5a52076c55479e38d16e6957fe3c9c0b33518eb68caadd54f2de116",
    "summer_coupons_sources.csv":"eb89c52203f8b5b7c8827b864dd8081224b37d5d4b5650c43907c42a82138783",
    "summer_coupons_sides.csv":"a7e922774e6b56b8278e3a33d7eebad5b9aec37b7da8f3ff5ed1985ac8fac9a2",
    "market_coverage_editions.csv":"2aa1b68619ddc2e388079ead57aa7b0e0ceb7cdc8aa0e69b2186836b1671d2de",
    "slate_composition_coverage.csv":"fcef6125b78a21240af96f16cb80fdf3edb71132bee167bcbdf863a2c7ce1a1d",
}
MARKETS = {"Moneyline":"ML","Puck Line":"PL","Total":"OU"}
WINDOWS = (1,3,6,12,24,48,72,168,None)


def key(r):
    return tuple(r[k] for k in KEY)


def read_sources(home):
    raw = {name:local(HERE/name,h) for name,h in PINS.items()}
    schedule = index()
    baseline = comp.build(home)
    assert csv_report(comp.tables(baseline)[0]).encode()==raw["slate_composition_coverage.csv"]
    root = home/"Documents/ChatGPT/Gambling/outputs"
    tables = summer.run(root)
    for label,rows in zip(("queries","sources","sides"),tables,strict=True):
        assert csv_report(rows).encode()==raw["summer_coupons_"+label+".csv"]
    sides = records(raw["alternate_bovada_sides.csv"])+records(raw["summer_coupons_sides.csv"])
    assert len(sides)==1632
    response = {key(r):r for r in records(raw["summer_coupons_sources.csv"])}
    assert len(response)==46 and len({k[:3] for k in response})==46
    blocked = records(raw["alternate_bovada_blocked.csv"])
    assert len(blocked)==6 and {r["status"] for r in blocked}=={"BLOCKED_POSTPONED_EVENT"}
    assert {r["book_event_id"] for r in blocked}=={"12834526"}
    assert all(r["book_event_id"]!="12834526" for r in sides)
    markets = records(raw["market_coverage_editions.csv"])
    stage = {(r["game_id"],r["capture_utc"],r["response_sha256"],r["market"]):r for r in markets}
    assert len(stage)==len(markets)==816
    by_board = defaultdict(list)
    selected = {}
    for r in sides:
        gid,m = r["game_id"],MARKETS[r["market"]]
        k = key(r)
        assert k in response and k[2].startswith("https://www.bovada.lv/")
        assert utc(k[0])<datetime.fromisoformat(k[3])<=datetime.fromisoformat(k[4])
        check = stage[gid,*k[:2],m]
        assert check["issuance"]=="UNVERIFIED" and check["event_id"]==r["book_event_id"]
        assert check["market_id"]==r["market_id"] and check["edition"]==r["edition"]
        assert (r["outcome_id"],r["price_id"]) in {
            (check[p+"outcome_id"],check[p+"price_id"]) for p in ("","other_")}
        by_board[r["league_date"],k,gid].append(r)
        if r["edition"]=="selected":
            assert selected.setdefault(gid,k)==k
    assert len(by_board)==272 and len(selected)==218
    assert set(selected)=={r["game_id"] for r in baseline if r["individual"]}
    batches = defaultdict(lambda:defaultdict(dict))
    for (day,k,gid),rows in by_board.items():
        board(rows,schedule[day][gid])
        batches[day][k][gid] = {(r["market"],r["side"]):r for r in rows}
    seen = Counter(k for day,k,gid in by_board)
    assert len(seen)==41
    for k,r in response.items():
        excluded = int(k==key(blocked[0]))
        assert int(r["league_games"])-int(r["live"])==seen[k]+excluded
    return schedule,batches,selected,stage,response


def cover(expected,groups):
    """Minimum number of whole receipts to span a set. Never construct a synthetic board."""
    if not expected or any(not v or not v<=expected for v in groups.values()):
        raise ValueError("Empty or unexpected game")
    if set().union(*groups.values())!=expected:
        return ()
    for n in range(1,len(groups)+1):
        for keys in combinations(sorted(groups),n):
            if set().union(*(groups[k] for k in keys))==expected:
                return keys
    raise AssertionError("Unreachable")


def classify(expected,groups,first,hours=None):
    if not expected or any(not v or not v<=expected for v in groups.values()):
        raise ValueError("Empty or unexpected game")
    eligible = {k:g for k,g in sorted(groups.items()) if utc(k[0])<first and
                (hours is None or (first-utc(k[0])).total_seconds()<=3600*hours)}
    full = [k for k,g in eligible.items() if g==expected]
    union = set().union(*eligible.values())
    best = max((len(v) for v in eligible.values()),default=0)
    span = int((utc(max(eligible)[0])-utc(min(eligible)[0])).total_seconds()) if eligible else ""
    return eligible,full,union,best,span

def ids(games):
    return " ".join(sorted(games))


def selected_rows(day,receipt,by_key,selected,stage,source,first):
    """Use the latest whole response only. Keep older study identifiers for reconciliation."""
    for gid,rows in sorted(by_key[receipt].items()):
        old = by_key[selected[gid]][gid]
        assert rows.keys()==old.keys()==SIDES
        for market,s in sorted(rows):
            r,p = rows[market,s],old[market,s]
            check = stage[gid,*receipt[:2],MARKETS[market]]
            yield dict(date=day,season=r["season"],game_id=gid,away=r["away"],home=r["home"],
                       first_start=first.isoformat(),**dict(zip(KEY,receipt)),cache_file=source["cache_file"],
                       archive_url=source["archive_url"],book_event_id=r["book_event_id"],
                       book_start_ms=r["book_start_ms"],event_modified_ms=r["event_modified_ms"],
                       market=MARKETS[market],side=s,market_id=r["market_id"],outcome_id=r["outcome_id"],
                       price_id=r["price_id"],line=r["handicap"],american=r["american"],
                       prior_capture=p["capture_utc"],prior_sha256=p["response_sha256"],
                       prior_price_id=p["price_id"],prior_line=p["handicap"],prior_american=p["american"],
                       same_receipt=int(selected[gid]==receipt),terms_changed=int(
                           (p["handicap"],p["american"])!=(r["handicap"],r["american"])),
                       price_check=check["price_first"],issuance="UNVERIFIED",replay="BLOCKED")


def inventory(schedule,batches,selected,stage,sources):
    baseline = {r["date"]:r for r in records(local(HERE/"nhl_club_clock_coverage.csv",comp.PINS["coverage"]))}
    days,receipts,quotes,windows = [],[],[],[]
    for day,games in sorted(schedule.items()):
        expected = set(games)
        n = len(expected)
        first = min(datetime.fromisoformat(g["start_time_utc"]) for g in games.values())
        by_key = batches.get(day,{})
        groups = {k:set(v) for k,v in by_key.items()}
        eligible,full,union,best,span = classify(expected,groups,first)
        all_seen = set().union(*groups.values())
        minimum = cover(expected,eligible)
        meta = baseline[day]
        assert len(union)==int(meta["before_first"]) and len(all_seen)==int(meta["individual"])
        assert bool(full)==(meta["status"]=="COMPLETE") and len(full)>=int(meta["complete_responses"])
        assert all(g["season_label"]==meta["season"] for g in games.values())
        assert first==datetime.fromisoformat(meta["first_utc"])
        base = dict(date=day,season=meta["season"],scheduled=n,first_start_utc=first.isoformat())
        best_key = max((k for k,v in eligible.items() if len(v)==best),default=None)
        selection = {selected[g] for g in all_seen}
        days.append(dict(**base,response_count=len(groups),eligible_count=len(eligible),individual=len(all_seen),
                         eligible_union=len(union),best_single=best,complete_count=len(full),
                         original_complete_count=meta["complete_responses"],original_receipts=len(selection),
                         minimum_for_union=len(minimum) if minimum else "UNAVAILABLE",
                         first_complete=full[0][0] if full else "",last_complete=full[-1][0] if full else "",
                         eligible_span_seconds=span,
                         latest_lead_seconds=int((first-utc(full[-1][0])).total_seconds()) if full else "",
                         best_receipt=best_key[1] if best_key else "",
                         best_missing=ids(expected-eligible[best_key]) if best_key else ids(expected),
                         missing_at_first=ids(expected-union),late_only=ids(all_seen-union),
                         missing_individual=ids(expected-all_seen),status=meta["status"]))
        for k,v in sorted(groups.items()):
            orig = sources[k]
            receipts.append(dict(**base,**dict(zip(KEY,k)),cache_file=orig["cache_file"],
                archive_url=orig["archive_url"],lead_seconds=int((first-utc(k[0])).total_seconds()),
                games=len(v),game_ids=ids(v),missing=ids(expected-v),selected_games=sum(selected[i]==k for i in v),
                eligible=int(k in eligible),full=int(k in full),latest_full=int(bool(full) and k==full[-1]),
                state="LATE_FOR_SLATE" if k not in eligible else "COMPLETE" if k in full else "PARTIAL"))
        if full:
            quotes.extend(selected_rows(day,full[-1],by_key,selected,stage,sources[full[-1]],first))
        for hours in WINDOWS:
            e,f,u,b,_ = classify(expected,groups,first,hours)
            windows.append(dict(**base,hours=hours or "any",available=len(e),best=b,union=len(u),
                                complete=int(bool(f)),full_receipts=len(f),games=n if f else 0,
                                complete_ids=set(f)))
    assert len(days)==678 and sum(r["scheduled"] for r in days)==4198
    assert sum(r["individual"] for r in days)==218 and sum(r["eligible_union"] for r in days)==186
    assert len(quotes)==len({(r["game_id"],r["market"],r["side"]) for r in quotes})==168*6
    assert len({key(r) for r in receipts})==41 and sum(r["games"] for r in receipts)==272
    summary = []
    for season in (*comp.SEASONS,"all"):
        for h in WINDOWS:
            part = [r for r in windows if (season=="all" or season==r["season"]) and r["hours"]==(h or "any")]
            summary.append(dict(season=season,hours_before_first=h or "any",scheduled_dates=len(part),
                scheduled_games=sum(r["scheduled"] for r in part),dates_with_any=sum(r["available"]>0 for r in part),
                best_single_games=sum(r["best"] for r in part),union_games=sum(r["union"] for r in part),
                complete_dates=sum(r["complete"] for r in part),complete_games=sum(r["games"] for r in part),
                complete_date_receipts=sum(r["full_receipts"] for r in part),
                distinct_complete_sources=len(set().union(*(r["complete_ids"] for r in part)))))
    return dict(dates=days,receipts=receipts,latest_sides=quotes,windows=summary)


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Verification requires assertions")
    data = inventory(*read_sources(Path.home()))
    for r in data["windows"]:
        if r["season"]=="all" or r["hours_before_first"] in (24,"any"):
            print(*r.values())
    print("extra complete",[(r["date"],r["complete_count"]) for r in data["dates"]
                            if r["complete_count"]!=int(r["original_complete_count"])])
    print("quote changes",Counter((q["same_receipt"],q["terms_changed"]) for q in data["latest_sides"]))
    if "--save" in sys.argv:
        for label,rows in data.items():
            write_once("slate_receipt_"+label,csv_report(rows))
