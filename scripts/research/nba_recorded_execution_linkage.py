"""Recorded source-commit linkage only; never imports or executes a model."""
import argparse,hashlib,json,re,sqlite3
from pathlib import Path
from copy import deepcopy
SNAP="ea07be6a7256e109842d756dfa8c3d560c5edae1f238de93bf788d0fc46ab36c"
RUN="NBA_LIVE_20261229T130617Z_2026-12-29"
COMMIT="a49a4a255f3df1a775e8b55cc466081980d8decd"
PINS={"legacy_models/nba_r3/scoring_core.py":"d416e0652cab1f25d3ff2b5cee2a4b52268f72b814d80d66a49eeb47343f376e","legacy_models/nba_r4/scoring_core.py":"774d6be233793179e86b8c818108ef0d2bdeb155d96eea0a2b0acde1d1c08864"}
def require(ok,m):
    if not ok:raise ValueError(m)
def fingerprint(path,pin):
    require(hashlib.file_digest(path.open("rb"),"sha256").hexdigest()==pin,"snapshot fingerprint")
def linkage(projection,sources):
    scorer=projection["scorer"]
    require(scorer["code_commit"]==COMMIT,"recorded commit/ref mismatch")
    require(set(sources)==set(PINS),"source set")
    for name,pin in PINS.items():
        require(hashlib.sha256(sources[name].encode()).hexdigest()==pin,"recorded-commit scorer pin")
def leaves(value):
    if isinstance(value,dict):
        for v in value.values():yield from leaves(v)
    elif isinstance(value,list):
        for v in value:yield from leaves(v)
    else:yield value
def main():
    ap=argparse.ArgumentParser();ap.add_argument("--snapshot",required=True);ap.add_argument("--sources",required=True);ap.add_argument("--private-projection",required=True);args=ap.parse_args()
    p=Path(args.snapshot);fingerprint(p,SNAP)
    db=sqlite3.connect(p.resolve().as_uri()+"?mode=ro&immutable=1",uri=True);db.execute("pragma query_only=on")
    try:
        rows=db.execute("SELECT input_cutoff_utc,created_utc,environment_json,scorer_json FROM md_model_runs WHERE run_id=? AND sport='NBA' AND run_kind='LIVE'",(RUN,)).fetchall()
        require(len(rows)==1,"selected run")
        cutoff,inserted,env,scorer=rows[0]
        projection=dict(run_id=RUN,input_cutoff_utc=cutoff,inserted_utc=inserted,environment=json.loads(env),scorer=json.loads(scorer))
    finally:db.close()
    fingerprint(p,SNAP)
    sources=json.loads(Path(args.sources).read_text());linkage(projection,sources)
    controls={}
    changed=deepcopy(projection);changed["scorer"]["code_commit"]="0"*40
    badsources=dict(sources);badsources[next(iter(badsources))]+=" "
    for label,v,s in (("wrong_recorded_commit",changed,sources),("changed_scorer_bytes",projection,badsources)):
        try:linkage(v,s)
        except ValueError:controls[label]=True
        else:raise AssertionError(label)
    try:fingerprint(p,"0"*64)
    except ValueError:controls["wrong_snapshot_pin"]=True
    else:raise AssertionError("wrong snapshot")
    raw=json.dumps(projection,sort_keys=True,separators=(",",":")).encode()
    Path(args.private_projection).write_bytes(raw)
    direct=[v for v in leaves(projection["scorer"]) if isinstance(v,str) and re.fullmatch("[0-9a-f]{64}",v)]
    tree_fields=[k for k in projection["scorer"] if any(t in k.lower() for t in ("dirty","worktree","diff"))]
    print(json.dumps(dict(run_id=RUN,snapshot_sha256=SNAP,input_cutoff_utc=cutoff,inserted_utc=inserted,
        selected_rows=1,environment_keys=sorted(projection["environment"]),scorer_keys=sorted(projection["scorer"]),
        recorded_code_commit=COMMIT,matched_scorer_files=2,source_sha256=PINS,
        direct_scorer_file_digest_leaves=len(direct),working_tree_state_fields=tree_fields,
        production_authority_recorded=projection["scorer"].get("production_authority"),
        private_projection_sha256=hashlib.sha256(raw).hexdigest(),negative_controls=controls,
        immutable_before_after_sha=True,scorer_executed=False,actual_execution_authenticated=False,
        admissions=0,grades=0,untouched=0,
        limitation="Recorded code_commit resolves to supplied GitHub source pins, not proof of executed local bytes/clean worktree/original fitting or historical availability. Raw environment/pipeline metadata remains private."),indent=2))
if __name__=="__main__":main()
