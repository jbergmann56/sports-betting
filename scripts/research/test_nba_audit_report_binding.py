"""Synthetic binding tests. No original source-verification claims or outcome access."""
from copy import deepcopy
import hashlib,json
import nba_prospective_admission as a
import nba_prospective_normalization as n
import nba_audit_report_binding as b
from test_nba_prospective_normalization import fixture as normalized_fixture

def encode(report):return a.canonical(report).encode()
def fixture():
    c,raw=normalized_fixture();c=n.normalize(c,raw)
    for name in ("seal_index","capture_quotes","receipt_metadata"):c["evidence"][name]=hashlib.sha256(name.encode()).hexdigest()
    verifiers={kind:hashlib.sha256(("fictional-verifier-"+kind).encode()).hexdigest() for kind in a.AUDITS}
    h=b.digest(b.context(c))
    reports={}
    for kind in a.AUDITS:
        report=dict(protocol=b.PROTOCOL,kind=kind,context_sha256=h,
            artifacts={k:c["evidence"][k] for k in b.EVIDENCE},
            verifier_sha256=verifiers[kind],verification_evidence_sha256="e"*64,status="PASS",
            checks={k:True for k in b.CHECKS[kind]},
            witnesses={field:dict(value=c[field],artifact_sha256=c["evidence"][artifact],basis=basis)
                       for field,(artifact,basis) in b.WITNESSES[kind].items()})
        reports[kind]=encode(report)
    for kind,blob in reports.items():c["audits"][kind]["report_sha256"]=hashlib.sha256(blob).hexdigest()
    return c,reports,verifiers

def run_tests():
    passed=0;context_swaps=0;c,reports,versions=fixture()
    def rejects(cc=c,rr=reports,vv=versions):
        try:b.bind(cc,rr,vv)
        except (ValueError,TypeError,KeyError):return True
        return False
    def altered(kind,change):
        cc=deepcopy(c);rr=deepcopy(reports);r=json.loads(rr[kind]);change(r)
        rr[kind]=encode(r);cc["audits"][kind]["report_sha256"]=hashlib.sha256(rr[kind]).hexdigest()
        return cc,rr
    bound=b.bind(c,reports,versions)
    assert bound["summary"]["reports_bound"]==6 and bound["summary"]["artifact_links"]==72
    assert bound["summary"]["witness_links"]==10 and bound["summary"]["assertion_names"]==26 and bound["summary"]["certified_untouched"]==0;passed+=1
    assert a.assemble([bound["candidate"]])["summary"]["admitted"]==1;passed+=1
    assert bound["summary"]["source_authentication"]=="NOT_PERFORMED_BY_BINDER";passed+=1
    saved=deepcopy((c,reports,versions));b.bind(c,reports,versions)
    assert (c,reports,versions)==saved;passed+=1
    assert b.bind(c,dict(reversed(list(reports.items()))),dict(reversed(list(versions.items()))))==bound;passed+=1
    assert a.assemble([bound["candidate"]])["private_decisions"][0]["source_record_sha256"]!=a.assemble([c])["private_decisions"][0]["source_record_sha256"];passed+=1
    for field,value in (("run_id","other-run"),("physical_id","other-physical"),
                        ("away","Other Team"),("input_cutoff","2026-12-29T09:00:00Z"),
                        ("history_last","2026-12-27"),("locked_at","2026-12-29T17:00:00Z"),
                        ("outcome","WIN"),("accounts",{})):
        cc=deepcopy(c);cc[field]=value
        if field in ("run_id","physical_id","away","input_cutoff","history_last"):
            assert a.assemble([cc])["summary"]["admitted"]==1
            context_swaps+=1
        assert rejects(cc=cc),(field,value);passed+=1
    for field in ("predictions","segments"):
        cc=deepcopy(c)
        if field=="predictions":cc[field]["R3"]["margin"]+=1
        else:cc[field]["home_b2b"]=not cc[field]["home_b2b"]
        assert a.assemble([cc])["summary"]["admitted"]==1
        context_swaps+=1
        assert rejects(cc=cc);passed+=1
    for name in b.EVIDENCE:
        cc=deepcopy(c);cc["evidence"][name]="d"*64
        assert rejects(cc=cc),name;passed+=1
    for kind in a.AUDITS:
        rr=deepcopy(reports);del rr[kind]
        assert rejects(rr=rr);passed+=1
    rr=deepcopy(reports);rr["unknown"]=b"{}"
    assert rejects(rr=rr);passed+=1
    rr=deepcopy(reports);rr["seal"]+=b" "
    assert rejects(rr=rr);passed+=1
    rr=deepcopy(reports);rr["seal"]=reports["source_bytes"]
    cc=deepcopy(c);cc["audits"]["seal"]["report_sha256"]=hashlib.sha256(rr["seal"]).hexdigest()
    assert rejects(cc=cc,rr=rr);passed+=1
    mutations=(
        ("protocol","OTHER"),("kind","provider_contracts"),("context_sha256","d"*64),
        ("artifacts",{}),("verifier_sha256","d"*64),("verification_evidence_sha256","MISSING"),
        ("status","PARTIAL"),("checks",{}),("witnesses",{}))
    for field,value in mutations:
        cc,rr=altered("seal",lambda r,f=field,v=value:r.__setitem__(f,v))
        assert rejects(cc=cc,rr=rr),(field,value);passed+=1
    for value in (False,1,"PASS",None):
        cc,rr=altered("seal",lambda r,v=value:r["checks"].__setitem__("seven_seal_entries",v))
        assert rejects(cc=cc,rr=rr);passed+=1
    cc,rr=altered("seal",lambda r:r["checks"].__setitem__("unknown",True))
    assert rejects(cc=cc,rr=rr);passed+=1
    for field,value in (("value","2026-12-29T11:00:00Z"),("artifact_sha256","d"*64),("basis","WRAPPER_FINISH")):
        cc,rr=altered("first_registration",lambda r,f=field,v=value:r["witnesses"]["registered_R3"].__setitem__(f,v))
        assert rejects(cc=cc,rr=rr);passed+=1
    vv=deepcopy(versions);vv["seal"]="d"*64
    assert rejects(vv=vv);passed+=1
    vv=deepcopy(versions);del vv["source_bytes"]
    assert rejects(vv=vv);passed+=1
    cc=deepcopy(c);del cc["normalization"]
    assert rejects(cc=cc);passed+=1
    cc=deepcopy(c);cc["normalization"]["source_sha256"]["forecasts_R3"]="d"*64
    assert rejects(cc=cc);passed+=1
    assert rejects(cc=bound["candidate"]);passed+=1
    # Byte pin may match malformed JSON; reject duplicate keys rather than keep a final value.
    cc=deepcopy(c);rr=deepcopy(reports);rr["seal"]=b'{"kind":"seal","kind":"seal"}'
    cc["audits"]["seal"]["report_sha256"]=hashlib.sha256(rr["seal"]).hexdigest()
    assert rejects(cc=cc,rr=rr);passed+=1
    return dict(check_groups_passed=passed,synthetic_candidates=1,reports_per_candidate=6,
        artifact_links_per_candidate=72,clock_date_witness_links=10,check_assertions_per_candidate=26,
        synthetic_context_swaps=context_swaps,standalone_manifest_accepts=context_swaps,binding_rejects=context_swaps,real_candidates=0,
        target_outcomes_read=0,source_authentication_performed=False,certified_untouched_pairs=0)
