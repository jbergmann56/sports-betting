"""Read-only archive index reconciliation. Keep earlier prices in a separate ledger."""
from collections import Counter
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path
from urllib.parse import parse_qs,urlsplit
import base64
import gzip
import hashlib
import json

import alternate_bovada_editions as alt
from slate_composition import HERE, BOARD, clock, local, records, csv_report, write_once

DIRS = {"league":"NHL_SEASON_CDX_20261229T1718Z","summer":"NHL_SUMMER_CDX_20261229T1719Z",
        "weekend":"NHL_WEEKENDS_20261229T1716Z"}
EXACT = "NHL_ARCHIVE_EXACT_20261229T1720Z"
PROVEN = "92af5a8e5bccdb63c01cbb7fa73161221d61345ffb1f69a513892f642010e929"


def candidate(url):
    x = urlsplit(url)
    q = parse_qs(x.query)
    if "true" in q.get("liveOnly",[]):
        return False
    path = x.path.rstrip("/")
    selected = {k for value in q.get("selectedPaths",[]) for k in value.split(",")}
    return (path.endswith(("/description","/hockey")) or "/hockey/nhl" in path
            or bool(selected & {"2100","23142"}))


def parse(data):
    rows = json.loads(data)
    if not rows:
        return set()
    assert rows[0]==["timestamp","original","statuscode","digest"]
    assert all(len(r)==4 and r[2]=="200" for r in rows[1:])
    return {tuple(r) for r in rows[1:]}


def indices(root):
    prior = set()
    for file in sorted((root/"NHL_WAYBACK_COUPON_RECOVERY").glob("cdx-quarter-*.body")):
        data = file.read_bytes()
        assert alt.pin(data)==file.stem.removeprefix("cdx-quarter-")
        if data.startswith(b"<html>"):
            continue
        prior.update(r for r in parse(data) if "202209"<=r[0]<"202507")
    full,parts,receipt = set(),{},[]
    for role,folder in DIRS.items():
        parts[role] = set()
        for p in sorted((root/folder).glob("*.json")):
            d = json.loads(p.read_bytes())
            data = p.with_suffix(".body").read_bytes()
            assert d["http"]==200 and d["sha256"]==alt.pin(data) and d["size"]==len(data)
            assert datetime.fromisoformat(d["requested"])<datetime.fromisoformat(d["received"])
            query = parse_qs(urlsplit(d["url"]).query)
            assert query["url"]==["www.bovada.lv/services/sports/event/*"] and query["filter"]==["statuscode:200"]
            if role!="weekend":
                y = p.stem
                assert query["from"]==[y+("0701" if role=="summer" else "0901")]
                assert query["to"]==[y+"0831" if role=="summer" else str(int(y)+1)+"0630"]
            events = parse(data)
            assert len(events)==d["count"] and not parts[role]&events
            assert all(query["from"][0].ljust(14,"0")<=r[0]<=query["to"][0].ljust(14,"9") for r in events)
            parts[role].update(events)
            receipt.append(dict(role=role,folder=folder,**d,candidates=sum(candidate(r[1]) for r in events)))
    assert len(prior)==1029 and prior<parts["league"] and len(parts["league"])==1117
    assert len(parts["weekend"])==145 and parts["weekend"]<parts["league"]
    full = parts["league"]|parts["summer"]
    assert len(full)==1174 and len(receipt)==13
    return receipt,sorted(r for r in full if candidate(r[1]))


def body(data,h,digest):
    # Validate compressed bytes exactly as captured before decoding the JSON.
    assert alt.pin(data)==h and base64.b32encode(hashlib.sha1(data).digest()).decode()==digest
    return json.loads(gzip.decompress(data) if data[:2]==b"\x1f\x8b" else data)


def official_game(event,teams):
    when = datetime.fromtimestamp(event["startTime"]/1000,timezone.utc)
    a,h = alt.teams(event)
    matches = [g for g in teams if (g["away_abbr"],g["home_abbr"])==(a,h)
               and datetime.fromisoformat(g["start_time_utc"])==when]
    if len(matches)!=1:
        raise ValueError("Need unique official fixture")
    return matches[0]


def run(root):
    if not __debug__:
        raise RuntimeError("Enable verification")
    receipt,candidates = indices(root)
    existing = {(r["capture_utc"],r["original_url"]):r for r in records(local(HERE/"alternate_bovada_sources.csv",PROVEN))}
    assert len(existing)==39 and len(candidates)==46 and existing.keys()<{r[:2] for r in candidates}
    games = [g for slate in clock.index().values() for g in slate.values()]
    selected = {r["game_id"]:r for r in records(local(HERE/"selected_game_boards.csv",BOARD))}
    ledger,extra = [],[]
    for stamp,url,_,digest in candidates:
        cap = alt.utc(stamp)
        replay = "https://web.archive.org/web/"+stamp+"id_/"+url
        known = existing.get((stamp,url))
        if known:
            name = known["cache_file"]
            request,end,h = (known[k] for k in ("request_utc","retrieved_utc","response_sha256"))
            assert replay==known["replay_url"]
        else:
            name = EXACT+"/"+stamp+".body"
            m = json.loads((root/name).with_suffix(".json").read_bytes())
            assert m["http"]==200 and (m["original"],m["capture"],m["digest"],m["archive"])==(url,stamp,digest,replay)
            headers = json.loads((root/name).with_suffix(".headers").read_bytes())
            assert parsedate_to_datetime(headers["memento-datetime"])==cap
            request,end,h = (m[k] for k in ("request","received","sha256"))
        assert cap<datetime.fromisoformat(request)<=datetime.fromisoformat(end)
        doc = body((root/name).read_bytes(),h,digest)
        events = [e for block in doc for e in block.get("events",[]) if str(e.get("competitionId"))=="23142"
                  and e.get("description")!="Away Goals @ Home Goals"]
        base = dict(capture_utc=stamp,original_url=url,response_sha256=h,request_utc=request,retrieved_utc=end)
        ledger.append(dict(**base,archive_url=replay,cache_file=name,cdx_digest=digest,
                      indexed_before=int(bool(known)),league_games=len(events),live=sum(e["live"] for e in events)))
        if known:
            continue
        for event in events:
            if event["live"]:
                continue
            game = official_game(event,games)
            gid = game["game_id"]
            original = selected[gid]
            assert cap<alt.utc(original["capture_utc"])<datetime.fromisoformat(original["cutoff_utc"])
            assert (original["away"],original["home"])==alt.teams(event)
            source = dict(game_id=gid,season=game["season_label"],league_date=game["date"],
                population=original["population"],deadline=original["cutoff_utc"],game_start_utc=game["start_time_utc"],
                edition="early_summer",**base,book_event_id=str(event["id"]),book_start_ms=event["startTime"],
                event_modified_ms=event["lastModified"],away=original["away"],home=original["home"],start_delta_sec=0)
            for pair in alt.prices(event,cap).values():
                extra.extend(dict(**source,**side) for side in pair)
    assert len(extra)==len({(r["capture_utc"],r["book_event_id"],r["outcome_id"]) for r in extra})==48
    assert Counter(r["game_id"] for r in extra)=={str(i):12 for i in (2024020001,2024020003,2024020004,2024020005)}
    return receipt,ledger,extra


if __name__=="__main__":
    data = run(Path.home()/"Documents/ChatGPT/Gambling/outputs")
    for k,table in zip(("queries","sources","sides"),data,strict=True):
        write_once("summer_coupons_"+k,csv_report(table))
