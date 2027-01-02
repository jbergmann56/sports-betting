"""Independent 28-feature state reconstruction on pinned processed NBA histories."""
import collections
import datetime
import io
import itertools
import json
import math
import statistics
from pathlib import Path
from zipfile import ZipFile
from scripts.research import nba_nov06_processed_replay as ref


def check(ok,message):
    if not ok: raise ValueError(message)


def mean(values,default=0.):
    return statistics.mean(values) if values else default


def build(history,model):
    check(model in {"r3","r4"},"model")
    games=ref.prepare(history)
    states={};league=[];season=None
    def initial():
        return dict(elo=1500.,last=None,dates=[],m=[],pf=[],pa=[],
                    pm=[],ppf=[],ppa=[],prior=0.,ewma=0.)
    for day,group in itertools.groupby(games,key=lambda r:r["date"]):
        batch=list(group);ss={r["season"] for r in batch}
        check(len(ss)==1,"mixed season")
        current=ss.pop()
        if current!=season:
            if season is not None:
                for t in states.values():
                    t["elo"]=1500.+.65*(t["elo"]-1500.)
                    t["prior"]=mean(t["m"],t["prior"])
                    t["pm"],t["ppf"],t["ppa"]=t["m"],t["pf"],t["pa"]
                    t["m"],t["pf"],t["pa"]=[],[],[]
                    t["ewma"]=t["prior"] if model=="r3" else 0.
                    if model=="r3":t["last"]=None
            league=[];season=current
        names=[r[k] for r in batch for k in ["away","home"]]
        check(len(names)==len(set(names)),"same-day team collision")
        for name in names:states.setdefault(name,initial())
        before={n:states[n]["elo"] for n in names}
        today=datetime.date.fromisoformat(day)
        for r in batch:
            home,away=r["home"],r["away"]
            hs,ass=float(r["home_score"]),float(r["away_score"])
            expected=1./(1.+10.**(-(before[home]-before[away]+25.)/400.))
            shift=15.*(float(hs>ass)-expected)
            states[home]["elo"]+=shift;states[away]["elo"]-=shift
            for name,pf,pa in [(home,hs,ass),(away,ass,hs)]:
                t=states[name];margin=pf-pa
                t["m"].append(margin);t["pf"].append(pf);t["pa"].append(pa)
                t["ewma"]=.1*margin+.9*t["ewma"]
                t["last"]=today
                t["dates"]=[d for d in t["dates"]+[today] if (today-d).days<=5]
            league.append(hs+ass)
    return states,league


def snapshot(t,day,model):
    m=t["m"];delta=(day-t["last"]).days if t["last"] is not None else None
    def window(name,previous,n,default):
        return mean(t[name][-n:],mean(t[previous],default))
    return dict(elo=t["elo"],prior_margin=t["prior"],
                cum_margin=mean(m,t["prior"] if model=="r3" else 0.),
                ewma_margin=t["ewma"],
                margin5=window("m","pm",5,0.),margin10=window("m","pm",10,0.),
                pf5=window("pf","ppf",5,112.4),pf10=window("pf","ppf",10,112.4),
                pa5=window("pa","ppa",5,112.),pa10=window("pa","ppa",10,112.),
                rest=min(7,max(0,delta-1)) if delta is not None else 3,
                b2b=int(delta==1),
                three4=int(sum((day-d).days<=3 for d in t["dates"])>=2),
                four6=int(sum((day-d).days<=5 for d in t["dates"])>=3),
                games=len(m))


def feature(context,day,away,home,model):
    states,league=context
    check(away in states and home in states and away!=home,"unknown identity")
    a,h=[snapshot(states[n],day,model) for n in [away,home]]
    names=["elo","prior_margin","cum_margin","ewma_margin","margin5","margin10",
           "rest","b2b","three4","four6"]
    f={n+"_diff_home":h[n]-a[n] for n in names}
    if model=="r3":
        for n in ["b2b","three4","four6"]:f[n+"_diff_home"]*=-1
    f["season_stage"]=(h["games"]+a["games"])/2
    for side,t in [("away",a),("home",h)]:
        for n in ["pf5","pa5","pf10","pa10"]:f[side+"_"+n]=t[n]
        for n,suffix in [("rest","rest"),("b2b","b2b"),("three4","3in4"),("four6","4in6")]:
            f[side+"_"+suffix]=t[n]
    f["league_avg_total"]=mean(league,220.)
    return f


def audit(paths):
    data={k:Path(paths[k]).read_bytes() for k in ref.PINS}
    check(all(ref.sha(data[k])==ref.PINS[k] for k in ref.PINS),"archive pins")
    groups=[];output_groups=[];diffs=collections.defaultdict(list);partial=0
    with ZipFile(io.BytesIO(data["base"])) as b,ZipFile(io.BytesIO(data["nov06"])) as o,ZipFile(io.BytesIO(data["nov07"])) as l:
        board=ref.table(ref.read(o,"quotes/nba_game_lines.csv"))
        check(len(board)==9,"board")
        with ZipFile(io.BytesIO(ref.read(b,"nba_previous_production_r4/R3_CHALLENGER_ARCHIVE.zip"))) as r:
            for model,(lane,corepin,hpin,fpin,release) in ref.LANES.items():
                z,root=(b,"nba_previous_production_r4/production/") if model=="r4" else (r,"nba_authoritative_r3/")
                hb=ref.read(l,"NBA_R4_R3_SCORE/"+lane+"/NBA_HISTORY_THROUGH_OCT28.csv")
                check(ref.sha(hb)==hpin,"history")
                history=ref.table(hb);check(len(history)==10347,"history count")
                context=build(history,model)
                frozen,_=ref.state(ref.read(z,root+"scoring_core.py"),corepin,history)
                coeff=ref.read(z,root+"data/v27_coefficients.json");check(ref.sha(coeff)==ref.COEF,"coefficients")
                coeff=json.loads(coeff)["models"]
                fb=ref.read(o,"scoring/nba_"+model+"_full.csv");check(ref.sha(fb)==fpin,"forecasts")
                saved=collections.defaultdict(list)
                for row in ref.table(fb):saved[(row["Away"],row["Home"])].append(row)
                check(set(saved)=={(x["away"],x["home"]) for x in board},"identity")
                lane_d=[];out={n:[] for n,_,_,_ in ref.OUTPUTS}
                for row in board:
                    a,h=row["away"],row["home"];day=datetime.date(2026,11,6)
                    f=feature(context,day,a,h,model);original=frozen(h,a,day)
                    check(set(f)==set(original) and len(f)==28,"feature schema")
                    for name,v in f.items():
                        delta=abs(v-original[name]);check(math.isfinite(delta),"finite delta")
                        diffs[model,name].append(delta);lane_d.append(delta)
                    partial+=sum(0<len(context[0][n]["m"])<10 for n in [a,h])
                    rr=saved[a,h];check(len(rr)==3 and all(x["Release"]==release for x in rr),"saved rows")
                    for n,field,logistic,tol in ref.OUTPUTS:
                        targets={float(x[field]) for x in rr};check(len(targets)==1,"target")
                        value,_=ref.predict(f,coeff[n],logistic)
                        out[n].append(abs(value-targets.pop()))
                groups.append(dict(model=model,checks=len(lane_d),passed=sum(d<=1e-10 for d in lane_d),
                                   max_absolute_difference=max(lane_d)))
                for n,field,logistic,tol in ref.OUTPUTS:
                    ds=out[n];output_groups.append(dict(model=model,output=field,checks=len(ds),
                        passed=sum(d<=tol for d in ds),max_absolute_difference=max(ds),tolerance=tol))
    return dict(evidence_class="independent feature reconstruction against frozen code on processed references",
                archive_pins=ref.PINS,feature_tolerance=1e-10,candidate_games=9,model_game_pairs=18,
                feature_checks=sum(g["checks"] for g in groups),passed_feature_checks=sum(g["passed"] for g in groups),
                groups=groups,output_groups=output_groups,partial_current_window_team_model_appearances=partial,
                feature_groups=[dict(model=m,feature=n,checks=len(ds),passed=sum(x<=1e-10 for x in ds),
                max_absolute_difference=max(ds)) for (m,n),ds in sorted(diffs.items())],
                original_input_availability_authenticated=False,new_evaluation_games=0,new_certified_oos_games=0)


def validate(paths):
    result=audit(paths);check(result==audit(paths),"repeat")
    positives=0
    for n in [0,1,9,10]:
        t=dict(elo=1500.,last=None,dates=[],m=[2.]*n,pf=[120.]*n,pa=[118.]*n,
               pm=[8.],ppf=[108.],ppa=[100.],prior=8.,ewma=8.)
        for model in ["r3","r4"]:
            s=snapshot(t,datetime.date(2026,11,6),model)
            check(s["margin10"]==(2. if n else 8.) and s["pf10"]==(120. if n else 108.),"partial window")
            check(s["cum_margin"]==(2. if n else (8. if model=="r3" else 0.)),"empty cumulative")
            positives+=1
    empty={**t,"m":[],"pf":[],"pa":[],"pm":[],"ppf":[],"ppa":[]}
    s=snapshot(empty,datetime.date(2026,11,6),"r4")
    check(s["pf10"]==112.4 and s["pa10"]==112. and s["margin10"]==0.,"default fallback");positives+=1
    # Analytical season reset and model-specific carryover.
    h=[dict(game_key="2025-10-01|A|B",date="2025-10-01",season="old",away="A",home="B",away_score="90",home_score="100"),
       dict(game_key="2026-10-01|C|D",date="2026-10-01",season="new",away="C",home="D",away_score="90",home_score="100")]
    for model in ["r3","r4"]:
        ctx=build(h,model);a=ctx[0]["A"]
        check(a["ewma"]==(-10. if model=="r3" else 0.) and
              (a["last"] is None)==(model=="r3"),"season reset");positives+=1
    recent={**t,"last":datetime.date(2026,11,5),"dates":[datetime.date(2026,11,d) for d in [3,4,5]]}
    context=({"A":recent,"B":{**t,"last":None,"dates":[]}},[])
    f4=feature(context,datetime.date(2026,11,6),"B","A","r4")
    f3=feature(context,datetime.date(2026,11,6),"B","A","r3")
    check(all(f4[n+"_diff_home"]==1 and f3[n+"_diff_home"]==-1
              for n in ["b2b","three4","four6"]),"fatigue sign");positives+=1
    rejects=0
    for bad in [h+[h[0]],[{**h[0],"date":"2026-11-06"}],
                h+[{**h[1],"game_key":"2026-10-01|C|A","home":"A"}]]:
        try: build(bad,"r4")
        except ValueError:rejects+=1
        else:raise AssertionError("bad history")
    check(all(ref.sha(Path(paths[k]).read_bytes())==ref.PINS[k] for k in ref.PINS),"unchanged")
    result["tests"]=dict(deterministic=True,input_hashes_unchanged=True,positive_fixtures=positives,negative_fixtures=rejects)
    return result
