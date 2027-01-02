"""Audit historical Bovada CDX coverage and exact retrieval receipts without scoring games."""
from collections import Counter,defaultdict
from datetime import datetime,timedelta
from email.utils import parsedate_to_datetime
import gzip
from hashlib import sha256
import json
from pathlib import Path
import re
import sys
from urllib.parse import parse_qs,parse_qsl,unquote,urlsplit

import summer_coupons as summer
import prior_coupons as prior
from slate_composition import HERE,local,records,csv_report,write_once

PLAN = "2d449ba2bf2be4039a31ff60a969ca6af4addeed06501c7fd302a919cbf01d71"
FOLDER = "NHL_RESIDUAL_WAYBACK_20261229T2011Z"
PULLS = "b498b085044b36fb21bff2e638f43e21243e17b20f0422d88248617ae1f46f65"
OLD = {
    "2022_23_hockey_event_root":"50933257d9243eb67f4cd4f704f0ecc18972becc7647fb9f8fec75363b5324a4",
    "2022_23_hockey_quarter":"277b940c26d0c6d7fb7734f4aaccc67c338a13418366d796c9714c963ac4a6ad",
    "2023_25_event_root":"e8b1ec0bc5061ab06fe08c65a74c8847c8dad3fc738a33687ebf107c5bee4335",
    "pre2023_gap_event_root":"e583ae02ccbd9ba5884d053ded9f54ac70fd31ae315e5f7a6e8673ac4234fc9d",
}
PINS = {"prior_coupons_sources":"6accf2a20e947b60f09aad488b1d10b2de2817965926e772fbf74147a468623a",
        "summer_coupons_sources":"eb89c52203f8b5b7c8827b864dd8081224b37d5d4b5650c43907c42a82138783",
        "summer_coupons_queries":"13cb6e26c5a52076c55479e38d16e6957fe3c9c0b33518eb68caadd54f2de116",
        "prior_coupons_indices":"5cf334c330d7e742df1d0b6faccf472d46a2f4bb1c234ff94ba308d55ec06370",
        "early_quotes_boards":"28a90d0740a4acd18985b40ea5c6c55ca007dbf9092d5f57a81562471a707851"}
ROOT = "https://www.bovada.lv/services/sports/event/"
CDX = "https://web.archive.org/cdx/search/cdx"
sha = lambda data:sha256(data).hexdigest()


def pinned(name):
    return records(local(HERE/(name+".csv"),PINS[name]))


def verified(root):
    for family,tables in (("prior",prior.run(root)),("summer",summer.run(root))):
        name = family+"_coupons_"
        for label,data in zip(("indices" if family=="prior" else "queries","sources"),tables[:2]):
            assert summer.csv_report(data).encode()==local(HERE/(name+label+".csv"),PINS[name+label])
    sources = {}
    for r in pinned("prior_coupons_sources")+pinned("summer_coupons_sources"):
        token = (r["capture_utc"],r["original_url"],r.get("cdx") or r["cdx_digest"])
        assert token not in sources
        sources[token] = r["response_sha256"]
    return sources


def windows(parts):
    last = datetime(2020,6,30)
    for start,end in sorted(parts):
        assert start==last+timedelta(days=1) and start<=end
        last = end
    assert last==datetime(2025,6,30)


def index(root):
    parts,weekends,spans = {},set(),[]
    for meta in pinned("prior_coupons_indices")+pinned("summer_coupons_queries"):
        folder = meta.get("folder",prior.INDEX)
        path = root/folder/(meta["day"]+".body")
        doc = path.read_bytes()
        assert sha(doc)==meta["sha256"] and len(doc)==int(meta["size"])
        assert meta["url"].split("?")[0]==CDX
        q = parse_qs(urlsplit(meta["url"]).query)
        assert q["url"]==[ROOT.split("://")[1]+"*"] and q["filter"]==["statuscode:200"]
        assert set(q)=={"url","from","to","output","fl","filter"}
        block = summer.parse(doc)
        assert len(block)==int(meta["count"])==max(0,len(json.loads(doc))-1)
        first,last = q["from"][0],q["to"][0]
        assert all(first.ljust(14,"0")<=r[0]<=last.ljust(14,"9") for r in block)
        if meta.get("role")=="weekend":
            assert not weekends & block
            weekends.update(block)
            continue
        spans.append(tuple(datetime.strptime(x,"%Y%m%d") for x in (first,last)))
        for row in block:
            assert row not in parts
            parts[row] = first+"-"+last
    windows(spans)
    assert len(parts)==1285 and len(weekends)==145 and weekends<parts.keys()
    assert len(set(row[:2] for row in parts))==len(parts)
    return parts,weekends


def quarters(root,parts):
    ledger,comparable,old = [],set(),set()
    for key,digest in OLD.items():
        for i,r in enumerate(json.loads(local(HERE/("wayback_"+key+"_queries.json"),digest)),1):
            q = parse_qs(urlsplit(r["url"]).query)
            suffix = "" if key=="2022_23_hockey_quarter" else "*"
            assert (q["from"],q["to"],q["url"])==([r["start"]],[r["end"]],[r["path"]+suffix])
            assert q["limit"]==["250"]
            prefix = r["path"].removesuffix("*")
            same = {z for z in parts if r["start"]<=z[0][:8]<=r["end"] and z[1].split("://")[1].startswith(prefix)}
            assert r.get("sha256") or r["http_status"]=="000"
            if r.get("sha256"):
                raw = (root/"NHL_WAYBACK_COUPON_RECOVERY"/("cdx-quarter-"+r["sha256"]+".body")).read_bytes()
                assert sha(raw)==r["sha256"]
            ok = r["http_status"]=="200"
            if ok:
                assert r["sha256"]
                found = summer.parse(raw)
                assert found<=same
                if key!="2022_23_hockey_quarter":
                    assert not comparable & same
                    comparable.update(same)
                    old.update(found)
            ledger.append(dict(query=key,ordinal=i,first=r["start"],last=r["end"],path=r["path"],
                earlier_http=r["http_status"],earlier_sha256=r.get("sha256",""),earlier_rows=len(found) if ok else "",
                at_limit=int(len(found)==250) if ok else "",later_rows=len(same),
                extra=len(same-found) if ok else "",extra_candidates=sum(summer.candidate(z[1]) for z in same-found) if ok else ""))
    return ledger,old,comparable


def classify(url,ids):
    assert url.startswith(ROOT)
    route = urlsplit(url)
    path = unquote(route.path).lower().replace("//","/").strip("/")
    fields = defaultdict(list)
    for k,v in parse_qsl(route.query,keep_blank_values=True):
        fields[k.lower()].append(v.lower())
    selected = {x.strip() for v in fields["selectedpaths"] for x in v.split(",")}
    event = ",".join(fields["event"])
    league = ",".join(fields["leagueid"])
    sport = path.split("/description/")[-1].split("/")[0]
    live = set(fields["liveonly"])
    if len(live)>1:
        return "AMBIGUOUS_LIVE"
    if live=={"true"}:
        return "LIVE_ONLY"
    if summer.candidate(url):
        return "ORIGINAL"
    if set(fields["event"]) & ids:
        return "KNOWN_EVENT_REFERENCE"
    if selected & {"2100","23142"} or re.search(r"\b(nhl|hcky|23142|2100)\b",unquote(url),re.I):
        return "REVIEW_IDENTIFIER"
    if path.endswith("/player-props-gateway/api/schedule"):
        if event:
            return "OTHER_EVENT_SCHEDULE"
        return "LEAGUE_141" if league=="141" else "OTHER_LEAGUE_SCHEDULE"
    if sport=="hockey":
        return "OTHER_HOCKEY_ROUTE"
    if path.endswith("/specials/parlay-booster"):
        return "PROMOTION_ROUTE"
    if path.endswith("/streamconfig") or "/nav/" in path:
        return "CONFIG_OR_NAV"
    if sport in ("basketball","baseball","football","tennis","soccer","politics","entertainment",
                 "ufc-mma","esports","golf","horse-racing","table-tennis","cricket","curling","volleyball",
                 "snooker","rugby-union","boxing","motor-sports") or "/nfl-specials-requests/" in path:
        return "OTHER_ROUTE"
    return "UNCLASSIFIED"

def decode(raw,digest,headers):
    import base64
    import hashlib
    def equal(b):
        return base64.b32encode(hashlib.sha1(b).digest()).decode()==digest
    if equal(raw):
        payload = gzip.decompress(raw) if raw.startswith(b"\x1f\x8b") else raw
        return payload,"wire"
    # Sometimes the archive transfer is gzip, while the indexed original was uncompressed.
    assert headers["content-encoding"].lower()=="gzip" and not headers.get("x-archive-orig-content-encoding")
    payload = gzip.decompress(raw)
    assert equal(payload)
    if "x-archive-orig-content-length" in headers:
        assert int(headers["x-archive-orig-content-length"])==len(payload)
    return payload,"decoded"


def nhl_items(doc):
    assert set(doc)=={"data","error"} and doc["error"] is None
    assert isinstance(doc["data"],list)
    for item in doc["data"]:
        assert {"event","status","leagueId","title"}<=item.keys()<={
            "event","status","leagueId","title","inplayEnabled"}
        assert (str(item["leagueId"])=="141")==(item["title"]=="National Hockey League")
        if str(item["leagueId"])=="141":
            assert str(item["event"]).isdigit()
            yield item


def verify_receipt(m,path,events,parts):
    assert datetime.fromisoformat(m["request"])<=datetime.fromisoformat(m["received"])
    if "http" not in m:
        assert m["error"] in ("ConnectionError","ConnectTimeout","ReadTimeout")
        assert not path.with_suffix(".body").exists()
        return m["error"],""
    body = path.with_suffix(".body").read_bytes()
    assert sha(body)==m["sha256"] and len(body)==m["size"]
    headers = {k.lower():v for k,v in json.loads(path.with_suffix(".headers").read_bytes()).items()}
    if m["http"]!=200:
        assert not m["exact"]
        return str(m["http"]),headers.get("location","")
    if "original" not in m:
        assert len(json.loads(body))==len(parts)+1 and summer.parse(body)==set(parts)
        return "FULL_INDEX",""
    assert parsedate_to_datetime(headers["memento-datetime"])==summer.alt.utc(m["capture"])
    data,mode = decode(body,m["digest"],headers)
    assert (mode=="wire")==m["match"]==m["exact"]
    m.update(mode=mode,decoded_sha256=sha(data))
    doc = json.loads(data)
    if isinstance(doc,dict):
        assert "/player-props-gateway/api/schedule?" in m["original"]
        found = list(nhl_items(doc))
        seen = set()
        for item in found:
            event = str(item["event"])
            assert event not in seen
            seen.add(event)
            events.append(dict(capture=m["capture"],cdx=m["digest"],event=event,
                response_sha256=m["sha256"],league_id=141,source_status=item["status"],
                source_inplay_enabled=item.get("inplayEnabled",""),query=urlsplit(m["original"]).query,
                price_status="UNSCORED",issuance="UNVERIFIED"))
        return "SCHEDULE_ONLY",str(len(found))
    events = [e for block in doc for e in block.get("events",[])]
    if any(str(e["competitionId"])=="23142" for e in events):
        raise ValueError("Additional NHL event requires full review")
    return "NO_NHL_EVENT"," ".join(sorted({str(e["competitionId"]) for e in events}))


def receipt_digest(files):
    return sha(json.dumps([(f.name,sha(f.read_bytes())) for f in files],separators=(",",":")).encode())


def attempts(root,parts,folders):
    out,by_key,events = [],defaultdict(list),[]
    for folder,token in folders:
        files = sorted((root/folder).glob("*.json"))
        assert receipt_digest(files)==token
        for f in files:
            m = json.loads(f.read_bytes())
            if "original" in m:
                key = m["capture"],m["original"],"200",m["digest"]
                assert key in parts and not summer.candidate(m["original"])
                assert summer.alt.utc(key[0])<datetime.fromisoformat(m["request"])
                assert m["archive"]=="https://web.archive.org/web/"+key[0]+"id_/"+key[1]
            else:
                assert m["url"].startswith(CDX+"?")
                q = parse_qs(urlsplit(m["url"]).query)
                assert q["limit"]==["3000"] and q["showResumeKey"]==["true"]
                assert q["from"]==["20200701"] and q["to"]==["20250630"]
                assert q["url"]==[ROOT.split("://")[1]+"*"] and q["filter"]==["statuscode:200"]
                key = None
            status,detail = verify_receipt(m,f,events,parts)
            if key:
                by_key[key].append(status)
            out.append(dict(folder=folder,receipt=f.name,received=m["received"],request=m["request"],
                capture=m.get("capture",""),url=m.get("archive") or m["url"],cdx=m.get("digest",""),
                http=m.get("http",""),sha256=m.get("sha256",""),status=status,detail=detail,mode=m.get("mode",""),decoded_sha256=m.get("decoded_sha256","")))
    return out,by_key,events


def audit(root):
    if not __debug__:
        raise RuntimeError("Assertions required")
    local(HERE/"../../decisions/2026-12-29-nhl-archive-residual-protocol.md",PLAN)
    import archived_event_scope as scope
    assert csv_report(scope.inventory(root)).encode()==local(HERE/"archived_event_scope.csv",
        "de2eac1ffcb9098a67ac6ea91089d720d9afdf200991f1e4757bfe93cc93a401")
    sources = verified(root)
    parts,weekends = index(root)
    assert set(sources)=={(t,u,d) for t,u,_,d in parts if summer.candidate(u)}
    earlier,old,comparable = quarters(root,parts)
    receipts,attempted,events = attempts(root,parts,FOLDERS)
    boards = pinned("early_quotes_boards")
    assert len(boards)==272 and len({r["game_id"] for r in boards})==218
    ids = {r["event_id"] for r in boards}
    known = {d:h for (t,u,d),h in sources.items()}
    assert len(known)==len(sources)
    teams = {name.lower().replace(" ","-").replace(".","") for name in summer.alt.TEAMS}
    assert any(r["status"]=="FULL_INDEX" for r in receipts)
    entries,linkage = [],[]
    for key in sorted(parts):
        t,u,_,d = key
        route = classify(u,ids)
        assert route not in ("REVIEW_IDENTIFIER","UNCLASSIFIED","AMBIGUOUS_LIVE")
        reviewed = route=="ORIGINAL"
        assert reviewed==summer.candidate(u)
        exact = [v for v in attempted.get(key,[]) if v in ("SCHEDULE_ONLY","NO_NHL_EVENT")]
        if d in known and not reviewed:
            assert known[d]==sha(b"[]")
        url = urlsplit(u)
        query = parse_qs(url.query,keep_blank_values=True)
        text = unquote(u).lower()
        hits = sorted(team for team in teams if team in text)
        assert not hits or reviewed or route=="LIVE_ONLY"
        earlier_status = "PRESENT" if key in old else "LIMIT_REMAINDER" if key in comparable else "OTHER_DATES"
        entries.append(dict(capture=t,original_url=u,cdx_digest=d,window=parts[key],quarter=earlier_status,
            weekend_repeat=int(key in weekends),encoded=int("%" in u),repeated=int(any(len(v)>1 for v in query.values())),
            explicit_team=" ".join(hits),original_candidate=int(reviewed),route=route,
            known_body_sha256=known.get(d,""),attempts=len(attempted.get(key,[])),verified_content=exact[0] if exact else ""))
        if route not in ("KNOWN_EVENT_REFERENCE","LEAGUE_141"):
            continue
        direct = query.get("event",[""])[0]
        close = [z for z in parts if "/hockey/nhl" in z[1] and summer.candidate(z[1])
                 and abs((summer.alt.utc(t)-summer.alt.utc(z[0])).total_seconds())<=3]
        assert len(close)==1
        ct,cu,_,cd = close[0]
        games = [r for r in boards if r["response_sha256"]==known[cd] and r["capture_utc"]==ct]
        if direct:
            assert len(games)==1 and games[0]["event_id"]==direct
        linkage.append(dict(schedule_capture=t,schedule_digest=d,reference=route,
            direct_event=direct,direct_game=games[0]["game_id"] if direct else "",
            coupon_capture=ct,coupon_url=cu,coupon_sha256=known[cd],coupon_boards=len(games),
            seconds_apart=int((summer.alt.utc(t)-summer.alt.utc(ct)).total_seconds()),
            identity="ID_ONLY" if direct else "TIME_ONLY",additional_verified_sides=0))
    target = {"KNOWN_EVENT_REFERENCE","OTHER_EVENT_SCHEDULE","LEAGUE_141","OTHER_LEAGUE_SCHEDULE",
              "OTHER_HOCKEY_ROUTE","PROMOTION_ROUTE"}
    assert len(attempted)==198
    assert all(bool(r["attempts"])==(r["route"] in target) for r in entries)
    assert len(linkage)==10 and len(entries)==1285 and len(sources)==64
    events,summary = reconcile(events,boards)
    scans = local_lookup(root,{r["event"] for r in summary})
    return dict(crawl=scans,entries=entries,quarters=earlier,attempts=receipts,links=linkage,events=events,identities=summary)



def reconcile(events,boards):
    # These are schedule identifiers. Never borrow a price or assign a game by time.
    known,grouped = defaultdict(list),defaultdict(list)
    for r in boards:
        known[r["event_id"]].append(r)
    blocked = {r["book_event_id"] for r in records(local(HERE/"alternate_bovada_blocked.csv",
        "7f62607cdfe937f00f86de17378bb4e464c344a16167f34f400d42023bcbf5da"))}
    assert len(known)==222 and not known.keys() & blocked
    assert len({(r["capture"],r["cdx"],r["event"]) for r in events})==len(events)
    for row in events:
        eid = row["event"]
        hits = known.get(eid,[])
        game_ids = {r["game_id"] for r in hits}
        assert len(game_ids)<=1
        row["reference"] = ("COUPON_ID" if hits else "POSTPONED_ID" if eid in blocked else "UNLINKED")
        row["coupon_game_reference"] = next(iter(game_ids),"")
        if hits:
            assert len({r["scheduled_utc"] for r in hits})==1
        row["scheduled_utc"] = hits[0]["scheduled_utc"] if hits else ""
        row["relative_to_schedule"] = ("EARLIER" if summer.alt.utc(row["capture"]) <
            datetime.fromisoformat(hits[0]["scheduled_utc"]) else "AT_OR_LATER") if hits else ""
        row["same_second"] = int(any(r["capture_utc"]==row["capture"] for r in hits))
        grouped[eid].append(row)
    summary = []
    for eid,rows in sorted(grouped.items()):
        refs = known.get(eid,[])
        first = min(r["capture"] for r in rows)
        earliest = min((r["capture_utc"] for r in refs),default="")
        summary.append(dict(event=eid,reference=rows[0]["reference"],coupon_game_reference=rows[0]["coupon_game_reference"],
            occurrences=len(rows),first_schedule=first,last_schedule=max(r["capture"] for r in rows),
            first_coupon=earliest,schedule_precedes_coupon=int(first<earliest) if refs else "",
            same_second=max(r["same_second"] for r in rows),additional_quotes=0,replay="BLOCKED"))
    return sorted(events,key=lambda r:(r["capture"],r["event"],r["cdx"])),summary


FOLDERS = [(FOLDER,PULLS),
           (FOLDER+"_PAGES","1304e52d9385b92aa735abce4f1027fd725938649eebf1f512723dda773ce3a2"),
           (FOLDER+"_RECHECK","4de4ea0bbe5c0e2be0dd9e2f9a36a5cb1351b9171c0c48b08fa81eac63909fcf")]
FOLDERS.extend([(FOLDER+"_MORE","1f5667940f3ec93e2c6e31de2b674db81d6157f140166453ecd5e16a75e73c9a"),
                (FOLDER+"_RETRY","db89f0f9be903dc5a502a4e442c72e72a538395c9a12d94908517285cd9c67c6")])

FOLDERS.extend([(FOLDER+"_FINAL","3bb471fb6afcb438258a5026f416caa967333e319ddadfd06123e47746e74331"),
                (FOLDER+"_REMAIN","c8c3e189185eb87af0a0b01b22d8ea60591e83a365efb566e7759c5b4c1abc26")])
def local_lookup(root,ids):
    # Read offline page copies only. Match complete IDs, never substrings.
    cache = root/"NHL_COMMON_CRAWL_20261218"
    result = []
    for f in sorted(cache.glob("*.gz")):
        raw = f.read_bytes()
        assert sha(raw)==f.name.split(".")[0]
        body = gzip.decompress(raw)
        hits = sorted(set(v.decode() for v in re.findall(rb"(?<![0-9])[0-9]{7,9}(?![0-9])",body)) & ids)
        result.append(dict(file=f.name,sha256=sha(raw),bytes=len(raw),body_bytes=len(body),
                           matches=len(hits),event_ids=" ".join(hits)))
    assert len(result)==279
    assert sha(json.dumps([(r["file"],r["sha256"]) for r in result],separators=(",",":")).encode())==(
        "427ec598e1f393998dd08d18cb1b77c95e2e4ed9129040c795c1e85c6a4ce6f2")
    return result


if __name__=="__main__":
    for name,rows in audit(Path.home()/"Documents/ChatGPT/Gambling/outputs").items():
        data = csv_report(rows)
        if "--save" in sys.argv:
            write_once("archive_residual_"+name,data)
        else:
            print(name,len(rows),sha(data.encode()))
