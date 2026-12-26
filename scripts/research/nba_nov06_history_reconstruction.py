"""Bounded reconstruction of archived NBA CSV bytes, with no model execution."""
import csv
import hashlib
import io
import json
from datetime import date
from pathlib import Path
from zipfile import ZipFile

PINS = {
 "base":"41ba946be54fc4b6203df0f799b891ebd3a6164014bf070a713e187ce00193d6",
 "later":"058914eb28849cedc4a376c1872622fd0b57bcb2864635d66691f76889ea7f2c",
 "earlier":"09a2c9837121da564771beea093705cbe406bf790ebf6cea07708f44699813ef"}
TARGET = "ff540ad573c71f04d05a7d18a32b8dd00747959080349522f53a4f4d9afe0700"


def check(ok, message):
    if not ok:
        raise ValueError(message)


def digest(b):
    return hashlib.sha256(b).hexdigest()


def member(z,n):
    check(z.namelist().count(n)==1,"member count")
    return z.read(n)


def rows(b):
    reader=csv.DictReader(io.StringIO(b.decode(),newline=""))
    values=list(reader)
    check(values and all(None not in r for r in values),"schema")
    keys=set()
    for r in values:
        check(date.fromisoformat(r["date"])<date(2026,11,6),"candidate outcome")
        key="|".join(r[k] for k in ["date","away","home"])
        check(key==r["game_key"] and key not in keys,"identity")
        keys.add(key)
    return values


def serialize(base, additions, newline):
    out=io.StringIO(newline="")
    writer=csv.DictWriter(out,fieldnames=list(base[0]),lineterminator=newline)
    writer.writeheader()
    writer.writerows(base+additions)
    return out.getvalue().encode()


def audit(base_path,later_path,earlier_path):
    paths=dict(base=base_path,later=later_path,earlier=earlier_path)
    raw={k:Path(p).read_bytes() for k,p in paths.items()}
    check(all(digest(raw[k])==PINS[k] for k in paths),"archive pins")
    fingerprints={}
    def get(z,n):
        b=member(z,n);fingerprints[n]=digest(b);return b
    with ZipFile(io.BytesIO(raw["base"])) as z:
        base=rows(get(z,"nba_previous_production_r4/production/data/history.csv"))
        scorer=get(z,"nba_previous_production_r4/production/nba.py").decode()
        check("hist.sort(key=lambda g:(g['date'],g['game_key']))" in scorer,"sort")
    with ZipFile(io.BytesIO(raw["earlier"])) as z:
        adapter=get(z,"scripts/score_nba_current.py").decode()
        check("w.writerows(existing+additions)" in adapter and
              "'away_score':int(float(a['score']))" in adapter and
              "'home_score':int(float(h['score']))" in adapter,"adapter serialization")
    with ZipFile(io.BytesIO(raw["later"])) as z:
        export=rows(get(z,"NBA_R4_R3_SCORE/production/NBA_HISTORY_THROUGH_OCT28.csv"))
        manifest=json.loads(get(z,"NBA_R4_R3_SCORE/production/run_manifest.json"))
        check(manifest["history_sha256"]==TARGET,"original pin")
    bmap={r["game_key"]:r for r in base}
    emap={r["game_key"]:r for r in export}
    check(bmap.keys()<=emap.keys() and len(base)==10295 and len(export)==10347,"coverage")
    check(all(all(bmap[k][f]==emap[k][f] for f in ["date","season","away","home"]) and
              all(float(bmap[k][f])==float(emap[k][f]) for f in ["away_score","home_score"])
              for k in bmap),"baseline drift")
    check([r["game_key"] for r in export]==sorted(emap),"export order")
    additions=[dict(r) for r in export if r["game_key"] not in bmap]
    for r in additions:
        for f in ["away_score","home_score"]:
            v=float(r[f]);check(v.is_integer() and v>=0,"score")
            r[f]=int(v)
    candidates=[]
    for label,newline in [("csv_default_CRLF","\r\n"),("LF_compatibility","\n")]:
        data=serialize(base,additions,newline)
        candidates.append(dict(rule=label,bytes=len(data),sha256=digest(data),
                               original_fingerprint_match=digest(data)==TARGET))
    return dict(input_pins=PINS,member_fingerprints=fingerprints,
                target_original_sha256=TARGET,base_rows=len(base),added_rows=len(additions),
                reconstructed_rows=len(base)+len(additions),candidate_count=len(candidates),
                candidates=candidates,exact_matches=sum(r["original_fingerprint_match"] for r in candidates),
                provider_event_order_available=False,original_Nov6_input_authenticated=False,
                new_forecasts_reproduced=0,new_evaluation_games=0,new_certified_oos_games=0)


def validate(base,later,earlier):
    v=audit(base,later,earlier)
    check(v==audit(base,later,earlier),"repeat")
    a=[dict(game_key="2026-11-05|A|B",date="2026-11-05",season="2026/2027",
            away="A",home="B",away_score="90",home_score="100")]
    b=rows(serialize(a,[],"\r\n"))
    check(a==b,"roundtrip")
    check(digest(serialize(a,[],"\r\n"))!=digest(serialize(a,[],"\n")),"newline distinction")
    cases=[serialize(a+a,[],"\r\n"),
           serialize([{**a[0],"date":"2026-11-06","game_key":"2026-11-06|A|B"}],[],"\n"),
           serialize([{**a[0],"game_key":"wrong"}],[],"\n")]
    for c in cases:
        try: rows(c)
        except ValueError: continue
        raise AssertionError("rejection")
    check(all(digest(Path(p).read_bytes())==PINS[k] for k,p in
              dict(base=base,later=later,earlier=earlier).items()),"unchanged")
    v["tests"]=dict(deterministic=True,input_hashes_unchanged=True,
                    positive_fixtures=2,negative_fixtures=3)
    return v
