"""W8-DEC-01. Pinned historical forecasts only. Run without -O."""
import ast
import json
import math
import sqlite3
import sys
from contextlib import closing
from datetime import date, timedelta
from hashlib import sha256
from pathlib import Path
from statistics import mean

import v11_selection as s

ROOT = Path.home() / "Documents/ChatGPT/Gambling/outputs"
S = "run/scored/"
FEATURES = ("base_forecasts", "pregame_features", "chronology_features")
FILES = ["daily_receipt.json", "intake/board.json", S+"audit.json"] + [
    S+x+".csv" for x in ("week8_all", "day0_all", *FEATURES)]
MARKETS = ("ML", "PL", "OU")
D0 = "ae1f9c5bf3b26deb5b421a235c14bbb28a259429edfa198db422f05265107579"
W8 = "88002c603be3a74feb3b0f3e3d5b1fa891a0a45b7c369ee72a8ddb347c19f3e0"
LEGACY = "Legacy SegmentChampion (research)"
PREFIX = "2026-12-"


def check(b, h):
    assert sha256(b).hexdigest() == h
    return b


def archived(db, r):
    prefix = r["receipt_path"].rsplit("/", 1)[0]+"/"
    pairs = list(db.execute("select stage_path,source_sha256 from md_run_inputs where run_id=?", (r["run_id"],)))
    files = {}
    for key in FILES:
        h, = [v for k,v in pairs if k == prefix+key]
        chunks = list(db.execute("select chunk_no,data from md_source_file_chunks where sha256=? order by chunk_no", (h,)))
        assert [i for i,b in chunks] == list(range(len(chunks)))
        files[key] = check(b"".join(b for i,b in chunks), h)
    for k,field in zip((FILES[0], FILES[2], S+"day0_all.csv"), ("receipt_sha256","audit_sha256","day0_csv_sha256")):
        check(files[k], r[field])
    notes, = db.execute("select notes from md_model_runs where run_id=?", (r["run_id"],)).fetchone()
    return files, "superseded" in notes


def verify(files, day):
    receipt, audit = [json.loads(files[k]) for k in (FILES[0], FILES[2])]
    assert receipt["date"] == day == audit["date"] and receipt["frozen_assets_verified"]
    assert audit["frozen_day0_sha256"] == D0
    check(files[FILES[2]], receipt["outputs"]["audit.json"])
    return {k:sha256(v).hexdigest() for k,v in files.items()}


def sources(root, db):
    s.local(Path("../../decisions/2026-12-29-nhl-week8-editions-protocol.md"),
            "04b1eef71e02727c668f9bf5cff58dbfc790f20268cc79dcc67b4ed5817e8358")
    driver = s.local(Path("week8_december_paired_ml.py"),
                     "04aba97c10b2b3fcba91d0ba3fc3a91d9b6cc66ada50614f921863ef67c584a5")
    s.local(Path("week8_contracts.py"), "77c9aab9056a867d95dfda0cd0d3dc8458106cea2449f77b254c5fc1fbe31d29")
    folders = ast.literal_eval(next(n.iter for n in ast.parse(driver).body
                                    if isinstance(n,ast.For) and isinstance(n.target,ast.Tuple)))
    ledger = s.records(check((root/"NHL_BETSHEET_2026-12-18/run/scoring/native/run/asof/results.csv").read_bytes(),
                             "e8b78ac5d1c762f8ed2b0319031d69c322ae7e152f59ca3bb369acd06307e1eb"))
    schedule = json.loads(check((root/"NHL_V11_FINALS_20261226T061008Z/schedule.json").read_bytes(), s.FINALS))
    games, delivered, v11, evidence = {}, {}, {}, []
    for block in schedule["gameWeek"]:
        day = block["date"]
        if s.START <= day <= s.END:
            for g in block["games"]:
                a,h = g["awayTeam"],g["homeTeam"]
                key = day,a["abbrev"],h["abbrev"]
                assert key not in games and g["gameState"] in ("OFF","FINAL")
                games[key] = str(g["id"]),a["score"],h["score"]
    for folder,digest,n in folders:
        day = PREFIX+folder[-2:]
        p = root/folder
        manifest = json.loads(check((p/"excel_delivery_manifest.json").read_bytes(), digest))
        raw = {k:check((p/k).read_bytes(), v) for k,v in manifest["inputs"].items()}
        files = {k:raw["native/"+k] for k in FILES}
        hashes = verify(files, day)
        check(raw["native/"+S+"all_scored_with_pnl.csv"],
              json.loads(files[FILES[0]])["outputs"]["all_scored_with_pnl.csv"])
        slate = json.loads(raw["paste_intake/schedule.json"])
        assert slate["date_ct"] == day and len(slate["games"]) == n
        for g in slate["games"]:
            key = day,g["away"],g["home"]
            final, = [r for r in ledger if (r["date"],r["away"],r["home"]) == key]
            assert final["source"] == "https://api-web.nhle.com/v1/score/"+day
            record = str(g["official_game_id"]),int(final["away_goals"]),int(final["home_goals"])
            assert games.setdefault(key,record) == record
        delivered[day] = files
        evidence.append(dict(date=day,source=folder,manifest=digest,role="original study",**hashes))
    ids = s.records(s.local(Path("../../results/2026-12-26-nhl-v11-output-identities.csv"), s.OUTPUTS))
    for r in ids:
        files, obsolete = archived(db,r)
        day = r["run_id"].split("_")[3]
        hashes = verify(files,day)
        role = "superseded" if obsolete else "V11"
        if not obsolete:
            if day in v11:
                assert all(files[k] == v11[day][k] for k in FILES[1:] if k != FILES[2])
                role = "duplicate"
            else:
                v11[day] = files
        if day in delivered and (day.endswith("15") or obsolete):
            assert files == delivered[day]
        evidence.append(dict(date=day,source=r["run_id"]+"/"+r["receipt_path"],role=role,**hashes))
    assert len(set(g[0] for g in games.values())) == len(games)
    assert len(delivered) == len(v11) == 5
    return delivered,v11,games,evidence

def vector(row, prefix, loss):
    v = tuple(row[prefix+k] for k in ("win",loss,"push"))
    assert all(0 <= float(p) <= 1 for p in v) and abs(sum(map(float,v))-1)<1e-9
    return v


def pair(w,d,day):
    m = w["family"]
    assert w["date"] == d["date"] == w["feature_cutoff_exclusive"] == day
    assert w["feature_asof"] and w["feature_asof"] < day and w["model_package_sha256"] == W8
    assert w["event_id"] == d["game_id"] and w["matchup"] == d["game"]
    assert w["model"] == LEGACY and d["model"] == f"NHL-{m}-DAY0-V1-2026-10-25"
    assert int(w["american_odds"]) == int(d["american_odds"])
    assert not w["quote_last_modified_utc"]
    if m == "ML":
        assert not w["handicap"] and not d["line"]
    else:
        assert float(w["handicap"]) == float(d["line"])
    vectors = vector(d,"model_p_","loss"),vector(w,"probability_","lose")
    if m == "ML" or not float(w["handicap"]).is_integer():
        assert all(float(v[2]) == 0 for v in vectors)
    return vectors


def normalize(dates,games):
    sides = {}
    for day,files in dates.items():
        ws = [w for w in s.records(files[S+"week8_all.csv"]) if w["model"] == LEGACY]
        ds = [d for d in s.records(files[S+"day0_all.csv"]) if "DAY0" in d["model"]]
        features = {k:s.records(files[S+k+".csv"]) for k in FEATURES}
        assert len(ws) == len(ds) == 6*len(set(w["matchup"] for w in ws))
        for w in ws:
            a,h = w["matchup"].split(" @ ")
            gid,ag,hg = games[day,a,h]
            m,side = w["family"],w["selection"]
            assert m in MARKETS and ag != hg
            orientation = (("Over","Under") if m=="OU" else (h,a)).index(side)
            label = f'{side} {float(w["handicap"]):+g}' if m=="PL" else side
            d, = [x for x in ds if (x["game"],x["market"],x["selection"]) == (w["matchup"],m,label)]
            v = pair(w,d,day)
            native = dict(day0=d,week8=w)
            for name,rows in features.items():
                x, = [r for r in rows if (r["date"],r["away"],r["home"]) == (day,a,h)]
                assert not x["away_goals"] and not x["home_goals"]
                for team in ("away","home"):
                    assert x[team+"_history_through"] and x[team+"_history_through"]<day
                native[name] = x
            key = day,gid,m,orientation
            assert key not in sides
            sides[key] = native,v,(ag,hg)
    assert len(sides)==6*len({k[1] for k in sides})
    for (day,gid,m,i),(native,v,_) in sides.items():
        other,u,_ = sides[day,gid,m,1-i]
        assert other["day0"]["game_id"] == native["day0"]["game_id"]
        assert float(other["day0"]["line"] or 0) == (-1 if m=="PL" else 1)*float(native["day0"]["line"] or 0)
        for x,y in zip(v,u):
            assert all(abs(float(x[j])-float(y[k]))<1e-9 for j,k in enumerate((1,0,2)))
    return sides


def changes(a,b):
    return "|".join(sorted(k for k in a.keys() | b.keys() if a.get(k)!=b.get(k)))


def overlap(original,refresh):
    keys = sorted(original.keys() & refresh.keys())
    assert len(keys)==90 and {k[0] for k in keys}=={PREFIX+"15",PREFIX+"16"}
    rows = []
    for key in keys:
        day,gid,m,i = key
        a,b = original[key][0],refresh[key][0]
        record = dict(date=day,game_id=gid,market=m,side=a["week8"]["selection"])
        for field in a:
            record[field+"_differences"] = changes(a[field],b[field])
        for prefix,table in (("study_",original),("v11_",refresh)):
            native,v,_ = table[key]
            d = native["day0"]
            record.update({prefix+"event":d["game_id"],prefix+"line":d["line"],prefix+"price":d["american_odds"],
                           prefix+"day0":"|".join(v[0]),prefix+"week8":"|".join(v[1]),
                           prefix+"rows_sha256":sha256(json.dumps(native,sort_keys=True).encode()).hexdigest()})
        rows.append(record)
    return rows


def metrics(v,y):
    p = list(map(float,v))
    sq = [(x-(i==y))**2 for i,x in enumerate(p)]
    return sum(sq[:2])/2,sum(sq),-math.log(p[y]) if p[y] else math.inf


def score(table,away=False):
    rows = []
    for (day,gid,m,i),(native,v,(ag,hg)) in sorted(table.items()):
        if i != int(away and m!="OU"):
            continue
        d = native["day0"]
        line = float(d["line"] or 0)
        margin = hg+ag-line if m=="OU" else (ag-hg if i else hg-ag)+line
        y = 2 if margin==0 else int(margin<0)
        dt = date.fromisoformat(day)
        row = dict(date=day,week=str(dt-timedelta(days=dt.weekday())),game_id=gid,
                   market=m,selection=d["selection"],line=d["line"],outcome=("W","L","P")[y])
        for name,vec in zip(("day0","week8"),v):
            for metric,value in zip(("ranked","full","log"),metrics(vec,y)):
                row[name+"_"+metric] = value
        rows.append(row)
    assert len(rows)==len({(r["game_id"],r["market"]) for r in rows})
    return rows

def prior(original,refresh,v11):
    expected = [
        (.189192,.200216,.568118,.592447),(.268487,.259650,.731880,.714176),(.216853,.220949,.625244,.634910),
        (.577027,.587841,.773457,.784626),(.364334,.369353,.552163,.557743),(.502831,.511624,.696261,.705481),
        (.557385,.561594,.852274,.856722),(.500936,.494988,.763710,.729504),(.537693,.538359,.821380,.812343)]
    observed = []
    for m in MARKETS:
        rows = [r for r in score(original) if r["market"]==m]
        for group in ([r for r in rows if r["date"]<s.START],[r for r in rows if r["date"]>=s.START],rows):
            observed.append(tuple(round(mean(r[model+"_"+metric] for r in group),6)
                                  for metric in ("ranked" if m=="ML" else "full","log")
                                  for model in ("week8","day0")))
    assert observed == expected
    fixture = s.records(s.local(Path("../../results/2026-12-26-nhl-week8-three-market-loss.csv"),
                                "2372d5b4baeafcf992700608d0faa5e193533aa7aac473def5942cbdef8f6bd6"))
    rows = score(refresh,away=True)
    assert len(rows)==len(fixture)==105
    for row in rows:
        saved, = [r for r in fixture if all(r[k]==row[k] for k in ("date","game_id","market"))]
        check(v11[row["date"]][S+"week8_all.csv"],saved["week8_source_sha256"])
        assert float(saved["line"])==float(row["line"] or 0)
        for name in ("day0","week8"):
            assert abs(float(saved[name+"_loss"])-row[name+"_ranked"])<1e-12


def summarize(rows):
    for m in MARKETS:
        sample = [r for r in rows if r["market"]==m]
        groups = [("pooled","all",sample)]
        for field in ("date","week"):
            for val in sorted({r[field] for r in sample}):
                groups.append((field,val,[r for r in sample if r[field]==val]))
        for kind,label,group in groups:
            out = dict(edition=sample[0]["edition"],market=m,period=kind,start=label,n=len(group),
                       pushes=sum(r["outcome"]=="P" for r in group))
            for metric in ("ranked","full","log"):
                for name in ("day0","week8"):
                    key = name+"_"+metric
                    out[key] = mean(r[key] for r in group)
                out["delta_"+metric] = out["week8_"+metric]-out["day0_"+metric]
            yield out


def study(root=ROOT):
    with closing(sqlite3.connect(s.DB.as_uri()+"?mode=ro",uri=True)) as db:
        db.execute("BEGIN")
        delivered,v11,games,evidence = sources(root,db)
    a,b = normalize(delivered,games),normalize(v11,games)
    prior(a,b,v11)
    comparisons = overlap(a,b)
    changed_lines = {(r["game_id"],r["market"]) for r in comparisons if r["study_line"]!=r["v11_line"]}
    assert len(changed_lines)==1
    game_rows,summary = [],[]
    for name,table in (("original",b|a),("refreshed",a|b)):
        rows = []
        for r in score(table):
            key = r["date"],r["game_id"],r["market"],0
            assert all(table[key[:-1]+(i,)] is (a if table[key] is a.get(key) else b)[key[:-1]+(i,)]
                       for i in (0,1))
            rows.append(dict(edition=name,source="delivery" if table[key] is a.get(key) else "v11",**r))
        assert len(rows)==189 and len({r["game_id"] for r in rows})==63
        assert {key for key,g in games.items() if g[0] not in {r["game_id"] for r in rows}}=={(s.END,"CHI","OTT")}
        game_rows.extend(rows)
        summary.extend(summarize(rows))
        fixed = [r for r in rows if (r["game_id"],r["market"]) not in changed_lines]
        for r in summarize(fixed):
            if r["market"]=="OU" and r["period"]=="pooled":
                summary.append(dict(r,period="same_line"))
    return dict(sources=evidence,overlap=comparisons,games=game_rows,metrics=summary)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Verification requires assertions")
    outputs = study()
    for row in outputs["metrics"]:
        if row["period"] != "date":
            print(*[round(x,7) if isinstance(x,float) else x for x in row.values()])
    if "--save" in sys.argv:
        for name,records in outputs.items():
            s.write_once("week8_editions_"+name,s.csv_report(records))
