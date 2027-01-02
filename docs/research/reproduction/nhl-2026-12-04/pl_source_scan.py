"""Find original NHL puck-line tables and dispatcher signatures without opening wager files."""
from collections import Counter,defaultdict
from concurrent.futures import ThreadPoolExecutor
import json
import sys
from zipfile import BadZipFile
from schedule_identity import SNAP,SNAP_HASH,BASES,database,members,sha
from slate_composition import csv_report,write_once

TERMS=(b"earlyseasonmoderateev",b"early_season_moderate_ev",b"nhl_pl_production",b"nhl_pl_v3",
       b"nhl_pl_v2",b"pl_segment_production",b"pl_2023_25_walkforward",b"pl_v3_challenger",
       b"pl_market_reconstruction",b"pl_segment_exploration",b"pl_production_verified",
       b"pl_early_composite",b"ou_late_over_consensus",b"segment_router",b"segment_v0.1")
TARGET="6e9f6b1c684bf6bdf46aa1f16383c7447c7cbdd40bedb4d313470dd6ed6c6be3"


def signatures(body):
    h=sha(body)
    lower=body.lower()
    result=[t.decode() for t in TERMS if t in lower]
    if h==TARGET:
        result.append("oct29_ledger_hash")
    header=body[:8192].split(b"\n",1)[0].lower()
    if b"," in header and not header.lstrip().startswith((b"<",b"[",b"{")) and (b"puck" in header or b"pl_" in header or b"_pl" in header):
        if any(t in header for t in (b"v2",b"v3",b"pred",b"prob",b"provenance",b"selected",b"estimat",b"reconstr",b"model",b"ev_")):
            fields=header.decode("utf8","replace").split(",")
            lines=len(body.splitlines())-1
            feature=" ".join(f.strip().strip('"') for f in fields if
                             any(k in f for k in ("pl_","_pl","pred","v2","v3","puck","prob","game_id","spread","odds","model")))
            result.append(("pl_header",sha(header),lines,feature[:600]))
    if b"," in header and (b"game" in header or b"season" in header) and any(
            k in header for k in (b"pred",b"prob",b"v2",b"v3",b"price",b"odds",b"selected",b"market")):
        lines=len(body.splitlines())-1
        if lines in (36,110,118,192,4195,6545,8390):
            result.append(("row_count",sha(header),lines,header.decode("utf8","replace")[:480]))
    return h,result


def inspect(data):
    counts,hits=Counter(),[]
    try:
        for status,body in members(data):
            counts[status]+=1
            if status=="checked":
                h,terms=signatures(body)
                if terms:
                    hits.append((h,terms))
    except (BadZipFile,OSError,EOFError,ValueError,RuntimeError):
        counts["failed"]+=1
    return counts,hits


def run():
    assert sha(SNAP.read_bytes())==SNAP_HASH
    tally=defaultdict(Counter)
    matches=defaultdict(set)
    headers={}
    seen=set()
    def add(base,stats):
        counts,hits=stats
        tally[base].update(counts)
        for h,terms in hits:
            for term in terms:
                if isinstance(term,tuple):
                    label,head,n,feature=term
                    headers[head]=feature
                else:
                    label,head,n=term,"",""
                matches[base,label].add((h,head,n))
    def read(row):
        b,key,n,d=row
        buf=(BASES[b]/key).read_bytes()
        assert len(buf)==n and sha(buf)==d
        return inspect(buf)
    rows=[]
    for b,key,n,d,_,_ in json.loads(SNAP.read_bytes()):
        if b not in BASES:
            continue
        tally[b]["objects"]+=1
        if not d:
            tally[b]["oversize"]+=1
        elif (b,d) not in seen:
            seen.add((b,d))
            rows.append((b,key,n,d))
        else:
            tally[b]["duplicate"]+=1
    with ThreadPoolExecutor(8) as pool:
        for (b,k,n,d),stats in zip(rows,pool.map(read,rows),strict=True):
            add(b,stats)
    for b,d,data in database():
        if b=="registry":
            tally[b]["objects"]+=1
            add(b,inspect(data))
    return dict(scope=[dict(source=b,**{k:c[k] for k in ("objects","duplicate","checked","excluded","oversize","failed","depth")})
                       for b,c in sorted(tally.items())],
                hits=[dict(source=b,signature=t,member_sha256=h,header_sha256=head,data_lines=n)
                      for (b,t),hs in sorted(matches.items()) for h,head,n in sorted(hs)]),headers


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Assertions required")
    out,headers=run()
    for name,rows in out.items():
        data=csv_report(rows)
        print(name,len(rows),sha(data.encode()))
        print(rows if name=="scope" else Counter(r["signature"] for r in rows),flush=True)
        if "--save" in sys.argv:
            write_once("pl_source_scan_"+name,data)
