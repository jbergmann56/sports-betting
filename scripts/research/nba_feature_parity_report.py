"""Pure research feature parity against frozen references and pinned independent reconstruction."""
from copy import deepcopy
from datetime import date
from pathlib import Path
import hashlib,json,math
import nba_prospective_admission as a
import nba_audit_report_binding as b
import nba_prospective_normalization as n
import nba_margin_feature_audit as margin
import nba_rolling_feature_audit as rolling
import nba_november_parameter_replay as parameter

CORRECTION="2b9ce96b7f63140468e2e03acecf58dff8080ce553676e4ba0f4e007858e692a"
MATH_PINS={
 "margin":"5ca1ddb3a9ed29f5a9d03a776eeccde2862c38245c65f91c232c42cbe3c28d56",
 "rolling":"539a664ab0b5fa16a0247206e9feda129ccc6f38e3f1a4bda71cfdeb4da303ce",
 "parameter":"5152760dc134be8d4b1c2e20c515270ae6d018fcede87fa9bf07f05fe6a1adf2"}
HISTORY_HEADERS=["game_key","date","season","away","home","away_score","home_score","source","original_game_id","holdout_flag","market_model_eligible"]
OUTPUTS=(("spread_structural","margin","Model_Home_Margin",False,1e-9),
         ("total_structural","total","Predicted_Total",False,1e-9),
         ("moneyline_structural","p_home","Structural_Home_Win_P",True,1e-12))
PROTOCOL="NBA_FROZEN_FEATURE_PARITY_V1"

class UnsupportedFeatureBoundary(ValueError):
    pass

def require(ok,message):
    if not ok:raise ValueError(message)

def season(day):
    d=date.fromisoformat(day);start=d.year if d.month>=8 else d.year-1
    return f"{start}/{start+1}"

def history(candidate,raw):
    rows=n.parse(raw,candidate["evidence"]["history"],HISTORY_HEADERS)
    require(bool(rows),"empty history")
    for row in rows:
        require(date.fromisoformat(row["date"]).isoformat()==row["date"] and row["date"]<candidate["slate_date"],"history feature cutoff")
        require(row["season"]==season(row["date"]),"history season")
        require(row["game_key"]==row["date"]+"|"+row["away"]+"|"+row["home"],"history key/date/team mismatch")
        require(all(isinstance(row[k],str) and row[k].strip()==row[k] and row[k] for k in ("game_key","away","home")) and row["away"]!=row["home"],"history identity")
        require(all(n.num(row[k])>=0 and n.num(row[k]).is_integer() for k in ("away_score","home_score")),"history scores")
    require(len({row["game_key"] for row in rows})==len(rows) and
        len({(row["date"],row["away"],row["home"]) for row in rows})==len(rows),"duplicate history")
    last=max(row["date"] for row in rows)
    require(last==candidate["history_last"] and 0<(date.fromisoformat(candidate["slate_date"])-date.fromisoformat(last)).days<=7,"history recency")
    current=season(candidate["slate_date"])
    if season(last)!=current:raise UnsupportedFeatureBoundary("target season has no prior history; fallback not covered")
    counts={side:sum(row["season"]==current and candidate[side] in (row["away"],row["home"]) for row in rows) for side in ("away","home")}
    if min(counts.values())<10:raise UnsupportedFeatureBoundary("requires ten current-season games per team; early/fallback not covered")
    return rows,counts

def count_evidence(candidate,counts):
    proof=a.canonical(dict(protocol="NBA_PRELOCK_TEAM_COUNTS_V1",identity=list(a.identity(candidate)),
        history_sha256=candidate["evidence"]["history"],history_last=candidate["history_last"],
        games_home=counts["home"],games_away=counts["away"],source_availability="EXTERNAL_REQUIRED")).encode()
    return dict(private_proof_bytes=proof,normalizer_record=dict(identity=list(a.identity(candidate)),
        history_sha256=candidate["evidence"]["history"],games_home=counts["home"],games_away=counts["away"],
        audit_sha256=hashlib.sha256(proof).hexdigest()))

def derive_team_counts(candidate,history_bytes):
    """Derive noncircular content evidence before normalization and selection hashes."""
    require(not a.has_outcomes_or_accounts(candidate) and not any(k in candidate for k in
        ("locked_at","decision_sha256","source_record_sha256","report_binding")),"count evidence after lock/contamination")
    rows,counts=history(candidate,history_bytes)
    return count_evidence(candidate,counts)

def produce(candidate,blobs,references,verifier_sha256):
    ctx=b.context(candidate);require(a.digest(verifier_sha256),"verifier digest")
    require(isinstance(blobs,dict) and set(blobs)=={*n.FILES,"history"},"source file set")
    require(isinstance(references,dict) and set(references)=={"R3_core","R4_core","config","correction"},"frozen reference set")
    pins={**a.FINGERPRINTS,"correction":CORRECTION}
    require(all(isinstance(references[k],bytes) and hashlib.sha256(references[k]).hexdigest()==v for k,v in pins.items()),"frozen reference identity")
    for name,module in (("margin",margin),("rolling",rolling),("parameter",parameter)):
        require(hashlib.sha256(Path(module.__file__).read_bytes()).hexdigest()==MATH_PINS[name],"research reconstruction code pin")
    base={k:deepcopy(v) for k,v in candidate.items() if k not in ("predictions","segments","normalization")}
    recalc=n.normalize(base,{k:blobs[k] for k in n.FILES},candidate["normalization"].get("team_counts"))
    require(all(recalc[k]==candidate[k] for k in ("predictions","segments","normalization")),"normalized source context mismatch")
    rows,counts=history(candidate,blobs["history"])
    derived_counts=count_evidence(candidate,counts)
    if candidate["normalization"].get("team_counts") is not None:
        require(candidate["normalization"]["team_counts"]==derived_counts["normalizer_record"],"stage count/history proof mismatch")
    corrections=margin.load_corrections(references["correction"])
    effective=[];changed=0
    for row in rows:
        if row["game_key"] in corrections:
            away,home=corrections[row["game_key"]]
            changed+=(float(row["away_score"]),float(row["home_score"]))!=(away,home)
            effective.append(dict(row,away_score=str(away),home_score=str(home)))
        else:effective.append(row)
    models=json.loads(references["config"],object_pairs_hook=b.unique_object)["models"]
    key=a.identity(candidate);feature_checks=[];forecast_checks=[];rebuilt_outputs={}
    for label in ("R3","R4"):
        source=effective if label=="R3" else rows
        fm,nm=margin.reconstruct(source,*key,label.lower())
        ft,nt=rolling.reconstruct(source,*key)
        require(set(fm)&set(ft)=={"season_stage"} and fm["season_stage"]==ft["season_stage"] and nm==nt==min(counts.values()),"reconstruction overlap/count")
        rebuilt={**fm,**ft}
        require({"f_"+k for k in rebuilt}=={k for k in n.FEATURE_HEADERS if k.startswith("f_")} and len(rebuilt)==28 and
            all(math.isfinite(v) for v in rebuilt.values()),"rebuilt feature schema")
        features=n.parse(blobs["features_"+label],candidate["evidence"]["features_"+label],n.FEATURE_HEADERS)
        feature=[row for row in features if n.identity(row)==key]
        require(len(feature)==1,"selected feature identity");saved=feature[0]
        forecasts=[row for row in n.parse(blobs["forecasts_"+label],candidate["evidence"]["forecasts_"+label],n.FORECAST_HEADERS) if n.identity(row)==key]
        for name,value in sorted(rebuilt.items()):
            delta=abs(value-n.num(saved["f_"+name]));require(delta<=1e-10,"independent feature mismatch")
            feature_checks.append(dict(model=label,feature=name,absolute_difference=delta))
        outputs={}
        for model,target,column,logistic,tolerance in OUTPUTS:
            value,imputed=parameter.predict(rebuilt,models[model],logistic)
            require(imputed==0,"imputation outside bounded feature scope")
            for row in (saved,*forecasts):
                delta=abs(value-n.num(row[column]));require(delta<=tolerance,"independent structural forecast mismatch")
                forecast_checks.append(dict(model=label,output=target,absolute_difference=delta,tolerance=tolerance))
            require(abs(value-candidate["predictions"][label][target])<=tolerance,"candidate prediction mismatch")
            outputs[target]=value
        rebuilt_outputs[label]=outputs
    proof=a.canonical(dict(protocol=PROTOCOL,context_sha256=b.digest(ctx),source_sha256={k:candidate["evidence"][k] for k in blobs},
        frozen_reference_sha256=pins,reconstruction_code_sha256=MATH_PINS,
        history_rows=len(rows),current_season_team_counts=counts,team_counts_proof_sha256=derived_counts["normalizer_record"]["audit_sha256"],R3_overlay_changed_rows=changed,
        feature_comparisons=feature_checks,structural_comparisons=forecast_checks,rebuilt_outputs=rebuilt_outputs,
        feature_cutoff=candidate["history_last"],independent_history_source_authentication="EXTERNAL_REQUIRED",
        original_fit_execution_and_untouched_certification="NOT_PERFORMED")).encode()
    kind="feature_parity"
    report=a.canonical(dict(protocol=b.PROTOCOL,kind=kind,context_sha256=b.digest(ctx),
        artifacts={k:candidate["evidence"][k] for k in b.EVIDENCE},verifier_sha256=verifier_sha256,
        verification_evidence_sha256=hashlib.sha256(proof).hexdigest(),status="PASS",
        checks={k:True for k in b.CHECKS[kind]},witnesses={f:dict(value=candidate[f],
            artifact_sha256=candidate["evidence"][artifact],basis=basis) for f,(artifact,basis) in b.WITNESSES[kind].items()})).encode()
    return dict(private_report_bytes=report,private_proof_bytes=proof,private_team_count_evidence=derived_counts,
        summary=dict(feature_checks=len(feature_checks),structural_outputs=6,saved_structural_field_checks=len(forecast_checks),
            max_feature_absolute_difference=max(x["absolute_difference"] for x in feature_checks),
            max_structural_absolute_difference=max(x["absolute_difference"] for x in forecast_checks),
            history_rows=len(rows),R3_overlay_changed_rows=changed,certified_untouched=0),
        limitation="Reconstruction and frozen arithmetic for ten-plus current-season games. Early/fallback scope,original input availability,fit/selection execution and untouched validation remain unverified.")
