"""Wider 2020-22 Bovada archive screen. Exclude incompatible starts at the edition level."""
from collections import Counter,defaultdict
from datetime import datetime,timezone
from email.utils import parsedate_to_datetime
from pathlib import Path
from urllib.parse import parse_qs,urlsplit
from zipfile import ZipFile
import json
import gzip

import early_boards as original
from summer_coupons import alt,body,candidate,parse,HERE,local,records,csv_report,write_once

INDEX = "NHL_PRIOR_SEASONS_INDEX_20261229T1734Z"
BODIES = "NHL_PRIOR_SEASONS_BODIES_20261229T1734Z"
SCHEDULE = "04f977e312b96b2eacb3a87c7de1f3e6b376638502388c2841e65378b11c4a59"
GAPS = "dc38e3994705f0bcf0df6fde6531d9c69e8933c720768be9daae9a595c0b6974"


def fixtures():
    games = defaultdict(dict)
    with ZipFile(HERE/"pre2023_official_club_schedules.zip") as z:
        for r in json.loads(local(HERE/"pre2023_official_schedule_manifest.json",SCHEDULE)):
            data = z.read(r["file"])
            assert alt.pin(data)==r["sha256"]
            for g in json.loads(data)["games"]:
                if g["gameType"] not in (2,3):
                    continue
                key = str(g["id"])
                pair = g["awayTeam"]["abbrev"],g["homeTeam"]["abbrev"]
                team = r["file"].split("_")[0]
                assert team in pair and team not in games[key]
                games[key][team] = (*pair,g["gameDate"],g["startTimeUTC"])
    assert len(games)==2353 and all(len(x)==2 and len(set(x.values()))==1 for x in games.values())
    return {k:next(iter(x.values())) for k,x in games.items()}


def identify(event,official,stamp):
    # A match by names and date alone is a lead. Apply the one-hour rule to this capture.
    pair = alt.teams(event)
    book = datetime.fromtimestamp(event["startTime"]/1000,timezone.utc)
    matches = [(abs((datetime.fromisoformat(t)-book).total_seconds()),gid,t)
               for gid,(a,h,d,t) in official.items() if pair==(a,h)]
    if not matches:
        raise ValueError("No matching teams")
    delta,gid,t = min(matches)
    assert delta<=12*3600 and sum(x[0]==delta for x in matches)==1
    start = datetime.fromisoformat(t)
    if event["live"]:
        state = "LIVE"
    elif delta>3600:
        state = "START_MISMATCH"
    elif alt.utc(stamp)>=min(start,book):
        state = "LATE"
    else:
        state = "IN_WINDOW"
    return dict(candidate_game=gid,away=pair[0],home=pair[1],book_start=book.isoformat(),
                scheduled=start.isoformat(),difference_seconds=int((book-start).total_seconds()),status=state)


def earlier(root):
    sides = records(local(HERE/"wayback_pre2023_multisport_side_observations.csv",original.SIDES))
    refs = original.receipts(root,sides)
    seen = {(r["capture_utc"],r["book_event_id"],r["market"],r["side"]):r for r in sides}
    assert len(seen)==len(sides)==120
    return refs,seen


def run(root):
    if not __debug__:
        raise RuntimeError("Assertions required")
    refs,seen = earlier(root)
    official = fixtures()
    gaps = records(local(HERE/"pre2023_original_field_disposition.csv",GAPS))
    missing = defaultdict(set)
    for row in gaps:
        missing[row["game_id"]].add(row["original_missing_field"])
    assert len(gaps)==1086 and len(missing)==1009
    queries,archive,events,blocked = [],[],[],[]
    items = set()
    for y in ("2020","2021"):
        p = root/INDEX/(y+".json")
        m = json.loads(p.read_bytes())
        query = parse_qs(urlsplit(m["url"]).query)
        assert query["url"]==["www.bovada.lv/services/sports/event/*"]
        assert query["from"]==[y+"0701"] and query["to"]==[str(int(y)+1)+"0630"]
        data = p.with_suffix(".body").read_bytes()
        assert m["http"]==200 and m["sha256"]==alt.pin(data)
        assert datetime.fromisoformat(m["requested"])<datetime.fromisoformat(m["received"])
        part = parse(data)
        assert len(part)==m["count"]
        items.update(part)
        queries.append(dict(**m,candidates=sum(candidate(u) for t,u,s,h in part)))
    assert len(items)==111
    for t,url,_,cdx in sorted(items):
        if not candidate(url):
            continue
        replay = "https://web.archive.org/web/"+t+"id_/"+url
        if t in refs:
            z = refs[t]
            assert (z["original_url"],z["cdx"])==(url,cdx)
            folder = original.CACHE
            requested,received,digest = z["requested"],z["received"],z["wire_sha"]
            data = (root/folder/(t+".body")).read_bytes()
            assert alt.pin(data)==digest and z["replay_url"]==replay
            doc = json.loads(gzip.decompress(data))
        else:
            folder = BODIES
            p = root/folder/(t+".json")
            r = json.loads(p.read_bytes())
            assert r["http"]==200 and r["match"] and (r["capture"],r["original"],r["archive"],r["digest"])==(t,url,replay,cdx)
            headers = {k.lower():v for k,v in json.loads(p.with_suffix(".headers").read_bytes()).items()}
            assert parsedate_to_datetime(headers["memento-datetime"])==alt.utc(t)
            requested,received,digest = r["request"],r["received"],r["sha256"]
            doc = body(p.with_suffix(".body").read_bytes(),digest,cdx)
        assert alt.utc(t)<datetime.fromisoformat(requested)<=datetime.fromisoformat(received)
        meta = dict(capture_utc=t,original_url=url,replay_url=replay,cdx=cdx,request=requested,received=received,
                    response_sha256=digest,folder=folder)
        if isinstance(doc,dict):
            assert "/nav/" in url and "events" not in doc
            doc = []
        nhl = [e for g in doc for e in g.get("events",[]) if str(e.get("competitionId"))=="23142"]
        archive.append(dict(**meta,league_entries=len(nhl)))
        for e in nhl:
            eid = str(e["id"])
            item = dict(capture_utc=t,response_sha256=digest,book_event_id=eid,description=e["description"])
            if e["description"]=="Away Goals @ Home Goals" or e["type"]!="GAMEEVENT":
                events.append(dict(**item,status="AGGREGATE" if e["type"]=="GAMEEVENT" else e["type"]))
                continue
            match = identify(e,official,t)
            gid = match["candidate_game"]
            events.append(dict(**item,**match,gap_fields=" ".join(sorted(missing.get(gid,())))))
            if match["status"] in ("LIVE","LATE"):
                continue
            for pair in alt.prices(e,alt.utc(t)).values():
                for side in pair:
                    if match["status"]=="START_MISMATCH":
                        blocked.append(dict(**item,**match,**side,eligible=0))
                    else:
                        old = seen.pop((t,eid,side["market"],side["side"]))
                        assert old["game_id"]==gid and old["original_url"]==url
                        assert all(old[k]==str(v) for k,v in side.items())
    assert len(archive)==18 and not seen and len(blocked)==54
    return queries,archive,events,blocked


if __name__=="__main__":
    for name,rows in zip(("indices","sources","events","excluded_sides"),
                         run(Path.home()/"Documents/ChatGPT/Gambling/outputs"),strict=True):
        write_once("prior_coupons_"+name,csv_report(rows))
