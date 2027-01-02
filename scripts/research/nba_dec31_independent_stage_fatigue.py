"""Independent date/team-only Dec31 stage and raw fatigue checks. No scoring/outcomes."""
import csv,io,json,hashlib,sqlite3,copy,sys
from pathlib import Path
from datetime import date,datetime,timezone
SNAP="1af66bb0a74570638db30c907be16a52a5fc1fabfbaf7ef9fd37f63798570a56"
RUN="NBA_LIVE_20261231T130427Z_2026-12-31"
PINS={"features_r3.csv":"1ce7f6cbcf5acbaf53d240b9e031daeab477afca1e78fa9fa7bfd520e001db19","features_r4.csv":"73ce2eb31a39a375ccd4d99040ca2fd2f67dd4d1698098969df77d1f1305cebc","inputs/nba_history_through_2026-12-30.csv":"04c56ac8ed39ff67276edf25fdce1aac11a9648a026fca9e3d9764bf413250a8"}
def require(ok,msg):
    if not ok:raise ValueError(msg)
def fingerprint(p):return hashlib.file_digest(p.open("rb"),"sha256").hexdigest()
def projection(raw,pin,keys):
    require(hashlib.sha256(raw).hexdigest()==pin,"source pin")
    reader=csv.reader(io.StringIO(raw.decode("utf-8-sig")));headers=next(reader)
    require(len(headers)==len(set(headers)) and set(keys)<=set(headers),"headers")
    idx=[headers.index(k) for k in keys]
    return [dict(zip(keys,[fields[i] for i in idx])) for fields in reader]
def season(d):
    y=d.year if d.month>=8 else d.year-1
    return str(y)+"/"+str(y+1)
def compare(hist,features):
    seen=set();schedule={}
    for r in hist:
        d=date.fromisoformat(r["date"])
        require(d<date(2026,12,31) and r["season"]==season(d),"history date/season")
        key=(r["date"],r["away"],r["home"])
        require(key not in seen and r["game_key"]=="|".join(key),"history identity/duplicate")
        seen.add(key)
        for side in ("away","home"):schedule.setdefault(r[side],[]).append((d,r["season"]))
    identities=None;result=[];mismatches=[]
    for label in ("R3","R4"):
        rows=features[label];keys={(r["Date"],r["Away"],r["Home"]) for r in rows}
        require(len(rows)==len(keys)==8 and (identities is None or keys==identities),"paired identities")
        identities=keys
        for r in sorted(rows,key=lambda r:(r["Away"],r["Home"])):
            require(r["Date"]=="2026-12-31" and r["Release"]==("NBA_AUTHORITATIVE_R3_20261029" if label=="R3" else "NBA_PREVIOUS_PRODUCTION_R4_20261030"),"feature identity/release")
            d=date.fromisoformat(r["Date"]);s=season(d);counts={}
            for side in ("away","home"):
                games=schedule.get(r[side.title()],[])
                require(bool(games),"unknown team")
                counts[side]=sum(ss==s for day,ss in games)
                require(counts[side]>=10,"unsupported early season")
                for name,lag,threshold in (("3in4",3,2),("4in6",5,3)):
                    n=sum(1<= (d-day).days <=lag for day,ss in games)
                    expected=int(n>=threshold);actual=float(r["f_"+side+"_"+name])
                    if actual!=expected:mismatches.append(dict(model=label,game=r["Away"]+" @ "+r["Home"],field=side+"_"+name,expected=expected,actual=actual))
            avg=(counts["home"]+counts["away"])/2
            if float(r["f_season_stage"])!=avg:mismatches.append(dict(model=label,game=r["Away"]+" @ "+r["Home"],field="f_season_stage",expected=avg,actual=float(r["f_season_stage"])))
            if label=="R3":
                result.append(dict(game=r["Away"]+" @ "+r["Home"],games_away=counts["away"],games_home=counts["home"],stage_average=avg,
                    stage="BOTH_BELOW_20" if max(counts.values())<20 else "BOTH_AT_LEAST_20" if min(counts.values())>=20 else "MIXED"))
    return dict(games=result,mismatches=mismatches,raw_flag_comparisons=64,raw_flag_matches=64-sum(x["field"]!="f_season_stage" for x in mismatches),stage_average_comparisons=16,stage_average_matches=16-sum(x["field"]=="f_season_stage" for x in mismatches))
def main():
    p=Path(sys.argv[1]);require(fingerprint(p)==SNAP,"snapshot pin")
    db=sqlite3.connect(p.resolve().as_uri()+"?mode=ro&immutable=1",uri=True);db.execute("pragma query_only=on")
    data={}
    try:
        for path,pin in PINS.items():
            rows=db.execute("select source_sha256 from md_run_inputs where run_id=? and stage_path=?",(RUN,path)).fetchall()
            require(rows==[(pin,)],"registration pin")
            raw=b"".join(r[0] for r in db.execute("select data from md_source_file_chunks where sha256=? order by chunk_no",(pin,)))
            keys=["game_key","date","season","away","home"] if path.startswith("inputs") else ["Date","Away","Home","Release","f_home_3in4","f_away_3in4","f_home_4in6","f_away_4in6","f_season_stage"]
            data[path]=projection(raw,pin,keys)
    finally:db.close()
    require(fingerprint(p)==SNAP,"snapshot changed")
    hist=data["inputs/nba_history_through_2026-12-30.csv"];f={k:data["features_"+k.lower()+".csv"] for k in ("R3","R4")}
    # Report the genuine earliest failing prerequisite; never bypass it to compare features.
    bad=[dict(date=r["date"],recorded_season=r["season"],expected_season=season(date.fromisoformat(r["date"]))) for r in hist
         if date.fromisoformat(r["date"])>=date(2026,12,31) or r["season"]!=season(date.fromisoformat(r["date"]))]
    if bad:
        print(json.dumps(dict(status="BLOCKED_HISTORY_DATE_SEASON",run_id=RUN,snapshot_sha256=SNAP,source_pins=PINS,
            script_sha256=fingerprint(Path(__file__)),failed_history_rows=len(bad),history_rows_checked=len(hist),
            season_pairs=sorted({(r["recorded_season"],r["expected_season"]) for r in bad}),
            mismatch_date_min=min(r["date"] for r in bad),mismatch_date_max=max(r["date"] for r in bad),
            examples=bad[:8],future_or_target_rows=sum(date.fromisoformat(r["date"])>=date(2026,12,31) for r in hist),
            actual_feature_comparisons=0,negative_controls_executed=0,original_earliest_failure_preserved=True,
            immutable_query_only_before_after_sha=True,history_score_fields_used=0,outcomes_read=0,admissions=0,grades=0,untouched=0,
            verified_utc=datetime.now(timezone.utc).isoformat(),
            limitation="Declared August season mapping conflicts with pinned history. No fallback, relabeling or eligibility lock; window/count comparisons not run."),indent=2))
        return
    out=compare(hist,f);controls={}
    for name,field in (("changed_raw_flag","f_home_3in4"),("changed_stage_average","f_season_stage")):
        alt=copy.deepcopy(f);alt["R3"][0][field]=str(float(alt["R3"][0][field])+1)
        require(bool(compare(hist,alt)["mismatches"]),name+" accepted");controls[name]="REJECTED"
    try:projection(b"changed","0"*64,["date"])
    except ValueError:controls["wrong_source_pin"]="REJECTED"
    else:raise AssertionError("wrong pin")
    out.update(run_id=RUN,feature_date="2026-12-31",paired_identities=8,source_pins=PINS,snapshot_sha256=SNAP,
        script_sha256=fingerprint(Path(__file__)),negative_controls=controls,immutable_query_only_before_after_sha=True,
        history_fields_used=["game_key","date","season","away","home"],history_score_fields_used=0,
        frozen_or_model_execution=False,B2B_replayed=False,admissions=0,grades=0,untouched=0,
        verified_utc=datetime.now(timezone.utc).isoformat(),
        limitation="Independent date-only content consistency, not original execution, history availability, full feature truth, source PASS, private admission or untouched certification.")
    print(json.dumps(out,indent=2,sort_keys=True))
if __name__=="__main__":main()
