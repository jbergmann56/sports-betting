"""Bounded read-only NBA run/source metadata inspection; no source chunks, finals or accounts."""
import hashlib,json,sqlite3
from pathlib import Path
CORE=("manifest.json","features_r3.csv","features_r4.csv","forecasts_r3.csv","forecasts.csv","inputs/capture_quotes.csv","run_archive.json")
SQL_RUNS="""SELECT run_id,input_cutoff_utc,created_utc FROM md_model_runs
WHERE sport='NBA' AND run_kind='LIVE' AND
run_id LIKE 'NBA_LIVE_20261231%'
ORDER BY input_cutoff_utc,created_utc,run_id"""
SQL_INPUTS="""SELECT i.stage_path,i.source_sha256,s.bytes,s.chunk_count,s.registered_utc,s.provenance
FROM md_run_inputs i LEFT JOIN md_source_files s ON s.sha256=i.source_sha256
WHERE i.run_id=? AND (i.stage_path IN (?,?,?,?,?,?,?) OR i.stage_path GLOB 'inputs/nba_history_through_*.csv')
ORDER BY i.stage_path"""
def fingerprint(path):
    with Path(path).open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def inspect(snapshot,expected):
    if fingerprint(snapshot)!=expected:raise ValueError("snapshot pin")
    db=sqlite3.connect(Path(snapshot).resolve().as_uri()+"?mode=ro&immutable=1",uri=True)
    db.execute("pragma query_only=on")
    try:
        runs=db.execute(SQL_RUNS).fetchall()
        result=[]
        for run,cutoff,created in runs:
            rows=db.execute(SQL_INPUTS,(run,*CORE)).fetchall()
            names=[r[0] for r in rows];history=[p for p in names if p.startswith("inputs/nba_history_through_")]
            expected_paths=set(CORE)|set(history)
            if len(names)!=len(set(names)):raise ValueError("duplicate stage paths")
            matched=[]
            for p,h,size,chunks,reg,prov in rows:
                got=db.execute("SELECT count(*),min(chunk_no),max(chunk_no),sum(length(data)) FROM md_source_file_chunks WHERE sha256=?",(h,)).fetchone()
                ok=size is not None and chunks is not None and got==(chunks,0,chunks-1,size)
                matched.append(dict(path=p,sha256=h,bytes=size,declared_chunks=chunks,
                    registered_utc=reg,selected_first_provenance=prov==f"NBA live run {run}: {p}",
                    chunk_metadata_consistent=ok))
            result.append(dict(run_id=run,input_cutoff_utc=cutoff,created_utc=created,
                core_paths_present=all(p in names for p in CORE),history_paths=len(history),
                source_records=len(rows),chunk_metadata_consistent=sum(x["chunk_metadata_consistent"] for x in matched),
                selected_first_provenance=sum(x["selected_first_provenance"] for x in matched),
                source_files=matched))
    finally:db.close()
    if fingerprint(snapshot)!=expected:raise ValueError("snapshot changed")
    return dict(protocol="NBA_DEC31_SCOPED_REGISTRATION_INVENTORY_V1",snapshot_sha256=expected,
        selected_dates=["2026-12-31"],nba_live_run_metadata=result,
        selected_runs=len(result),source_records=sum(r["source_records"] for r in result),
        chunk_metadata_consistent=sum(r["chunk_metadata_consistent"] for r in result),
        chunk_bodies_materialized=0,source_hashes_reconstructed=0,admissions=0,graded_games=0,certified_untouched=0,
        limitation="Recorded metadata and chunk lengths only; not source-byte authentication, earliest game membership, independent clock proof, history/features, binding or admission.")
if __name__=="__main__":
    import sys
    expected="1af66bb0a74570638db30c907be16a52a5fc1fabfbaf7ef9fd37f63798570a56"
    actual=inspect(sys.argv[1],expected)
    try:inspect(sys.argv[1],"0"*64)
    except ValueError:actual["wrong_actual_snapshot_pin_rejected"]=True
    else:raise AssertionError("wrong pin accepted")
    print(json.dumps(actual,indent=2,sort_keys=True))
