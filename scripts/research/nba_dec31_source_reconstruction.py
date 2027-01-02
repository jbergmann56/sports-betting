"""Reconstruct only eight Dec31 source pins; parse archive index only, never source CSV values."""
import argparse,hashlib,json,sqlite3
from pathlib import Path
SNAP="1af66bb0a74570638db30c907be16a52a5fc1fabfbaf7ef9fd37f63798570a56"
RUN="NBA_LIVE_20261231T130427Z_2026-12-31"
def sha(b):return hashlib.sha256(b).hexdigest()
def fingerprint(p):
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def require(ok,msg):
    if not ok:raise ValueError(msg)
def indexed(index,files):
    matched=0
    for f in files:
        if f["path"]=="run_archive.json":continue
        rows=[e for e in index["files"] if e["path"]==f["path"]]
        require(len(rows)==1 and rows[0]["sha256"]==f["sha256"] and rows[0]["bytes"]==f["bytes"],"archive member mismatch")
        matched+=1
    return matched
def extract(snapshot,prior):
    require(fingerprint(snapshot)==SNAP,"snapshot pin")
    inventory=prior["registration_metadata"]["nba_live_run_metadata"]
    require(len(inventory)==1 and inventory[0]["run_id"]==RUN,"selected run")
    files=inventory[0]["source_files"];require(len(files)==8,"source count")
    db=sqlite3.connect(snapshot.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)
    db.execute("pragma query_only=on");require(db.execute("pragma query_only").fetchone()[0]==1,"query_only")
    private=snapshot.parent/"dec31_source_bytes";private.mkdir(mode=0o700,exist_ok=True)
    blobs={};out=[]
    try:
        for f in files:
            parts=db.execute("SELECT chunk_no,data FROM md_source_file_chunks WHERE sha256=? ORDER BY chunk_no",(f["sha256"],)).fetchall()
            require([r[0] for r in parts]==list(range(f["declared_chunks"])),"chunk sequence")
            raw=b"".join(bytes(r[1]) for r in parts)
            require(len(raw)==f["bytes"] and sha(raw)==f["sha256"],"source fingerprint")
            target=private/f["sha256"];target.write_bytes(raw);target.chmod(0o600)
            blobs[f["path"]]=raw
            out.append({k:f[k] for k in ("path","sha256","bytes","declared_chunks")})
    finally:db.close()
    index=json.loads(blobs["run_archive.json"]);count=indexed(index,files)
    # New index contract controls; do not rerun old source-corruption suites.
    from copy import deepcopy
    controls={}
    nonindex=next(f for f in files if f["path"]!="run_archive.json")
    missing=deepcopy(index);missing["files"]=[e for e in missing["files"] if e["path"]!=nonindex["path"]]
    changed=deepcopy(index)
    next(e for e in changed["files"] if e["path"]==nonindex["path"])["sha256"]="0"*64
    for label,bad in (("missing_actual_member",missing),("changed_actual_member_hash",changed)):
        try:indexed(bad,files)
        except ValueError:controls[label]=True
        else:raise AssertionError(label)
    require(fingerprint(snapshot)==SNAP,"snapshot changed")
    return dict(run_id=RUN,snapshot_sha256=SNAP,source_references=len(out),
        unique_hashes=len({x["sha256"] for x in out}),source_bytes=sum(x["bytes"] for x in out),
        chunks=sum(x["declared_chunks"] for x in out),index_entries_verified=count,
        sources=out,negative_controls=controls,immutable_before_after_sha=True,
        csv_values_parsed=0,manifest_values_parsed=0,outcome_values_used=0,
        admissions=0,graded_games=0,certified_untouched=0,
        limitation="Source bytes and stored index agree; original copies/provider/receipt/registration/history/features/earliest ordering/admission remain open. No CSV/manifest/account values inspected.")
if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("--snapshot",required=True);ap.add_argument("--prior",required=True);a=ap.parse_args()
    print(json.dumps(extract(Path(a.snapshot),json.loads(Path(a.prior).read_text())),indent=2))
