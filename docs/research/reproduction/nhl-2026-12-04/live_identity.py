"""Offline reconciliation of indexed live-only NHL captures. No price or outcome fields."""
from collections import Counter,defaultdict
from datetime import datetime
from email.utils import parsedate_to_datetime
import json
from pathlib import Path
import sys
from urllib.parse import parse_qs,urlsplit,unquote

import schedule_identity as si
from schedule_identity import ROOT, ar, alt, sha, HERE, local, csv_report, write_once

PLAN="571766e0c5f3de87b62d44e87dbe8f42c39e727bc18f57195dfe9a5b641bef11"
META="b437714c0d5c354882765988787ceb487141971732512476b9812f189247d1c2"
FOLDER=ROOT/"NHL_LIVE_ID_20261229T2042Z"


def category(url):
    s=urlsplit(url)
    if parse_qs(s.query).get("liveOnly")!=["true"] or s.hostname!="www.bovada.lv":
        return None
    path=unquote(s.path).lower()
    if "/description/" not in path:
        return None
    return {"":"mixed","hockey":"hockey","hockey/nhl":"nhl"}.get(
        path.split("/description/")[-1].strip("/"))


def manifest(folder):
    paths=sorted(folder.glob("*.json"))
    assert sha(json.dumps([(p.name,sha(p.read_bytes())) for p in paths],separators=(",",":")).encode())==META
    return paths


def verify(p,src):
    m=json.loads(p.read_bytes())
    t,url,digest=(src[k] for k in ("capture","original_url","cdx_digest"))
    assert category(url) and (m["capture"],m["original"],m["digest"])==(t,url,digest)
    assert p.stem==t+"_"+digest+"_"+str(m["attempt"])
    assert m["archive"]=="https://web.archive.org/web/"+t+"id_/"+url
    assert alt.utc(t)<datetime.fromisoformat(m["request"])<=datetime.fromisoformat(m["received"])
    meta=dict(capture=t,cdx=digest,original=url,archive=m["archive"],request=m["request"],
              received=m["received"],attempt=m["attempt"],receipt_sha256=sha(p.read_bytes()),
              http=m.get("http",""),error=m.get("error",""),response_sha256=m.get("sha256",""),
              headers_sha256="",digest_check="",status="FAILED")
    if m.get("error"):
        assert not m.get("http") and not p.with_suffix(".body").exists()
        return meta,None
    data=p.with_suffix(".body").read_bytes()
    raw=p.with_suffix(".headers").read_bytes()
    h={k.lower():v for k,v in json.loads(raw).items()}
    assert len(data)==m["size"] and sha(data)==m["sha256"]
    meta.update(headers_sha256=sha(raw))
    if m["http"]!=200:
        return meta,None
    assert parsedate_to_datetime(h["memento-datetime"])==alt.utc(t)
    body,method=ar.decode(data,digest,h)
    assert m["exact"]==(method=="wire")
    meta.update(digest_check=method,status="VERIFIED")
    return meta,body


def fixtures():
    games=[g for slate in ar.summer.clock.index().values() for g in slate.values()]
    for gid,(a,h,d,t) in ar.prior.fixtures().items():
        games.append(dict(game_id=gid,away_abbr=a,home_abbr=h,start_time_utc=t,
                          season_label=gid[:4]+"-"+str(int(gid[:4])+1)[2:]))
    assert len(games)==len({g["game_id"] for g in games})==6551
    return games


def classify(e,stamp,games,known,schedule):
    eid=str(e["id"])
    assert e["live"] is True
    g=si.identify(e,games)
    start=datetime.fromisoformat(g["start_time_utc"])
    gid=g["game_id"]
    reference=known.get(eid)
    status="UNLISTED"
    if reference:
        status="CONFIRMED" if reference["game"]==gid else "CONFLICT"
    elif eid in schedule:
        status="INCREMENTAL"
    return dict(capture=stamp,event=eid,game=gid,season=g["season_label"],away=g["away_abbr"],
                home=g["home_abbr"],scheduled=g["start_time_utc"],book_start_ms=e["startTime"],
                book_delta=int(e["startTime"]/1000-start.timestamp()),
                capture_delta=int((alt.utc(stamp)-start).total_seconds()),status=status,
                prior=reference["status"] if reference else "",eligible_sides=0,replay="BLOCKED")


def source_body(src,attempts):
    t,d=src["capture"],src["cdx_digest"]
    cache=ROOT/"NHL_WAYBACK_COUPON_RECOVERY"/(t+"-"+d+".json")
    saved=None
    if cache.exists():
        data=cache.read_bytes()
        ar.summer.body(data,sha(data),d)
        saved=ar.gzip.decompress(data) if data.startswith(b"\x1f\x8b") else data
    checked=[(r,b) for r,b in attempts if b is not None]
    assert len(checked)<=1
    body=checked[0][1] if checked else saved
    if checked and saved is not None:
        assert saved==body
    base=dict(capture=t,cdx=d,category=category(src["original_url"]),original=src["original_url"],
              requests=len(attempts),local_sha256=sha(data) if saved is not None else "",
              verified_response=checked[0][0]["response_sha256"] if checked else "",
              decoded_sha256=sha(body) if body is not None else "",
              evidence="RECEIPT" if checked else "INDEXED_COPY" if saved is not None else "UNRESOLVED",
              nhl_entries="",eligible_sides=0)
    return base,body


def audit():
    if not __debug__:
        raise RuntimeError("Assertions required")
    local(HERE/"../../decisions/2026-12-29-nhl-live-identity-protocol.md",PLAN)
    old=ar.audit(ROOT)
    assert sha(csv_report(old["entries"]).encode())=="b7d1a024b405f826d1a0c121eb10b60dade669d85488a93d98c1edc3398f69ce"
    refs={r["event"]:r for r in old["identities"]}
    receipts=si.live_receipts(old["entries"])
    prior=si.reconcile(refs,receipts)
    assert sha(csv_report(prior).encode())=="7476254ae4d1a41668159daa0db7a347f4d51ad6411f4883aabd631c047a1f6c"
    known={r["event"]:r for r in prior}
    assert len(refs)==636 and len(known)==129
    sources={(r["capture"],r["cdx_digest"]):r for r in old["entries"] if category(r["original_url"])}
    assert Counter(category(s["original_url"]) for s in sources.values())==dict(mixed=45,nhl=13,hockey=3)
    assert all(s["route"]=="LIVE_ONLY" for s in sources.values())
    files=manifest(FOLDER)+[si.SNAP.parent/(r["capture_utc"]+"_"+r["cdx_digest"]+"_1.json") for r in receipts]
    checked=defaultdict(list)
    for p in sorted(files):
        t,d,_=p.stem.split("_")
        checked[t,d].append(verify(p,sources[t,d]))
    assert checked.keys()==sources.keys()
    games=fixtures()
    events,attempts,coverage=[],[],[]
    seen={}
    for k,s in sorted(sources.items()):
        trials=checked[k]
        assert [r["attempt"] for r,b in trials]==list(range(1,1+len(trials)))
        attempts.extend(r for r,b in trials)
        rec,body=source_body(s,trials)
        coverage.append(rec)
        if body is None:
            continue
        assert seen.setdefault(k[1],rec["decoded_sha256"])==rec["decoded_sha256"]
        parsed=json.loads(body)
        found=[e for block in parsed for e in block.get("events",[]) if str(e.get("competitionId"))=="23142"]
        assert len(found)==len({str(e["id"]) for e in found})
        rec["nhl_entries"]=len(found)
        for e in found:
            row=classify(e,k[0],games,known,refs)
            events.append(dict(**row,cdx=k[1],evidence=rec["evidence"],decoded_sha256=rec["decoded_sha256"]))
    for r in events:
        r["games_per_id"]=len({e["game"] for e in events if e["event"]==r["event"]})
        r["ids_per_game"]=len({e["event"] for e in events if e["game"]==r["game"]})
        if r["games_per_id"]!=1:
            r["status"]="CONFLICT"
    return dict(attempts=attempts,coverage=coverage,events=events)


if __name__=="__main__":
    for name,rows in audit().items():
        data=csv_report(rows)
        print(name,len(rows),sha(data.encode()))
        if "--save" in sys.argv:
            write_once("live_identity_"+name,data)
