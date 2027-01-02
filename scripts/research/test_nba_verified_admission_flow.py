"""Complete synthetic raw-source integration. No fictional audit bodies, outcomes or SQLite writes."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import hashlib,json
import nba_prospective_admission as a
import nba_prospective_evaluation as e
import nba_audit_report_binding as b
import nba_source_seal_reports as s
import nba_recorded_registration_report as r
import nba_pinned_receipt_projection as origin
import nba_provider_contract_report as provider
import nba_history_availability_report as h
import nba_verified_admission_flow as flow
from test_nba_feature_parity_report import fixture as feature_fixture,encode
from test_nba_provider_contract_report import fixture as provider_fixture

class Cursor:
    def __init__(self,rows):self.rows=rows
    def fetchall(self):return self.rows

class Fake:
    def __init__(self,cat):self.cat=deepcopy(cat);self.calls=[];self.closed=False
    def execute(self,sql,args=()):
        self.calls.append((sql,args))
        if self.cat.get("fail_on")==sql:raise RuntimeError("simulated disconnected source")
        if sql=="pragma query_only=on":return Cursor([])
        if sql==s.RUN:return Cursor(self.cat["run"] if args==(self.cat["run_id"],) else [])
        if sql==s.INPUTS:
            assert args==(self.cat["run_id"],);return Cursor(self.cat["inputs"])
        if sql in (s.META,s.CHUNKS,s.ORIGINS,r.ORIGINS):
            key={s.META:"source_meta",s.CHUNKS:"chunks",s.ORIGINS:"origins",r.ORIGINS:"origins"}[sql]
            return Cursor(self.cat[key].get(args[0],[]))
        if sql==origin.SQL:
            assert args==(self.cat["receipt"]["attempt_id"],"NBA")
            return Cursor([tuple(self.cat["receipt"][k] for k in origin.COLUMNS)])
        if sql==h.META:return Cursor(self.cat["score_meta"].get(args[0],[]))
        if sql==h.BODY:return Cursor(self.cat["score_body"].get(args[0],[]))
        if sql==h.OBS:return Cursor(self.cat["obs"].get(args,[]))
        if sql==h.CONFLICT:return Cursor([])
        raise AssertionError("SQL outside source-only allowlist")
    def close(self):self.closed=True

def fixture(path,references,unsupported=False,multi_attempt=False,low_games=False):
    c,blobs,rows,_,_,_=feature_fixture(references)
    _,pblobs,projection,_,_=provider_fixture()
    if low_games:rows=[row for row in rows if row['date']!='2026-12-02']
    score_meta={};score_body={};observations={}
    for i,row in enumerate(rows):
        gid=str(1000+i);day=row["date"];start=day+"T23:00:00Z"
        event=dict(id=gid,date=start,status=dict(type=dict(completed=True,state="post")),
            competitions=[dict(competitors=[dict(homeAway=side,team=dict(displayName=row[side]),score=row[side+"_score"]) for side in ("away","home")])])
        raw=a.canonical(dict(events=[event])).encode();retrieved="2026-12-29T09:00:00Z"
        cid=hashlib.sha256(raw+retrieved.encode()).hexdigest();ref=cid[:16]
        row["source"]="ESPN_SCOREBOARD:"+ref;row["original_game_id"]="ESPN-"+gid
        score_meta[ref+"%"]=[(cid,"https://site.api.espn.com/apis/site/v2/sports/basketball/nba/scoreboard?dates="+day.replace("-",""),day,retrieved,hashlib.sha256(raw).hexdigest(),len(raw))]
        score_body[cid]=[(raw,)]
        observations[(cid,gid)]=[(start,day,1,row["away"],row["home"],int(row["away_score"]),int(row["home_score"]))]
    if unsupported:rows[0]["source"]="BASE_UNVERIFIED"
    blobs["history"]=encode(rows,h.HEADERS)
    blobs.update(pblobs)
    if multi_attempt:
        quotes=list(__import__("csv").DictReader(__import__("io").StringIO(blobs["capture_quotes"].decode())))
        quotes[0]["source_attempt_id"]="different-attempt"
        blobs["capture_quotes"]=encode(quotes,provider.HEADERS)
    blobs["manifest"]=a.canonical(dict(run_id="distinct-manifest-label",slate_date=c["slate_date"],started_utc=c["started"],finished_utc=c["started"])).encode()
    stage={**s.FIXED,"history":"inputs/nba_history_through_"+c["history_last"]+".csv"}
    model_names=set(stage)-{"seal_index"}
    blobs["seal_index"]=a.canonical(dict(files=[dict(path=stage[k],sha256=hashlib.sha256(blobs[k]).hexdigest(),bytes=len(blobs[k])) for k in sorted(model_names)])).encode()
    c={k:deepcopy(v) for k,v in c.items() if k not in flow.RESERVED}
    # Provider origin belongs to its capture run,distinct from model scoring run.
    metadata=json.loads(blobs["receipt_metadata"])
    c["provider_attempt_id"]=metadata["attempt_id"];c["provider_run_id"]=metadata["run_id"]
    c["evidence"]={k:hashlib.sha256(blobs[k]).hexdigest() for k in flow.BLOBS}
    c["evidence"]["snapshot"]=origin.file_sha256(path)
    cat=dict(run_id=c["run_id"],run=[(c["input_cutoff"],c["inserted"])],inputs=[],source_meta={},chunks={},origins={},
        receipt=metadata,score_meta=score_meta,score_body=score_body,obs=observations)
    for name,p in stage.items():
        raw=blobs[name];sha=hashlib.sha256(raw).hexdigest()
        registered=c["registered_R3"] if name=="forecasts_R3" else c["registered_R4"] if name=="forecasts_R4" else "2026-12-29T15:30:00Z" if name=="seal_index" else "2026-12-29T14:30:00Z"
        cat["inputs"].append((p,sha));cat["source_meta"][sha]=[(len(raw),2,registered,f"NBA live run {c['run_id']}: {p}")]
        mid=len(raw)//2;cat["chunks"][sha]=[(0,raw[:mid]),(1,raw[mid:])]
        cat["origins"][sha]=[(c["run_id"],p,c["inserted"])]
    copies={k:blobs[k] for k in ("forecasts_R3","forecasts_R4","seal_index")}
    return c,blobs,copies,cat

def run_tests(references):
    passed=0
    with TemporaryDirectory(prefix="nba-checked-flow-") as temp:
        path=Path(temp)/"opaque-snapshot.bin";path.write_bytes(b"synthetic combined snapshot, not SQLite")
        c,blobs,copies,cat=fixture(path,references)
        expected=flow.versions()["expected_verifiers"];lock="2026-12-29T16:30:00Z";clock="d"*64
        def invoke(records=None,inputs=None,dbcat=cat,versions=expected,at=lock,clock_pin=clock,refs=references):
            records=[c] if records is None else records
            inputs={c["run_id"]:dict(blobs=blobs,original_copies=copies)} if inputs is None else inputs
            connections=[]
            def connect(*args,**kwargs):
                assert args[0].endswith("?mode=ro&immutable=1") and kwargs=={"uri":True}
                fake=Fake(dbcat);connections.append(fake);return fake
            try:
                with patch.object(s.sqlite3,"connect",side_effect=connect):
                    out=flow.verify_and_lock(records,path,inputs,refs,versions,at,clock_pin)
                return out,connections
            finally:assert all(db.closed for db in connections)
        def reject(**kwargs):
            try:invoke(**kwargs)
            except (ValueError,KeyError,TypeError,OverflowError):return True
            return False
        out,connections=invoke();check=next(iter(out["private_verifications"].values()))
        assert out["summary"]==dict(selected_identities=1,admitted=1,rejected=0,verification_failures=0,
            complete_generated_report_sets=1,original_exact_duplicates=0,outside_window=0,locked_receipts=1,outcomes_read=0,certified_untouched=0);passed+=1
        assert len(connections)==5 and sum(sql==s.CHUNKS for db in connections for sql,args in db.calls)==8;passed+=1
        candidate=out["private_admitted_candidates"][0]
        assert candidate["segments"]["games_home"]==11 and candidate["segments"]["games_away"]==10
        assert e.segments(candidate)==("BOTH_BELOW_20","UNEQUAL_B2B");passed+=1
        assert set(check["private_report_bytes"])==set(check["private_proof_bytes"])==set(a.AUDITS)
        ctxs={json.loads(blob)["context_sha256"] for blob in check["private_report_bytes"].values()}
        assert ctxs=={candidate["report_binding"]["context_sha256"]};passed+=1
        for kind,blob in check["private_report_bytes"].items():
            report=json.loads(blob)
            assert report["verification_evidence_sha256"]==hashlib.sha256(check["private_proof_bytes"][kind]).hexdigest()
            assert report["verifier_sha256"]==expected[kind]
            placeholder=b.digest(dict(unverified_context_placeholder=kind,protocol=flow.PROTOCOL))
            assert candidate["audits"][kind]["report_sha256"]!=placeholder
        assert check["summary"]["placeholders_returned"]==0;passed+=1
        assert json.loads(check["private_proof_bytes"]["provider_contracts"])["snapshot_receipt_origin"]["protocol"]=="NBA_PINNED_RECEIPT_PROJECTION_V1"
        assert json.loads(check["private_proof_bytes"]["history_availability"])["rows"]==21
        assert json.loads(check["private_proof_bytes"]["feature_parity"])["team_counts_proof_sha256"]==candidate["normalization"]["team_counts"]["audit_sha256"];passed+=1
        pending=e.evaluate(out["private_bundle"],out["private_admitted_candidates"],[],out["private_receipts"],lock)
        assert pending["summary"]["graded_games"]==0 and pending["summary"]["join_statuses"]=={"PENDING_FINAL":1} and pending["metrics"] is None;passed+=1
        before=deepcopy((c,blobs,copies,cat,references));invoke();assert (c,blobs,copies,cat,references)==before;passed+=1
        merged=flow.append_locked(out,out)
        assert merged["summary"]["locked_decisions"]==1 and merged["summary"]["selection_conflicts"]==0 and merged["private_receipts"]==out["private_receipts"];passed+=1
        later_lock,_=invoke(at="2026-12-29T17:00:00Z")
        assert flow.append_locked(out,later_lock)["private_receipts"]==out["private_receipts"];passed+=1
        reverse=deepcopy(cat);reverse["inputs"].reverse()
        assert invoke(dbcat=reverse)[0]==out;passed+=1
        dup,_=invoke(records=[c,deepcopy(c)])
        assert dup["summary"]["admitted"]==1 and dup["summary"]["original_exact_duplicates"]==1 and dup["summary"]["complete_generated_report_sets"]==1;passed+=1
        # A failed earliest capture is locked rejected; the later payload is never accessed.
        later=deepcopy(c);later["run_id"]="later-run";later["input_cutoff"]="2026-12-29T10:30:00Z"
        bad_copies=deepcopy(copies);bad_copies.pop("forecasts_R3")
        class NeverAccess(dict):
            def __getitem__(self,key):
                if key=="later-run":raise AssertionError("later replacement attempted")
                return super().__getitem__(key)
        inputs=NeverAccess({c["run_id"]:dict(blobs=blobs,original_copies=bad_copies),"later-run":None})
        failed,_=invoke(records=[later,c],inputs=inputs)
        decision=failed["private_bundle"]["private_decisions"][0]
        assert decision["status"]=="REJECTED" and decision["source_run"]==c["run_id"] and "SOURCE_VERIFICATION_FAILED" in decision["reasons"]
        assert failed["summary"]["verification_failures"]==1 and failed["summary"]["complete_generated_report_sets"]==0;passed+=1
        retained=flow.append_locked(failed,out)
        assert retained["summary"]["admitted"]==0 and retained["summary"]["selection_conflicts"]==1 and retained["private_receipts"]==failed["private_receipts"];passed+=1
        ambiguous=deepcopy(c);ambiguous["input_cutoff"]="2026-12-29T10:30:00Z"
        amb,dbs=invoke(records=[ambiguous,c])
        assert amb["summary"]["admitted"]==0 and "AMBIGUOUS_FIRST_CAPTURE" in amb["private_bundle"]["private_decisions"][0]["reasons"] and not dbs;passed+=1
        foreign=deepcopy(c);foreign["home"]="Other Home";foreign["run_id"]="foreign-run"
        collision,_=invoke(records=[c,foreign])
        assert collision["summary"]["admitted"]==0 and all("PHYSICAL_ID_COLLISION" in d["reasons"] for d in collision["private_bundle"]["private_decisions"]);passed+=1
        outside=deepcopy(c);outside["slate_date"]="2026-12-28"
        excluded,_=invoke(records=[outside,c])
        assert excluded["summary"]["admitted"]==1 and excluded["summary"]["outside_window"]==1;passed+=1
        invalid,_=invoke(records=[c,{"away":"missing"},None])
        assert invalid["private_bundle"]["summary"]["original_invalid_identity_records"]==2;passed+=1
        empty,dbs=invoke(records=[])
        assert empty["summary"]["selected_identities"]==0 and not dbs;passed+=1
        for name in ("manifest","features_R3","forecasts_R4","capture_quotes","provider","receipt_metadata"):
            altered=deepcopy(blobs);altered[name]+=b" "
            inputs={c["run_id"]:dict(blobs=altered,original_copies=copies)}
            bad,_=invoke(inputs=inputs)
            assert bad["summary"]["admitted"]==0 and bad["summary"]["verification_failures"]==1,name;passed+=1
        # Re-pinned synthetic history with unsupported provenance still cannot receive PASS.
        rr=list(__import__("csv").DictReader(__import__("io").StringIO(blobs["history"].decode())))
        rr[0]["source"]="BASE_UNVERIFIED";altered=deepcopy(blobs);altered["history"]=encode(rr,h.HEADERS)
        cc=deepcopy(c);cc["evidence"]["history"]=hashlib.sha256(altered["history"]).hexdigest()
        # Deliberately leave snapshot input pin unchanged too; either substantive source gate must fail.
        bad,_=invoke(records=[cc],inputs={c["run_id"]:dict(blobs=altered,original_copies=copies)})
        assert bad["summary"]["admitted"]==0;passed+=1
        # Fully pinned unsupported provenance is a technical block, not a permanent rejection.
        cb,bb,cp,dc=fixture(path,references,unsupported=True)
        try:invoke(records=[cb],inputs={cb["run_id"]:dict(blobs=bb,original_copies=cp)},dbcat=dc)
        except flow.VerificationBlocked:passed+=1
        else:raise AssertionError("unsupported scope became eligibility decision")
        try:invoke(inputs={})
        except flow.VerificationBlocked:passed+=1
        else:raise AssertionError("unavailable payload became eligibility decision")
        with patch.object(flow.Path,"is_file",return_value=False):
            try:invoke()
            except flow.VerificationBlocked:passed+=1
            else:raise AssertionError("unavailable snapshot became eligibility decision")
        for option in ("multi_attempt","low_games"):
            cb,bb,cp,dc=fixture(path,references,**{option:True})
            try:invoke(records=[cb],inputs={cb["run_id"]:dict(blobs=bb,original_copies=cp)},dbcat=dc)
            except flow.VerificationBlocked:passed+=1
            else:raise AssertionError("unsupported boundary became locked rejection: "+option)
        for field,value in (("audits",{}),("normalization",{}),("report_binding",{}),("locked_at",lock),("predictions",{}),("outcome","WIN"),("metadata",{"accounts":{"balance":1}})):
            cc=deepcopy(c);cc[field]=value
            assert reject(records=[cc]),field;passed+=1
        versions=deepcopy(expected);versions["seal"]="e"*64
        assert reject(versions=versions);passed+=1
        for name in references:
            refs=deepcopy(references);refs[name]+=b" "
            assert reject(refs=refs),name;passed+=1
        assert reject(at="2026-12-29T15:59:59Z");passed+=1
        assert reject(clock_pin="invalid");passed+=1
        tampered=deepcopy(out["private_bundle"]);tampered["private_decisions"][0]["status"]="REJECTED"
        try:e.lock_index(tampered,out["private_receipts"],a.timestamp(lock))
        except ValueError:passed+=1
        else:raise AssertionError("altered decision hash accepted")
        # Runtime/source interruption propagates; it must not become a source-based rejection/lock.
        dbcat=deepcopy(cat);dbcat["fail_on"]=s.RUN
        try:invoke(dbcat=dbcat)
        except RuntimeError:passed+=1
        else:raise AssertionError("runtime interruption converted to lock")
    return dict(check_groups_passed=passed,fictional_target_games=1,synthetic_prior_history_rows=21,
        generated_audit_reports=6,checked_private_proofs=6,shared_contexts=1,placeholder_reports_returned=0,
        fixture_report_bodies=0,source_artifacts_reconstructed=8,snapshot_connections=5,
        synthetic_locked_admitted=1,synthetic_pending_finals=1,synthetic_graded_games=0,
        real_reports=0,real_admissions=0,target_game_results_read=0,certified_untouched_pairs=0,
        scope="ESPN_ONLY_HISTORY_AND_TEN_PLUS_FEATURES",code_versions="EXECUTING_SOURCE_MANIFEST")
