"""Check archived row arithmetic only; no scoring, fitting, outcomes or admissions."""
import csv,io,json,hashlib,sqlite3,argparse
from pathlib import Path
SNAP="1af66bb0a74570638db30c907be16a52a5fc1fabfbaf7ef9fd37f63798570a56"
RUN="NBA_LIVE_20261231T130427Z_2026-12-31"
PINS={"R3":"1ce7f6cbcf5acbaf53d240b9e031daeab477afca1e78fa9fa7bfd520e001db19","R4":"73ce2eb31a39a375ccd4d99040ca2fd2f67dd4d1698098969df77d1f1305cebc"}
RELEASES={"R3":"NBA_AUTHORITATIVE_R3_20261029","R4":"NBA_PREVIOUS_PRODUCTION_R4_20261030"}
FIELDS={"b2b":"b2b","three4":"3in4","four6":"4in6"}
def require(ok,m):
    if not ok:raise ValueError(m)
def fingerprint(path,expected):
    require(hashlib.file_digest(path.open("rb"),"sha256").hexdigest()==expected,"snapshot pin")
def check(rows,label):
    require(len(rows)==8,"population")
    identities={};checks=0
    for row in rows:
        key=tuple(row[k] for k in ("Date","Away","Home"))
        require(key not in identities,"duplicate identity");identities[key]=row
        require(row["Release"]==RELEASES[label],"release")
        for field,flag in FIELDS.items():
            home=float(row["f_home_"+flag]);away=float(row["f_away_"+flag])
            require(home in (0,1) and away in (0,1),"binary fatigue flag")
            expected=away-home if label=="R3" else home-away
            require(float(row["f_"+field+"_diff_home"])==expected,"signed diagnostic arithmetic")
            checks+=1
    return identities,checks
def main():
    ap=argparse.ArgumentParser();ap.add_argument("--snapshot",required=True);args=ap.parse_args()
    path=Path(args.snapshot)
    fingerprint(path,SNAP)
    db=sqlite3.connect(path.resolve().as_uri()+"?mode=ro&immutable=1",uri=True);db.execute("pragma query_only=on")
    data={}
    try:
        for label,pin in PINS.items():
            name="features_"+label.lower()+".csv"
            r=db.execute("SELECT source_sha256 FROM md_run_inputs WHERE run_id=? AND stage_path=?",(RUN,name)).fetchall()
            require(r==[(pin,)],"registered source pin")
            raw=b"".join(row[0] for row in db.execute("SELECT data FROM md_source_file_chunks WHERE sha256=? ORDER BY chunk_no",(pin,)))
            require(hashlib.sha256(raw).hexdigest()==pin,"feature bytes pin")
            reader=csv.DictReader(io.StringIO(raw.decode("utf-8-sig")))
            keep={"Date","Away","Home","Release"}|{f"f_{side}_{flag}" for side in ("home","away") for flag in FIELDS.values()}|{f"f_{field}_diff_home" for field in FIELDS}
            data[label]=[{k:r[k] for k in keep} for r in reader]
    finally:db.close()
    fingerprint(path,SNAP)
    ids={};counts={}
    for label in PINS:ids[label],counts[label]=check(data[label],label)
    require(set(ids["R3"])==set(ids["R4"]),"paired identities")
    raw_checks=0;different=[]
    for key,left in ids["R3"].items():
        right=ids["R4"][key]
        for field,flag in FIELDS.items():
            for side in ("home","away"):
                require(float(left["f_"+side+"_"+flag])==float(right["f_"+side+"_"+flag]),"cross-release raw flag mismatch")
                raw_checks+=1
            a=float(left["f_"+field+"_diff_home"]);b=float(right["f_"+field+"_diff_home"])
            if a!=b:different.append(dict(Date=key[0],Away=key[1],Home=key[2],field=field,home_flag=float(left["f_home_"+flag]),away_flag=float(left["f_away_"+flag]),R3=a,R4=b))
    negatives={}
    for name,column,value in (("changed_diagnostic","f_three4_diff_home","17"),("nonbinary_flag","f_home_3in4","2")):
        changed=[dict(r) for r in data["R3"]];changed[0][column]=value
        try:check(changed,"R3")
        except ValueError:negatives[name]=True
        else:raise AssertionError(name)
    try:fingerprint(path,"0"*64)
    except ValueError:negatives["wrong_snapshot_pin"]=True
    else:raise AssertionError("wrong pin")
    print(json.dumps(dict(run_id=RUN,snapshot_sha256=SNAP,source_pins=PINS,
        paired_identities=len(ids["R3"]),row_arithmetic_checks=counts,total_diagnostic_checks=sum(counts.values()),
        cross_release_raw_flag_matches=raw_checks,differing_diagnostics=different,
        script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),source_byte_guards=True,immutable_before_after_sha=True,negative_controls=negatives,
        release_execution_binding_verified=False,history_or_outcome_queries=0,
        full_admission_metadata_certified=False,admissions=0,grades=0,untouched=0,
        limitation="Actual archived row arithmetic and paired raw flags only; no proof that the release source executed, history features were available, or private pre-outcome admission gates passed."),indent=2))
if __name__=="__main__":main()
