"""Two research reports from pinned source chunks/index and recorded provenance. No database writes."""
from copy import deepcopy
import hashlib,json,sqlite3
from pathlib import Path
import nba_prospective_admission as a
import nba_audit_report_binding as b
import nba_pinned_receipt_projection as origin

FIXED={"manifest":"manifest.json","features_R3":"features_r3.csv","features_R4":"features_r4.csv",
       "forecasts_R3":"forecasts_r3.csv","forecasts_R4":"forecasts.csv",
       "capture_quotes":"inputs/capture_quotes.csv","seal_index":"run_archive.json"}
EXTERNAL=("provider","receipt_metadata","registration_evidence")
RUN="SELECT input_cutoff_utc,created_utc FROM md_model_runs WHERE run_id=? AND sport='NBA' AND run_kind='LIVE'"
INPUTS="SELECT stage_path,source_sha256 FROM md_run_inputs WHERE run_id=?"
META="SELECT bytes,chunk_count,registered_utc,provenance FROM md_source_files WHERE sha256=?"
CHUNKS="SELECT chunk_no,data FROM md_source_file_chunks WHERE sha256=? ORDER BY chunk_no"
ORIGINS="SELECT i.run_id,i.stage_path,m.created_utc FROM md_run_inputs i JOIN md_model_runs m USING(run_id) WHERE i.source_sha256=?"

def require(ok,message):
    if not ok:raise ValueError(message)

def one(rows,message):
    values=list(rows);require(len(values)==1,message);return values[0]

def produce(candidate,snapshot,original_copies,external_bytes,verifier_versions):
    context=b.context(candidate)
    require(set(original_copies)=={"forecasts_R3","forecasts_R4","seal_index"},"original copy set")
    require(set(external_bytes)==set(EXTERNAL),"external byte source set")
    require(set(verifier_versions)=={"source_bytes","seal"} and all(a.digest(v) for v in verifier_versions.values()),"verifier versions")
    path=Path(snapshot);expected=candidate["evidence"]["snapshot"]
    require(path.is_file() and origin.file_sha256(path)==expected,"snapshot fingerprint")
    db=sqlite3.connect(path.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)
    materialized={};metadata={};traces={};stage={}
    try:
        db.execute("pragma query_only=on")
        run=one(db.execute(RUN,(candidate["run_id"],)).fetchall(),"selected NBA LIVE run")
        require(len(run)==2 and a.timestamp(run[0])==a.timestamp(candidate["input_cutoff"]) and
                a.timestamp(run[1])==a.timestamp(candidate["inserted"]),"run metadata clocks")
        pairs=db.execute(INPUTS,(candidate["run_id"],)).fetchall()
        paths={}
        for name,h in pairs:
            require(name not in paths,"duplicate model input path");paths[name]=h
        history=one((p for p in paths if p.startswith("inputs/nba_history_through_")),"history path")
        stage={**FIXED,"history":history}
        for name,source_path in stage.items():
            h=candidate["evidence"][name]
            require(paths.get(source_path)==h,"model input/source pin")
            meta=one(db.execute(META,(h,)).fetchall(),"source metadata")
            require(len(meta)==4 and type(meta[0]) is int and meta[0]>=0 and type(meta[1]) is int and meta[1]>=1,"source length/chunk count")
            chunks=db.execute(CHUNKS,(h,)).fetchall()
            require(len(chunks)==meta[1] and [r[0] for r in chunks]==list(range(meta[1])),"chunk sequence/count")
            require(all(type(r[0]) is int and isinstance(r[1],(bytes,bytearray,memoryview)) for r in chunks),"chunk types")
            raw=b"".join(bytes(r[1]) for r in chunks)
            require(len(raw)==meta[0] and hashlib.sha256(raw).hexdigest()==h,"reconstructed source hash/length")
            materialized[name]=raw;metadata[name]=meta
            registered=a.timestamp(meta[2])
            selected=f"NBA live run {candidate['run_id']}: {source_path}"
            if meta[3]==selected:
                traces[name]=dict(status="SELECTED_FIRST_SOURCE",registered_utc=meta[2],provenance=meta[3],origins=[])
            else:
                require(name in {"history","capture_quotes","features_R3","features_R4"},"foreign first-source artifact")
                origins=db.execute(ORIGINS,(h,)).fetchall()
                matches=[row for row in origins if meta[3]==f"NBA live run {row[0]}: {row[1]}" and
                    a.timestamp(row[2])<=a.timestamp(candidate["inserted"])]
                require(bool(matches) and registered<=a.timestamp(candidate["inserted"]),"untraceable/later reused source")
                traces[name]=dict(status="TRACED_REUSED_INPUT",registered_utc=meta[2],provenance=meta[3],origins=[dict(run_id=r[0],stage_path=r[1],created_utc=r[2]) for r in matches])
            require(registered<a.timestamp(candidate["tip"]),"source registered after tip")
        for label in ("R3","R4"):
            registered=a.timestamp(metadata["forecasts_"+label][2])
            require(registered==a.timestamp(candidate["registered_"+label]) and
                    a.timestamp(candidate["freeze_"+label])<=registered<=a.timestamp(metadata["seal_index"][2])
                    <=a.timestamp(candidate["inserted"])<a.timestamp(candidate["tip"]),"forecast/index registration")
    finally:
        db.close()
    require(origin.file_sha256(path)==expected,"snapshot changed during extraction")
    for name,raw in external_bytes.items():
        require(isinstance(raw,bytes) and hashlib.sha256(raw).hexdigest()==candidate["evidence"][name],"external source byte pin")
    for name,raw in original_copies.items():
        require(isinstance(raw,bytes) and raw==materialized[name],"original file/chunk mismatch")
    manifest=json.loads(materialized["manifest"],object_pairs_hook=b.unique_object)
    require(manifest["slate_date"]==candidate["slate_date"] and
            a.timestamp(manifest["started_utc"])==a.timestamp(candidate["started"]),"manifest slate/start")
    index=json.loads(materialized["seal_index"],object_pairs_hook=b.unique_object)
    require(isinstance(index.get("files"),list),"archive index schema")
    core=[name for name in stage if name!="seal_index"]
    for name in core:
        entry=one((e for e in index["files"] if e.get("path")==stage[name]),"missing/duplicate core seal entry")
        require(entry["sha256"]==candidate["evidence"][name] and type(entry["bytes"]) is int
            and entry["bytes"]==len(materialized[name]),"core seal hash/length")
    common=dict(context_sha256=b.digest(context),snapshot_sha256=expected,
        source_files={name:dict(sha256=candidate["evidence"][name],bytes=len(raw),chunks=metadata[name][1],registered_utc=metadata[name][2],provenance=metadata[name][3])
                      for name,raw in materialized.items()},
        recorded_provenance_trace=traces,manifest_run_label=manifest.get("run_id"),model_run_id=candidate["run_id"],
        external_archival_and_clock_authenticity="EXTERNAL_REQUIRED",
        wrapper_finish_as_independent_witness=False)
    proofs={kind:a.canonical(dict(common,category=kind,core_seal_entries=len(core),
        original_forecast_copies=2,original_index_copies=1,external_byte_sources=3)).encode()
        for kind in ("source_bytes","seal")}
    reports={}
    for kind,proof in proofs.items():
        report=dict(protocol=b.PROTOCOL,kind=kind,context_sha256=common["context_sha256"],
            artifacts={k:candidate["evidence"][k] for k in b.EVIDENCE},verifier_sha256=verifier_versions[kind],
            verification_evidence_sha256=hashlib.sha256(proof).hexdigest(),status="PASS",
            checks={k:True for k in b.CHECKS[kind]},
            witnesses={field:dict(value=candidate[field],artifact_sha256=candidate["evidence"][artifact],basis=basis)
                       for field,(artifact,basis) in b.WITNESSES[kind].items()})
        reports[kind]=a.canonical(report).encode()
    return dict(private_report_bytes=reports,private_proof_bytes=proofs,
        summary=dict(report_categories=2,model_artifacts=len(materialized),core_seal_entries=len(core),
            chunks_verified=sum(m[1] for m in metadata.values()),original_copy_matches=3,external_byte_pins=3,
            traced_reused_inputs=sum(v["status"]=="TRACED_REUSED_INPUT" for v in traces.values()),certified_untouched=0),
        limitation="Checks supplied original copies and recorded source metadata. Does not attest original archival existence, independent wall time, feature/history truth or original statistical fitting. Other categories and real certification remain separate.")
