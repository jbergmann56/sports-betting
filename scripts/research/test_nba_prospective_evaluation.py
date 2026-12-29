"""Synthetic oracle and failure controls, not real prospective validation."""
from copy import deepcopy
from datetime import date, timedelta
import math
import nba_prospective_admission as a
import nba_prospective_evaluation as e

ASOF="2027-01-26T18:00:00Z"

def fixture():
    records=[]
    days=("2026-12-29","2027-01-05","2027-01-12","2027-01-19")
    for i,day in enumerate(days):
        clock=lambda h:day+f"T{h:02d}:00:00Z"
        nextday=str(date.fromisoformat(day)+timedelta(days=1))
        records.append(dict(slate_date=day,away="Synthetic Away",home="Synthetic Home",
            physical_id=f"synthetic-game-{i}",run_id=f"synthetic-run-{i}",
            input_cutoff=clock(10),received=clock(11),started=clock(12),freeze_R3=clock(13),
            freeze_R4=clock(14),registered_R3=clock(15),registered_R4=clock(15),inserted=clock(16),
            tip=nextday+"T02:00:00Z",history_last=str(date.fromisoformat(day)-timedelta(days=1)),
            physical=True,live=False,releases=deepcopy(a.RELEASES),fingerprints=deepcopy(a.FINGERPRINTS),
            evidence={k:"a"*64 for k in a.DIGESTS},audits={k:dict(status="PASS",report_sha256="b"*64) for k in a.AUDITS},
            predictions={"R3":dict(margin=2.,total=205.,p_home=.6),"R4":dict(margin=0.,total=204.,p_home=.5)},
            segments=dict(games_home=(10,20,10,30)[i],games_away=(10,20,20,30)[i],home_b2b=bool(i%2),away_b2b=False)))
    bundle=a.assemble(records)
    receipts=[dict(identity=d["identity"],decision_sha256=e.fingerprint(d),
        locked_at=d["identity"][0]+"T17:00:00Z",clock_evidence_sha256="c"*64) for d in bundle["private_decisions"]]
    finals=[dict(slate_date=r["slate_date"],away=r["away"],home=r["home"],physical_id=r["physical_id"],
        status="FINAL",home_score=105,away_score=100,source_sha256="d"*64,
        accessed_at="2027-01-26T17:00:00Z") for r in records]
    return bundle,records,finals,receipts

def run_tests():
    passed=0
    bundle,records,finals,receipts=fixture()
    def run(b=bundle,r=records,f=finals,l=receipts,asof=ASOF,close=False):
        return e.evaluate(b,r,f,l,asof,final_window=close)
    def rejects(**kwargs):
        try:
            run(**kwargs)
        except ValueError:
            return True
        return False
    out=run()
    assert out["summary"]["graded_games"]==4 and out["decision"]=="DESCRIPTIVE_ONLY"
    assert out["uncertainty"]["status"]=="DEFERRED_FIXED_WINDOW_CLOSE";passed+=1
    for label,expect in (("R3",(3.,0.,0.,.16,-math.log(.6),.6,.4)),
                         ("R4",(5.,1.,1.,.25,-math.log(.5),.5,.5))):
        m=out["metrics"][label]
        for name,value in zip(("margin_mae","total_mae","total_rmse","brier","log_loss","mean_p_home","fixed_band_ece"),expect):
            assert math.isclose(m[name],value,rel_tol=0,abs_tol=1e-12),(name,m[name],value)
        assert sum(x["n"] for x in m["calibration"])==4 and m["home_win_rate"]==1
    passed+=1
    delta=out["metrics"]["delta_R3_minus_R4"]
    assert delta["margin_mae"]==-2 and delta["total_mae"]==-1 and delta["total_rmse"]==-1
    assert math.isclose(delta["brier"],-.09,abs_tol=1e-12);passed+=1
    assert {k:v["R3"]["n"] for k,v in out["segments"]["stage"].items()}=={"BOTH_AT_LEAST_20":2,"BOTH_BELOW_20":1,"MIXED":1}
    assert {k:v["R3"]["n"] for k,v in out["segments"]["fatigue"].items()}=={"EQUAL_B2B":2,"UNEQUAL_B2B":2};passed+=1
    reverse=run(r=list(reversed(records)),f=list(reversed(finals)),l=list(reversed(receipts)))
    assert reverse==out;passed+=1
    before=deepcopy((bundle,records,finals,receipts));run()
    assert (bundle,records,finals,receipts)==before;passed+=1
    pending=run(f=[])
    assert pending["summary"]["ungraded_games"]==4 and pending["metrics"] is None;passed+=1
    duplicate=run(f=finals+[deepcopy(finals[0])])
    assert duplicate["metrics"]==out["metrics"] and duplicate["summary"]["exact_duplicate_final_records"]==1;passed+=1
    consistent=deepcopy(finals[0]);consistent["source_sha256"]="e"*64
    assert run(f=finals+[consistent])["metrics"]==out["metrics"];passed+=1
    conflict=deepcopy(finals[0]);conflict["home_score"]=106
    bad=run(f=finals+[conflict])
    assert bad["summary"]["join_statuses"]=={"CONFLICTING_FINAL":1,"GRADED":3};passed+=1
    physical=deepcopy(finals);physical[0]["physical_id"]="wrong-game"
    assert run(f=physical)["summary"]["join_statuses"]["CONFLICTING_PHYSICAL_ID"]==1;passed+=1
    for field,value in (("home_score",-1),("home_score",True),("home_score",100),("home_score",105.0),
                        ("status","LIVE"),("home_score",None)):
        invalid=deepcopy(finals);invalid[0][field]=value
        assert run(f=invalid)["summary"]["join_statuses"]["INVALID_FINAL"]==1
        passed+=1
    pf=deepcopy(finals);pf[0]["status"]="PENDING";pf[0]["home_score"]=None;pf[0]["away_score"]=None
    assert run(f=pf)["summary"]["join_statuses"]["PENDING_FINAL"]==1;passed+=1
    assert run(r=records[1:])["summary"]["join_statuses"]["MISSING_LOCKED_SOURCE"]==1;passed+=1
    changed=deepcopy(records);changed[0]["predictions"]["R3"]["margin"]=99
    assert rejects(r=changed);passed+=1
    changed=deepcopy(records);changed[0]["run_id"]="later-replacement"
    assert rejects(r=changed);passed+=1
    assert rejects(r=records+[records[0]]);passed+=1
    locked=deepcopy(bundle);locked["private_decisions"][0]["source_run"]="changed-run"
    assert rejects(b=locked);passed+=1
    locked=deepcopy(bundle);locked["private_decisions"].append(deepcopy(locked["private_decisions"][0]))
    assert rejects(b=locked);passed+=1
    assert rejects(l=receipts[1:]);passed+=1
    assert rejects(l=receipts+[receipts[0]]);passed+=1
    for field,value in (("decision_sha256","a"*64),("clock_evidence_sha256","MISSING"),
                        ("locked_at","2027-01-27T17:00:00Z"),("locked_at","2026-12-29T17:00:00")):
        l=deepcopy(receipts);l[0][field]=value
        assert rejects(l=l);passed+=1
    for value in ("2026-12-29T16:00:00Z","2026-12-29T17:00:00Z","2027-01-27T17:00:00Z","2027-01-26T17:00:00"):
        f=deepcopy(finals);f[0]["accessed_at"]=value
        assert rejects(f=f);passed+=1
    extra=deepcopy(finals[0]);extra["home"]="Unadmitted Home"
    assert rejects(f=finals+[extra]);passed+=1
    f=deepcopy(finals);f[0]["source_sha256"]="bad"
    assert rejects(f=f);passed+=1
    f=deepcopy(finals);f[0]["accounts"]={}
    assert rejects(f=f);passed+=1
    # Independent decision receipt clocks survive incremental additions.
    f=deepcopy(finals);f[0]["accessed_at"]="2026-12-30T18:00:00Z"
    assert run(f=f)["summary"]["graded_games"]==4;passed+=1
    wrong=deepcopy(bundle);wrong["summary"]["window_last"]="2027-02-01"
    assert rejects(b=wrong);passed+=1
    early=deepcopy(finals)
    for f in early:f["accessed_at"]="2027-01-25T23:00:00Z"
    assert rejects(f=early,asof="2027-01-26T05:59:59Z",close=True);passed+=1
    incomplete=run(f=finals[:-1],close=True)
    assert incomplete["decision"]=="INCOMPLETE_NO_PRIMARY_CONCLUSION";passed+=1
    closed=run(close=True)
    assert closed["decision"]=="R3_LOWER_MARGIN_ERROR_WITHIN_ADMITTED_SAMPLE"
    for unit in ("week","date"):
        b=closed["uncertainty"][unit]
        assert b["clusters"]==4 and b["draws"]==3000 and b["seed"]==2911
        for name,value in (("margin_mae",-2),("total_mae",-1),("total_rmse",-1)):
            assert all(math.isclose(x,value,abs_tol=1e-12) for x in b["intervals"][name]["interval"])
    passed+=1
    assert run(close=True)==closed;passed+=1
    one=a.assemble(records[:1])
    single=e.evaluate(one,records[:1],finals[:1],receipts[:1],ASOF,final_window=True)
    assert single["decision"]=="INSUFFICIENT_CLUSTERS";passed+=1
    # Normalized probabilities are locked before evaluation, including 0/1 boundaries.
    rr=deepcopy(records)
    for i,r in enumerate(rr):r["predictions"]["R3"]["p_home"]=(0.,.1,.9,1.)[i]
    bb=a.assemble(rr)
    ll=[dict(identity=d["identity"],decision_sha256=e.fingerprint(d),locked_at=d["identity"][0]+"T17:00:00Z",clock_evidence_sha256="c"*64) for d in bb["private_decisions"]]
    boundary=e.evaluate(bb,rr,finals,ll,ASOF,final_window=True)
    m=boundary["metrics"]["R3"]
    assert m["log_loss"] is None and m["unbounded_log_loss_games"]==1
    assert [m["calibration"][i]["n"] for i in (0,1,9)]==[1,1,2]
    assert boundary["uncertainty"]["week"]["intervals"]["log_loss"]["interval"] is None;passed+=1
    for value in (float("inf"),float("nan"),True,-.1,1.1):
        rr=deepcopy(records);rr[0]["predictions"]["R3"]["p_home"]=value
        try:
            e.prediction(rr[0])
        except ValueError:
            passed+=1
        else:
            raise AssertionError("invalid probability")
    rr=deepcopy(records)
    for r in rr:r.pop("segments")
    bb=a.assemble(rr)
    ll=[dict(identity=d["identity"],decision_sha256=e.fingerprint(d),locked_at=d["identity"][0]+"T17:00:00Z",clock_evidence_sha256="c"*64) for d in bb["private_decisions"]]
    unavailable=e.evaluate(bb,rr,finals,ll,ASOF)
    assert unavailable["metrics"]==out["metrics"]
    assert unavailable["segments"]["stage"]["UNAVAILABLE"]["R3"]["n"]==4;passed+=1
    rr=deepcopy(records);rr[0].pop("predictions")
    bb=a.assemble(rr)
    ll=[dict(identity=d["identity"],decision_sha256=e.fingerprint(d),locked_at=d["identity"][0]+"T17:00:00Z",clock_evidence_sha256="c"*64) for d in bb["private_decisions"]]
    assert rejects(b=bb,r=rr,l=ll);passed+=1
    # Known-bad earliest source remains rejected and cannot receive an outcome.
    rr=deepcopy(records);rr[0]["evidence"]={}
    bb=a.assemble(rr)
    ll=[dict(identity=d["identity"],decision_sha256=e.fingerprint(d),locked_at=d["identity"][0]+"T17:00:00Z",clock_evidence_sha256="c"*64) for d in bb["private_decisions"]]
    assert rejects(b=bb,r=rr[1:],l=ll)
    permitted=e.evaluate(bb,rr[1:],finals[1:],ll,ASOF)
    assert permitted["summary"]["locked_rejected"]==1 and permitted["summary"]["graded_games"]==3;passed+=1
    empty=a.assemble([])
    no=e.evaluate(empty,[],[],[],ASOF,final_window=True)
    assert no["metrics"] is None and no["decision"]=="INCOMPLETE_NO_PRIMARY_CONCLUSION";passed+=1
    assert closed["authorization"]=="RESEARCH_ONLY_NO_PROMOTION" and closed["untouched_status"]=="NOT_CERTIFIED_BY_EVALUATOR";passed+=1
    # Hand-calculated nonlinear total RMSE and an away-win log-loss boundary.
    rows=[]
    for i,total_prediction in enumerate((205.,208.)):
        rows.append(dict(identity=("2026-12-29","Away"+str(i),"Home"+str(i)),
            predictions={"R3":dict(margin=0.,total=total_prediction,p_home=0.),
                         "R4":dict(margin=0.,total=204.,p_home=.5)},
            margin=-5,total=205,home_win=0,stage="UNAVAILABLE",fatigue="UNAVAILABLE"))
    nonlinear=e.metrics(rows)
    assert math.isclose(nonlinear["R3"]["total_rmse"],math.sqrt(4.5),abs_tol=1e-12)
    assert nonlinear["R3"]["log_loss"]==0 and nonlinear["R3"]["brier"]==0
    passed+=1
    # Unequal weeks: independently resample known cluster loss sums/counts.
    import random
    rows=[]
    specifications=((-2,1,5),(2,2,-5),(0,3,1),(-2,4,5))
    for week,(difference,count,margin) in enumerate(specifications):
        for j in range(count):
            rows.append(dict(identity=(records[week]["slate_date"],"Away"+str(j),"Home"+str(j)),
                predictions=deepcopy(records[week]["predictions"]),margin=margin,total=205,
                home_win=int(margin>0),stage="UNAVAILABLE",fatigue="UNAVAILABLE"))
    rng=random.Random(2911)
    means=[]
    for _ in range(3000):
        sampled=[rng.randrange(4) for _ in range(4)]
        means.append(sum(specifications[i][0]*specifications[i][1] for i in sampled)/
                     sum(specifications[i][1] for i in sampled))
    means.sort()
    def oracle_percentile(q):
        index=2999*q;lo=int(index)
        return means[lo]+(means[min(lo+1,2999)]-means[lo])*(index-lo)
    interval=e.bootstrap(rows,"week")["intervals"]["margin_mae"]["interval"]
    assert all(math.isclose(x,y,abs_tol=1e-12) for x,y in zip(interval,(oracle_percentile(.025),oracle_percentile(.975))))
    assert math.isclose(e.metrics(rows)["delta_R3_minus_R4"]["margin_mae"],-.6,abs_tol=1e-12)
    passed+=1
    # Decision criterion covers both numerical directions and the zero boundary.
    for forecast3,forecast4,expected in ((0.,2.,"R4_LOWER_MARGIN_ERROR_WITHIN_ADMITTED_SAMPLE"),
                                       (0.,0.,"INCONCLUSIVE")):
        rr=deepcopy(records)
        for r in rr:
            r["predictions"]["R3"]["margin"]=forecast3
            r["predictions"]["R4"]["margin"]=forecast4
        bb=a.assemble(rr)
        ll=[dict(identity=d["identity"],decision_sha256=e.fingerprint(d),locked_at=d["identity"][0]+"T17:00:00Z",clock_evidence_sha256="c"*64) for d in bb["private_decisions"]]
        assert e.evaluate(bb,rr,finals,ll,ASOF,final_window=True)["decision"]==expected
        passed+=1
    dirty=deepcopy(bundle);dirty["private_decisions"][0]["outcome_status"]="GRADED"
    assert rejects(b=dirty);passed+=1
    dirty=deepcopy(bundle);dirty["accounts"]={}
    assert rejects(b=dirty);passed+=1
    return dict(check_groups_passed=passed,synthetic_games=4,real_games=0,new_admissions=0,
        target_outcomes_queried=0,oracle=out["metrics"],
        synthetic_primary_interval=closed["uncertainty"]["week"]["intervals"]["margin_mae"]["interval"],
        bootstrap_draws=3000,bootstrap_seed=2911,unequal_week_seeded_interval=interval,nonlinear_rmse=nonlinear['R3']['total_rmse'])
