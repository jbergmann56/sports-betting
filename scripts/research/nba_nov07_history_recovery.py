"""N25-02. Inspect selected NBA exports without executing archived code."""
import csv
import hashlib
import io
import json
import math
from collections import Counter
from datetime import date
from pathlib import Path
from zipfile import ZipFile
ZIP_PIN = "058914eb28849cedc4a376c1872622fd0b57bcb2864635d66691f76889ea7f2c"
BASE_PIN = "41ba946be54fc4b6203df0f799b891ebd3a6164014bf070a713e187ce00193d6"
FORECAST_PINS = {
"production":"6807e1dc2753611f87df14313358eca7a2e2abd242ed17663cb8ab879bfcdea0",
"R3_challenger":"47dd4e4db6b801a059162203d3457f6ee31f4b91acb463829c86e6adc8c0d58a"}
ORIGINAL = "ff540ad573c71f04d05a7d18a32b8dd00747959080349522f53a4f4d9afe0700"
TARGET = "NBA_R4_history_through_20261105.csv"


def check(ok, message):
    if not ok:
        raise ValueError(message)


def sha(b):
    return hashlib.sha256(b).hexdigest()


def read(z, n):
    check(z.namelist().count(n)==1, "member count")
    return z.read(n)


def history(b):
    reader = csv.DictReader(io.StringIO(b.decode("utf-8-sig"), newline=""))
    fields = "game_key date season away home away_score home_score".split()
    check(all(reader.fieldnames.count(k)==1 for k in fields), "schema")
    out = {}
    for r in reader:
        check(None not in r and all(r[k] for k in fields), "missing")
        day = date.fromisoformat(r["date"])
        check(day < date(2026,11,6), "candidate or future outcome")
        key = "|".join(r[k] for k in ["date","away","home"])
        check(key==r["game_key"] and key not in out and r["away"]!=r["home"], "key")
        scores = tuple(float(r[k]) for k in ["away_score","home_score"])
        check(all(math.isfinite(v) and v>=0 and v.is_integer() for v in scores), "score")
        out[key] = (r["date"],r["season"],r["away"],r["home"],*scores)
    check(out, "empty")
    return out


def summary(rows):
    dates=Counter(r[0] for r in rows.values())
    return dict(rows=len(rows),first_date=min(dates),last_date=max(dates),
                season_2026_2027_rows=sum(r[1]=="2026/2027" for r in rows.values()),
                recent_date_counts={d:n for d,n in sorted(dates.items()) if d>="2026-10-30"})


def compare(a,b):
    common=a.keys()&b.keys()
    return dict(shared_keys=len(common),only_left=len(a.keys()-b.keys()),
                only_right=len(b.keys()-a.keys()),
                identity_differences=sum(a[k][:4]!=b[k][:4] for k in common),
                numeric_score_differences=sum(a[k][4:]!=b[k][4:] for k in common))


def audit(path, base):
    raw, original_base=Path(path).read_bytes(),Path(base).read_bytes()
    check(sha(raw)==ZIP_PIN and sha(original_base)==BASE_PIN,"archive pins")
    outputs, pins, rows={}, {}, {}
    with ZipFile(io.BytesIO(raw)) as z:
        for lane,pin in FORECAST_PINS.items():
            root="NBA_R4_R3_SCORE/"+lane+"/"
            def get(name):
                b=read(z,root+name)
                pins[root+name]=dict(bytes=len(b),sha256=sha(b))
                return b
            forecast=get("forecasts.csv")
            check(sha(forecast)==pin,"forecast identity")
            # Count only rows and release identity, with no forecast values or results.
            f=csv.DictReader(io.StringIO(forecast.decode()))
            labels=Counter(r["Release"] for r in f)
            expected="NBA_PREVIOUS_PRODUCTION_R4_20261030" if lane=="production" else "NBA_AUTHORITATIVE_R3_20261029"
            check(labels=={expected:21},"release rows")
            manifest=json.loads(get("run_manifest.json"))
            check(manifest["release"]==expected and manifest["rows"]==21
                  and manifest["history_sha256"]==ORIGINAL
                  and manifest["history_last"]=="2026-11-05","manifest")
            history_name="NBA_HISTORY_THROUGH_OCT28.csv"
            b=get(history_name)
            hashes=json.loads(get("OUTPUT_HASHES.json"))
            check(hashes[history_name]==sha(b) and hashes["forecasts.csv"]==pin,"output hashes")
            rows[lane]=history(b)
            outputs[lane]=dict(**summary(rows[lane]),forecast_rows=21,
                              original_history_sha256=manifest["history_sha256"],
                              exported_history_sha256=sha(b),
                              exported_bytes_equal_original=sha(b)==ORIGINAL)
        adapter=read(z,"scripts/score_nba_nov7_r2.py")
        pins["scripts/score_nba_nov7_r2.py"]=dict(bytes=len(adapter),sha256=sha(adapter))
        text=adapter.decode()
        check(TARGET in text and "'--production-history',str(hist)" in text
              and "'--challenger-history',str(hist)" in text,"adapter input")
        exact=any(Path(n).name==TARGET for n in z.namelist())
    with ZipFile(io.BytesIO(original_base)) as z:
        b=read(z,"nba_previous_production_r4/production/data/history.csv")
        pins["base!production/data/history.csv"]=dict(bytes=len(b),sha256=sha(b))
        base_rows=history(b)
    return dict(archive_sha256=ZIP_PIN,archive_bytes=len(raw),
                source_name=Path(path).name,source_library_id="libfile_6e1b925328e48191933bbaeace270213",
                library_version=0,base_archive_sha256=BASE_PIN,
                original_history_sha256=ORIGINAL,exact_original_member_present=exact,
                lanes=outputs,base_to_R4=compare(base_rows,rows["production"]),
                R4_to_R3=compare(rows["production"],rows["R3_challenger"]),
                member_fingerprints=pins,new_games_admitted=0,new_forecasts_reproduced=0,
                new_outcomes_evaluated=0,original_Nov6_input_identity_authenticated=False)


def validate(path,base):
    result=audit(path,base)
    check(result==audit(path,base),"replay")
    fixture=b"game_key,date,season,away,home,away_score,home_score\n2026-11-05|A|B,2026-11-05,2026/2027,A,B,90,100\n"
    a=history(fixture)
    check(compare(a,history(fixture.replace(b",90,100",b",90.0,100.0")))["numeric_score_differences"]==0,"numeric format")
    check(compare(a,history(fixture.replace(b",90,100",b",91,100")))["numeric_score_differences"]==1,"score drift")
    invalid=[fixture+fixture.splitlines(True)[1],fixture.replace(b"2026-11-05",b"2026-11-06"),
             fixture.replace(b",90,100",b",nan,100"),fixture.replace(b"|A|B",b"|C|B")]
    for b in invalid:
        try: history(b)
        except ValueError: continue
        raise AssertionError("negative fixture")
    check(sha(Path(path).read_bytes())==ZIP_PIN and sha(Path(base).read_bytes())==BASE_PIN,"unchanged")
    result["tests"]=dict(deterministic=True,input_hashes_unchanged=True,positive_fixtures=2,negative_fixtures=4)
    return result
