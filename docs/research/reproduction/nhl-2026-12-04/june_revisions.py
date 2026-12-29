"""Restricted pre-2023 projections. Unreadable revisions have no inferred values."""
from collections import Counter,defaultdict
import json
from pathlib import Path

import earlier_drive_fields as ed
from earlier_drive_fields import HERE,local,pin,records,write_once

LISTED = [["23791","2022-06-18T16:23:27.063Z"],
          ["23800","2022-06-19T15:30:20.118Z"],
          ["23816","2022-06-19T18:25:08.792Z"],
          ["23818","2022-06-21T02:29:50.613Z"],
          ["23819","2022-06-21T17:27:31.117Z"],
          ["23825","2022-06-22T11:58:35.285Z"],
          ["23826","2022-06-23T03:02:04.257Z"],
          ["23827","2022-06-23T03:54:45.568Z"],
          ["23835","2022-06-24T03:11:20.684Z"],
          ["23837","2022-06-25T11:23:41.242Z"],
          ["23855","2022-06-26T14:37:14.686Z"],
          ["23864","2022-06-27T11:17:28.264Z"],
          ["23890","2022-10-08T15:39:34.239Z"]]
VERIFIED = {
    "23818":(1977,"377a5ecf3af73e4a4255d441147fedbb6ce28d9c55badd1a8a8a4d873aeef1d4"),
    "23826":(1978,"0345efb3231c03edd955b594dfdb6210d0c96ac6e9a9ac6a18a4eaedbb4e152a"),
    "23835":(1979,"33936c0f37dd9e6b23b577dcfe8f3e43ef826b55d6efe2185fd64adde04027b8")
}


def run(home):
    if not __debug__:
        raise RuntimeError("Assertions required")
    folder = home/"Documents/ChatGPT/Gambling/outputs/NHL_WORKBOOK_FIELDS_20261229T1644Z"
    w = ed.e.source(home/"Downloads")
    gaps = Counter(r["game_id"] for r in records(local(HERE/"pre2023_original_field_disposition.csv",ed.GAPS)))
    mapped = defaultdict(list)
    for r in w["source"]:
        if r["game_id"] and str(int(r["game_id"])) in gaps:
            mapped[str(int(r["game_id"]))].append(r["source_row"])
    raw = {r["source_row"]:r for r in w["raw"]}
    assert len(gaps)==1009 and sum(gaps.values())==1086 and len(mapped)==424
    assert sum(gaps[i] for i in mapped)==435
    out = []
    for rev,stamp in LISTED:
        base = dict(revision=rev,modified=stamp,issuance="UNVERIFIED")
        if rev not in VERIFIED:
            out.append(dict(**base,status="NO_RETAINED_PROJECTION"))
            continue
        n,digest = VERIFIED[rev]
        obj = json.loads(pin((folder/(rev+".json")).read_bytes(),digest))
        assert obj["fileId"]=="1NuuKXsfCao6cbL1b9KbKbD94J8CKqBa4pjjJruqGsis"
        assert obj["revision"]==rev and obj["modified"]==stamp and obj["columns"]=="C K L O P Q R S T U"
        rows = obj["rows"]
        assert len(rows)==n and all(len(r)==10 for r in rows)
        assert rows[0]==["Date","Away","Home","Away Line","Home Line Odds","Away Line","Away Odds",
                         "Home Odds","Over Under","OU Odds"]
        count = 0
        for i,indices in mapped.items():
            for index in indices:
                r = rows[index-1]
                old = raw[index]
                assert ed.date_matches(r[0],old["c03_Date"])
                for j,column in enumerate((11,12,15,16,17,18,19,20,21),1):
                    key, = [k for k in old if k.startswith("c%02d_"%column)]
                    assert ed.normalized(old[key])==ed.normalized(r[j]),(rev,index,column)
                count+=1
        assert count==461
        out.append(dict(**base,status="MATCHED_MAPPED_FIELDS",sha256=digest,rows=n,compared_rows=count,
                        compared_market_cells=count*7,gap_games=len(mapped),missing_fields=sum(gaps[i] for i in mapped),
                        unmapped_games=len(gaps)-len(mapped),fills=0))
    return out


if __name__=="__main__":
    from day0_forward import csv_report
    write_once("june_revisions",csv_report(run(Path.home())))
