"""Synthetic source routing and boundary tests; never model admission."""
from copy import deepcopy
import csv,io,json
import nba_history_source_partition as s
import nba_extension_identity_lineage as identity

def row(day,away,home,source,original_id="BASE-ID",flag="False"):
    result={k:"" for k in identity.HEADERS}
    result.update(game_key=day+"|"+away+"|"+home,date=day,season="2026/2027",
        away=away,home=home,away_score="101",home_score="104",source=source,
        original_game_id=original_id,holdout_flag=flag,market_model_eligible=flag)
    return result

def encode(rows):
    out=io.StringIO();w=csv.DictWriter(out,fieldnames=identity.HEADERS);w.writeheader();w.writerows(rows)
    return out.getvalue().encode()

def fixture():
    base=row("2026-12-27","A","H","FROZEN_BASE",flag="True")
    extension=row("2026-12-28","B","H","FROZEN_NOV11_SCRIPT_MANUAL_FINALS","EXTENSION-ID")
    espn=row("2026-12-28","C","H","ESPN_SCOREBOARD:"+"a"*16,"ESPN-123")
    return dict(history=[base,extension,espn],base=[base],extension=[base,extension,espn],
        slate_date="2026-12-29",history_last="2026-12-28",scoring_start="2026-12-29T18:00:00Z",
        candidate_context_sha256="c"*64,
        records={"base":dict(recorded_available_at="2026-11-12T22:07:32Z",record_reference_sha256="d"*64),
                 "extension":dict(recorded_available_at="2026-12-21T06:05:11Z",record_reference_sha256="e"*64)})

def arguments(f):
    raw={k:encode(f[k]) for k in ("history","base","extension")}
    pins={k:s.sha(v) for k,v in raw.items()}
    records={k:dict(f["records"][k],artifact_sha256=pins[k]) for k in ("base","extension")}
    return raw["history"],{k:raw[k] for k in ("base","extension")},pins,records

def execute(f,change=None):
    args=list(arguments(f))
    if change:change(args)
    return s.partition(*args,**{k:f[k] for k in ("slate_date","history_last","scoring_start","candidate_context_sha256")})

def rejected(f,message,change=None):
    try:execute(f,change)
    except ValueError as error:assert message in str(error),(message,str(error))
    else:raise AssertionError("negative accepted: "+message)

def run_tests():
    count=0;f=fixture();before=deepcopy(f);out=execute(f);proof=json.loads(out["private_partition_bytes"])
    assert out["summary"]["routes"]==dict(FROZEN_REFERENCE_CONTENT=1,EXTENSION_REFERENCE_CONTENT=1,ESPN_CAPTURE_REQUIRED=1)
    assert not out["summary"]["full_history_report_eligible"] and out["summary"]["raw_source_checks_executed"]==0
    assert out["summary"]["actual_model_evaluations"]==out["summary"]["new_admissions"]==out["summary"]["certified_untouched"]==0
    assert not any("report" in key for key in out) and proof["status"]!="PASS" and "checks" not in proof
    count+=1
    assert f==before and execute(f)==out;count+=1
    f=fixture();f["history"][0]=deepcopy(f["history"][0]);f["history"][0]["away_score"]="101.0"
    assert execute(f)["summary"]["routes"]==out["summary"]["routes"];count+=1
    for item in ("history","base","extension"):
        rejected(fixture(),item+" byte pin",lambda args,item=item:args[2].update({item:"0"*64}));count+=1
    rejected(fixture(),"source collections",lambda args:args[1].update(unexpected=b"x"));count+=1
    rejected(fixture(),"reference schema",lambda args:args[3]["base"].update(status="PASS"));count+=1
    rejected(fixture(),"reference byte binding",lambda args:args[3]["base"].update(artifact_sha256="f"*64));count+=1
    rejected(fixture(),"reference byte binding",lambda args:args[3]["base"].update(record_reference_sha256="not a digest"));count+=1
    f=fixture();f["records"]["base"]["recorded_available_at"]="2026-12-29T18:00:01Z";rejected(f,"reference recorded after");count+=1
    f=fixture();f["records"]["extension"]["recorded_available_at"]="2026-12-29T18:00:01Z";rejected(f,"reference recorded after");count+=1
    f=fixture();f["scoring_start"]="2026-12-29T18:00:00";rejected(f,"timezone");count+=1
    f=fixture();f["candidate_context_sha256"]="invalid";rejected(f,"context digest");count+=1
    f=fixture();f["history"][0]=deepcopy(f["history"][0]);f["history"][0]["game_key"]="forged";rejected(f,"canonical key");count+=1
    f=fixture();f["history"].append(deepcopy(f["history"][0]));rejected(f,"duplicate identities");count+=1
    f=fixture();f["base"].append(deepcopy(f["base"][0]));rejected(f,"duplicate identities");count+=1
    f=fixture();f["history"][0]=row("2026-12-29","A","H","FROZEN_BASE",flag="True");rejected(f,"strict prior");count+=1
    f=fixture();f["history_last"]="2026-12-27";rejected(f,"recency");count+=1
    f=fixture();f["slate_date"]="2027-01-05";rejected(f,"recency");count+=1
    f=fixture();f["slate_date"]="2027-01-04";assert execute(f)["summary"]["history_rows"]==3;count+=1
    for field,value in [("home_score","105"),("source","OTHER_LABEL"),("original_game_id","foreign"),("holdout_flag","False")]:
        f=fixture();f["history"][0]=deepcopy(f["history"][0]);f["history"][0][field]=value
        rejected(f,"content/claim mismatch");count+=1
    f=fixture();f["history"][1]=deepcopy(f["history"][1]);f["history"][1]["home_score"]="105";rejected(f,"content/claim mismatch");count+=1
    f=fixture();f["extension"][0]=deepcopy(f["extension"][0]);f["extension"][0]["home_score"]="105";rejected(f,"overlapping base");count+=1
    f=fixture();f["history"].append(row("2026-12-28","Unmapped","H","FROZEN_NOV11_SCRIPT_MANUAL_FINALS"));rejected(f,"unmapped non-ESPN");count+=1
    f=fixture();f["extension"][1]=deepcopy(f["extension"][1]);f["extension"][1]["source"]="UNKNOWN_SOURCE";rejected(f,"unsupported extension reference");count+=1
    f=fixture();f["history"][0]=deepcopy(f["history"][0]);f["history"][0].update(source="ESPN_SCOREBOARD:"+"a"*16,original_game_id="ESPN-456",holdout_flag="False",market_model_eligible="False")
    rejected(f,"route overlap");count+=1
    f=fixture();f["history"][2]=deepcopy(f["history"][2]);f["history"][2]["holdout_flag"]="True";rejected(f,"scoreboard builder flags");count+=1
    f=fixture();f["history"].append(row("2026-12-28","D","H","ESPN_SCOREBOARD:"+"b"*64,"ESPN-123"));rejected(f,"unique scoreboard");count+=1
    f=fixture();f["history"][2]=deepcopy(f["history"][2]);f["history"][2]["original_game_id"]="MISSING";rejected(f,"unique scoreboard");count+=1
    for value in ("NaN","Infinity","101.5","-1","True"):
        f=fixture();f["history"][0]=deepcopy(f["history"][0]);f["history"][0]["away_score"]=value
        rejected(f,"score" if value=="True" else "integral");count+=1
    f=fixture();f["history"][0]=deepcopy(f["history"][0]);f["history"][0]["holdout_flag"]="true";rejected(f,"flag representation");count+=1
    f=fixture();f["history"][0]=deepcopy(f["history"][0]);f["history"][0]["season"]="2025/2026";rejected(f,"season");count+=1
    f=fixture();alias=row("2026-12-28","Los Angeles Clippers","H","FROZEN_NOV11_SCRIPT_MANUAL_FINALS","ALIAS-ID")
    f["extension"].append(alias);current=deepcopy(alias);current.update(away="LA Clippers",game_key="2026-12-28|LA Clippers|H");f["history"].append(current)
    assert execute(f)["summary"]["documented_aliases"]["EXTENSION_REFERENCE_CONTENT"]==1;count+=1
    f=fixture();f["history"].append(row("2026-12-28","LA Clippers","Los Angeles Clippers","FROZEN_NOV11_SCRIPT_MANUAL_FINALS"));rejected(f,"canonical key");count+=1
    f=fixture();out=execute(f);f["candidate_context_sha256"]="f"*64;other=execute(f)
    assert out["summary"]["partition_sha256"]!=other["summary"]["partition_sha256"];count+=1
    f=fixture();out=execute(f);f["scoring_start"]="2026-12-29T18:00:01Z"
    assert out["summary"]["partition_sha256"]!=execute(f)["summary"]["partition_sha256"];count+=1
    f=fixture();out=execute(f);f["records"]["base"]["record_reference_sha256"]="f"*64
    assert out["summary"]["partition_sha256"]!=execute(f)["summary"]["partition_sha256"];count+=1
    # Routing a scoreboard row never reads a provider body or pretends its source is authenticated.
    assert next(r for r in json.loads(execute(f)["private_partition_bytes"])["rows"] if r["route"]=="ESPN_CAPTURE_REQUIRED")["source"]["provider_event_id"]=="123";count+=1
    return dict(status="PASS",new_control_groups=count,fictional_history_rows=3,routes=3,
                history_reports=0,raw_provider_bodies_read=0,actual_model_evaluations=0,new_admissions=0)

if __name__=="__main__":print(json.dumps(run_tests(),sort_keys=True))

