"""Synthetic six-producer integration with all three history routes. No real admissions/results."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import hashlib,json,csv,io
import nba_verified_admission_flow as flow
import nba_mixed_history_availability as mixed
import nba_source_seal_reports as s
import nba_prospective_admission as a
import nba_prospective_evaluation as e
from test_nba_verified_admission_flow import fixture as original_fixture,Fake
from test_nba_history_availability_report import encode
from test_nba_mixed_reference_fixture import references as make_references

def replace_history(c,blobs,copies,cat,raw):
    blobs["history"]=raw
    stage={**s.FIXED,"history":"inputs/nba_history_through_"+c["history_last"]+".csv"}
    core=set(stage)-{"seal_index"}
    blobs["seal_index"]=a.canonical(dict(files=[dict(path=stage[k],sha256=hashlib.sha256(blobs[k]).hexdigest(),bytes=len(blobs[k])) for k in sorted(core)])).encode()
    for name in ("history","seal_index"):
        old=c["evidence"][name];blob=blobs[name];sha=hashlib.sha256(blob).hexdigest()
        oldmeta=cat["source_meta"][old][0];c["evidence"][name]=sha
        cat["inputs"]=[(p,sha if p==stage[name] else h) for p,h in cat["inputs"]]
        cat["source_meta"][sha]=[(len(blob),2,oldmeta[2],f"NBA live run {c['run_id']}: {stage[name]}")]
        mid=len(blob)//2;cat["chunks"][sha]=[(0,blob[:mid]),(1,blob[mid:])]
        cat["origins"][sha]=[(c["run_id"],stage[name],c["inserted"])]
    copies["seal_index"]=blobs["seal_index"]

def fixture(directory,references):
    path=Path(directory)/"opaque.bin";path.write_bytes(b"synthetic complete mixed snapshot, not SQLite")
    c,blobs,copies,cat=original_fixture(path,references)
    rows=list(csv.DictReader(io.StringIO(blobs["history"].decode())))
    rows[0].update(source="FROZEN_V27_MASTER",original_game_id="BASE-1",holdout_flag="True",market_model_eligible="True")
    rows[1].update(source="FROZEN_NOV11_SCRIPT_MANUAL_FINALS",original_game_id="EXTENSION-1")
    payload,policy=make_references(directory,rows,{rows[0]["game_key"]},{rows[1]["game_key"]})
    replace_history(c,blobs,copies,cat,encode(rows))
    return dict(candidate=c,snapshot=path,blobs=blobs,copies=copies,catalog=cat,sources=payload,policy=policy,rows=rows)

def invoke(f,references,expected=None,records=None,sources=None,catalog=None):
    with patch.object(mixed,"APPROVED_POLICY",deepcopy(f["policy"])):
        versions=flow.versions()["expected_verifiers"] if expected is None else expected
        records=[f["candidate"]] if records is None else records
        sources={f["candidate"]["run_id"]:dict(blobs=f["blobs"],original_copies=f["copies"],history_sources=f["sources"])} if sources is None else sources
        connections=[]
        def connect(*args,**kwargs):
            assert args[0].endswith("?mode=ro&immutable=1") and kwargs=={"uri":True}
            db=Fake(f["catalog"] if catalog is None else catalog);connections.append(db);return db
        try:
            with patch.object(s.sqlite3,"connect",side_effect=connect):
                out=flow.verify_and_lock(records,f["snapshot"],sources,references,versions,"2026-12-29T16:30:00Z","d"*64)
            return out,connections
        finally:assert all(db.closed for db in connections)

def run_tests(references):
    count=0;cases=set()
    with TemporaryDirectory() as directory:
        f=fixture(directory,references);out,connections=invoke(f,references)
        verified=next(iter(out["private_verifications"].values()))
        assert out["summary"]["admitted"]==1 and out["summary"]["complete_generated_report_sets"]==1
        assert verified["summary"]["reports_generated"]==verified["summary"]["proofs_checked"]==6
        assert verified["summary"]["placeholders_returned"]==0 and len(connections)==5
        proof=json.loads(verified["private_proof_bytes"]["history_availability"])
        assert proof["history_rows"]==21 and len(proof["checked_rows"])==21
        assert {row["route"] for row in proof["checked_rows"]}==set(mixed.partition.ROUTES)
        assert {json.loads(blob)["context_sha256"] for blob in verified["private_report_bytes"].values()}=={proof["context_sha256"]}
        assert mixed.CONTEXT_FIELD in verified["private_candidate"]
        count+=1;cases.update(["MC-02","MC-07","MC-21","MC-27"])
        before=deepcopy((f["candidate"],f["blobs"],f["copies"],f["catalog"],f["policy"]))
        assert invoke(f,references)[0]==out and (f["candidate"],f["blobs"],f["copies"],f["catalog"],f["policy"])==before
        count+=1
        with patch.object(mixed,"APPROVED_POLICY",f["policy"]):
            original_versions=flow.versions()["expected_verifiers"]
            assert len(flow.versions()["private_code_manifest"])==20
            for module in (mixed,mixed.partition,mixed.identity,mixed.base,mixed.extension):
                temporary=Path(directory)/"changed_module.py";temporary.write_bytes(b"changed synthetic verifier")
                with patch.object(module,"__file__",str(temporary)):
                    assert flow.versions()["expected_verifiers"]!=original_versions
                    try:invoke(f,references,expected=original_versions)
                    except ValueError as error:assert "verifier code versions" in str(error)
                    else:raise AssertionError("transitive helper change escaped version binding")
                count+=1
            count+=1;cases.add("MC-12")
        changed=deepcopy(f);changed["policy"]["selection"]["recorded_basis"]="CHANGED_SOURCE_POLICY"
        changed_out,_=invoke(changed,references)
        other=next(iter(changed_out["private_verifications"].values()))
        assert other["private_candidate"][mixed.CONTEXT_FIELD]!=verified["private_candidate"][mixed.CONTEXT_FIELD]
        assert other["private_candidate"]["report_binding"]["context_sha256"]!=verified["private_candidate"]["report_binding"]["context_sha256"]
        count+=1;cases.add("MC-11")
        c=deepcopy(f["candidate"]);c[mixed.CONTEXT_FIELD]="e"*64
        try:invoke(f,references,records=[c])
        except ValueError as error:assert "caller audit/normalized/locked" in str(error)
        else:raise AssertionError("caller policy marker accepted")
        count+=1;cases.add("MC-22")
        missing={f["candidate"]["run_id"]:dict(blobs=f["blobs"],original_copies=f["copies"],history_sources={})}
        try:invoke(f,references,sources=missing)
        except flow.VerificationBlocked:count+=1;cases.add("MC-23")
        else:raise AssertionError("missing references became a lock")
        missing_archive=deepcopy(f);missing_archive["sources"]["archive_path"]=Path(directory)/"absent.zip"
        try:invoke(missing_archive,references)
        except flow.VerificationBlocked:count+=1
        else:raise AssertionError("missing archive became a lock")
        # Raw source runtime failures propagate instead of producing eligibility decisions.
        cat=deepcopy(f["catalog"]);cat["fail_on"]=s.RUN
        try:invoke(f,references,catalog=cat)
        except RuntimeError:count+=1;cases.add("MC-24")
        else:raise AssertionError("runtime converted to a lock")
        # A genuine earliest-source mismatch is retained; append cannot turn its rejection into admission.
        failed=deepcopy(f);rows=deepcopy(failed["rows"]);rows[0]["home_score"]=str(int(rows[0]["home_score"])+1)
        replace_history(failed["candidate"],failed["blobs"],failed["copies"],failed["catalog"],encode(rows))
        rejected,_=invoke(failed,references)
        assert rejected["summary"]["verification_failures"]==1 and rejected["summary"]["admitted"]==0
        merged=flow.append_locked(rejected,out)
        assert merged["private_bundle"]["private_decisions"][0]["status"]=="REJECTED"
        assert merged["private_receipts"][0]==rejected["private_receipts"][0]
        count+=1;cases.add("MC-25")
        bad=deepcopy(f);bad["candidate"]["outcome"]="WIN"
        try:invoke(bad,references)
        except ValueError:count+=1;cases.add("MC-26")
        else:raise AssertionError("target outcome contamination accepted")
        # Full source objects remain byte-pinned after all synthetic runs.
        assert all(hashlib.sha256(blob).hexdigest()==f["candidate"]["evidence"][name] for name,blob in f["blobs"].items())
        count+=1;cases.add("MC-28")
    return dict(status="PASS",new_control_groups=count,matrix_cases_with_integration_evidence=sorted(cases),
        fictional_history_rows=21,checked_history_rows=21,history_source_routes=3,
        generated_reports=6,shared_contexts=1,snapshot_connections=5,fictional_admitted_pending=1,
        real_admissions=0,real_history_reports=0,graded_games=0,target_finals_read=0,certified_untouched=0)

