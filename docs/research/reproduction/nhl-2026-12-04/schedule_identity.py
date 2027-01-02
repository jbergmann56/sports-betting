"""Match historical schedule IDs to independent receipts. No new prices or grading."""
from collections import Counter, defaultdict
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from io import BytesIO
import gzip
import json
from pathlib import Path
import re
import sqlite3
import sys
from zipfile import ZipFile, BadZipFile

import archive_residual as ar
import alternate_bovada_editions as alt
from market_coverage_registry import INVENTORY
from slate_composition import HERE, local, csv_report, write_once

sha = ar.sha
ROOT = Path.home()/"Documents/ChatGPT/Gambling/outputs"
DATA = Path("C:/Github/Sports-Betting/data")
SNAP = ROOT/"NHL_SCHEDULE_ID_20261229T2027Z"/"inventory.json"
EXCLUDE = re.compile(r"account|wager|transaction|settle|cash|private|payout|ledger|bankroll|credential|auth_token|bet_history|chat_export|\.venv|site-packages|node_modules|NHL_RESIDUAL_WAYBACK|NHL_SCHEDULE_ID_",re.I)
TYPES = ".body .html .htm .json .csv .gz .zip .ndjson .jsonl .raw .warc .har .xml .xlsx".split()
LIMIT = 128*1024*1024
TARGET = re.compile(rb"1[0-9]{7}(?![0-9])")
PLAN = "350e9be896b4a9ee4f6c5ca3ec1e91a06424417c5c608fd6428e7cbafe4eaca9"
BASES = {"outputs":ROOT,"data":DATA,"downloads":Path.home()/"Downloads"}


def candidates(data,ids):
    return {m.group().decode() for m in TARGET.finditer(data)
            if (not m.start() or not 48<=data[m.start()-1]<=57) and m.group() in ids}


def inventory():
    scope = []
    for base,path in BASES.items():
        for f in path.glob("*" if base=="downloads" else "**/*"):
            key = f.relative_to(path).as_posix()
            if base=="data" and key.split("/")[0] not in {"captures","archives","daily","catalog","research","nfl","nhl_inline","GAMBLING_ROLLING_AUTHORITATIVE_QUOTES_AND_SCORES.zip"}:
                continue
            if base=="downloads" and not re.search(r"nhl|bovada|hockey",key,re.I):
                continue
            if f.suffix.lower() not in TYPES or EXCLUDE.search(key) or not f.is_file() or f.is_symlink():
                continue
            s = f.stat()
            if max(s.st_ctime,s.st_mtime)>1798576025:
                continue
            scope.append((base,key,s.st_size))
    return sorted(scope)


def members(body,depth=0):
    if depth>5:
        yield "depth",b""
    elif body.startswith(b"\x1f\x8b"):
        with gzip.GzipFile(fileobj=BytesIO(body)) as gz:
            buf=gz.read(LIMIT+1)
        if len(buf)>LIMIT:
            yield "oversize",b""
        else:
            yield from members(buf,depth+1)
    elif body.startswith(b"PK\x03\x04"):
        with ZipFile(BytesIO(body)) as z:
            for item in z.infolist():
                if EXCLUDE.search(item.filename):
                    yield "excluded",b""
                elif item.file_size>LIMIT:
                    yield "oversize",b""
                elif not item.is_dir():
                    yield from members(z.read(item),depth+1)
    else:
        yield "checked",body


def database():
    db = sqlite3.connect((DATA/"gambling.sqlite").as_uri()+"?mode=ro",uri=True)
    try:
        db.execute("BEGIN")
        rows = db.execute("select sha256, bytes from md_source_files where sensitivity in "
                          "('MODEL_INTERNAL','PUBLIC_MARKET') order by sha256").fetchall()
        assert sha("\n".join(x[0] for x in rows).encode())==INVENTORY
        for digest,size in rows:
            data = b"".join(x[0] for x in db.execute(
                "select data from md_source_file_chunks where sha256=? order by chunk_no",(digest,)))
            assert len(data)==size and sha(data)==digest
            yield "registry",digest,data
        for table in ("events","market_quotes"):
            data = "\n".join(x[0] for x in db.execute(
                "select event_id from "+table+" order by event_id")).encode()
            yield table,sha(data),data
    finally:
        db.close()



def identify(e,games):
    assert (e["type"],e["sport"],str(e["competitionId"]))==("GAMEEVENT","HCKY","23142")
    away,home=alt.teams(e)
    when=datetime.fromtimestamp(e["startTime"]/1000,timezone.utc)
    # Match the original edition audit's one-hour bound. Reject multiple candidates.
    found=[g for g in games if (g["away_abbr"],g["home_abbr"])==(away,home)
           and abs((datetime.fromisoformat(g["start_time_utc"])-when).total_seconds())<=3600]
    if len(found)!=1:
        raise ValueError("No unique fixture within one hour")
    return found[0]


def reconcile(refs,sources):
    boards={(i["capture_utc"],i["response_sha256"],i["event_id"]):i
            for i in ar.pinned("early_quotes_boards")}
    assert len(boards)==272
    games=[g for slate in ar.summer.clock.index().values() for g in slate.values()]
    results={}
    for src in ar.pinned("summer_coupons_sources")+sources:
        h,stamp=src["response_sha256"],src["capture_utc"]
        body=(ROOT/src["cache_file"]).read_bytes()
        doc=ar.summer.body(body,h,src["cdx_digest"])
        cap=alt.utc(stamp)
        for event in (e for block in doc for e in block.get("events",[])):
            eid=str(event["id"])
            if eid not in refs:
                continue
            key=stamp,h,eid
            assert key not in results
            ref=refs[eid]
            g=identify(event,games)
            start=datetime.fromisoformat(g["start_time_utc"])
            delay=int(event["startTime"]/1000-start.timestamp())
            if key in boards:
                r=boards[key]
                assert g["game_id"]==r["game_id"]==ref["coupon_game_reference"]
                assert alt.teams(event)==(r["away"],r["home"])
                assert cap<datetime.fromisoformat(r["cutoff_utc"])<=start
                assert len(alt.prices(event,cap))==3
                status="CONTROL"
            else:
                assert event["live"] is True and start<=cap
                assert ref["reference"]=="UNLINKED"
                status="LIVE_IDENTITY_ONLY"
            results[key]=dict(event=eid,game=g["game_id"],season=g["season_label"],
                away=g["away_abbr"],home=g["home_abbr"],schedule_utc=g["start_time_utc"],
                book_minus_schedule_seconds=delay,capture=stamp,response_sha256=h,
                capture_minus_schedule_seconds=int((cap-start).total_seconds()),
                live=int(event["live"]),status=status,new_quote_sides=0,replay="BLOCKED")
    controls={r["event"] for r in results.values() if r["status"]=="CONTROL"}
    assert controls=={eid for eid,r in refs.items() if r["reference"]=="COUPON_ID"}
    assert len(controls)==114
    for i in {r["event"] for r in results.values()}:
        assert len({r["game"] for r in results.values() if r["event"]==i})==1
    return [results[key] for key in sorted(results)]
def inspect(data,ids):
    count,hits=Counter(),[]
    try:
        for status,body in members(data):
            count[status]+=1
            if status=="checked":
                matched=candidates(body,ids)
                if matched:
                    h=sha(body)
                    hits.extend((h,i) for i in sorted(matched))
    except (BadZipFile,OSError,EOFError,RuntimeError,ValueError):
        count["failed"]+=1
    return [sha(data),dict(count),hits]


def snapshot(ids):
    from concurrent.futures import ThreadPoolExecutor,as_completed
    def read(row):
        base,key,size=row
        if size>LIMIT:
            return [*row,"",{"oversize":1},[]]
        data=(BASES[base]/key).read_bytes()
        assert len(data)==size
        return [*row,*inspect(data,ids)]
    rows=inventory()
    print("local inventory",len(rows),flush=True)
    with ThreadPoolExecutor(max_workers=12) as pool:
        todo=[pool.submit(read,row) for row in rows]
        results=[]
        for f in as_completed(todo):
            results.append(f.result())
            if len(results)%5000==0:
                print("read",len(results),flush=True)
    for base,digest,data in database():
        results.append([base,digest,len(data),*inspect(data,ids)])
    return json.dumps(sorted(results),separators=(",",":")).encode()



SNAP_HASH="b243cd9ea1e436142ca8ebfa5a4495b3767dd660648d50bcbef396bb3cac7005"
RECEIPTS={
    "20240105004856":"34a624fee1b424cfe3ca11f20c74ac50fc956dcefe1d4105657a812c6e32435a",
    "20240517012022":"7ac4089a3147398d2c7bb05911f1efdcd1d7eecc02fee13b13762221144e244b",
    "20241215013331":"ba27a41ddd4cd64ff487ee1ba4804de461a78e8e507b55816de49b63a98028c0",
}


def live_receipts(entries):
    result=[]
    for stamp,pin in RECEIPTS.items():
        [f]=SNAP.parent.glob(stamp+"_*.json")
        m=json.loads(local(f,pin))
        raw=f.with_suffix(".body").read_bytes()
        headers=json.loads(f.with_suffix(".headers").read_bytes())
        assert m["http"]==200 and m["exact"] and m["sha256"]==sha(raw) and m["capture"]==stamp
        assert m["archive"]=="https://web.archive.org/web/"+stamp+"id_/"+m["original"]
        assert parsedate_to_datetime(headers["memento-datetime"])==alt.utc(stamp)
        assert alt.utc(stamp)<datetime.fromisoformat(m["request"])<=datetime.fromisoformat(m["received"])
        assert sum((e["capture"],e["original_url"],e["cdx_digest"],e["route"])==
                   (stamp,m["original"],m["digest"],"LIVE_ONLY") for e in entries)==1
        key="NHL_WAYBACK_COUPON_RECOVERY/"+stamp+"-"+m["digest"]+".json"
        assert (ROOT/key).read_bytes()==raw
        result.append(dict(capture_utc=stamp,original_url=m["original"],response_sha256=m["sha256"],
                           request_utc=m["request"],retrieved_utc=m["received"],archive_url=m["archive"],
                           cache_file=key,cdx_digest=m["digest"],receipt_sha256=pin))
    return result


def historical_tables(rows,ids):
    # Only inspect archived event keys. Do not restore a journal, change a DB or read account tables.
    result=[]
    for base,key,n,digest,count,_ in rows:
        if not count.get("oversize"):
            continue
        expected=digest or "a8b5397aafaec8ef9d895f58d4336e3991068dbae32b8a84f42701e293779362"
        raw=(BASES[base]/key).read_bytes()
        assert sha(raw)==expected
        if not digest:
            _,totals,hits=inspect(raw,ids)
            assert not hits and totals["oversize"]==1
            print("extra ZIP",totals)
        with ZipFile(BytesIO(raw)) as z:
            [member]=[r for r in z.infolist() if r.file_size>LIMIT]
            assert member.filename.endswith(".sqlite")
            buf=z.read(member)
            db=sqlite3.connect(":memory:")
            try:
                db.deserialize(buf)
                db.execute("pragma query_only=1")
                for table in ("events","market_quotes"):
                    values=[r[0] for r in db.execute("select event_id from "+table)]
                    assert not ids.intersection(v.encode() for v in values)
                    result.append(dict(archive_sha256=expected,db_sha256=sha(buf),table=table,
                                       rows=len(values),ids=len(set(values)),hits=0))
            finally:
                db.close()
    return result


def report(rows,links):
    groups=defaultdict(list)
    for row in rows:
        groups[row[0]].append(row)
    expected={(r["response_sha256"],r["event"]) for r in links}
    found=set()
    summary=[]
    for base,batch in sorted(groups.items()):
        counts=sum((Counter(r[4]) for r in batch),Counter())
        hits=[(d,i) for b,k,n,d,c,hh in batch for h,i in hh]
        for d,i in hits:
            if (d,i) in expected:
                found.add((d,i))
            else:
                assert (d,i)==("8126c2ce7ee03face3852cfe88a623ad23bbba1ccc6536190ed27584eaa53f71","13440414")
        summary.append(dict(source=base,objects=len(batch),checked=counts["checked"],excluded=counts["excluded"],
            oversized=counts["oversize"],failures=counts["failed"],depth=counts["depth"],hits=len(hits),
            distinct_ids=len({i for d,i in hits}),unique_body_ids=len(set(hits)),
            manifest_sha256=sha(json.dumps(batch,separators=(",",":")).encode())))
    assert found==expected
    return summary


def audit():
    if not __debug__:
        raise RuntimeError("Verification requires assertions")
    local(HERE/"../../decisions/2026-12-29-nhl-schedule-id-protocol.md",PLAN)
    prior=ar.audit(ROOT)
    assert sha(csv_report(prior["identities"]).encode())=="1eedc0a3e5eb0a361d8d5f2ec01a232c2973816ea1370104953321a6e87968c1"
    refs={r["event"]:r for r in prior["identities"]}
    ids={i.encode() for i in refs}
    assert len(ids)==636 and all(len(i)==8 and i.startswith(b"1") for i in ids)
    data=snapshot(ids) if "--rescan" in sys.argv else SNAP.read_bytes()
    assert sha(data)==SNAP_HASH
    rows=json.loads(data)
    sources=live_receipts(prior["entries"])
    links=reconcile(refs,sources)
    tables=historical_tables(rows,ids)
    scope=report(rows,links)
    return dict(sources=sources,links=links,scope=scope,tables=tables)


if __name__=="__main__":
    for name,rows in audit().items():
        data=csv_report(rows)
        print(name,len(rows),sha(data.encode()))
        if "--save" in sys.argv:
            write_once("schedule_identity_"+name,data)
