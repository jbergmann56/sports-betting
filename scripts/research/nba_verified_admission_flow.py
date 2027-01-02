"""Outcome-blind composition of checked research reports and immutable admission receipts."""
from collections import Counter
from copy import deepcopy
from pathlib import Path
import hashlib,json
import nba_prospective_admission as a
import nba_prospective_evaluation as e
import nba_audit_report_binding as b
import nba_prospective_normalization as n
import nba_source_seal_reports as s
import nba_recorded_registration_report as r
import nba_pinned_receipt_projection as origin
import nba_provider_contract_report as provider
import nba_history_availability_report as h
import nba_mixed_history_availability as mixed
import nba_feature_parity_report as f

PROTOCOL="NBA_CHECKED_ADMISSION_FLOW_V1"
BLOBS={"manifest","features_R3","features_R4","forecasts_R3","forecasts_R4","capture_quotes","history","seal_index","provider","receipt_metadata"}
class VerificationBlocked(RuntimeError):
    pass

RESERVED={"audits","predictions","segments","normalization","report_binding","locked_at","decision_sha256","source_record_sha256",mixed.CONTEXT_FIELD}

def require(ok,message):
    if not ok:raise ValueError(message)

def versions():
    modules={"flow":Path(__file__),"admission":Path(a.__file__),"evaluation":Path(e.__file__),
        "binding":Path(b.__file__),"normalization":Path(n.__file__),"source_seal":Path(s.__file__),
        "registration":Path(r.__file__),"receipt_origin":Path(origin.__file__),"provider":Path(provider.__file__),
        "history":Path(h.__file__),"feature":Path(f.__file__),"margin":Path(f.margin.__file__),
        "rolling":Path(f.rolling.__file__),"parameter":Path(f.parameter.__file__),
        "history_mixed":Path(mixed.__file__),"history_partition":Path(mixed.partition.__file__),
        "history_identity":Path(mixed.identity.__file__),"history_base":Path(mixed.base.__file__),
        "history_extension":Path(mixed.extension.__file__)}
    manifest={name:hashlib.sha256(path.read_bytes()).hexdigest() for name,path in sorted(modules.items())}
    manifest["history_reference_policy"]=mixed.policy_digest()
    result={kind:b.digest(dict(protocol=PROTOCOL,category=kind,code_manifest=manifest)) for kind in a.AUDITS}
    return dict(private_code_manifest=manifest,expected_verifiers=result)

def references_ok(references):
    for name,module in (("margin",f.margin),("rolling",f.rolling),("parameter",f.parameter)):
        require(hashlib.sha256(Path(module.__file__).read_bytes()).hexdigest()==f.MATH_PINS[name],"research reconstruction configuration pin")
    pins={**a.FINGERPRINTS,"correction":f.CORRECTION}
    require(isinstance(references,dict) and set(references)==set(pins) and
        all(isinstance(references[k],bytes) and hashlib.sha256(references[k]).hexdigest()==v for k,v in pins.items()),"frozen references")

def base_ok(base,check_identity=True):
    require(isinstance(base,dict) and not a.has_outcomes_or_accounts(base),"base contains outcomes/accounts")
    require(not RESERVED.intersection(base),"caller audit/normalized/locked fields prohibited")
    if check_identity:a.identity(base)

def verify_one(base,snapshot,blobs,original_copies,references,expected_verifiers,history_sources=None):
    base_ok(base);references_ok(references)
    bundle=versions();require(expected_verifiers==bundle["expected_verifiers"],"verifier code versions")
    require(isinstance(blobs,dict) and set(blobs)==BLOBS,"raw source set")
    require(isinstance(base.get("evidence"),dict) and set(base["evidence"])==BLOBS|{"snapshot"},"base source pin set")
    require(all(isinstance(blobs[k],bytes) and hashlib.sha256(blobs[k]).hexdigest()==base["evidence"][k] for k in BLOBS),"base source byte pins")
    candidate=deepcopy(base)
    if history_sources is not None:candidate=mixed.attach_context(candidate)
    registration=r.extract(snapshot,candidate["evidence"]["snapshot"],candidate["run_id"])
    candidate["evidence"]["registration_evidence"]=hashlib.sha256(registration).hexdigest()
    counts=f.derive_team_counts(candidate,blobs["history"])
    candidate=n.normalize(candidate,{k:blobs[k] for k in n.FILES},counts["normalizer_record"])
    # Legacy context interfaces require this internal scaffolding. It is UNVERIFIED,
    # never evidence, never returned, and every entry is replaced before binding/admission.
    placeholders={kind:b.digest(dict(unverified_context_placeholder=kind,protocol=PROTOCOL)) for kind in a.AUDITS}
    candidate["audits"]={kind:dict(status="PASS",report_sha256=token) for kind,token in placeholders.items()}
    external={k:blobs[k] for k in ("provider","receipt_metadata")}
    external["registration_evidence"]=registration
    registered=r.produce(candidate,snapshot,original_copies,external,
        {k:expected_verifiers[k] for k in ("source_bytes","seal","first_registration")})
    reports=deepcopy(registered["private_source_reports"]);proofs=deepcopy(registered["private_source_proofs"])
    reports["first_registration"]=registered["private_report_bytes"];proofs["first_registration"]=registered["private_proof_bytes"]
    provided=origin.produce_from_snapshot(candidate,{k:blobs[k] for k in ("provider","receipt_metadata","capture_quotes")},
        snapshot,expected_verifiers["provider_contracts"])
    historical=(h.produce(candidate,snapshot,blobs["history"],expected_verifiers["history_availability"])
        if history_sources is None else mixed.produce(candidate,snapshot,blobs["history"],history_sources,
                                                      expected_verifiers["history_availability"]))
    features=f.produce(candidate,{k:blobs[k] for k in (*n.FILES,"history")},references,expected_verifiers["feature_parity"])
    for kind,out in (("provider_contracts",provided),("history_availability",historical),("feature_parity",features)):
        reports[kind]=out["private_report_bytes"];proofs[kind]=out["private_proof_bytes"]
    require(set(reports)==set(proofs)==set(a.AUDITS),"incomplete checked reports")
    for kind,blob in reports.items():
        body=json.loads(blob,object_pairs_hook=b.unique_object)
        require(body["verification_evidence_sha256"]==hashlib.sha256(proofs[kind]).hexdigest(),"checked report proof pin")
        require(body["verifier_sha256"]==expected_verifiers[kind],"checked verifier version")
        digest=hashlib.sha256(blob).hexdigest()
        require(digest!=placeholders[kind],"unverified placeholder survived")
        candidate["audits"][kind]=dict(status="PASS",report_sha256=digest)
    bound=b.bind(candidate,reports,expected_verifiers)
    return dict(private_candidate=bound["candidate"],private_report_bytes=reports,private_proof_bytes=proofs,
        private_registration_bytes=registration,private_team_count_evidence=counts,
        private_code_manifest=bundle["private_code_manifest"],
        summary=dict(reports_generated=6,proofs_checked=6,placeholders_returned=0,
            individual_games_home=counts["normalizer_record"]["games_home"],
            individual_games_away=counts["normalizer_record"]["games_away"],
            context_sha256=bound["candidate"]["report_binding"]["context_sha256"],certified_untouched=0),
        limitation="Executed checks and content binding only. Original archival/clock authentication,complete source coverage and untouched certification remain external.")

def verify_and_lock(records,snapshot,source_inputs,references,expected_verifiers,locked_at,clock_evidence_sha256):
    require(isinstance(records,list) and isinstance(source_inputs,dict),"record/input collections")
    references_ok(references);require(expected_verifiers==versions()["expected_verifiers"],"verifier code versions")
    if not Path(snapshot).is_file():raise VerificationBlocked("pinned snapshot not locally available")
    require(a.digest(clock_evidence_sha256),"lock clock evidence")
    lock_time=a.timestamp(locked_at)
    for row in records:
        if isinstance(row,dict):base_ok(row,False)
    valid=[]
    for row in records:
        try:a.identity(row)
        except (ValueError,TypeError,AttributeError):continue
        valid.append(row)
    # Use the established assembler for ordering/collision detection BEFORE source checks.
    # Its missing-audit reasons at this phase are not admission decisions.
    pre=a.assemble(records);prepared=[];verified={};failures=[];selection_blocks={}
    for first in pre["private_decisions"]:
        ident=tuple(first["identity"])
        items=[row for row in valid if a.identity(row)==ident]
        block={reason for reason in first["reasons"] if reason in {"AMBIGUOUS_FIRST_CAPTURE","PHYSICAL_ID_COLLISION"}}
        selection_blocks[ident]=block
        if first["source_run"] is None:
            prepared.extend(items);continue
        chosen={a.canonical(row):row for row in items if row.get("run_id")==first["source_run"]}
        require(len(chosen)==1,"ambiguous selected source escaped ordering")
        base=next(iter(chosen.values()))
        if block:
            prepared.append(base);continue
        if base["run_id"] not in source_inputs:raise VerificationBlocked("selected source payload unavailable")
        try:
            payload=source_inputs[base["run_id"]]
            require(isinstance(payload,dict) and set(payload) in ({"blobs","original_copies"},
                {"blobs","original_copies","history_sources"}),"selected source payload")
            checked=verify_one(base,snapshot,payload["blobs"],payload["original_copies"],references,expected_verifiers,
                               history_sources=payload.get("history_sources"))
            prepared.append(checked["private_candidate"]);verified[ident]=checked
        except (h.UnsupportedHistory,f.UnsupportedFeatureBoundary,provider.UnsupportedEvidence) as error:
            raise VerificationBlocked("verifier scope unavailable: "+str(error)) from error
        except (ValueError,KeyError,TypeError,OverflowError) as error:
            # Content/unsupported-source failures remain at the chosen FIRST capture.
            # Transport/SQLite/runtime errors propagate and produce no admission lock.
            prepared.append(base);failures.append(dict(identity=ident,source_run=base.get("run_id"),
                failure_type=type(error).__name__,detail=str(error)))
    bundle=a.assemble(prepared)
    failed={tuple(x["identity"]) for x in failures}
    for decision in bundle["private_decisions"]:
        ident=tuple(decision["identity"]);extra=selection_blocks.get(ident,set())
        if ident in failed:extra=extra|{"SOURCE_VERIFICATION_FAILED"}
        if extra:decision["status"]="REJECTED";decision["reasons"]=sorted(set(decision["reasons"])|extra)
        if ident in verified:
            require(lock_time>=a.timestamp(verified[ident]["private_candidate"]["inserted"]),"lock precedes verified source insertion")
    summary=bundle["summary"]
    summary.update(admitted=sum(x["status"]=="ADMITTED" for x in bundle["private_decisions"]),
        rejected=sum(x["status"]=="REJECTED" for x in bundle["private_decisions"]),
        reasons=dict(sorted(Counter(reason for x in bundle["private_decisions"] for reason in x["reasons"]).items())),
        original_exact_duplicates=pre["summary"]["exact_duplicates"],
        original_invalid_identity_records=pre["summary"]["invalid_identity_records"],
        original_outside_window=pre["summary"]["outside_window"])
    receipts=[dict(identity=decision["identity"],decision_sha256=e.fingerprint(decision),locked_at=locked_at,
        clock_evidence_sha256=clock_evidence_sha256) for decision in bundle["private_decisions"]]
    e.lock_index(bundle,receipts,lock_time)
    admitted={tuple(x["identity"]) for x in bundle["private_decisions"] if x["status"]=="ADMITTED"}
    candidates=[verified[key]["private_candidate"] for key in sorted(admitted)]
    return dict(private_bundle=bundle,private_receipts=receipts,private_admitted_candidates=candidates,
        private_verifications=verified,private_failures=failures,
        summary=dict(selected_identities=len(bundle["private_decisions"]),admitted=len(admitted),
            rejected=len(bundle["private_decisions"])-len(admitted),verification_failures=len(failures),
            complete_generated_report_sets=len(verified),original_exact_duplicates=pre["summary"]["exact_duplicates"],
            outside_window=pre["summary"]["outside_window"],locked_receipts=len(receipts),
            outcomes_read=0,certified_untouched=0),
        limitation="Locks only the supplied candidate inventory using supplied clock references. Independent source/time authenticity and complete candidate coverage are not certified; no outcome evaluation or promotion.")

def append_locked(previous,fresh):
    """Append supplied verified checkpoints; preserve every old decision and receipt exactly."""
    receipts=previous["private_receipts"]+fresh["private_receipts"]
    require(bool(receipts) or not previous["private_bundle"]["private_decisions"],"missing previous receipts")
    asof=max((a.timestamp(x["locked_at"]) for x in receipts),default=a.timestamp("2026-12-29T00:00:00Z"))
    e.lock_index(previous["private_bundle"],previous["private_receipts"],asof)
    e.lock_index(fresh["private_bundle"],fresh["private_receipts"],asof)
    merged=a.extend_locked(previous["private_bundle"],fresh["private_bundle"])
    chosen={tuple(x["identity"]):deepcopy(x) for x in previous["private_receipts"]}
    for receipt in fresh["private_receipts"]:chosen.setdefault(tuple(receipt["identity"]),deepcopy(receipt))
    locked=[chosen[tuple(x["identity"])] for x in merged["private_decisions"]]
    e.lock_index(merged,locked,asof)
    candidates={}
    for result in (previous,fresh):
        for row in result["private_admitted_candidates"]:candidates.setdefault(a.identity(row),deepcopy(row))
    admitted={tuple(x["identity"]):x for x in merged["private_decisions"] if x["status"]=="ADMITTED"}
    selected=[]
    for ident,decision in sorted(admitted.items()):
        require(ident in candidates and e.fingerprint(candidates[ident])==decision["source_record_sha256"],"locked source candidate missing/changed")
        selected.append(candidates[ident])
    return dict(private_bundle=merged,private_receipts=locked,private_admitted_candidates=selected,
        summary=dict(locked_decisions=len(merged["private_decisions"]),admitted=len(admitted),
            selection_conflicts=len(merged.get("selection_conflicts",[])),certified_untouched=0),
        limitation="Append consistency only;retain prior independently checked raw-source evidence separately. Old rejections and receipt clocks never become new admissions retroactively.")
