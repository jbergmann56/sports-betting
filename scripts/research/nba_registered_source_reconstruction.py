"""Bounded source reconstruction from pinned prior metadata; no outcomes/accounts emitted."""
import csv,hashlib,io,json,sqlite3
from pathlib import Path
def sha(b):return hashlib.sha256(b).hexdigest()
def fingerprint(p):
    with Path(p).open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def reconstruct(parts,record):
    if [p[0] for p in parts]!=list(range(record["declared_chunks"])):raise ValueError("chunk sequence")
    raw=b"".join(bytes(p[1]) for p in parts)
    if len(raw)!=record["bytes"] or sha(raw)!=record["sha256"]:raise ValueError("source bytes")
    return raw
def extract(snapshot,prior):
    pin=prior["snapshot"]["sha256"]
    if fingerprint(snapshot)!=pin:raise ValueError("snapshot pin")
    db=sqlite3.connect(Path(snapshot).resolve().as_uri()+"?mode=ro&immutable=1",uri=True)
    db.execute("pragma query_only=on");blobs={};out=[];identities={}
    private=Path(snapshot).parent/"source_bytes";private.mkdir(mode=0o700,exist_ok=True)
    try:
        for run in prior["inventory"]["nba_live_run_metadata"]:
            files=run["source_files"];by={}
            for f in files:
                h=f["sha256"]
                if h not in blobs:
                    blobs[h]=reconstruct(db.execute("select chunk_no,data from md_source_file_chunks where sha256=? order by chunk_no",(h,)).fetchall(),f)
                    (private/h).write_bytes(blobs[h])
                by[f["path"]]=blobs[h]
            index=json.loads(by["run_archive.json"]);index_ok=0
            for f in files:
                if f["path"]=="run_archive.json":continue
                found=[e for e in index["files"] if e["path"]==f["path"]]
                if len(found)!=1 or found[0]["sha256"]!=f["sha256"] or found[0]["bytes"]!=f["bytes"]:raise ValueError("index pin")
                index_ok+=1
            sets={};forecasts={}
            for name in ("features_r3.csv","features_r4.csv","forecasts_r3.csv","forecasts.csv"):
                rows=list(csv.DictReader(io.StringIO(by[name].decode("utf-8-sig"))))
                sets[name]={(r["Date"],r["Away"],r["Home"]) for r in rows}
                if name.startswith("forecasts"):
                    forecasts[name]=dict(rows=len(rows),releases=sorted({r["Release"] for r in rows}),
                        freeze_times=sorted({r["Frozen_UTC"] for r in rows}))
            paired=all(v==sets["features_r3.csv"] for v in sets.values())
            if not paired:raise ValueError("identity sets")
            ids=sets["features_r3.csv"]
            for ident in ids:identities.setdefault(ident,[]).append((run["input_cutoff_utc"],run["run_id"]))
            hist=next(p for p in by if p.startswith("inputs/nba_history_through_"))
            reader=csv.DictReader(io.StringIO(by[hist].decode("utf-8-sig")))
            col=next((c for c in ("Date","date","game_date") if c in reader.fieldnames),None)
            if col is None:raise ValueError("unsupported history date")
            dates=[r[col] for r in reader];counts={}
            for d in dates:counts[d]=counts.get(d,0)+1
            out.append(dict(run_id=run["run_id"],input_cutoff_utc=run["input_cutoff_utc"],
                source_references=len(files),index_entries_verified=index_ok,paired_identity_sets=paired,
                unique_game_identities=len(ids),forecast_metadata=forecasts,
                capture_path_registered="inputs/capture_quotes.csv" in by,
                capture_path_in_index=any(e["path"]=="inputs/capture_quotes.csv" for e in index["files"]),
                history=dict(path=hist,rows=len(dates),min_date=min(dates),max_date=max(dates),
                    dec29_rows=counts.get("2026-12-29",0),date_column=col)))
    finally:db.close()
    if fingerprint(snapshot)!=pin:raise ValueError("snapshot changed")
    earliest={}
    for ident,records in identities.items():
        r=min(records)[1];earliest[r]=earliest.get(r,0)+1
    return dict(snapshot_sha256=pin,source_references=sum(x["source_references"] for x in out),
        unique_source_blobs=len(blobs),unique_source_bytes=sum(map(len,blobs.values())),
        index_entries_verified=sum(x["index_entries_verified"] for x in out),runs=out,
        unique_game_identities=len(identities),earliest_observed_identity_counts=earliest,
        earliest_scope="only four registered runs; not full capture universe or admission selection",
        outcome_values_used=0,admissions=0,graded_games=0,certified_untouched=0)
def controls():
    raw=b"fictional";r=dict(declared_chunks=1,bytes=len(raw),sha256=sha(raw));passed=0
    assert reconstruct([(0,raw)],r)==raw;passed+=1
    for parts,record in (([(0,raw+b"x")],r),([],r),([(1,raw)],r),([(0,raw)],{**r,"sha256":"0"*64})):
        try:reconstruct(parts,record)
        except ValueError:passed+=1
        else:raise AssertionError("corruption accepted")
    return dict(groups_passed=passed,negative_controls=4,fictional_inputs=True)
if __name__=="__main__":
    import sys
    print(json.dumps(dict(extraction=extract(sys.argv[1],json.load(sys.stdin)),controls=controls()),sort_keys=True))
