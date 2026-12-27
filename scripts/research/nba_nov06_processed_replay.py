"""Frozen feature-state replay on explicitly processed history references."""
import ast
import collections
import csv
import datetime
import hashlib
import io
import json
import math
import statistics
from pathlib import Path
from zipfile import ZipFile
from scripts.research.nba_november_parameter_replay import predict

PINS={"nov06":"09a2c9837121da564771beea093705cbe406bf790ebf6cea07708f44699813ef",
"nov07":"058914eb28849cedc4a376c1872622fd0b57bcb2864635d66691f76889ea7f2c",
"base":"41ba946be54fc4b6203df0f799b891ebd3a6164014bf070a713e187ce00193d6"}
COEF="df214c5ce427f4d39a86afd2fa301f3498e5eef77617a55e9b9e7b37f8d04771"
LANES={
"r4":("production","774d6be233793179e86b8c818108ef0d2bdeb155d96eea0a2b0acde1d1c08864",
"f6be177725c5e5899fb53622b84781ac1604c47932871ab6455598537cc3bf3d",
"15d31a2975eaf524f63788ad5202b435af6d6735942ab6e54145257a027e5529","NBA_PREVIOUS_PRODUCTION_R4_20261030"),
"r3":("R3_challenger","d416e0652cab1f25d3ff2b5cee2a4b52268f72b814d80d66a49eeb47343f376e",
"682aef95d8b77438fdc178b6c3ca26c606a43fdc6e1eab6e9085a49966dcf499",
"402f6b0e9a31f5299e575544b25f6b5c8adab32177b6ea219e52c327047a61c2","NBA_AUTHORITATIVE_R3_20261029")}
OUTPUTS=[("spread_structural","Model_Home_Margin",False,1e-9),
("total_structural","Predicted_Total",False,1e-9),
("moneyline_structural","Structural_Home_Win_P",True,1e-12)]


def check(ok,message):
    if not ok: raise ValueError(message)


def sha(b): return hashlib.sha256(b).hexdigest()


def read(z,n):
    check(z.namelist().count(n)==1,"member")
    return z.read(n)


def table(b): return list(csv.DictReader(io.StringIO(b.decode("utf-8-sig"),newline="")))


def prepare(rows):
    keys=set()
    for r in rows:
        check(datetime.date.fromisoformat(r["date"])<datetime.date(2026,11,6),"future history")
        key="|".join(r[k] for k in ["date","away","home"])
        check(key==r["game_key"] and key not in keys,"history identity")
        keys.add(key)
        check(all(math.isfinite(float(r[k])) and float(r[k])>=0 for k in ["away_score","home_score"]),"score")
    return sorted(rows,key=lambda r:(r["date"],r["game_key"]))


def state(core,pin,history):
    check(sha(core)==pin,"core pin")
    # Only the pinned feature-state prefix executes. Imports and later market,
    # sizing, writer and forecast loops are excluded.
    prefix=core.decode().split("\ndef predict(",1)[0]
    check("def makefeature(" in prefix and "board=[]" not in prefix,"prefix boundary")
    tree=ast.parse(prefix)
    tree.body=[n for n in tree.body if not isinstance(n,(ast.Import,ast.ImportFrom))
               and not (isinstance(n,ast.Expr) and isinstance(n.value,ast.Constant)
                        and isinstance(n.value.value,str))]
    check(all(isinstance(n,(ast.FunctionDef,ast.Assign,ast.For)) for n in tree.body),"prefix nodes")
    check(not any(isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and
                  n.func.id in {"open","eval","exec","compile","__import__"} for n in ast.walk(tree)),"IO boundary")
    scope=dict(hist=prepare(history),collections=collections,statistics=statistics,
               datetime=datetime,math=math)
    exec(compile(tree,"<pinned frozen feature-state prefix>","exec"),scope)
    return scope["makefeature"],sha(prefix.encode())


def audit(paths):
    data={k:Path(paths[k]).read_bytes() for k in PINS}
    check(all(sha(data[k])==PINS[k] for k in PINS),"archive pins")
    groups=[];features_total=0;imputed=0;prefix_pins={}
    with ZipFile(io.BytesIO(data["base"])) as base, ZipFile(io.BytesIO(data["nov06"])) as original, ZipFile(io.BytesIO(data["nov07"])) as later:
        r3bytes=read(base,"nba_previous_production_r4/R3_CHALLENGER_ARCHIVE.zip")
        with ZipFile(io.BytesIO(r3bytes)) as nested:
            board=table(read(original,"quotes/nba_game_lines.csv"))
            expected={("2026-11-06",r["away"],r["home"]) for r in board}
            check(len(board)==len(expected)==9,"board")
            for model,(lane,corepin,hpin,fpin,release) in LANES.items():
                z,root=(base,"nba_previous_production_r4/production/") if model=="r4" else (nested,"nba_authoritative_r3/")
                core=read(z,root+"scoring_core.py")
                coeff=read(z,root+"data/v27_coefficients.json")
                check(sha(coeff)==COEF,"coefficient pin")
                h=read(later,"NBA_R4_R3_SCORE/"+lane+"/NBA_HISTORY_THROUGH_OCT28.csv")
                f=read(original,"scoring/nba_"+model+"_full.csv")
                check(sha(h)==hpin and sha(f)==fpin,"history/forecast pin")
                history=table(h);check(len(history)==10347,"history count")
                make,prefix_pins[model]=state(core,corepin,history)
                rows=table(f);bykey=collections.defaultdict(list)
                for r in rows:
                    check(r["Release"]==release,"release")
                    bykey[(r["Date"],r["Away"],r["Home"])].append(r)
                check(set(bykey)==expected and len(rows)==27,"cohort")
                deltas={name:[] for name,_,_,_ in OUTPUTS}
                for key,rr in sorted(bykey.items()):
                    check(len(rr)==3 and {r["Market"] for r in rr}=={"Moneyline","Spread","Total"},"market keys")
                    feature=make(key[2],key[1],datetime.date.fromisoformat(key[0]))
                    check(len(feature)==28 and all(math.isfinite(float(v)) for v in feature.values()),"features")
                    features_total+=len(feature)
                    for name,field,logistic,tol in OUTPUTS:
                        saved={float(r[field]) for r in rr}
                        check(len(saved)==1 and all(math.isfinite(x) for x in saved),"saved target")
                        value,n=predict(feature,json.loads(coeff)["models"][name],logistic);imputed+=n
                        deltas[name].append(abs(value-next(iter(saved))))
                for name,field,logistic,tol in OUTPUTS:
                    ds=deltas[name]
                    groups.append(dict(model=model,output=field,checks=len(ds),
                        passed=sum(d<=tol for d in ds),max_absolute_difference=max(ds),tolerance=tol))
    return dict(evidence_class="frozen-code replay on later processed-history reference",
                archive_pins=PINS,core_pins={m:x[1] for m,x in LANES.items()},
                coefficient_sha256=COEF,prefix_sha256=prefix_pins,candidate_games=9,
                model_game_pairs=18,feature_values_generated=features_total,
                forecast_checks=sum(g["checks"] for g in groups),
                passed_forecast_checks=sum(g["passed"] for g in groups),groups=groups,
                imputed_feature_uses=imputed,independent_feature_certification=False,
                original_input_availability_authenticated=False,outcomes_accessed=False,
                new_evaluation_games=0,new_certified_oos_games=0)


def validate(paths):
    result=audit(paths)
    check(result==audit(paths),"repeat")
    toy={"intercept":1.,"features":[{"Feature":"x","Imputer_Median":4.,
         "Scaler_Mean":2.,"Scaler_Scale":2.,"Coefficient_Standardized":3.}]}
    check(predict({"x":6},toy)==(7.,0),"linear")
    check(abs(predict({"x":6},toy,True)[0]-1/(1+math.exp(-7)))<1e-15,"logistic")
    r=dict(game_key="2026-11-05|A|B",date="2026-11-05",away="A",home="B",
           away_score="90",home_score="100")
    bads=[[r,r],[{**r,"date":"2026-11-06"}],[{**r,"game_key":"wrong"}],
          [{**r,"away_score":"nan"}]]
    for bad in bads:
        try: prepare(bad)
        except ValueError: continue
        raise AssertionError("invalid history accepted")
    try: state(b"changed",LANES["r4"][1],[r])
    except ValueError: pass
    else: raise AssertionError("bad core")
    check(all(sha(Path(paths[k]).read_bytes())==PINS[k] for k in PINS),"unchanged")
    result["tests"]=dict(deterministic=True,input_hashes_unchanged=True,positive_fixtures=2,negative_fixtures=5)
    return result
