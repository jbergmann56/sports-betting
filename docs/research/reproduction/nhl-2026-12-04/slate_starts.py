"""Audit all six market sides against the first scheduled and actual start on each date."""
from collections import defaultdict
from datetime import datetime, timezone, timedelta
import json
from pathlib import Path

import edition_24h as ed
import nhl_club_clock as club
from alternate_bovada_editions import utc
from count_forward import HERE, local, records, table
from league_srs_clock import end_report
from november_linkage import pin, write_once

PLAN = "2068c513a454b85257261f2157dc4662f4577203d6bee4f7bed0579b261ec6c9"
CACHE = "NHL_SLATE_STARTS_20261229T152033Z"
MAP = "610d3a4086c5e207729a348fdac576b0bb6fd5fec220c6d6766751a56b9d383d"
RECEIPTS = "d98b865267ffd868fbcc9a3887ed14e72f1875ce078e08fe3024e5dc31599dce"
TIMING = "ebc490c9f1ace248e5dedb006e215edcba49a9b60f42f3ac75e02cce79e77ad6"
SOURCES = "0d8ba62f905819f8004812e0103165b9b63f570c003a89eabf16a973c6b6cbd8"
COVERAGE = "675408d2578b838de02702285d90e7fbec6259667ab0d8aca3e96d0500d2addd"
MEMBERS = "9fafd18bb6a0292c68d635758e2ce1f9b7bd0dee285fcce6f723235aed4f7930"
dt = datetime.fromisoformat


def verify_reports(root,schedule,cov):
    folders = json.loads(pin((root/CACHE/"sources.txt").read_bytes(),MAP))
    games = {i:g for day,group in schedule.items() if int(cov[day]["individual"]) for i,g in group.items()}
    assert len(folders)==304 and set(games)-set(folders)=={"2024020001"}
    pin(b"".join((root/folders[i]/(i+".json")).read_bytes() for i in sorted(folders)),RECEIPTS)
    folders["2024020001"] = CACHE
    assert len(games)==305 and games.keys()==folders.keys()
    starts = {}
    for i,g in sorted(games.items()):
        if i=="2024020001":
            # The existing North American clock reader does not cover this Prague start.
            r = json.loads(pin((root/CACHE/(i+".json")).read_bytes(),
                "82a5753cc79837243bf8f434292173c484062ebad88c6b4dcf5f636a9fc36c45"))
            assert r["status"]==200 and r["url"]=="https://www.nhl.com/scores/htmlreports/20242025/GS020001.HTM"
            raw = pin((root/CACHE/(i+".htm")).read_bytes(),r["sha256"])
            assert raw==(root/"NHL_V13_PRAGUE_20261229T141928Z"/(i+".htm")).read_bytes()
            text = raw.decode("latin1").replace("&nbsp;"," ")
            assert "Game 0001<" in text and "Start 7:14 CEST; End 9:41 CEST" in text
            assert g["date"]=="2024-10-04"
            start = datetime(2024,10,4,19,14,tzinfo=timezone(timedelta(hours=2)))
            assert abs(start-dt(g["start_time_utc"]))<timedelta(hours=1)
            r["start_utc"] = start.astimezone(timezone.utc).isoformat()
        else:
            r = end_report(root/folders[i],g)
        before = dt(g["start_time_utc"])
        actual = dt(r["start_utc"])
        starts[i] = dict(game_id=i,date=g["date"],away=g["away_abbr"],home=g["home_abbr"],
                         scheduled=g["start_time_utc"],reported=r["start_utc"],
                         delta_seconds=int((actual-before).total_seconds()),folder=folders[i],
                         url=r["url"],requested=r.get("requested",""),received=r["received"],sha256=r["sha256"])
    return starts


def key(r):
    return r["game_id"],r["capture_utc"],r["response_sha256"]


def eligible(groups,expected,first,actual):
    complete = []
    for (capture,digest),members in sorted(groups.items()):
        assert members and members.keys()<=expected
        if members.keys()==expected and utc(capture)<min(first,actual) and all(r["individual"] for r in members.values()):
            complete.append((capture,digest))
    if len({k[0] for k in complete})!=len(complete):
        raise ValueError("Tied complete response times")
    return complete


def audit(root):
    local(HERE/"../../decisions/2026-12-29-nhl-complete-lines-protocol.md",PLAN)
    prior = ed.reports(root)
    for k,h in (("reports",SOURCES),("boards",TIMING)):
        assert prior[k].encode()==local(HERE/("edition_24h_"+k+".csv"),h)
    clocks = {key(r):r for r in records(prior["boards"].encode())}
    cov = {r["date"]:r for r in records(local(HERE/"nhl_club_clock_coverage.csv",COVERAGE))}
    last = {r["game_id"]:r for r in records(local(HERE/"nhl_club_clock_members.csv",MEMBERS))}
    schedule = club.index()
    assert len(cov)==678 and schedule.keys()==cov.keys()
    starts = verify_reports(root,schedule,cov)
    pairs = defaultdict(dict)
    for q in ed.read("edition_market_pairs"):
        k = key(q)
        assert q["market"] not in pairs[k] and q["event_id"]==clocks[k]["event_id"]
        assert q["forecast_issuance"]=="UNVERIFIED" and q["replay"]=="BLOCKED"
        pairs[k][q["market"]] = q
    assert pairs.keys()==clocks.keys() and len(pairs)==264
    days = defaultdict(lambda:defaultdict(dict))
    for k,markets in sorted(pairs.items()):
        assert set(markets)=={"ML","PL","OU"}
        q = markets["OU"]
        i,stamp,h = k
        day = q["date"]
        g = starts[i]
        assert day==g["date"] and (q["away"],q["home"])==(g["away"],g["home"])
        cap = utc(stamp)
        book = datetime.fromtimestamp(int(q["book_start_ms"])/1000,timezone.utc)
        valid = cap<min(dt(g["scheduled"]),dt(g["reported"]),book)
        days[day][stamp,h][i] = dict(game_id=i,date=day,season=q["season"],capture=stamp,
            response=h,event=q["event_id"],edition=q["edition"],individual=int(valid),
            scheduled_lead=int((dt(g["scheduled"])-cap).total_seconds()),
            reported_lead=int((dt(g["reported"])-cap).total_seconds()),
            book_lead=int((book-cap).total_seconds()),feature_ready=int(clocks[k]["common_clock"]),
            pending=clocks[k]["pending"],missing_team=q["missing_team"],
            contract_markets=clocks[k]["common_candidate"],issuance="UNVERIFIED",replay="BLOCKED")
    assert len(days)==47
    dates,boards = [],[]
    for day,groups in sorted(days.items()):
        expected = set(schedule[day])
        first = min(dt(starts[i]["scheduled"]) for i in expected)
        actual = min(dt(starts[i]["reported"]) for i in expected)
        assert first==dt(cov[day]["first_utc"])
        whole = eligible(groups,expected,first,actual)
        selected = whole[-1] if whole else None
        ready = False
        blocked = []
        seen,before,reported = set(),set(),set()
        for k,items in sorted(groups.items()):
            cap = utc(k[0])
            failed = sorted(i for i,v in items.items() if not v["feature_ready"])
            if selected==k:
                ready = not failed
                blocked = failed
            for i,row in sorted(items.items()):
                seen.add(i)
                if cap<first:
                    before.add(i)
                if cap<actual:
                    reported.add(i)
                row.update(first_scheduled=first.isoformat(),first_reported=actual.isoformat(),
                           lead_to_first=int((first-cap).total_seconds()),
                           before_both=int(cap<min(first,actual)),complete=int(k in whole),
                           latest_complete=int(selected==k),all_ready=int(k in whole and not failed),
                           primary=int(selected==k and not failed))
                boards.append(row)
        assert len(seen)==int(cov[day]["individual"]) and len(before)==int(cov[day]["before_first"])
        dates.append(dict(date=day,season=cov[day]["season"],scheduled=len(expected),
            first_scheduled=first.isoformat(),first_reported=actual.isoformat(),
            physical_games=len(seen),before_scheduled=len(before),before_reported=len(reported),
            complete_editions=len(whole),latest=selected[0] if selected else "",
            response=selected[1] if selected else "",all_ready=int(ready),
            blocked_games=" ".join(blocked),primary_games=len(expected) if ready else 0))
    for r in boards:
        if r["latest_complete"]:
            assert (r["game_id"],r["capture"],r["response"])==key(last[r["game_id"]])
    assert len(boards)==264
    return list(starts.values()),dates,boards


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Assertions required")
    starts,dates,boards = audit(Path.home()/"Documents/ChatGPT/Gambling/outputs")
    for k,data in (("reports",starts),("dates",dates),("games",boards)):
        write_once("slate_starts_"+k,table(data))
