"""Cross-check the expanded schedule against NHL start reports and shared receipt groups."""
from collections import Counter,defaultdict
from datetime import datetime,timezone
from pathlib import Path

import edition_blocks as eb
import slate_starts as starts
import early_quotes as q
from early_quotes import HERE, local, records, csv_report, write_once, utc, dt

BOARDS = "28a90d0740a4acd18985b40ea5c6c55ca007dbf9092d5f57a81562471a707851"
MARKETS = "7ba7ba1664e2eeedb807957293ae79bf80bf5473594dd4912af7bff43a53fbb8"
REFERENCE = "b76b72f3ed8b8080294cdf4de03b98f2da3058cb222f63276ab641428ef8d958"


def combine(boards,additional):
    pairs = q.prior.read("edition_market_pairs")
    selected = {r["game_id"]:r for r in pairs if r["edition"]=="selected"}
    by_id = {(r["game_id"],r["capture_utc"]):r for r in boards}
    assert len(by_id)==272
    for row in additional:
        r = by_id[row["game_id"],row["capture_utc"]]
        assert r["event_id"]==row["event_id"] and row["response_sha256"]==r["response_sha256"]
        ref = selected[r["game_id"]]
        pairs.append(dict(row,date=r["date"],season=r["season"],away=r["away"],home=r["home"],
            role=ref["role"],edition=r["edition"],registry_v01=ref["registry_v01"],
            selected_utc=ref["capture_utc"],forecast_issuance=row["issuance"]))
    assert len(pairs)==816
    return pairs


def memberships(pairs):
    chain,prices = eb.identities(pairs)
    mapping,links = eb.blocks(pairs)
    assert len(mapping)==27
    def counts(level):
        return sum(k[0]==level for k in chain)
    assert counts("game_id")==218 and sum(len(v) for v in prices.values())==1632
    info = dict(games=counts("game_id"),events=counts("event_id"),markets=counts("market_id"),
                outcomes=counts("outcome_id"),price_ids=counts("price_id"),sides=2*len(pairs),
                receipts=sum(k[0]=="body" for k in links),cross_week=sum(
                    k[0]=="body" and len(v)>1 for k,v in links.items()),
                weeks=len(mapping),linked_groups=len(set(mapping.values())))
    groups = defaultdict(list)
    for r in pairs:
        groups[mapping[eb.week(r["date"])]].append(r)
    rows = []
    for block,part in sorted(groups.items()):
        season, = {r["season"] for r in part}
        rows.append(dict(block=block,season=season,role=eb.ROLES[season],games=len(q.all_games(part)),
                  pairs=len(part),responses=len({r["response_sha256"] for r in part}),
                  weeks=" ".join(sorted({eb.week(r["date"]) for r in part})),
                  days=" ".join(sorted({r["date"] for r in part})),
                  sources=" ".join(sorted({r["response_sha256"] for r in part}))))
    assert sum(r["responses"] for r in rows)==info["receipts"]
    return [info],rows


def compare_leads(root,boards):
    cov = {r["date"]:r for r in records(local(HERE/"nhl_club_clock_coverage.csv",starts.COVERAGE))}
    schedule = q.index()
    reports = starts.verify_reports(root,schedule,cov)
    old = {(r["game_id"],r["capture"],r["response"]):r for r in records(local(HERE/"slate_starts_games.csv",REFERENCE))}
    by_event = {q.ep.identity(r):r for r in q.ep.load("sides")+records(
        local(HERE/"summer_coupons_sides.csv",q.SUMMER["sides"]))}
    audit = []
    for r in boards:
        day,gid,t,h = r["date"],r["game_id"],r["capture_utc"],r["response_sha256"]
        game = reports[gid]
        b = by_event[gid,t,h,r["event_id"]]
        cap = utc(t)
        scheduled = dt(game["scheduled"])
        actual = dt(game["reported"])
        book = datetime.fromtimestamp(int(b["book_start_ms"])/1000,timezone.utc)
        first = min(dt(reports[g]["reported"]) for g in schedule[day])
        assert cap<min(book,scheduled,actual)
        assert (game["away"],game["home"],game["date"])==(r["away"],r["home"],day)
        seconds = [int((x-cap).total_seconds()) for x in (scheduled,actual,book,first)]
        assert seconds[0]==int(r["game_seconds"])
        if r["edition"]!="early_summer":
            ref = old.pop((gid,t,h))
            assert [int(ref[k]) for k in ("scheduled_lead","reported_lead","book_lead")]==seconds[:3]
            assert ref["event"]==r["event_id"] and ref["feature_ready"]==r["common_clock"]
        audit.append(dict(game_id=gid,date=day,capture_utc=t,response_sha256=h,scheduled=seconds[0],
                          reported=seconds[1],book=seconds[2],first_reported=seconds[3],
                          first_scheduled=r["first_seconds"],common_clock=r["common_clock"],
                          block_week=eb.week(day),start_report_sha256=game["sha256"]))
    assert not old
    return audit


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Assertions required")
    boards = records(local(HERE/"early_quotes_boards.csv",BOARDS))
    pairs = combine(boards,records(local(HERE/"early_quotes_markets.csv",MARKETS)))
    info,blocks = memberships(pairs)
    leads = compare_leads(Path.home()/"Documents/ChatGPT/Gambling/outputs",boards)
    for name,data in (("identity",info),("blocks",blocks),("leads",leads)):
        write_once("early_quotes_"+name,csv_report(data))
