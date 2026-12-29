"""Reconcile every retained Bovada edition to the selected NHL research pairs. No results."""
from collections import defaultdict
from datetime import datetime
import gzip
from hashlib import sha256
import json
from pathlib import Path
import sys

import alternate_bovada_editions as raw
import selected_market_provenance as selected
from count_forward import HERE, local, records, table

BASE = "531df201fb37b68933a05bc342ba65a29109bb82073ebd78350a4f28aab20058"
PINS = {
    "sides":"e68c5491a42e59b2a229506f8873ea9d0801428a8adef94a85f322ce0e0cd79d",
    "sources":"92af5a8e5bccdb63c01cbb7fa73161221d61345ffb1f69a513892f642010e929",
    "timing":"c3cff1fa8dab6e4ecc0ec5a0f5c6262486fec431aea4c8cdb20782e7cfc0fee0",
    "crosswalk":"df90dbebb040ad3a3f04ec80c109b5c1e934d48ab83dc3ac2b456ada4112db88",
    "totals":"a4f7ffe7023981626932c35ec620dc92d277fb3259f72731e692269ee0e00a5e",
}
EXACT = "LINE_AND_BOTH_PRICES_MATCH"
GATES = ("contract_match","common_candidate","structural_candidate","price_candidate")


def load(name):
    return records(local(HERE/f"alternate_bovada_{name}.csv",PINS[name]))


def check_raw(cache):
    # Verify retained responses, clock checks, contracts and source records first.
    for name,body in raw.ledgers(cache):
        assert body==(HERE/name).read_text(encoding="utf8")
    expected = {(r["capture_utc"],r["book_event_id"],r["market_id"],r["outcome_id"],r["price_id"])
                for r in load("sides")}
    assert len(expected)==1584
    schema = defaultdict(set)
    seen = set()
    for rec,path in raw.sources(cache):
        b = path.read_bytes()
        raw.verify_receipt(rec,b)
        stamp = rec["capture_utc"]
        for block in json.loads(gzip.decompress(b) if b.startswith(b"\x1f\x8b") else b):
            for event in block.get("events",[]):
                if str(event.get("competitionId"))!="23142":
                    continue
                for group in event.get("displayGroups",[]):
                    for m in group["markets"]:
                        for o in m["outcomes"]:
                            p = o["price"]
                            key = (stamp,str(event["id"]),str(m["id"]),str(o["id"]),str(p["id"]))
                            if key not in expected:
                                continue
                            assert key not in seen
                            seen.add(key)
                            for level,obj in (("market",m),("outcome",o),("price",p)):
                                schema[level].update(obj.keys())
    assert seen==expected
    assert schema["market"]==set("id descriptionKey description key marketTypeId status singleOnly notes period outcomes".split())
    assert schema["outcome"]==set("id description status type price competitorId".split())
    assert schema["price"]==set("id american decimal fractional malay indonesian hongkong handicap".split())


def identity(row):
    return row["game_id"],row["capture_utc"],row["response_sha256"],row["book_event_id"]


def compare(a,b):
    # Equal terms can have different price IDs. Report both dimensions.
    if a["event_id"]!=b["event_id"]:
        ids = "EVENT_CHANGED"
    elif any(a[f]!=b[f] for f in ("market_id","outcome_id","other_outcome_id")):
        ids = "CONTRACT_ID_CHANGED"
    elif any(a[f]!=b[f] for f in ("price_id","other_price_id")):
        ids = "PRICE_ID_CHANGED"
    else:
        ids = "SAME_IDS"
    if any(selected.line(a[f])!=selected.line(b[f]) for f in ("handicap","other_handicap")):
        terms = "LINE_CHANGED"
    elif any(selected.odds(a[f])!=selected.odds(b[f]) for f in ("american","other_american")):
        terms = "PRICE_CHANGED"
    else:
        terms = "SAME_TERMS"
    assert ids!="SAME_IDS" or terms=="SAME_TERMS"
    return ids,terms


def build():
    original = records(local(HERE/"selected_market_provenance.csv",BASE))
    assert table(selected.assemble(selected.read("selected_game_boards"))).encode()==local(
        HERE/"selected_market_provenance.csv",BASE)
    by_market = {(r["game_id"],r["market"]):r for r in original}
    receipts = {(r["capture_utc"],r["response_sha256"]):r for r in load("sources")}
    timing = {identity(r):r for r in load("timing")}
    prices = {(r["game_id"],r["track"][:2]):r for r in selected.read("all_available_price_tracks")}
    tracks = {(identity(r),r["market"]):r for r in load("crosswalk")}
    previous = defaultdict(dict)
    for r in raw.ledger("all_editions_previous_game_clock"):
        ref = by_market[r["game_id"],"ML"]
        if (ref["capture_utc"],ref["response_sha256"])==(r["capture_utc"],r["response_sha256"]):
            previous[r["game_id"]][r["side"]]=r
    pairs = defaultdict(dict)
    for r in load("sides"):
        k = selected.MARKETS[r["market"]][0]
        pair = pairs[identity(r),k]
        assert r["side"] not in pair
        pair[r["side"]]=r
    assert set(tracks)==set(pairs) and len(pairs)==792
    assert len(receipts)==39 and len(by_market)==654 and len(timing)==46
    result = []
    for (key,k),pair in sorted(pairs.items()):
        gid,stamp,h,eid = key
        ref = by_market[gid,k]
        a,b = pair[ref["side"]],pair[ref["other"]]
        rec = receipts[stamp,h]
        assert len(pair)==2 and tracks[key,k]["market_id"]==a["market_id"]==b["market_id"]
        for field in ("original_url","request_utc","retrieved_utc"):
            assert rec[field]==a[field]==b[field]
        assert rec["http_status"]=="200" and rec["replay_url"]==(
            "https://web.archive.org/web/"+stamp+"id_/"+a["original_url"])
        assert (a["deadline"],a["game_start_utc"],a["league_date"],a["population"])==(
            ref["cutoff_utc"],ref["start_utc"],ref["date"],ref["population"])
        cap = raw.utc(stamp)
        assert cap < datetime.fromisoformat(a["deadline"]) and cap.timestamp()*1000<int(a["book_start_ms"])
        assert cap < datetime.fromisoformat(a["request_utc"]) <= datetime.fromisoformat(a["retrieved_utc"])
        assert int(a["event_modified_ms"]) < (cap.timestamp()+1)*1000
        assert set(previous[gid])=={"away","home"}
        pending = sorted(r["previous_game_id"] for r in previous[gid].values() if not raw.history_ok(r,cap))
        match = selected.line(ref["forecast_line"])==selected.line(a["handicap"])
        if a["edition"]=="selected":
            assert key not in timing and stamp==ref["capture_utc"]
            late = ref["pending_league"]
        else:
            check = timing[key]
            assert stamp < ref["capture_utc"]==check["selected_utc"] and check["selected_event"]==ref["event_id"]
            assert pending==check["missing_team"].split() and match==(k in check["matches"].split())
            late = check["late_league"]
            assert int(check["timing_pass"])==int(not pending and not late)
        common = not pending and not late
        price = prices.get((gid,k))
        status = "NO_ARCHIVED_TRACK"
        if price:
            candidate = dict(price,book_line=a["handicap"],book_price=a["american"],
                             opposite_book_price=b["american"],status=tracks[key,k]["price_track"])
            status = selected.price_status(candidate,k,a,b)
        else:
            assert tracks[key,k]["price_track"]=="NO_PRICE_FORECAST"
        row = dict(ref,capture_utc=stamp,book_start_ms=a["book_start_ms"],original_url=a["original_url"],
            response_sha256=h,request_utc=a["request_utc"],retrieved_utc=a["retrieved_utc"],event_id=eid,
            market_id=a["market_id"],handicap=a["handicap"],outcome_id=a["outcome_id"],price_id=a["price_id"],
            american=a["american"],other_handicap=b["handicap"],other_outcome_id=b["outcome_id"],
            other_price_id=b["price_id"],other_american=b["american"],contract_match=str(int(match)),
            team_clock=str(int(not pending)),pending_league=late,common_candidate=str(int(match and common)),
            structural_candidate=str(int(match and not pending and (k=="OU" or not late))),
            price_contract=status,price_candidate=str(int(status==EXACT and common)))
        if a["edition"]=="selected":
            assert row==ref
        ids,terms = compare(row,ref)
        if key in timing:
            assert (terms!="SAME_TERMS")==(k in timing[key]["changed_terms"].split())
        row.update(edition=a["edition"],selected_utc=ref["capture_utc"],selected_event=ref["event_id"],
                   event_modified_ms=a["event_modified_ms"],missing_team=" ".join(pending),
                   id_comparison=ids,term_comparison=terms,away=a["away"],home=a["home"],
                   replay_url=rec["replay_url"],price_track_line=price["forecast_line"] if price else "",
                   price_track_side=price["forecast_price"] if price else "",
                   price_track_opposite=price["opposite_forecast_price"] if price else "",
                   price_source_clock=price["source_snapshot"] if price else "")
        result.append(row)
    return result

def rollup(rows):
    markets,boards = defaultdict(list),defaultdict(list)
    for r in rows:
        markets[r["game_id"],r["market"]].append(r)
        boards[r["game_id"],r["capture_utc"],r["response_sha256"],r["event_id"]].append(r)
    assert len(markets)==654 and len(boards)==264
    market_rows = []
    for (gid,k),group in sorted(markets.items()):
        group.sort(key=lambda r:r["capture_utc"])
        assert len({r["capture_utc"] for r in group})==len(group)
        ref = group[-1]
        assert ref["edition"]=="selected" and all(r["edition"]!="selected" for r in group[:-1])
        ids = {(r["event_id"],r["market_id"],r["outcome_id"],r["other_outcome_id"],
                r["price_id"],r["other_price_id"]) for r in group}
        terms = {(selected.line(r["handicap"]),selected.odds(r["american"]),
                  selected.odds(r["other_american"])) for r in group}
        item = dict(game_id=gid,season=ref["season"],date=ref["date"],population=ref["population"],
                    market=k,captures=len(group),events=len({r["event_id"] for r in group}),
                    id_pairs=len(ids),terms=len(terms),first_utc=group[0]["capture_utc"],
                    selected_utc=ref["capture_utc"])
        for gate in GATES:
            hits = [r["capture_utc"] for r in group if r[gate]=="1"]
            item[gate+"_selected"]=int(ref[gate])
            item[gate+"_captures"]=len(hits)
            item[gate+"_first"]=hits[0] if hits else ""
            item[gate+"_last"]=hits[-1] if hits else ""
        item.update(same_capture_both=sum(r["structural_candidate"]==r["price_candidate"]=="1" for r in group),
                    replay="BLOCKED")
        market_rows.append(item)
    slates = defaultdict(list)
    for (gid,stamp,h,eid),group in boards.items():
        assert {r["market"] for r in group}=={"ML","PL","OU"} and len(group)==3
        assert len({r["edition"] for r in group})==1
        slates[gid].append((stamp,group))
    games = []
    for gid,seq in sorted(slates.items()):
        seq.sort(key=lambda x:x[0])
        stamp,chosen = seq[-1]
        assert all(r["edition"]=="selected" for r in chosen)
        item = dict(game_id=gid,season=chosen[0]["season"],date=chosen[0]["date"],
                    population=chosen[0]["population"],captures=len(seq),selected_utc=stamp)
        for gate in ("common_candidate","structural_candidate"):
            sets = [{r["market"] for r in group if r[gate]=="1"} for _,group in seq]
            same = [clock for (clock,_),s in zip(seq,sets,strict=True) if len(s)==3]
            item[gate+"_selected"]=" ".join(sorted(sets[-1]))
            item[gate+"_any"]=" ".join(sorted(set.union(*sets)))
            item[gate+"_max_together"]=max(map(len,sets))
            item[gate+"_all_three_utc"]=" ".join(same)
        item.update(price_ou_utc=" ".join(clock for clock,group in seq if any(
            r["market"]=="OU" and r["price_candidate"]=="1" for r in group)),replay="BLOCKED")
        games.append(item)
    assert len(games)==218
    return market_rows,games


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Assertions required")
    check_raw(Path(sys.argv[1]))
    rows = build()
    markets,games = rollup(rows)
    for name,group in (("pairs",rows),("markets",markets),("games",games)):
        path = HERE/f"edition_market_{name}.csv"
        body = table(group)
        if path.exists():
            assert path.read_text(encoding="utf8")==body,path
        else:
            with path.open("x",encoding="utf8",newline="") as f:
                f.write(body)
        print(path.name,sha256(body.encode()).hexdigest())
