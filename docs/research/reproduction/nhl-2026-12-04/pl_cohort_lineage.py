"""Trace two frozen data editions to the archived NHL Model aggregate PL counts.
No price estimation, prediction, grading, registry dispatch, or outcome access.
"""
from collections import Counter
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
import sys
from zipfile import ZipFile

from slate_composition import MASTER,ARCHIVE,records,csv_report,write_once

V3="508bde322897706e25da16e6ccc4f13c4c863caa06382a3cee9e6be10ac65bd2"
DIRECT="17573bed423f4f428ce4603d868b370572abb1c9777f80c5bf8defa5f160b8a8"
# NHL Model message ad6fe3b2-38bf-45bc-aa3c-43f787b25de8. Aggregate claims only.
COUNTS={"2021":(949,0,3),"2022":(1400,1,0),"2023":(300,1099,1),
        "2024":(0,1398,2),"2025":(12,1386,0)}
PL=("pl_away","pl_price_away","pl_price_home")
ML=("ml_away","ml_home")
KEYS=("game_id","season_end","date","away_abbr","home_abbr")


def read(path,pin,name,digest):
    assert sha256(path.read_bytes()).hexdigest()==pin
    with ZipFile(path) as z:
        [f]=[i for i in z.namelist() if i.endswith(name)]
        data=z.read(f)
    assert sha256(data).hexdigest()==digest
    rows=records(data)
    by_id={r["game_id"]:r for r in rows}
    assert len(by_id)==len(rows)==6551
    return by_id


def complete(row,fields,label):
    flags=[bool(row[k].strip()) for k in fields]
    assert len(set(flags))==1 and row[label]==str(int(all(flags)))
    return flags[0]


def compare(a,b):
    assert all(a[k]==b[k] for k in KEYS)
    earlier=complete(a,PL,"pl_eligible")
    now=complete(b,PL,"pl_eligible")
    ml=complete(b,ML,"ml_eligible")
    if earlier:
        assert now and all(Decimal(a[k])==Decimal(b[k]) for k in PL)
    if now:
        assert ml and abs(Decimal(b["pl_away"]))==Decimal("1.5")
        assert all(abs(Decimal(b[k]))>=100 for k in PL[1:])
        if not earlier:
            assert all(b[k+"_audit_status"]=="directly_recovered" for k in PL)
        return "PL_PRESENT" if earlier else "PL_RECOVERED"
    return "ML_ONLY" if ml else "NEITHER"


def audit(home):
    x=read(home/"Downloads/NHL_SEGMENT_CHAMPION_CHALLENGER_PACKAGE.zip",ARCHIVE,
           "outputs/nhl_rebuild_2025/NHL_DB_CLEAN_REBUILT_2025.csv",MASTER)
    y=read(home/"Documents/ChatGPT/Gambling/outputs/NHL_RESEARCH_20261205_RECOVERED/NHL_ML_DIRECT_RECONSTRUCTION_PACKAGE_V3.zip",
           V3,"NHL_HISTORICAL_MARKET_MASTER_ML_DIRECT_V3.csv",DIRECT)
    assert x.keys()==y.keys()
    flags={gid:compare(x[gid],y[gid]) for gid in x}
    summaries,exceptions=[],[]
    for year,target in COUNTS.items():
        games=[k for k in y if y[k]["season_end"]==year]
        [role]={y[k]["validation_role"] for k in games}
        c=Counter(flags[k] for k in games)
        actual=(c["PL_PRESENT"]+c["PL_RECOVERED"],c["ML_ONLY"],c["NEITHER"])
        assert actual==target
        potential=[y[k] for k in games if flags[k]=="ML_ONLY"]
        book=Counter(r["ml_direct_selected_book"] for r in potential)
        summaries.append(dict(season_end=year,original_role=role,games=len(games),original_pl=c["PL_PRESENT"],
            additions=c["PL_RECOVERED"],paired_pl=actual[0],ml_only=actual[1],neither=actual[2],
            ml_only_direct=sum(v for k,v in book.items() if k),ml_only_open=sum(
                r["ml_snapshot"]=="opening_fallback" for r in potential),
            chat_retained=target[0],chat_estimated=target[1],chat_missing=target[2],
            match="COUNTS_ONLY",prediction_file="UNVERIFIED"))
        for k in sorted(games):
            if flags[k] in ("PL_RECOVERED","NEITHER") or (flags[k]=="ML_ONLY" and year=="2022"):
                exceptions.append(dict(**{f:y[k][f] for f in KEYS},state=flags[k],
                    source_status=y[k]["pl_price_home_audit_status"],model_row="UNVERIFIED"))
    assert sum(r["games"] for r in summaries)==6551
    return dict(cohorts=summaries,exceptions=exceptions)


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Assertions required")
    for name,rows in audit(Path.home()).items():
        body=csv_report(rows)
        print(name,len(rows),sha256(body.encode()).hexdigest())
        if "--save" in sys.argv:
            write_once("pl_cohort_lineage_"+name,body)
