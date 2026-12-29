"""Synthetic first-registration controls. Opaque snapshot files, mocked reads, no SQLite writes."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import hashlib,json
import nba_prospective_admission as a
import nba_audit_report_binding as b
import nba_source_seal_reports as s
import nba_recorded_registration_report as r
from test_nba_source_seal_reports import fixture,Fake,Cursor

class RegistrationFake(Fake):
    def execute(self,sql,args=()):
        if sql==s.RUN and args!=(self.catalog["run_id"],):
            self.calls.append((sql,args));return Cursor([])
        if sql==r.ORIGINS:
            self.calls.append((sql,args))
            if self.catalog.get("fail_on")==sql:raise RuntimeError("simulated registration read error")
            if self.mutate:self.mutate();self.mutate=None
            return Cursor(self.catalog["origins"].get(args[0],[]))
        return super().execute(sql,args)

def run_tests():
    passed=0
    with TemporaryDirectory(prefix="nba-registration-") as temp:
        path=Path(temp)/"opaque-snapshot.bin";path.write_bytes(b"synthetic registration snapshot, not SQLite")
        c,cat,copies,ext,v,raw,stage,old_reports,versions,pblobs,projection=fixture(path)
        versions={**v,"first_registration":versions["first_registration"]}
        def extract(dbcat=cat,expected=None,rid=None,mutate=None):
            fake=RegistrationFake(deepcopy(dbcat),mutate)
            try:
                with patch.object(r.sqlite3,"connect",return_value=fake) as connect:
                    data=r.extract(path,expected or c["evidence"]["snapshot"],rid or c["run_id"])
                    assert connect.call_args.kwargs=={"uri":True}
                    assert connect.call_args.args[0].endswith("?mode=ro&immutable=1")
                assert fake.calls[0]==("pragma query_only=on",())
                assert all(sql!="SELECT chunk_no,data FROM md_source_file_chunks WHERE sha256=? ORDER BY chunk_no" for sql,args in fake.calls)
                return data,fake
            finally:
                if fake.calls:assert fake.closed
        evidence,extract_fake=extract()
        def invoke(cc=c,dbcat=cat,originals=copies,external=ext,vv=versions,repin=True):
            cc=deepcopy(cc);external=deepcopy(external)
            if repin:
                evidence,_=extract(dbcat)
                external["registration_evidence"]=evidence
                cc["evidence"]["registration_evidence"]=hashlib.sha256(evidence).hexdigest()
            fake1=RegistrationFake(deepcopy(dbcat));fake2=RegistrationFake(deepcopy(dbcat))
            with patch.object(r.sqlite3,"connect",side_effect=[fake1,fake2]) as connect:
                out=r.produce(cc,path,originals,external,vv)
                assert connect.call_count==2
            assert fake1.closed and fake2.closed
            return out,cc,external
        def reject(**kwargs):
            try:invoke(**kwargs)
            except (ValueError,TypeError,KeyError,OverflowError):return True
            return False
        out,cc,external=invoke()
        assert out["summary"]==dict(report_categories=1,registration_records=8,traced_reused_inputs=0,
            source_and_seal_reports_reexecuted=2,real_certification_performed=False,certified_untouched=0);passed+=1
        proof=json.loads(out["private_proof_bytes"]);report=json.loads(out["private_report_bytes"])
        assert report["verification_evidence_sha256"]==hashlib.sha256(out["private_proof_bytes"]).hexdigest()
        assert proof["independent_archival_and_clock_authenticity"]=="EXTERNAL_REQUIRED"
        assert proof["wrapper_finish_as_independent_witness"] is False
        assert len(proof["checked_source_proof_sha256"])==2;passed+=1
        before=deepcopy((c,cat,copies,ext,versions));invoke()
        assert (c,cat,copies,ext,versions)==before;passed+=1
        reverse=deepcopy(cat);reverse["inputs"].reverse()
        for values in reverse["origins"].values():values.reverse()
        assert invoke(dbcat=reverse)[0]==out;passed+=1
        assert len(json.loads(evidence)["source_records"])==8 and extract_fake.closed;passed+=1
        # Later reuse is omitted from this selected run's origin projection.
        later=deepcopy(cat);h=c["evidence"]["features_R3"]
        later["origins"][h].append(("future-run","features_r3.csv","2026-12-30T15:00:00Z"))
        assert extract(later)[0]==evidence;passed+=1
        # Provenance reuse may use another path; its registration must precede that origin.
        reused=deepcopy(cat);m=list(reused["meta"][h][0]);m[3]="NBA live run origin-run: earlier/features.csv";reused["meta"][h]=[tuple(m)]
        reused["origins"][h].append(("origin-run","earlier/features.csv","2026-12-29T14:45:00Z"))
        assert invoke(dbcat=reused)[0]["summary"]["traced_reused_inputs"]==1;passed+=1
        for mode in ("missing","duplicate","wrong_path","wrong_run","wrong_insertion","naive","bad_type"):
            db=deepcopy(cat);h=c["evidence"]["features_R3"];row=db["origins"][h][0]
            if mode=="missing":db["origins"][h]=[]
            elif mode=="duplicate":db["origins"][h]*=2
            elif mode=="wrong_path":db["origins"][h]=[(row[0],"foreign",row[2])]
            elif mode=="wrong_run":db["origins"][h]=[("foreign",row[1],row[2])]
            elif mode=="wrong_insertion":db["origins"][h]=[(row[0],row[1],"2026-12-29T15:00:00Z")]
            elif mode=="naive":db["origins"][h]=[(row[0],row[1],"2026-12-29T14:00:00")]
            else:db["origins"][h]=[(row[0],row[1],None)]
            assert reject(dbcat=db),mode;passed+=1
        for mode in ("no_provenance_match","registration_after_origin","late_origin"):
            db=deepcopy(reused);h=c["evidence"]["features_R3"]
            if mode=="no_provenance_match":db["origins"][h]=db["origins"][h][:1]
            elif mode=="registration_after_origin":db["origins"][h][-1]=("origin-run","earlier/features.csv","2026-12-29T14:00:00Z")
            else:db["origins"][h][-1]=("origin-run","earlier/features.csv","2026-12-29T17:00:00Z")
            assert reject(dbcat=db),mode;passed+=1
        for name in ("forecasts_R3","forecasts_R4","seal_index","manifest"):
            db=deepcopy(cat);h=c["evidence"][name];m=list(db["meta"][h][0]);m[3]="NBA live run foreign: elsewhere";db["meta"][h]=[tuple(m)]
            db["origins"][h].append(("foreign","elsewhere","2026-12-29T15:30:00Z"))
            assert reject(dbcat=db),name;passed+=1
        for mode in ("source_after_index","index_after_insertion","forecast_registration_mismatch","forecast_before_freeze","source_naive","empty_provenance"):
            db=deepcopy(cat);name="features_R3" if mode in ("source_after_index","source_naive","empty_provenance") else "seal_index" if mode=="index_after_insertion" else "forecasts_R3"
            h=c["evidence"][name];m=list(db["meta"][h][0])
            if mode=="source_after_index":m[2]="2026-12-29T15:45:00Z"
            elif mode=="index_after_insertion":m[2]="2026-12-29T17:00:00Z"
            elif mode=="forecast_registration_mismatch":m[2]="2026-12-29T15:01:00Z"
            elif mode=="forecast_before_freeze":m[2]="2026-12-29T13:00:00Z"
            elif mode=="source_naive":m[2]="2026-12-29T14:00:00"
            else:m[3]=""
            db["meta"][h]=[tuple(m)]
            assert reject(dbcat=db),mode;passed+=1
        for mode in ("no_run","duplicate_run","reversed_clocks","missing_input","duplicate_input","foreign_pin","two_history","missing_metadata"):
            db=deepcopy(cat)
            if mode=="no_run":db["run"]=[]
            elif mode=="duplicate_run":db["run"]*=2
            elif mode=="reversed_clocks":db["run"]=[("2026-12-30T15:00:00Z",c["inserted"])]
            elif mode=="missing_input":db["inputs"].pop()
            elif mode=="duplicate_input":db["inputs"].append(db["inputs"][0])
            elif mode=="foreign_pin":db["inputs"][0]=(db["inputs"][0][0],"invalid")
            elif mode=="two_history":db["inputs"].append(("inputs/nba_history_through_other.csv","d"*64))
            else:db["meta"][c["evidence"]["manifest"]]=[]
            assert reject(dbcat=db),mode;passed+=1
        for field,value in (("snapshot","d"*64),("run_id","foreign"),("input_cutoff","2026-12-29T09:00:00Z"),("inserted","2026-12-29T16:30:00Z"),("registration_evidence","d"*64)):
            changed=deepcopy(cc)
            if field in ("snapshot","registration_evidence"):changed["evidence"][field]=value
            else:changed[field]=value
            assert reject(cc=changed,external=external,repin=False),field;passed+=1
        for blob in (b"PASS",external["registration_evidence"]+b" ",b'{"status":"PASS","outcome":"WIN"}'):
            changed=deepcopy(cc);altered=deepcopy(external);altered["registration_evidence"]=blob
            changed["evidence"]["registration_evidence"]=hashlib.sha256(blob).hexdigest()
            assert reject(cc=changed,external=altered,repin=False);passed+=1
        for name in copies:
            altered=deepcopy(copies);altered[name]+=b"altered"
            assert reject(originals=altered),name;passed+=1
        db=deepcopy(cat);h=c["evidence"]["forecasts_R4"];db["chunks"][h][0]=(0,b"altered")
        assert reject(dbcat=db);passed+=1
        changed=deepcopy(c);changed["result"]="WIN";assert reject(cc=changed);passed+=1
        vv=deepcopy(versions);vv["first_registration"]="invalid";assert reject(vv=vv);passed+=1
        for sql in (s.RUN,r.ORIGINS):
            db=deepcopy(cat);db["fail_on"]=sql
            try:extract(db)
            except RuntimeError:passed+=1
            else:raise AssertionError("read failure hidden")
        try:extract(mutate=lambda:path.write_bytes(b"mutated snapshot"))
        except ValueError:passed+=1
        else:raise AssertionError("snapshot mutation accepted")
        path.write_bytes(b"synthetic registration snapshot, not SQLite")
        # Required binder accepts the generated registration report, other five reports fictional.
        reports={};ctx=b.digest(b.context(cc))
        for kind,data in old_reports.items():
            item=json.loads(data);item["context_sha256"]=ctx;item["artifacts"]={k:cc["evidence"][k] for k in b.EVIDENCE}
            item["witnesses"]={f:dict(value=cc[f],artifact_sha256=cc["evidence"][artifact],basis=basis) for f,(artifact,basis) in b.WITNESSES[kind].items()}
            reports[kind]=a.canonical(item).encode()
        reports["first_registration"]=out["private_report_bytes"]
        candidate=deepcopy(cc)
        for kind,data in reports.items():candidate["audits"][kind]["report_sha256"]=hashlib.sha256(data).hexdigest()
        all_versions={k:json.loads(data)["verifier_sha256"] for k,data in reports.items()}
        assert b.bind(candidate,reports,all_versions)["summary"]["reports_bound"]==6;passed+=1
    return dict(check_groups_passed=passed,synthetic_games=1,new_report_categories=1,
        registration_records=8,source_and_seal_reports_executed=2,
        other_integration_reports="FIVE_FICTIONAL",sqlite_fixtures_created=0,
        real_reports=0,real_admissions=0,target_game_results_read=0,certified_untouched_pairs=0)
