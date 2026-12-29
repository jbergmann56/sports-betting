"""Synthetic source catalog tests; mocked connections only, no SQLite fixture creation."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import hashlib,json
import nba_prospective_admission as a
import nba_audit_report_binding as binding
import nba_provider_contract_report as provider
import nba_source_seal_reports as s
from test_nba_provider_contract_report import fixture as provider_fixture
from test_nba_prospective_normalization import fixture as normalize_fixture

class Cursor:
    def __init__(self,rows):self.rows=rows
    def fetchall(self):return self.rows
class Fake:
    def __init__(self,catalog,mutate=None):self.catalog=catalog;self.calls=[];self.closed=False;self.mutate=mutate
    def execute(self,sql,args=()):
        self.calls.append((sql,args))
        if sql=="pragma query_only=on":return Cursor([])
        if self.catalog.get("fail_on")==sql:raise RuntimeError("simulated source read error")
        if self.mutate:self.mutate();self.mutate=None
        require=lambda ok:None if ok else (_ for _ in ()).throw(AssertionError("unexpected query"))
        if sql==s.RUN:
            require(args==(self.catalog["run_id"],));return Cursor(self.catalog["run"])
        if sql==s.INPUTS:
            require(args==(self.catalog["run_id"],));return Cursor(self.catalog["inputs"])
        if sql in (s.META,s.CHUNKS,s.ORIGINS):
            return Cursor(self.catalog[{s.META:"meta",s.CHUNKS:"chunks",s.ORIGINS:"origins"}[sql]].get(args[0],[]))
        raise AssertionError("non-whitelisted SQL")
    def close(self):self.closed=True

def fixture(path):
    c,provider_blobs,projection,versions,old_reports=provider_fixture()
    _,normalized_blobs=normalize_fixture()
    raw={**normalized_blobs,"capture_quotes":provider_blobs["capture_quotes"],
        "history":b"date,game_key\n2026-12-28,synthetic-prior\n",
        "manifest":a.canonical(dict(run_id="distinct-manifest-label",slate_date=c["slate_date"],started_utc=c["started"],finished_utc=c["started"])).encode()}
    stage={**s.FIXED,"history":"inputs/nba_history_through_2026-12-28.csv"}
    raw["seal_index"]=a.canonical(dict(files=[dict(path=stage[k],sha256=hashlib.sha256(v).hexdigest(),bytes=len(v)) for k,v in raw.items()])).encode()
    external=dict(provider=provider_blobs["provider"],receipt_metadata=provider_blobs["receipt_metadata"],
        registration_evidence=b"synthetic registration extraction evidence")
    for k,v in {**raw,**external}.items():c["evidence"][k]=hashlib.sha256(v).hexdigest()
    c["evidence"]["snapshot"]=s.origin.file_sha256(path)
    catalog=dict(run_id=c["run_id"],run=[(c["input_cutoff"],c["inserted"])],inputs=[],meta={},chunks={},origins={})
    for name,blob in raw.items():
        h=c["evidence"][name];p=stage[name];registered=c["registered_R3"] if name=="forecasts_R3" else c["registered_R4"] if name=="forecasts_R4" else "2026-12-29T15:30:00Z" if name=="seal_index" else "2026-12-29T14:30:00Z"
        catalog["inputs"].append((p,h));catalog["meta"][h]=[(len(blob),2,registered,f"NBA live run {c['run_id']}: {p}")]
        mid=len(blob)//2;catalog["chunks"][h]=[(0,blob[:mid]),(1,blob[mid:])]
        catalog["origins"][h]=[(c["run_id"],p,c["inserted"])]
    return c,catalog,{k:raw[k] for k in ("forecasts_R3","forecasts_R4","seal_index")},external,{k:versions[k] for k in ("source_bytes","seal")},raw,stage,old_reports,versions,provider_blobs,projection

def run_tests():
    passed=0
    with TemporaryDirectory(prefix="nba-source-seal-") as temp:
        path=Path(temp)/"opaque-snapshot.bin";path.write_bytes(b"synthetic source snapshot, not SQLite")
        c,cat,copies,external,versions,raw,stage,old_reports,all_versions,pblobs,projection=fixture(path)
        def invoke(cc=c,dbcat=cat,originals=copies,ext=external,vv=versions,mutate=None):
            fake=Fake(deepcopy(dbcat),mutate)
            with patch.object(s.sqlite3,"connect",return_value=fake) as connect:
                result=s.produce(cc,path,originals,ext,vv)
                assert connect.call_args.kwargs=={"uri":True} and connect.call_args.args[0].endswith("?mode=ro&immutable=1")
            assert fake.closed and fake.calls[0]==("pragma query_only=on",())
            return result
        def reject(**kwargs):
            try:invoke(**kwargs)
            except (ValueError,KeyError,TypeError):return True
            return False
        out=invoke();assert out["summary"]==dict(report_categories=2,model_artifacts=8,core_seal_entries=7,chunks_verified=16,original_copy_matches=3,external_byte_pins=3,traced_reused_inputs=0,certified_untouched=0);passed+=1
        for kind in ("source_bytes","seal"):
            report=json.loads(out["private_report_bytes"][kind]);proof=out["private_proof_bytes"][kind]
            assert report["verification_evidence_sha256"]==hashlib.sha256(proof).hexdigest() and all(report["checks"].values())
            assert json.loads(proof)["wrapper_finish_as_independent_witness"] is False
            assert json.loads(proof)["manifest_run_label"]!=json.loads(proof)["model_run_id"]
        passed+=1
        before=deepcopy((c,cat,copies,external,versions));invoke()
        assert (c,cat,copies,external,versions)==before;passed+=1
        reordered=deepcopy(cat);reordered["inputs"].reverse()
        assert invoke(dbcat=reordered)==out;passed+=1
        # One reused feature requires origin mapping and both earlier timestamps.
        h=c["evidence"]["features_R3"];reused=deepcopy(cat)
        m=list(reused["meta"][h][0]);m[3]="NBA live run origin-run: old/features.csv";reused["meta"][h]=[tuple(m)]
        reused["origins"][h]=[("origin-run","old/features.csv","2026-12-29T14:00:00Z")]
        assert invoke(dbcat=reused)["summary"]["traced_reused_inputs"]==1;passed+=1
        for field,value in (("input_cutoff","2026-12-29T09:00:00Z"),("inserted","2026-12-29T16:30:00Z"),("snapshot","d"*64)):
            cc=deepcopy(c)
            if field=="snapshot":cc["evidence"][field]=value
            else:cc[field]=value
            assert reject(cc=cc);passed+=1
        for what in ("missing_run","duplicate_run","missing_input","duplicate_path","two_histories","wrong_input_pin"):
            dbcat=deepcopy(cat)
            if what=="missing_run":dbcat["run"]=[]
            if what=="duplicate_run":dbcat["run"]*=2
            if what=="missing_input":dbcat["inputs"]=dbcat["inputs"][1:]
            if what=="duplicate_path":dbcat["inputs"].append(dbcat["inputs"][0])
            if what=="two_histories":dbcat["inputs"].append(("inputs/nba_history_through_other.csv","a"*64))
            if what=="wrong_input_pin":dbcat["inputs"][0]=(dbcat["inputs"][0][0],"a"*64)
            assert reject(dbcat=dbcat),what;passed+=1
        for mode in ("missing_meta","duplicate_meta","byte_count","chunk_count","count_zero","boolean_count","missing_chunk","gap","duplicate_chunk","order","data","bad_type"):
            dbcat=deepcopy(cat);h=c["evidence"]["manifest"]
            if mode=="missing_meta":dbcat["meta"][h]=[]
            elif mode=="duplicate_meta":dbcat["meta"][h]*=2
            elif mode in ("byte_count","chunk_count","count_zero","boolean_count"):
                m=list(dbcat["meta"][h][0]);idx=0 if mode=="byte_count" else 1;m[idx]=1 if mode in ("byte_count","chunk_count") else 0 if mode=="count_zero" else True;dbcat["meta"][h]=[tuple(m)]
            elif mode=="missing_chunk":dbcat["chunks"][h].pop()
            elif mode=="gap":dbcat["chunks"][h][1]=(2,dbcat["chunks"][h][1][1])
            elif mode=="duplicate_chunk":dbcat["chunks"][h][1]=(0,dbcat["chunks"][h][1][1])
            elif mode=="order":dbcat["chunks"][h].reverse()
            elif mode=="data":dbcat["chunks"][h][0]=(0,b"changed")
            else:dbcat["chunks"][h][0]=(0,"not bytes")
            assert reject(dbcat=dbcat),mode;passed+=1
        for name in copies:
            altered=deepcopy(copies);altered[name]+=b"changed";assert reject(originals=altered);passed+=1
        for name in external:
            altered=deepcopy(external);altered[name]+=b"changed";assert reject(ext=altered);passed+=1
        for name in ("forecasts_R3","forecasts_R4","seal_index","manifest"):
            dbcat=deepcopy(cat);h=c["evidence"][name];m=list(dbcat["meta"][h][0]);m[3]="NBA live run foreign-run: foreign";dbcat["meta"][h]=[tuple(m)]
            assert reject(dbcat=dbcat);passed+=1
        for mode in ("no_origin","late_origin","late_registration"):
            dbcat=deepcopy(reused);h=c["evidence"]["features_R3"]
            if mode=="no_origin":dbcat["origins"][h]=[]
            elif mode=="late_origin":dbcat["origins"][h]=[("origin-run","old/features.csv","2026-12-29T17:00:00Z")]
            else:m=list(dbcat["meta"][h][0]);m[2]="2026-12-29T17:00:00Z";dbcat["meta"][h]=[tuple(m)]
            assert reject(dbcat=dbcat);passed+=1
        for name,time in (("forecasts_R3","2026-12-29T14:59:00Z"),("seal_index","2026-12-29T14:59:00Z"),("manifest",c["tip"])):
            dbcat=deepcopy(cat);h=c["evidence"][name];m=list(dbcat["meta"][h][0]);m[2]=time;dbcat["meta"][h]=[tuple(m)]
            assert reject(dbcat=dbcat);passed+=1
        # Pin internally changed manifest/index bytes so semantic guards, not hash mismatch, are exercised.
        def changed_source(name,body):
            cc=deepcopy(c);dbcat=deepcopy(cat);originals=deepcopy(copies);new=a.canonical(body).encode();old=cc["evidence"][name];h=hashlib.sha256(new).hexdigest();cc["evidence"][name]=h
            dbcat["inputs"]=[(p,h if v==old else v) for p,v in dbcat["inputs"]]
            m=list(dbcat["meta"].pop(old)[0]);m[0]=len(new);dbcat["meta"][h]=[tuple(m)]
            dbcat["chunks"].pop(old);mid=len(new)//2;dbcat["chunks"][h]=[(0,new[:mid]),(1,new[mid:])]
            if name in originals:originals[name]=new
            return cc,dbcat,originals
        for mode in ("missing","duplicate","bad_hash","bad_bytes"):
            index=json.loads(raw["seal_index"])
            if mode=="missing":index["files"].pop()
            elif mode=="duplicate":index["files"].append(deepcopy(index["files"][0]))
            elif mode=="bad_hash":index["files"][0]["sha256"]="d"*64
            else:index["files"][0]["bytes"]+=1
            cc,dbcat,originals=changed_source("seal_index",index)
            assert reject(cc=cc,dbcat=dbcat,originals=originals);passed+=1
        for field,value in (("slate_date","2026-12-30"),("started_utc","2026-12-29T13:00:00Z")):
            manifest=json.loads(raw["manifest"]);manifest[field]=value
            cc,dbcat,originals=changed_source("manifest",manifest)
            try:invoke(cc=cc,dbcat=dbcat,originals=originals)
            except ValueError as error:
                assert str(error)=="manifest slate/start";passed+=1
            else:raise AssertionError("manifest mismatch accepted")
        dbcat=deepcopy(cat);dbcat["fail_on"]=s.CHUNKS;fake=Fake(dbcat)
        with patch.object(s.sqlite3,"connect",return_value=fake):
            try:s.produce(c,path,copies,external,versions)
            except RuntimeError:pass
            else:raise AssertionError("read error suppressed")
        assert fake.closed;passed+=1
        extra=json.loads(raw["seal_index"]);extra["files"].append(dict(path="not-inspected",sha256="d"*64,bytes=1))
        cc,dbcat,originals=changed_source("seal_index",extra)
        assert invoke(cc=cc,dbcat=dbcat,originals=originals)["summary"]["core_seal_entries"]==7;passed+=1
        cc=deepcopy(c);cc["outcome"]="WIN"
        assert reject(cc=cc);passed+=1
        try:invoke(mutate=lambda:path.write_bytes(b"changed opaque snapshot"))
        except ValueError:passed+=1
        else:raise AssertionError("snapshot mutation accepted")
        path.write_bytes(b"synthetic source snapshot, not SQLite")
        # Two newly produced bodies bind alongside four explicitly fictional categories.
        reports={}
        ctx=binding.digest(binding.context(c))
        for kind,data in old_reports.items():
            report=json.loads(data);report["context_sha256"]=ctx;report["artifacts"]={k:c["evidence"][k] for k in binding.EVIDENCE}
            report["witnesses"]={f:dict(value=c[f],artifact_sha256=c["evidence"][artifact],basis=basis) for f,(artifact,basis) in binding.WITNESSES[kind].items()}
            reports[kind]=a.canonical(report).encode()
        reports.update(out["private_report_bytes"]);cc=deepcopy(c)
        for kind,data in reports.items():cc["audits"][kind]["report_sha256"]=hashlib.sha256(data).hexdigest()
        assert binding.bind(cc,reports,all_versions)["summary"]["reports_bound"]==6;passed+=1
    return dict(check_groups_passed=passed,synthetic_games=1,new_report_categories=2,model_artifacts=8,
        core_seal_entries=7,chunks_verified=16,original_copy_matches=3,other_reports_in_integration="FOUR_FICTIONAL",
        sqlite_fixtures_created=0,real_reports=0,real_games=0,target_game_results_read=0,certified_untouched_pairs=0)
