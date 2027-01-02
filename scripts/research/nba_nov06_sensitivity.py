"""Fixed nine-game paired deletion diagnostics. No refitting or account data."""
import hashlib
import json
import math
from pathlib import Path
from scripts.research import nba_nov06_retrospective as ref

BASELINE="141cafa51afc5a3ebab55bac941c27cbe99fe1535ae42cfc7ca732c39bddb6aa"
DEPENDENCY="ac2e51fc8bce54599306acd29c2f5dd38c48c4ad76a738ebd74a9e342ee44b75"
METRICS=("margin_mae","margin_rmse","brier","log_loss")


def check(ok,message):
    if not ok:raise ValueError(message)


def diagnose(cases):
    check(len(cases)>=2 and len({r["official_game_id"] for r in cases})==len(cases),"identity/count")
    full=ref.compare(cases)
    omitted=[]
    for i,c in enumerate(cases):
        sub=ref.compare(cases[:i]+cases[i+1:])
        omitted.append(dict(omitted_game_sha256=hashlib.sha256(c["official_game_id"].encode()).hexdigest(),
                            remaining_n=len(cases)-1,r3_minus_r4=sub["r3_minus_r4"],
                            total_forecasts_identical=sub["total_forecasts_identical"]))
    groups={}
    for name in METRICS:
        full_delta=full["r3_minus_r4"][name];ds=[r["r3_minus_r4"][name] for r in omitted]
        check(all(math.isfinite(d) for d in ds),"nonfinite")
        groups[name]=dict(full_r3_minus_r4=full_delta,
                         deletion_min_r3_minus_r4=min(ds),deletion_max_r3_minus_r4=max(ds),
                         r3_lower=sum(d<0 for d in ds),r4_lower=sum(d>0 for d in ds),
                         ties=sum(d==0 for d in ds),
                         sign_reversals=sum(d*full_delta<0 for d in ds))
    totals={name:all(r["r3_minus_r4"][name]==0 for r in omitted)
            for name in ["total_mae","total_rmse"]}
    return dict(original_n=len(cases),deletions=len(omitted),remaining_n=len(cases)-1,
                metrics=groups,total_delta_equality=totals,omitted_diagnostics=omitted)


def audit(archive,body,identity,baseline):
    raw=Path(baseline).read_bytes()
    check(ref.sha(raw)==BASELINE,"baseline pin")
    check(ref.sha(Path(ref.__file__).read_bytes())==DEPENDENCY,"dependency pin")
    expected=json.loads(raw)
    replay=ref.validate(archive,body,identity)
    check(replay==expected,"full-sample drift")
    cases=ref.load_cases(archive,body,identity);check(len(cases)==9,"fixed cohort")
    result=diagnose(cases)
    result.update(evidence_class="paired retrospective one-game deletion diagnostic",
                  baseline_sha256=BASELINE,evaluator_sha256=DEPENDENCY,
                  forecast_archive_sha256=ref.ZIP,official_body_sha256=ref.BODY,
                  identity_manifest_sha256=ref.SOURCE,new_evaluation_games=0,
                  new_certified_oos_games=0,overlapping_subsets_are_independent=False)
    return result


def validate(archive,body,identity,baseline):
    result=audit(archive,body,identity,baseline)
    check(result==audit(archive,body,identity,baseline),"repeat")
    toy=[dict(official_game_id=str(i),actual_margin=0.,actual_total=200.,home_win=1,
              r3=(10. if i==0 else 0.,200.,.9),r4=(0. if i==0 else 1.,200.,.5))
         for i in range(3)]
    d=diagnose(toy)
    check(d["metrics"]["margin_mae"]["sign_reversals"]==1 and
          d["metrics"]["margin_mae"]["r3_lower"]==1,"known sign reversal")
    identical=[{**r,"r3":r["r4"]} for r in toy]
    check(all(g["ties"]==3 for g in diagnose(identical)["metrics"].values()),"ties")
    check(all(d["total_delta_equality"].values()),"identical totals")
    rejected=0
    for rows in [toy[:1],toy+[toy[0]],
                 [{**toy[0],"r3":(float("nan"),200.,.9)},*toy[1:]]]:
        try:diagnose(rows)
        except ValueError:rejected+=1
        else:raise AssertionError("invalid diagnostic input")
    # Independent vector arithmetic for each deletion/model/ranked metric.
    import numpy as np
    cases=ref.load_cases(archive,body,identity);checks=0
    for i in range(9):
        sub=cases[:i]+cases[i+1:]
        saved={m:ref.metrics(sub,m) for m in ["r3","r4"]}
        for m in ["r3","r4"]:
            p=np.array([r[m] for r in sub]);y=np.array([r["home_win"] for r in sub])
            e=p[:,0]-np.array([r["actual_margin"] for r in sub])
            independent=dict(margin_mae=float(np.mean(np.abs(e))),
                             margin_rmse=float(np.sqrt(np.mean(e*e))),
                             brier=float(np.mean((p[:,2]-y)**2)),
                             log_loss=float(-np.mean(y*np.log(p[:,2])+(1-y)*np.log1p(-p[:,2]))))
            for name,v in independent.items():
                check(abs(v-saved[m][name])<=1e-12,"independent arithmetic");checks+=1
    result["tests"]=dict(deterministic=True,full_sample_replay_matches=True,
                         positive_fixtures=3,negative_rejections=rejected,
                         independent_vector_checks=checks)
    return result
