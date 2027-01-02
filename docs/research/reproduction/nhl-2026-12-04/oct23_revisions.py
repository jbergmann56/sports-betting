"""Check earlier dated projections without attributing an issuance time to any cell."""
import json
from collections import Counter,defaultdict
from pathlib import Path

import earlier_drive_fields as ed
from earlier_drive_fields import e, local, records, HERE, pin, write_once, normalized

REVISIONS = {
    "24267":("2022-10-23T04:45:48.522Z",2112,"5d90cd12b5d937ca2cc7a6a64f9bd83400c0e66ed69e6f52b532dd5e2f32e943"),
    "24414":("2022-10-23T15:51:14.036Z",2099,"a0364d8d1f86122a65ec3f4b12300fdf75b20cdfa8e10c47c0d6be138a2a159e"),
    "24610":("2022-10-23T21:05:49.170Z",2110,"d838b8bd32c69f30893371e336bc974eb2392da53a1fe5ca2a841eeb84221820")
}


def position(rev,n):
    return n+13 if rev=="24267" and n>=1997 else n


def parts(value):
    return tuple(normalized(t) for t in str(value).split("/"))


def run(home):
    if not __debug__:
        raise RuntimeError("Assertions required")
    folder = home/"Documents/ChatGPT/Gambling/outputs/NHL_WORKBOOK_FIELDS_20261229T1609Z"
    w = e.source(home/"Downloads")
    gaps = Counter(r["game_id"] for r in records(local(HERE/"pre2023_original_field_disposition.csv",ed.GAPS)))
    src = defaultdict(list)
    for r in w["source"]:
        if r["game_id"]:
            src[str(int(r["game_id"]))].append(r["source_row"])
    assert len(gaps)==1009 and sum(gaps.values())==1086
    focus = {n for i in gaps for n in src[i]}
    assert max(focus)<=2097
    raw = {g["source_row"]:g for g in w["raw"]}
    out = []
    for rev,(time,count,digest) in REVISIONS.items():
        obj = json.loads(pin((folder/(rev+".json")).read_bytes(),digest))
        assert obj["fileId"]=="1NuuKXsfCao6cbL1b9KbKbD94J8CKqBa4pjjJruqGsis"
        assert obj["revision"]==rev and obj["modified"]==time and obj["columns"]=="C K L O P Q R S T U"
        rows = obj["rows"]
        assert len(rows)==count and all(len(row)==10 for row in rows)
        assert rows[0]==["Date","Away","Home","Away Line","Home Line Odds","Away Line","Away Odds",
                         "Home Odds","Over Under","OU Odds"]
        if rev=="24267":
            assert [r[0] for r in rows[1996:2009]]==["10/13/2022"]*12+["10/14/2022"]
        assert rows[1177][1:3]==["New York Islanders","Toronto Maple Leafs"] and rows[1177][6:8]==["-175","150"]
        changed,bad,conflict = Counter(),[],[]
        for n in range(2,2098):
            g,row = raw[n],rows[position(rev,n)-1]
            assert ed.date_matches(row[0],g["c03_Date"])
            if tuple(map(normalized,row[1:3]))!=tuple(map(normalized,[g["c11_Away"],g["c12_Home"]])):
                assert n==1984 and row[1:3]==rows[1980][1:3] and row[3:]==rows[1981][3:]
                conflict.append(n)
                continue
            for j in range(15,22):
                key, = [k for k in g if k.startswith("c%02d_"%j)]
                a,b = g[key],row[j-12]
                if normalized(a)!=normalized(b):
                    if parts(a)==parts(b):
                        changed[j]+=1
                    else:
                        assert (n,j,a,b)==(1454,19,"-120/1-00","-120/+1-00")
                        bad.append(n)
        assert conflict==([] if rev=="24610" else [1984]) and bad==[1454]
        assert changed=={16:125,18:31,19:14}
        mapped = {i for i in gaps if src[i] and not set(src[i]).intersection(conflict+bad)}
        out.append(dict(revision=rev,modified=time,rows=count,sha256=digest,compared=2096,
                        inserted=position(rev,2097)-2097,trailing=count-position(rev,2097),
                        team_conflicts=len(conflict),malformed_differences=len(bad),format_changes=sum(changed.values()),
                        matched_gap_games=len(mapped),matched_missing_fields=sum(gaps[i] for i in mapped),
                        no_source=sum(not src[i] for i in gaps),conflicted_gaps=len(set(gaps)-mapped)-sum(not src[i] for i in gaps),
                        fills=0,issuance="UNVERIFIED"))
    return out


if __name__=="__main__":
    write_once("oct23_revisions",ed.table(run(Path.home())))
