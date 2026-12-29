"""Verify the intersection of direct Grand Salami boards and historical calibration clocks."""
from collections import defaultdict
from datetime import datetime
from decimal import Decimal
import gzip
from hashlib import sha256
import json
from pathlib import Path
import sys

from alternate_bovada_editions import prices, sources, utc, verify_receipt
from count_forward import HERE, local, records, table
from count_recency_clock import read
from count_recency_market import CLOCK

PINS = {
    "grand_salami_archived_market_sides":"9ec367bb0fcc78f9d0f0cb961e5859397bd03569b1d824928d04e65c959928a9",
    "grand_salami_archived_slate_scope":"10889fe1b36602366353e5421456c27a21c04ee867491135f277b763413e1f03",
    "grand_salami_archived_total_line_comparison":"9ce82abf2e4f06c9f7f147532531542c4b7caec51f00eb92869d19a3fddf0126",
}


def saved(name):
    return records(local(HERE/(name+".csv"),PINS[name]))


def event_sides(root):
    refs = {(r["capture_utc"],r["book_event_id"]):r for r in saved("grand_salami_archived_slate_scope")}
    old = {(r["capture_utc"],r["book_event_id"],r["market"],r["side"]):r
           for r in saved("grand_salami_archived_market_sides")}
    rows = []
    for rec,path in sources(root):
        raw = path.read_bytes()
        verify_receipt(rec,raw)
        body = gzip.decompress(raw) if raw.startswith(b"\x1f\x8b") else raw
        stamp = rec["capture_utc"]
        for block in json.loads(body):
            for e in block.get("events",[]):
                if e["description"]!="Away Goals @ Home Goals" or str(e.get("competitionId"))!="23142":
                    continue
                eid = str(e["id"])
                ref = refs.pop((stamp,eid))
                assert ref["response_sha256"]==rec["received_sha256"] and ref["original_url"]==rec["original_url"]
                assert ref["printed_notes"]==e["notes"]
                assert e["startTime"]/1000-utc(stamp).timestamp()==int(ref["seconds_before_book_start"])>0
                for name,sides in prices(e,utc(stamp)).items():
                    for s in sides:
                        expected = old.pop((stamp,eid,name,s["side"]))
                        assert all(s[k]==expected[k] for k in ("outcome_id","price_id","market_id","handicap","american"))
                        rows.append(dict(slate_date=ref["slate_date"],**expected,original_url=rec["original_url"],
                            response_sha256=rec["received_sha256"],request_utc=rec["request_utc"],
                            retrieved_utc=rec["completion_utc"],book_start_ms=e["startTime"]))
    assert len(rows)==54 and len(old)==6 and [r["slate_date"] for r in refs.values()]==["2022-05-17"]
    return sorted(rows,key=lambda r:(r["slate_date"],r["market"],r["side"]))


def membership(direct):
    schedule = defaultdict(set)
    first = {}
    for row in read("historical_market_recovery_index"):
        day = row["date"]
        schedule[day].add(row["game_id"])
        first[day] = min(first.get(day,row["start_time_utc"]),row["start_time_utc"])
    refs = {r["slate_date"]:r for r in saved("grand_salami_archived_slate_scope")}
    comparison = {r["slate_date"]:r for r in saved("grand_salami_archived_total_line_comparison")}
    quotes = defaultdict(dict)
    for row in read("edition_market_pairs"):
        key = row["date"],row["capture_utc"],row["response_sha256"],row["game_id"]
        assert row["market"] not in quotes[key]
        quotes[key][row["market"]] = row
    clocks = {(r["date"],r["capture_utc"],r["response_sha256"],r["game_id"]):r
              for r in records(local(HERE/"count_recency_clock.csv",CLOCK))}
    days = defaultdict(dict)
    for r in direct:
        k = r["market"],r["side"]
        assert k not in days[r["slate_date"]]
        days[r["slate_date"]][k] = r
    members = []
    for day,board in sorted(days.items()):
        ref = refs[day]
        stamp,h = ref["capture_utc"],ref["response_sha256"]
        assert len(board)==6 and all((r["capture_utc"],r["response_sha256"],r["book_event_id"])==
                                     (stamp,h,ref["book_event_id"]) for r in board.values())
        assert schedule[day]==set(ref["scheduled_game_ids"].split("|"))
        assert len(schedule[day])==int(ref["scheduled_games"])==int(ref["matched_same_coupon_games"])
        assert {key[3] for key in quotes if key[:3]==(day,stamp,h)}==schedule[day]
        seconds = (datetime.fromisoformat(first[day])-utc(stamp)).total_seconds()
        assert seconds==int(ref["seconds_before_first_league_start"])>0
        total = Decimal(0)
        for gid in sorted(schedule[day]):
            key = day,stamp,h,gid
            market,timing = quotes[key],clocks[key]
            assert set(market)=={"ML","PL","OU"}
            q = market["OU"]
            assert q["event_id"]==timing["event_id"] and q["market_id"]==timing["market_id"]
            assert q["edition"]==timing["edition"] and q["cutoff_utc"]==first[day]
            assert all(timing[k]=="1" for k in ("parent_pass","prior_pass","pool_decay_pass"))
            for r in market.values():
                assert r["event_id"]==q["event_id"] and r["edition"]==q["edition"]
                assert all(r[k]==board["Total","O"][k] for k in ("request_utc","retrieved_utc","original_url"))
            total += Decimal(q["handicap"])
            members.append(dict(slate_date=day,aggregate_event_id=ref["book_event_id"],capture_utc=stamp,
                response_sha256=h,game_id=gid,away=q["away"],home=q["home"],event_id=q["event_id"],
                edition=q["edition"],selected_utc=q["selected_utc"],game_total=q["handicap"],
                ml_id=market["ML"]["market_id"],pl_id=market["PL"]["market_id"],ou_id=q["market_id"],
                history_pass=timing["pool_decay_pass"],forecast_issuance="UNVERIFIED",settlement="UNVERIFIED"))
        c = comparison[day]
        assert total==Decimal(c["constituent_line_sum"])
        assert Decimal(board["Total","O"]["handicap"])==Decimal(c["direct_total"])
        assert [board["Total",s]["american"] for s in "OU"]==[c["over_price"],c["under_price"]]
    assert len(days)==9 and len(members)==len({r["game_id"] for r in members})==86
    return members


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Assertions required")
    sides = event_sides(Path(sys.argv[1]))
    for suffix,rows in (("sides",sides),("members",membership(sides))):
        path = HERE/f"gs_recency_{suffix}.csv"
        body = table(rows)
        if path.exists():
            assert path.read_text(encoding="utf8")==body
        else:
            with path.open("x",encoding="utf8",newline="") as f:
                f.write(body)
        print(path.name,sha256(body.encode()).hexdigest())
