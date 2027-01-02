"""Outcome-blind Dec31 manifest provenance projection; no account/CSV/outcome fields."""
import argparse,hashlib,json,re,sqlite3
from pathlib import Path
from copy import deepcopy
SNAP="1af66bb0a74570638db30c907be16a52a5fc1fabfbaf7ef9fd37f63798570a56"
PIN="d38b336ef0840e052d64f6011a48f2fe1070550d5586f07ea91ff1001090b8d2"
QUOTE="734adfddde08ba390965b0e216762cea0d1a92cec200b71fc0a33e4b17019cbf"
def require(v,msg):
    if not v:raise ValueError(msg)
def fp(p):
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def project(m):
    require(m["run_id"]=="20261231T130427Z" and m["slate_date"]=="2026-12-31","run identity")
    inp=m["inputs"];q=inp["capture_quotes_csv"];b=inp["board"]
    require(q["sha256"]==QUOTE and b["raw_sha256"]==QUOTE,"quote pins")
    ids=re.findall(r"(?<![0-9])([0-9]{8}T[0-9]{6}Z_[a-z0-9]+)",q["path"])
    require(len(set(ids))==1,"capture reference")
    models={}
    for name in ("R3","R4"):
        x=m["model_inputs"][name];models[name]={k:x[k] for k in ("status","games","features","max_abs_diff_vs_scorer","sha256")}
    return dict(run_id=m["run_id"],slate_date=m["slate_date"],started_utc=m["started_utc"],
        code_commit=m["code_commit"],tracked_dirty_count=None if m["code_uncommitted_changes"] is None else len(m["code_uncommitted_changes"]),
        capture_reference=ids[0],quote_sha256=QUOTE,quote_as_of_min=q["quote_as_of_utc_min"],quote_as_of_max=q["quote_as_of_utc_max"],
        source_kind=b["source_kind"],quote_freshness=b["quote_freshness"],start_sources=b["start_sources"],
        unknown_start_games_count=len(b["unknown_start_games"]),blocked_identity_games=b["blocked_identity_games"],
        r3_status=m["r3_evidence"]["status"],wagering_authorized=m["r3_evidence"]["wagering_authorized"],model_inputs=models,
        history_days_before_slate=m["run_validation"]["history_days_before_slate"])
def main():
    ap=argparse.ArgumentParser();ap.add_argument("--snapshot",required=True);a=ap.parse_args();p=Path(a.snapshot)
    require(fp(p)==SNAP,"snapshot pin")
    db=sqlite3.connect(p.resolve().as_uri()+"?mode=ro&immutable=1",uri=True);db.execute("pragma query_only=on")
    try:raw=b"".join(x[0] for x in db.execute("SELECT data FROM md_source_file_chunks WHERE sha256=? ORDER BY chunk_no",(PIN,)))
    finally:db.close()
    require(hashlib.sha256(raw).hexdigest()==PIN,"manifest pin");m=json.loads(raw);out=project(m);controls={}
    wrong=deepcopy(m);wrong["inputs"]["capture_quotes_csv"]["sha256"]="0"*64
    missing=deepcopy(m);missing["inputs"]["capture_quotes_csv"]["path"]="fictional-no-capture-id"
    for label,bad in (("wrong_quote_pin",wrong),("missing_capture_reference",missing)):
        try:project(bad)
        except ValueError:controls[label]=True
        else:raise AssertionError(label)
    require(fp(p)==SNAP,"snapshot changed")
    out.update(manifest_sha256=PIN,manifest_bytes=len(raw),negative_controls=controls,immutable_before_after_sha=True,
        actual_capture_authenticated=False,admissions=0,grades=0,untouched=0,
        limitation="Manifest-declared provenance only; capture/provider/receipt/history availability/earliest membership/executed local bytes and private admission unverified.")
    print(json.dumps(out,indent=2))
if __name__=="__main__":main()
