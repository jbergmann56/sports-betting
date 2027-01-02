"""Compare historical market cells only. Revision times do not date individual quotes."""
from collections import defaultdict
from datetime import datetime
from decimal import Decimal, InvalidOperation
import json
from pathlib import Path

import early_boards as e
from count_forward import HERE,local,records,table
from november_linkage import pin,write_once

GAPS = "dc38e3994705f0bcf0df6fde6531d9c69e8933c720768be9daae9a595c0b6974"
EARLIER = "3de6861221d75a8a2d5782c7634648ec65b06a1ea52e2a779b9ab9b4d2a7ee8e"
REVISIONS = {
    "24673":("2022-10-24T02:18:19.340Z","58dea08a56e58c3a76235729a91a03dad28f1ae5f1b365df33166fb321a86b7c"),
    "25261":("2022-10-30T13:06:42.668Z","74b118fb0aa5180924198d2e1a6303391404c9b6342199bf80169262db3d8de4")
}


def normalized(value):
    if value is None:
        return ""
    s = str(value).strip()
    if s=="EVEN":
        return Decimal(100)
    try:
        return Decimal(s)
    except InvalidOperation:
        return s


def date_matches(text,raw):
    if not text:
        return not raw
    if not raw:
        return False
    if text.count("/")==1:
        return datetime.strptime(text+"/2000","%m/%d/%Y").strftime("%m-%d")==raw[5:10]
    return datetime.strptime(text,"%m/%d/%Y").date().isoformat()==raw[:10]


def compare(root,dl):
    w = e.source(dl)
    gaps = defaultdict(list)
    for r in records(local(HERE/"pre2023_original_field_disposition.csv",GAPS)):
        assert r["original_after_audit"]=="MISSING"
        gaps[r["game_id"]].append(r["original_missing_field"])
    assert len(gaps)==1009 and sum(map(len,gaps.values()))==1086
    earlier = {r["game_id"]:r["capture"] for r in records(local(HERE/"early_boards_pairs.csv",EARLIER))}
    later = {r["game_id"]:r["capture_utc"] for r in records(local(HERE/"edition_market_pairs.csv",
             "c01d044e0fd7a91fc0f2ea065faea65f1b85bf35bd840b3ddb80929848b227fb")) if r["date"]<"2022-11-01"}
    assert len(later)==3 and len(earlier)==20
    captured = {**earlier,**later}
    source = defaultdict(list)
    for r in w["source"]:
        if r["game_id"]:
            source[str(int(r["game_id"]))].append(r["source_row"])
    raw = {r["source_row"]:r for r in w["raw"]}
    focus = set(gaps)|set(captured)
    assert max(n for i in focus for n in source[i])==2097
    out = []
    for rev,(time,digest) in REVISIONS.items():
        obj = json.loads(pin((root/"NHL_WORKBOOK_FIELDS_20261229T1526Z"/(rev+".json")).read_bytes(),digest))
        assert obj["revision"]==rev and obj["modified"]==time and obj["columns"]=="C K L O P Q R S T U"
        data = obj["rows"]
        assert data[0]==["Date","Away","Home","Away Line","Home Line Odds","Away Line","Away Odds",
                         "Home Odds","Over Under","OU Odds"]
        assert len(data)>=2097 and all(len(row)==10 for row in data)
        for n,row in enumerate(data[1:2097],2):
            g = raw[n]
            assert date_matches(row[0],g["c03_Date"])
            assert tuple(map(normalized,row[1:3]))==tuple(map(normalized,(g["c11_Away"],g["c12_Home"])))
        assert all(datetime.strptime(row[0],"%m/%d/%Y").date().isoformat()>="2022-10-21" for row in data[2097:])
        for i in sorted(focus):
            numbers = source[i]
            short = 0
            for n in numbers:
                row = data[n-1]
                short += int(row[0].count("/")==1)
                for j in range(15,22):
                    name, = [field for field in raw[n] if field.startswith("c%02d_"%j)]
                    assert normalized(raw[n][name])==normalized(row[j-12]),(rev,n,j)
            if i in captured:
                assert e.stamp(captured[i])<datetime.fromisoformat(time)
            out.append(dict(revision=rev,modified_utc=time,game_id=i,original_gaps=" ".join(sorted(gaps.get(i,[]))),
                            capture=captured.get(i,""),source_rows=" ".join(map(str,numbers)),
                            abbreviated_dates=short,fields_compared=len(numbers)*7,
                            status="SAME_MARKET_CELLS" if numbers else "NO_MAPPED_SOURCE",
                            original_fills=0,forecast_issuance="UNVERIFIED"))
    return out


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Assertions required")
    write_once("earlier_drive_fields",table(compare(Path.home()/"Documents/ChatGPT/Gambling/outputs",
                                                   Path.home()/"Downloads")))
