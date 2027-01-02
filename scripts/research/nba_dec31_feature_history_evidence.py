"""First-run feature evidence audit. Date/team-only history use; no outcome metrics."""
import csv,io,json,hashlib,math,sqlite3,argparse
from pathlib import Path
from datetime import date,timedelta
SNAP="1af66bb0a74570638db30c907be16a52a5fc1fabfbaf7ef9fd37f63798570a56"
RUN="NBA_LIVE_20261231T130427Z_2026-12-31"
PINS={"features_r3.csv":"1ce7f6cbcf5acbaf53d240b9e031daeab477afca1e78fa9fa7bfd520e001db19","features_r4.csv":"73ce2eb31a39a375ccd4d99040ca2fd2f67dd4d1698098969df77d1f1305cebc","inputs/nba_history_through_2026-12-30.csv":"04c56ac8ed39ff67276edf25fdce1aac11a9648a026fca9e3d9764bf413250a8"}
def require(v,m):
    if not v: raise ValueError(m)
def rows(raw,pin):
    require(hashlib.sha256(raw).hexdigest()==pin,"source pin")
    reader=csv.DictReader(io.StringIO(raw.decode("utf-8-sig")))
    headers=list(reader.fieldnames)
    keep=[k for k in headers if k in {"date","home","away","Date","Away","Home","Release"} or k.startswith("f_")]
    return headers,[{k:r[k] for k in keep} for r in reader]
def features(rs,release):
    require(len(rs)==8,"feature population")
    for r in rs:
        require(r["Release"]==release,"release identity")
        for k,v in r.items():
            if k.startswith("f_"): require(math.isfinite(float(v)),"nonfinite feature")
    out={(r["Date"],r["Away"],r["Home"]):r for r in rs}
    require(len(out)==len(rs),"duplicate feature identity")
    return out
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
    hist=data["inputs/nba_history_through_2026-12-30.csv"]
    # Only date/home/away are used; score and outcome fields are never accessed.
    schedules={}
    for row in hist:
        d=date.fromisoformat(row["date"][:10])
        for side in ("away","home"): schedules.setdefault(row[side],set()).add(d)
    checks=[];unknown=0
    for key,r in list(r3.items())+list(r4.items()):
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
        historical_score_fields_used=0,history_rows=len(hist),history_min_date=min(x["date"][:10] for x in hist),history_max_date=max(x["date"][:10] for x in hist),
        history_rows_by_recent_date={d:sum(x["date"][:10]==d for x in hist) for d in ("2026-12-29","2026-12-30","2026-12-31")},
        feature_dates=sorted({k[0] for k in r3}),
        script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        negative_controls=controls,immutable_before_after_sha=True,
        admissions=0,grades=0,untouched=0,availability_authenticated=False,
        limitation="Date-only B2B and cross-model metadata consistency do not authenticate historical feature values, original engine, stage/fatigue conventions, independent availability or full earliest capture ordering.")
    print(json.dumps(result,indent=2,sort_keys=True))
if __name__=="__main__":main()
