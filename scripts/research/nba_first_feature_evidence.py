"""First-run feature evidence audit. Date/team-only history use; no outcome metrics."""
import csv,io,json,hashlib,math,sqlite3,argparse
from pathlib import Path
from datetime import date,timedelta
SNAP="ea07be6a7256e109842d756dfa8c3d560c5edae1f238de93bf788d0fc46ab36c"
RUN="NBA_LIVE_20261229T130617Z_2026-12-29"
PINS={"features_r3.csv":"254005df9d13e6fc1f112848db9b55360f14c1af078e85c394d721917112de6e","features_r4.csv":"3093f53160e0855da80bef927d634893a4691a6a9bfda4a6d4d377807f23ed09","inputs/nba_history_through_2026-12-28.csv":"70ed43094aa6ef2cf5303a8d14832d11ac663a9070bf8920b26304423fbee84f"}
def require(v,m):
    if not v: raise ValueError(m)
def rows(raw,pin):
    require(hashlib.sha256(raw).hexdigest()==pin,"source pin")
    reader=csv.DictReader(io.StringIO(raw.decode("utf-8-sig")))
    return list(reader.fieldnames),list(reader)
def features(rs,release):
    require(len(rs)==8,"feature population")
    for r in rs:
        require(r["Release"]==release,"release identity")
        for k,v in r.items():
            if k.startswith("f_"): require(math.isfinite(float(v)),"nonfinite feature")
    return {(r["Date"],r["Away"],r["Home"]):r for r in rs}
def main():
    ap=argparse.ArgumentParser();ap.add_argument("--snapshot",required=True);args=ap.parse_args()
    p=Path(args.snapshot);sha=lambda:hashlib.file_digest(p.open("rb"),"sha256").hexdigest()
    require(sha()==SNAP,"snapshot pin")
    db=sqlite3.connect(p.resolve().as_uri()+"?mode=ro&immutable=1",uri=True);db.execute("pragma query_only=on")
    data={};headers={}
    try:
        for name,pin in PINS.items():
            source=db.execute("SELECT source_sha256 FROM md_run_inputs WHERE run_id=? AND stage_path=?",(RUN,name)).fetchone()
            require(source is not None and source[0]==pin,"registered input pin")
            raw=b"".join(r[0] for r in db.execute("SELECT data FROM md_source_file_chunks WHERE sha256=? ORDER BY chunk_no",(pin,)))
            headers[name],data[name]=rows(raw,pin)
    finally: db.close()
    require(sha()==SNAP,"snapshot changed")
    r3=features(data["features_r3.csv"],"NBA_AUTHORITATIVE_R3_20261029")
    r4=features(data["features_r4.csv"],"NBA_PREVIOUS_PRODUCTION_R4_20261030")
    require(set(r3)==set(r4) and len(r3)==8,"paired identities")
    fatigue=[k for k in headers["features_r3.csv"] if any(s in k for s in ("b2b","3in4","4in6","rest","season_stage","three4","four6"))]
    deltas=[dict(column=k,R3=r3[key][k],R4=r4[key][k]) for key in r3 for k in fatigue if r3[key][k]!=r4[key][k]]
    differences=len(deltas)
    hist=data["inputs/nba_history_through_2026-12-28.csv"]
    # Only date/home/away are used; score and outcome fields are never accessed.
    schedules={}
    for row in hist:
        d=date.fromisoformat(row["date"][:10])
        for side in ("away","home"): schedules.setdefault(row[side],set()).add(d)
    checks=[];unknown=0
    for key,r in r3.items():
        d=date.fromisoformat(r["Date"][:10])
        for side in ("away","home"):
            team=r[side.title()]
            if team not in schedules: unknown+=1;continue
            expected=int(d-timedelta(days=1) in schedules[team])
            actual=float(r["f_"+side+"_b2b"])
            checks.append(actual==expected)
    controls={}
    for label,change in (("release",lambda r:r[0].update(Release="foreign")),("nonfinite",lambda r:r[0].update(f_home_rest="nan"))):
        rs=[dict(r) for r in data["features_r3.csv"]];change(rs)
        try:features(rs,"NBA_AUTHORITATIVE_R3_20261029")
        except ValueError:controls[label]=True
        else:raise AssertionError(label)
    try:rows(b"changed","0"*64)
    except ValueError:controls["changed_bytes"]=True
    else:raise AssertionError("changed bytes")
    result=dict(run_id=RUN,snapshot_sha256=SNAP,source_pins=PINS,
        feature_rows_per_model=8,columns_per_model=[len(headers["features_r3.csv"]),len(headers["features_r4.csv"])],
        f_columns_per_model=[sum(k.startswith("f_") for k in headers[n]) for n in ("features_r3.csv","features_r4.csv")],
        finite_feature_cells=2*8*sum(k.startswith("f_") for k in headers["features_r3.csv"]),
        release_labels_match=True,paired_identities=8,fatigue_stage_columns=fatigue,
        fatigue_stage_cells_compared=len(r3)*len(fatigue),fatigue_stage_differences=differences,fatigue_stage_difference_values=deltas,
        date_only_b2b_checks=len(checks),date_only_b2b_matches=sum(checks),unknown_history_teams=unknown,
        timing_named_columns={n:[k for k in h if any(t in k.lower() for t in ("asof","as_of","timestamp","available","cutoff"))] for n,h in headers.items()},
        historical_score_fields_used=0,history_dates_coverage_carried_not_new_credit=True,
        negative_controls=controls,immutable_before_after_sha=True,
        admissions=0,grades=0,untouched=0,availability_authenticated=False,
        limitation="Date-only B2B and cross-model metadata consistency do not authenticate historical feature values, original engine, stage/fatigue conventions, independent availability or full earliest capture ordering.")
    print(json.dumps(result,indent=2,sort_keys=True))
if __name__=="__main__":main()
