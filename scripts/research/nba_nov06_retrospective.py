"""Nine-game paired retrospective structural diagnostics. No price/account reads."""
import csv
import datetime
import hashlib
import io
import json
import math
from pathlib import Path
from zipfile import ZipFile
from zoneinfo import ZoneInfo
SOURCE="2bc207c26ac260fef593899bfe33407239e63626b1c6548cc6ed4a9f5bc763a4"
BODY="a4e5d91aeb6f82606a57d6003c2a20887b15c447861892c982cfda4110ea6232"
ZIP="09a2c9837121da564771beea093705cbe406bf790ebf6cea07708f44699813ef"
PINS={"r3":"402f6b0e9a31f5299e575544b25f6b5c8adab32177b6ea219e52c327047a61c2",
"r4":"15d31a2975eaf524f63788ad5202b435af6d6735942ab6e54145257a027e5529"}
LABELS={"r3":"NBA_AUTHORITATIVE_R3_20261029","r4":"NBA_PREVIOUS_PRODUCTION_R4_20261030"}
FIELDS=["Model_Home_Margin","Predicted_Total","Structural_Home_Win_P"]


def check(ok,msg):
    if not ok:raise ValueError(msg)


def sha(b):return hashlib.sha256(b).hexdigest()


def prediction(values):
    x=tuple(float(v) for v in values)
    check(len(x)==3 and all(math.isfinite(v) for v in x) and 0<x[2]<1,"invalid prediction")
    return x


def final_score(value):
    x=float(value)
    check(math.isfinite(x) and x>=0 and x.is_integer(),"invalid score")
    return int(x)


def load_cases(archive,body,manifest):
    zr,br,mr=[Path(p).read_bytes() for p in [archive,body,manifest]]
    check(sha(zr)==ZIP and sha(br)==BODY and sha(mr)==SOURCE,"source pin")
    source=json.loads(mr);records=source["records"]
    check(len(records)==9 and source["coverage"]["official_final_valid"]==9,"cohort")
    keys={(r["date"],r["away"],r["home"]) for r in records}
    check(len(keys)==9 and {k[0] for k in keys}=={"2026-11-06"},"identity keys")
    preds={}
    with ZipFile(io.BytesIO(zr)) as z:
        for model,pin in PINS.items():
            name="scoring/nba_"+model+"_full.csv"
            check(z.namelist().count(name)==1,"archive member")
            raw=z.read(name);check(sha(raw)==pin,"forecast pin")
            groups={}
            for r in csv.DictReader(io.StringIO(raw.decode("utf-8-sig"))):
                check(r["Release"]==LABELS[model],"release")
                key=tuple(r[k] for k in ["Date","Away","Home"])
                groups.setdefault(key,[]).append(r)
            check(set(groups)==keys,"forecast keys")
            pp={}
            for key,rr in groups.items():
                check(len(rr)==3 and {r["Market"] for r in rr}=={"Moneyline","Spread","Total"},"market coverage")
                values={prediction([r[k] for k in FIELDS]) for r in rr}
                check(len(values)==1,"target agreement");pp[key]=values.pop()
            preds[model]=pp
    events=json.loads(br)["events"];byid={}
    for e in events:
        eid=str(e["id"]);check(eid not in byid,"duplicate event");byid[eid]=e
    cases=[]
    for r in sorted(records,key=lambda r:r["official_game_id"]):
        eid=r["official_game_id"];e=byid[eid]
        check(e["status"]["type"]["completed"] is True and e["status"]["type"]["name"]=="STATUS_FINAL","final")
        check(len(e["competitions"])==1,"competition")
        c=e["competitions"][0]["competitors"]
        a=[x for x in c if x["homeAway"]=="away"];h=[x for x in c if x["homeAway"]=="home"]
        check(len(a)==len(h)==1,"sides");a,h=a[0],h[0]
        t=datetime.datetime.fromisoformat(e["date"].replace("Z","+00:00"))
        check(t.utcoffset() is not None,"time")
        day=t.astimezone(ZoneInfo("America/Chicago")).date().isoformat()
        check((day,a["team"]["displayName"],h["team"]["displayName"])==(r["date"],r["away"],r["home"]),"official identity")
        check(str(a["team"]["id"])==r["away_provider_id"] and str(h["team"]["id"])==r["home_provider_id"],"provider IDs")
        ass,hs=final_score(a["score"]),final_score(h["score"]);check(ass!=hs,"tie")
        key=(r["date"],r["away"],r["home"])
        cases.append(dict(official_game_id=eid,actual_margin=hs-ass,actual_total=hs+ass,
                          home_win=int(hs>ass),r3=preds["r3"][key],r4=preds["r4"][key]))
    check(len(cases)==9,"case count")
    return cases


def metrics(cases,model):
    check(cases,"empty")
    errors={"margin":[],"total":[]};brier=[];logs=[]
    for r in cases:
        m,t,p=prediction(r[model]);y=r["home_win"];check(y in (0,1),"outcome")
        errors["margin"].append(m-r["actual_margin"])
        errors["total"].append(t-r["actual_total"])
        brier.append((p-y)**2)
        logs.append(-math.log(p if y else 1-p))
    result={}
    for name,e in errors.items():
        result.update({name+"_mae":sum(abs(x) for x in e)/len(e),
                       name+"_rmse":math.sqrt(sum(x*x for x in e)/len(e)),
                       name+"_bias":sum(e)/len(e)})
    result.update(brier=sum(brier)/len(brier),log_loss=sum(logs)/len(logs))
    return result


def compare(cases):
    a,b=metrics(cases,"r3"),metrics(cases,"r4")
    wins=dict(r3_lower_absolute_margin_error=0,r4_lower_absolute_margin_error=0,ties=0)
    for r in cases:
        x,y=abs(r["r3"][0]-r["actual_margin"]),abs(r["r4"][0]-r["actual_margin"])
        wins["r3_lower_absolute_margin_error" if x<y else "r4_lower_absolute_margin_error" if y<x else "ties"]+=1
    zero=[{**r,"control":(0.,0.,.5)} for r in cases]
    control=metrics(zero,"control")
    return dict(n=len(cases),models=dict(r3=a,r4=b),
                r3_minus_r4={k:a[k]-b[k] for k in a},individual_margin_wins=wins,
                controls={k:control[k] for k in ["margin_mae","margin_rmse","margin_bias","brier","log_loss"]},
                total_forecasts_identical=all(r["r3"][1]==r["r4"][1] for r in cases))


def validate(archive,body,manifest):
    cases=load_cases(archive,body,manifest)
    result=compare(cases);check(result==compare(load_cases(archive,body,manifest)),"repeat")
    toy=[dict(actual_margin=1,actual_total=200,home_win=1,r3=(0.,200.,.5),r4=(0.,200.,.5)),
         dict(actual_margin=-1,actual_total=202,home_win=0,r3=(0.,200.,.5),r4=(0.,200.,.5))]
    m=metrics(toy,"r3")
    expected=dict(margin_mae=1.,margin_rmse=1.,margin_bias=0.,total_mae=1.,
                  total_rmse=math.sqrt(2),total_bias=-1.,brier=.25,log_loss=math.log(2))
    check(all(abs(m[k]-v)<1e-15 for k,v in expected.items()),"analytical metrics")
    check(all(v==0 for v in compare(toy)["r3_minus_r4"].values()),"identical model")
    negatives=0
    for values in [(0,1,0),(0,1,1),(float("nan"),1,.5),(0,1,float("inf"))]:
        try:prediction(values)
        except ValueError:negatives+=1
        else:raise AssertionError("invalid prediction")
    for score in ["nan",-1,1.5]:
        try:final_score(score)
        except ValueError:negatives+=1
        else:raise AssertionError("invalid score")
    result.update(evidence_class="paired retrospective structural diagnostic; processed-reference reconstruction",
                  forecast_archive_sha256=ZIP,official_body_sha256=BODY,identity_manifest_sha256=SOURCE,
                  excluded_games=0,new_evaluation_games=9,new_certified_oos_games=0,
                  prices_or_accounts_accessed=False,
                  tests=dict(deterministic=True,analytical_metric_checks=8,
                             identical_model_delta_check=True,negative_rejections=negatives))
    return result
