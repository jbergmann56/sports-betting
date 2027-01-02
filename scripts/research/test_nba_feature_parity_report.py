"""Synthetic frozen-core oracle versus independent parity. Supply original pinned reference bytes."""
from copy import deepcopy
from datetime import date,timedelta
from pathlib import Path
import ast,csv,hashlib,io,json,math
import nba_prospective_admission as a
import nba_audit_report_binding as b
import nba_prospective_normalization as n
import nba_feature_parity_report as f
from test_nba_audit_report_binding import fixture as binding_fixture

def encode(rows,headers):
    stream=io.StringIO(newline="");writer=csv.DictWriter(stream,fieldnames=headers)
    writer.writeheader();writer.writerows(rows);return stream.getvalue().encode()

def oracle(references,label,history,day,away,home):
    """Execute only pinned frozen state/feature/predict sections; no quote/write/tier code."""
    source=references[label+"_core"]
    assert hashlib.sha256(source).hexdigest()==a.FINGERPRINTS[label+"_core"]
    tree=ast.parse(source);nodes=[];loops=0
    for node in tree.body:
        if isinstance(node,ast.Import):nodes.append(node)
        elif isinstance(node,ast.ImportFrom) and node.module!="scipy.stats":nodes.append(node)
        elif isinstance(node,ast.FunctionDef) and node.name in {"newteam","fallback","snapshot","makefeature","predict"}:nodes.append(node)
        elif isinstance(node,ast.Assign) and all(isinstance(t,ast.Name) and t.id in {"teams","season","league_totals","bydate"} for t in node.targets):nodes.append(node)
        elif isinstance(node,ast.For) and loops<2:nodes.append(node);loops+=1
    assert loops==2 and not any(isinstance(x,ast.FunctionDef) and x.name=="write" for x in nodes)
    namespace=dict(hist=deepcopy(history),C=json.loads(references["config"]))
    exec(compile(ast.Module(body=nodes,type_ignores=[]),"<pinned-frozen-synthetic-oracle>","exec"),namespace)
    features=namespace["makefeature"](home,away,date.fromisoformat(day))
    values={target:namespace["predict"](model,features) for model,target,column,logistic,tolerance in f.OUTPUTS}
    return features,values

def fixture(references,overlay=False,use_overlay=True):
    c,old_reports,versions=binding_fixture()
    c={k:deepcopy(v) for k,v in c.items() if k not in ("predictions","segments","normalization")}
    corrections={}
    for row in csv.DictReader(io.StringIO(references["correction"].decode("utf-8-sig"))):
        corrections[row["Game_Key"]]=(float(row["Resolved_Away_Score"]),float(row["Resolved_Home_Score"]))
    extra=[]
    if overlay:
        key=next(iter(corrections));old,away,home=key.split("|")
        c["away"],c["home"]=away,home;ascore,hscore=corrections[key]
        extra=[dict(game_key=key,date=old,season=f.season(old),away=away,home=home,
            away_score=str(ascore+4),home_score=str(hscore),source="SYNTHETIC_CORRECTION_CONTROL",
            original_game_id="synthetic-old",holdout_flag="False",market_model_eligible="False")]
    rows=extra
    def row(day,away,home,ascore,hscore):
        return dict(game_key=day+"|"+away+"|"+home,date=day,season="2026/2027",away=away,home=home,
            away_score=str(ascore),home_score=str(hscore),source="SYNTHETIC",original_game_id=day+home,
            holdout_flag="False",market_model_eligible="False")
    for i in range(10):
        dh=str(date(2026,12,1)+timedelta(days=i*2));da=str(date(2026,12,2)+timedelta(days=i*2))
        rows.append(row(dh,"Opponent H",c["home"],100+i%3,106+i%4))
        rows.append(row(da,c["away"],"Opponent A",102+i%5,104+i%3))
    rows.append(row("2026-12-28","Opponent H",c["home"],100,110))
    blobs={"history":encode(rows,f.HISTORY_HEADERS)};c["evidence"]["history"]=hashlib.sha256(blobs["history"]).hexdigest()
    expected={}
    for label in ("R3","R4"):
        effective=deepcopy(rows)
        if label=="R3" and use_overlay:
            for rr in effective:
                if rr["game_key"] in corrections:rr["away_score"],rr["home_score"]=map(str,corrections[rr["game_key"]])
        features,values=oracle(references,label,effective,c["slate_date"],c["away"],c["home"]);expected[label]=values
        base=dict(Date=c["slate_date"],Game=c["away"]+" @ "+c["home"],Away=c["away"],Home=c["home"],
            Model_Home_Margin=values["margin"],Predicted_Total=values["total"],Structural_Home_Win_P=values["p_home"],
            Release=a.RELEASES[label])
        feature=dict(base,**{"f_"+k:v for k,v in features.items()})
        forecast=[]
        for market in ("Spread","Moneyline","Total"):
            rr={k:"" for k in n.FORECAST_HEADERS};rr.update(base,Market=market,Away_B2B=features["away_b2b"],
                Home_B2B=features["home_b2b"],Frozen_UTC=c["freeze_"+label]);forecast.append(rr)
        blobs["features_"+label]=encode([feature],n.FEATURE_HEADERS)
        blobs["forecasts_"+label]=encode(forecast,n.FORECAST_HEADERS)
        for name in ("features_"+label,"forecasts_"+label):c["evidence"][name]=hashlib.sha256(blobs[name]).hexdigest()
    return n.normalize(c,{k:blobs[k] for k in n.FILES}),blobs,rows,old_reports,versions,expected

def refresh(c,blobs):
    cc={k:deepcopy(v) for k,v in c.items() if k not in ("predictions","segments","normalization")}
    for name,blob in blobs.items():cc["evidence"][name]=hashlib.sha256(blob).hexdigest()
    return n.normalize(cc,{k:blobs[k] for k in n.FILES})

def run_tests(references):
    passed=0;c,blobs,rows,old_reports,versions,expected=fixture(references);version=versions["feature_parity"]
    def invoke(cc=c,bb=blobs,rr=references,vv=version):return f.produce(cc,bb,rr,vv)
    def reject(**kwargs):
        try:invoke(**kwargs)
        except (ValueError,TypeError,KeyError,OverflowError):return True
        return False
    def edit_csv(name,column,value,all_rows=False):
        bb=deepcopy(blobs);items=list(csv.DictReader(io.StringIO(bb[name].decode())))
        for row in (items if all_rows else items[:1]):row[column]=value
        headers=n.FEATURE_HEADERS if name.startswith("features") else n.FORECAST_HEADERS
        bb[name]=encode(items,headers);return bb
    out=invoke();summary=out["summary"]
    assert summary["feature_checks"]==56 and summary["structural_outputs"]==6 and summary["saved_structural_field_checks"]==24
    assert summary["history_rows"]==21 and summary["R3_overlay_changed_rows"]==0 and summary["certified_untouched"]==0
    assert summary["max_feature_absolute_difference"]<=1e-10 and summary["max_structural_absolute_difference"]<=1e-12;passed+=1
    proof=json.loads(out["private_proof_bytes"]);report=json.loads(out["private_report_bytes"])
    assert proof["rebuilt_outputs"]==expected or all(abs(proof["rebuilt_outputs"][label][k]-expected[label][k])<=1e-12 for label in expected for k in expected[label])
    assert report["verification_evidence_sha256"]==hashlib.sha256(out["private_proof_bytes"]).hexdigest()
    assert proof["current_season_team_counts"]=={"home":11,"away":10};passed+=1
    assert expected["R3"]["margin"]!=expected["R4"]["margin"] and c["segments"]["home_b2b"] and not c["segments"]["away_b2b"];passed+=1
    before=deepcopy((c,blobs,references));invoke();assert (c,blobs,references)==before;passed+=1
    assert invoke(bb=dict(reversed(list(blobs.items()))))==out;passed+=1
    # Independently hashed R3 correction overlay is needed for this controlled original-key variant.
    co,bo,ro,_,_,_=fixture(references,overlay=True)
    assert invoke(cc=co,bb=bo)["summary"]["R3_overlay_changed_rows"]==1;passed+=1
    cw,bw,_,_,_,_=fixture(references,overlay=True,use_overlay=False)
    assert reject(cc=cw,bb=bw);passed+=1
    # Every saved feature participates, including fields not used by one regression.
    for column in [k for k in n.FEATURE_HEADERS if k.startswith("f_")]:
        value=str(float(list(csv.DictReader(io.StringIO(blobs["features_R3"].decode())))[0][column])+.01)
        bb=edit_csv("features_R3",column,value)
        try:cc=refresh(c,bb)
        except ValueError:passed+=1;continue
        assert reject(cc=cc,bb=bb),column;passed+=1
    # Consistent wrong fields pass normalization yet fail independent forecast reconstruction.
    for column,target in n.COLUMNS.items():
        for label in ("R3","R4"):
            bb=deepcopy(blobs);changed=expected[label][column]+(.001 if column=="p_home" else .01)
            for name,headers in (("features_"+label,n.FEATURE_HEADERS),("forecasts_"+label,n.FORECAST_HEADERS)):
                items=list(csv.DictReader(io.StringIO(bb[name].decode())))
                for row in items:row[target]=str(changed)
                bb[name]=encode(items,headers)
            cc=refresh(c,bb);assert reject(cc=cc,bb=bb),(label,column);passed+=1
    for name in references:
        rr=deepcopy(references);rr[name]+=b" "
        assert reject(rr=rr),name;passed+=1
    for name in blobs:
        bb=deepcopy(blobs);bb[name]+=b" "
        assert reject(bb=bb),name;passed+=1
    for mode in ("same_day","future","duplicate","same_team_day","nonfinite","negative","fractional","wrong_key","wrong_season","stale","empty","nine_games"):
        rr=deepcopy(rows);cc=deepcopy(c)
        if mode in ("same_day","future"):rr[-1]["date"]="2026-12-29" if mode=="same_day" else "2026-12-30";rr[-1]["game_key"]=rr[-1]["date"]+"|"+rr[-1]["away"]+"|"+rr[-1]["home"]
        elif mode=="duplicate":rr.append(deepcopy(rr[0]))
        elif mode=="same_team_day":
            extra=deepcopy(rr[0]);extra["away"]="Other Opponent";extra["game_key"]=extra["date"]+"|"+extra["away"]+"|"+extra["home"];rr.append(extra)
        elif mode=="nonfinite":rr[0]["home_score"]="nan"
        elif mode=="negative":rr[0]["away_score"]="-1"
        elif mode=="fractional":rr[0]["away_score"]="100.1"
        elif mode=="wrong_key":rr[0]["game_key"]="foreign"
        elif mode=="wrong_season":rr[0]["season"]="2025/2026"
        elif mode=="stale":cc["history_last"]="2026-12-20"
        elif mode=="empty":rr=[]
        else:rr=[row for row in rr if row["date"]!="2026-12-02"]
        bb=deepcopy(blobs);bb["history"]=encode(rr,f.HISTORY_HEADERS);cc["evidence"]["history"]=hashlib.sha256(bb["history"]).hexdigest()
        assert reject(cc=cc,bb=bb),mode;passed+=1
    # Stage is independently checked only when counts were supplied before normalization/hash.
    base={k:deepcopy(v) for k,v in c.items() if k not in ("predictions","segments","normalization")}
    derived=f.derive_team_counts(base,blobs["history"]);counts=deepcopy(derived["normalizer_record"])
    assert counts["audit_sha256"]==hashlib.sha256(derived["private_proof_bytes"]).hexdigest() and proof["team_counts_proof_sha256"]==counts["audit_sha256"];passed+=1
    assert f.derive_team_counts(c,blobs["history"])==derived;passed+=1
    counted=n.normalize(base,{k:blobs[k] for k in n.FILES},counts)
    assert invoke(cc=counted)["summary"]==summary;passed+=1
    counts["games_home"],counts["games_away"]=10,11
    swapped=n.normalize(base,{k:blobs[k] for k in n.FILES},counts)
    assert reject(cc=swapped);passed+=1
    for field,value in (("predictions",{"R3":{"margin":0,"total":200,"p_home":.5},"R4":{"margin":0,"total":200,"p_home":.5}}),
                        ("segments",dict(c["segments"],home_b2b=False)),("normalization",dict(c["normalization"],games_in_files=2))):
        cc=deepcopy(c);cc[field]=value;assert reject(cc=cc),field;passed+=1
    for field in ("locked_at","source_record_sha256","outcome"):
        cc=deepcopy(c);cc[field]="forbidden";assert reject(cc=cc);passed+=1
    bb=edit_csv("forecasts_R3","Result","WIN",True);cc=deepcopy(c);cc["evidence"]["forecasts_R3"]=hashlib.sha256(bb["forecasts_R3"]).hexdigest()
    assert reject(cc=cc,bb=bb);passed+=1
    assert reject(vv="invalid");passed+=1
    # File hash pin must reject modified research math before trusting its implementation.
    original=f.MATH_PINS["margin"]
    try:
        f.MATH_PINS["margin"]="d"*64
        assert reject();passed+=1
    finally:f.MATH_PINS["margin"]=original
    locked=deepcopy(base);locked["locked_at"]="2026-12-29T17:00:00Z"
    try:f.derive_team_counts(locked,blobs["history"])
    except ValueError:passed+=1
    else:raise AssertionError("counts derived after lock")
    corrupt=deepcopy(derived["normalizer_record"]);corrupt["audit_sha256"]="d"*64
    cc=n.normalize(base,{k:blobs[k] for k in n.FILES},corrupt)
    assert reject(cc=cc);passed+=1
    # Generated feature body integrates with five fictional reports.
    reports={};ctx=b.digest(b.context(c))
    for kind,data in old_reports.items():
        item=json.loads(data);item["context_sha256"]=ctx;item["artifacts"]={k:c["evidence"][k] for k in b.EVIDENCE}
        item["witnesses"]={field:dict(value=c[field],artifact_sha256=c["evidence"][artifact],basis=basis) for field,(artifact,basis) in b.WITNESSES[kind].items()}
        reports[kind]=a.canonical(item).encode()
    reports["feature_parity"]=out["private_report_bytes"];cc=deepcopy(c)
    for kind,data in reports.items():cc["audits"][kind]["report_sha256"]=hashlib.sha256(data).hexdigest()
    assert b.bind(cc,reports,versions)["summary"]["reports_bound"]==6;passed+=1
    return dict(check_groups_passed=passed,fictional_target_games=1,synthetic_prior_history_rows=21,
        feature_checks=56,structural_outputs=6,saved_structural_field_checks=24,
        max_feature_absolute_difference=summary["max_feature_absolute_difference"],
        max_structural_absolute_difference=summary["max_structural_absolute_difference"],
        frozen_correction_reference_rows=8909,oracle="PINNED_FROZEN_CORE_AST_FEATURE_PREDICT_ONLY",
        scope="TEN_PLUS_CURRENT_SEASON_GAMES",other_integration_reports="FIVE_FICTIONAL",
        synthetic_predictions=proof["rebuilt_outputs"],real_reports=0,real_admissions=0,
        new_actual_game_evaluations=0,target_game_results_read=0,certified_untouched_pairs=0)
