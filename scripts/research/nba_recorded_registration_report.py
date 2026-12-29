"""Recorded first-source metadata checks. Independent archival/clock authenticity remains external."""
from pathlib import Path
import hashlib,json,sqlite3
import nba_prospective_admission as a
import nba_audit_report_binding as b
import nba_source_seal_reports as s
import nba_pinned_receipt_projection as origin

PROTOCOL="NBA_RECORDED_REGISTRATION_V1"
ORIGINS="""SELECT i.run_id,i.stage_path,m.created_utc FROM md_run_inputs i
JOIN md_model_runs m USING(run_id) WHERE i.source_sha256=?
AND m.sport='NBA' AND m.run_kind='LIVE'"""

def require(ok,message):
    if not ok:raise ValueError(message)

def nonempty(value):
    return isinstance(value,str) and bool(value.strip())

def extract(snapshot,expected_sha256,run_id):
    """Return source-only canonical bytes before candidate hashing; no chunk/result reads."""
    require(a.digest(expected_sha256) and nonempty(run_id),"snapshot/run identity")
    path=Path(snapshot)
    require(path.is_file() and origin.file_sha256(path)==expected_sha256,"snapshot fingerprint")
    db=sqlite3.connect(path.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)
    records={}
    try:
        db.execute("pragma query_only=on")
        run=s.one(db.execute(s.RUN,(run_id,)).fetchall(),"selected NBA LIVE run")
        require(len(run)==2 and a.timestamp(run[0])<=a.timestamp(run[1]),"run clocks")
        pairs=db.execute(s.INPUTS,(run_id,)).fetchall()
        paths={}
        for name,h in pairs:
            require(nonempty(name) and name not in paths,"duplicate/invalid model path")
            paths[name]=h
        history=s.one((p for p in paths if p.startswith("inputs/nba_history_through_")),"history path")
        stage={**s.FIXED,"history":history}
        for name,p in stage.items():
            h=paths.get(p);require(a.digest(h),"source pin")
            meta=s.one(db.execute(s.META,(h,)).fetchall(),"source metadata")
            require(len(meta)==4 and nonempty(meta[3]),"source metadata schema")
            a.timestamp(meta[2])
            rows=db.execute(ORIGINS,(h,)).fetchall()
            origins=[]
            for row in rows:
                require(len(row)==3 and all(nonempty(v) for v in row),"origin row schema")
                when=a.timestamp(row[2])
                if when<=a.timestamp(run[1]):
                    origins.append(dict(run_id=row[0],stage_path=row[1],inserted_utc=row[2]))
            keys=[a.canonical(row) for row in origins]
            require(len(keys)==len(set(keys)),"duplicate origin rows")
            require(any(row["run_id"]==run_id and row["stage_path"]==p and
                a.timestamp(row["inserted_utc"])==a.timestamp(run[1]) for row in origins),"selected origin missing")
            records[name]=dict(stage_path=p,source_sha256=h,first_registered_utc=meta[2],
                provenance=meta[3],origin_input_rows=sorted(origins,key=a.canonical))
    finally:
        db.close()
    require(origin.file_sha256(path)==expected_sha256,"snapshot changed during registration extraction")
    return a.canonical(dict(protocol=PROTOCOL,snapshot_sha256=expected_sha256,model_run_id=run_id,
        input_cutoff_utc=run[0],run_inserted_utc=run[1],source_records=records)).encode()

def produce(candidate,snapshot,original_copies,external_bytes,verifier_versions):
    """Compare a pinned direct extraction, then independently execute source/index checks."""
    ctx=b.context(candidate)
    require(set(verifier_versions)=={"source_bytes","seal","first_registration"}
        and all(a.digest(v) for v in verifier_versions.values()),"verifier versions")
    observed=extract(snapshot,candidate["evidence"]["snapshot"],candidate["run_id"])
    require(isinstance(external_bytes,dict) and external_bytes.get("registration_evidence")==observed,
        "registration evidence differs from direct extraction")
    require(hashlib.sha256(observed).hexdigest()==candidate["evidence"]["registration_evidence"],
        "registration evidence pin")
    projection=json.loads(observed,object_pairs_hook=b.unique_object)
    require(a.timestamp(projection["input_cutoff_utc"])==a.timestamp(candidate["input_cutoff"]) and
        a.timestamp(projection["run_inserted_utc"])==a.timestamp(candidate["inserted"]),"candidate run clocks")
    records=projection["source_records"]
    index_time=a.timestamp(records["seal_index"]["first_registered_utc"])
    require(index_time<=a.timestamp(candidate["inserted"])<a.timestamp(candidate["tip"]),"index insertion/tip")
    reused=0
    for name,row in records.items():
        require(row["source_sha256"]==candidate["evidence"][name],"registration source pin")
        registered=a.timestamp(row["first_registered_utc"])
        require(registered<=index_time,"core source registered after index")
        selected=f"NBA live run {candidate['run_id']}: {row['stage_path']}"
        if row["provenance"]!=selected:
            require(name in {"features_R3","features_R4","history","capture_quotes"},"foreign first source")
            reused+=1
        matches=[o for o in row["origin_input_rows"] if
            row["provenance"]==f"NBA live run {o['run_id']}: {o['stage_path']}" and
            registered<=a.timestamp(o["inserted_utc"])<=a.timestamp(candidate["inserted"])]
        require(bool(matches),"first source provenance/registration")
    for label in ("R3","R4"):
        reg=a.timestamp(records["forecasts_"+label]["first_registered_utc"])
        require(a.timestamp(candidate["freeze_"+label])<=reg==a.timestamp(candidate["registered_"+label]),
            "forecast first registration")
    source=s.produce(candidate,snapshot,original_copies,external_bytes,
        {k:verifier_versions[k] for k in ("source_bytes","seal")})
    kind="first_registration"
    proof=a.canonical(dict(protocol=PROTOCOL,context_sha256=b.digest(ctx),
        registration_projection_sha256=hashlib.sha256(observed).hexdigest(),
        checked_source_proof_sha256={k:hashlib.sha256(v).hexdigest() for k,v in source["private_proof_bytes"].items()},
        source_records=records,model_run_id=candidate["run_id"],recorded_clock_order=True,
        independent_archival_and_clock_authenticity="EXTERNAL_REQUIRED",
        wrapper_finish_as_independent_witness=False)).encode()
    report=a.canonical(dict(protocol=b.PROTOCOL,kind=kind,context_sha256=b.digest(ctx),
        artifacts={k:candidate["evidence"][k] for k in b.EVIDENCE},verifier_sha256=verifier_versions[kind],
        verification_evidence_sha256=hashlib.sha256(proof).hexdigest(),status="PASS",
        checks={k:True for k in b.CHECKS[kind]},
        witnesses={f:dict(value=candidate[f],artifact_sha256=candidate["evidence"][artifact],basis=basis)
            for f,(artifact,basis) in b.WITNESSES[kind].items()})).encode()
    return dict(private_report_bytes=report,private_proof_bytes=proof,
        private_source_reports=source["private_report_bytes"],private_source_proofs=source["private_proof_bytes"],
        summary=dict(report_categories=1,registration_records=len(records),traced_reused_inputs=reused,
            source_and_seal_reports_reexecuted=2,real_certification_performed=False,certified_untouched=0),
        limitation="Verifies directly extracted recorded registrations and source provenance. Independent wall time, archival existence, feature/history truth and untouched certification remain external.")
