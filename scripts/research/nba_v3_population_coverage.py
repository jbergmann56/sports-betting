"""Read-only nested population arithmetic and priced-history coverage. No model fitting."""
from collections import Counter
from pathlib import Path
import csv
import hashlib
import io
import json
from zipfile import ZipFile

MASTER="f55989eca558908e6eb7d9075921a17a2fdc9853e0298a14c4b3c36353270485"
PACKAGE="0ebb3e6d635111d54e412254d4a180766beffe64f89d874c51cac64eb22bd81f"
MARKETS=("Spread","Total_Under","Moneyline_Home")

def validate(ledger, source):
    seen=set()
    for row in ledger:
        key=row["Game_Key"]
        if key not in source or row["Market"] not in MARKETS:
            raise ValueError("unknown game or market")
        pair=key,row["Market"]
        if pair in seen:
            raise ValueError("duplicate game/market")
        seen.add(pair)
        for field in ("Date","Season"):
            if row[field]!=source[key][field]:
                raise ValueError("date/season mismatch")
        if row["Holdout"]!=source[key]["Holdout_Flag"]:
            raise ValueError("holdout mismatch")
        if row["Outcome"] not in ("W","L","P"):
            raise ValueError("outcome domain")
    return seen

def controls(ledger, source):
    tests=[]
    tests.append(ledger+[dict(ledger[0])])
    for field,value in (("Game_Key","missing-game"),("Date","1900-01-01"),
                        ("Season","2099/2100"),("Holdout","True" if ledger[0]["Holdout"]=="False" else "False"),
                        ("Market","unknown-market"),("Outcome","UNKNOWN")):
        row=dict(ledger[0]);row[field]=value
        tests.append([row])
    for rows in tests:
        try:
            validate(rows,source)
        except ValueError:
            continue
        raise AssertionError("inconsistent evidence accepted")
    return len(tests)

def run(master, package):
    raw=Path(master).read_bytes()
    if hashlib.sha256(raw).hexdigest()!=MASTER:
        raise ValueError("source fingerprint")
    records=list(csv.DictReader(io.StringIO(raw.decode("utf-8-sig"))))
    source={r["Game_Key"]:r for r in records}
    if len(source)!=len(records) or len(source)!=8909:
        raise ValueError("master population")
    blob=Path(package).read_bytes()
    if hashlib.sha256(blob).hexdigest()!=PACKAGE:
        raise ValueError("package fingerprint")
    with ZipFile(io.BytesIO(blob)) as z:
        data=z.read("NBA_V3_FULL_MARKET_CALIBRATION_LEDGER.csv")
        cfg=json.loads(z.read("NBA_MODEL_AUTHORITY_V3_FULL_MARKET_CONFIG.json"))
    ledger=list(csv.DictReader(io.StringIO(data.decode("utf-8-sig"))))
    seen=validate(ledger,source)
    if len(ledger)!=8439:
        raise ValueError("ledger population")
    seasons=sorted({r["Season"] for r in records})
    first,last=seasons[0],seasons[-1]
    if first!="2018/2019" or last!="2024/2025":
        raise ValueError("season boundary")
    by_season={}
    for season in seasons:
        targets={k for k,r in source.items() if r["Season"]==season}
        available={r["Game_Key"] for r in ledger if r["Season"]==season}
        entry=dict(master_games=len(targets),priced_unique_games=len(available),
            union_coverage=len(available)/len(targets),market_records={})
        for market in MARKETS:
            rows=[r for r in ledger if r["Season"]==season and r["Market"]==market]
            entry["market_records"][market]=dict(all_rows=len(rows),nonpush=sum(r["Outcome"]!="P" for r in rows),
                                                  pushes=sum(r["Outcome"]=="P" for r in rows))
        by_season[season]=entry
    folds={}
    for market,name in (("Spread","spread"),("Total_Under","total")):
        decisive=[r for r in ledger if r["Market"]==market and r["Outcome"]!="P" and r["Holdout"]=="False"]
        groups=sorted({r["Season"] for r in decisive})
        candidate=[]
        for season in groups[1:]:
            train=[r for r in decisive if r["Season"]<season]
            test=[r for r in decisive if r["Season"]==season]
            if not train or not test or max(r["Date"] for r in train)>=min(r["Date"] for r in test):
                raise ValueError("candidate chronology")
            candidate.append(dict(season=season,train_n=len(train),train_last=max(r["Date"] for r in train),
                test_n=len(test),test_first=min(r["Date"] for r in test),test_last=max(r["Date"] for r in test)))
        proposed=sum(r["test_n"] for r in candidate)
        declared=cfg["broad_scoring"][name]["nested_development_metrics"]["n"]
        if proposed!=declared:
            raise ValueError("declared nested count differs")
        folds[market]=dict(warmup_season=groups[0],warmup_n=sum(r["Season"]==groups[0] for r in decisive),
                          candidate_test_n=proposed,declared_nested_n=declared,
                          candidate_folds=candidate,original_executed_folds_verified=False)
    populations={}
    for label,predicate in (("development_evaluation",lambda r:first<r["Season"]<last),
                            ("reserved_validation",lambda r:r["Season"]==last)):
        target={k for k,r in source.items() if predicate(r)}
        by_market={m:{r["Game_Key"] for r in ledger if r["Market"]==m and r["Game_Key"] in target} for m in MARKETS}
        union=set.union(*by_market.values())
        intersection=set.intersection(*by_market.values())
        populations[label]=dict(score_games=len(target),priced_union=len(union),
            coverage=len(union)/len(target),all_three_markets=len(intersection),
            market_only_counts={m:len(v) for m,v in by_market.items()})
    return dict(source_rows=len(records),ledger_rows=len(ledger),unique_game_market=len(seen),
        populations=populations,seasons=by_season,candidate_nested=folds,
        rejected_controls=controls(ledger,source),new_fits=0,nested_predictions_recovered=0,
        new_prospective_games=0)
