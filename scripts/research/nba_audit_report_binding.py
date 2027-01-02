"""Candidate/report consistency checks only. Raw authentication and untouched certification are external."""
from copy import deepcopy
from datetime import date
import hashlib
import json
import nba_prospective_admission as a
import nba_prospective_evaluation as e

PROTOCOL="NBA_AUDIT_REPORT_BINDING_V1"
EVIDENCE=(*a.DIGESTS,"seal_index","capture_quotes","receipt_metadata")
CHECKS={
 "source_bytes":("snapshot_hash","chunk_lengths","chunk_order","artifact_hashes","original_forecast_bytes"),
 "seal":("archive_index_bytes","seven_seal_entries","first_source_trace"),
 "provider_contracts":("original_body_hash","receipt_metadata_match","physical_event_identity","six_full_game_open_contracts","price_side_line_match"),
 "feature_parity":("frozen_parameter_hashes","raw_features_match","structural_forecasts_match","history_feature_cutoff"),
 "first_registration":("forecast_first_source","index_first_source","registration_before_tip","reused_input_trace"),
 "history_availability":("prior_slate_history","max_seven_days_age","unique_history_game_keys","raw_score_source_match","no_later_information")}
WITNESSES={
 "source_bytes":{"input_cutoff":("snapshot","MD_INPUT_CUTOFF")},
 "seal":{"started":("manifest","WRAPPER_SCORING_START")},
 "provider_contracts":{"received":("receipt_metadata","FETCH_RECEIPT"),"tip":("provider","PROVIDER_EVENT_START")},
 "feature_parity":{"freeze_R3":("forecasts_R3","FORECAST_FROZEN_UTC"),"freeze_R4":("forecasts_R4","FORECAST_FROZEN_UTC")},
 "first_registration":{"registered_R3":("registration_evidence","FIRST_SOURCE_REGISTRATION"),
                       "registered_R4":("registration_evidence","FIRST_SOURCE_REGISTRATION"),
                       "inserted":("registration_evidence","RUN_INSERTION")},
 "history_availability":{"history_last":("history","PRIOR_HISTORY_DATE")}}
FIELDS={"protocol","kind","context_sha256","artifacts","verifier_sha256","verification_evidence_sha256","status","checks","witnesses"}

def require(ok,message):
    if not ok:raise ValueError(message)

def digest(obj):
    return hashlib.sha256(a.canonical(obj).encode()).hexdigest()

def context(candidate):
    require(isinstance(candidate,dict) and not a.has_outcomes_or_accounts(candidate),"candidate contamination")
    require(not any(k in candidate for k in ("report_binding","locked_at","decision_sha256","source_record_sha256")),"already bound or locked")
    require(a.reasons(candidate)==[],"candidate prerequisites")
    e.prediction(candidate)
    normalization=candidate.get("normalization",{})
    require(normalization.get("protocol")=="NBA_PAIRED_CSV_V1" and normalization.get("upstream_authentication")=="EXTERNAL_REQUIRED","normalization prerequisite")
    require(normalization.get("source_sha256")=={k:candidate["evidence"].get(k) for k in ("features_R3","features_R4","forecasts_R3","forecasts_R4")},"normalization source pins")
    require(all(a.digest(candidate["evidence"].get(k)) for k in EVIDENCE),"missing source artifact")
    return {k:deepcopy(v) for k,v in candidate.items() if k!="audits"}

def unique_object(pairs):
    out={}
    for key,value in pairs:
        require(key not in out,"duplicate JSON key")
        out[key]=value
    return out

def bind(candidate,report_bytes,expected_verifiers):
    ctx=context(candidate)
    require(isinstance(report_bytes,dict) and set(report_bytes)==set(a.AUDITS),"report categories")
    require(isinstance(expected_verifiers,dict) and set(expected_verifiers)==set(a.AUDITS)
        and all(a.digest(v) for v in expected_verifiers.values()),"expected verifier versions")
    ctx_hash=digest(ctx)
    artifacts={k:candidate["evidence"][k] for k in EVIDENCE}
    hashes={}
    for kind in a.AUDITS:
        blob=report_bytes[kind]
        require(isinstance(blob,bytes),"report raw bytes required")
        h=hashlib.sha256(blob).hexdigest()
        require(h==candidate["audits"][kind]["report_sha256"],"report byte pin mismatch")
        report=json.loads(blob.decode("utf-8"),object_pairs_hook=unique_object)
        require(isinstance(report,dict) and set(report)==FIELDS,"report schema")
        require(report["protocol"]==PROTOCOL and report["kind"]==kind,"report kind/protocol")
        require(report["context_sha256"]==ctx_hash,"candidate context mismatch")
        require(report["artifacts"]==artifacts,"artifact links mismatch")
        require(report["verifier_sha256"]==expected_verifiers[kind] and a.digest(report["verification_evidence_sha256"]),"verifier/evidence reference")
        require(report["status"]=="PASS" and isinstance(report["checks"],dict)
            and set(report["checks"])==set(CHECKS[kind]) and all(v is True for v in report["checks"].values()),"incomplete audit assertions")
        require(isinstance(report["witnesses"],dict) and set(report["witnesses"])==set(WITNESSES[kind]),"witness fields")
        for field,(artifact,basis) in WITNESSES[kind].items():
            expected=dict(value=candidate[field],artifact_sha256=artifacts[artifact],basis=basis)
            require(report["witnesses"][field]==expected,"clock/date witness mismatch")
        hashes[kind]=h
    require(len(set(hashes.values()))==len(a.AUDITS),"reused report body")
    result=deepcopy(candidate)
    result["report_binding"]=dict(protocol=PROTOCOL,context_sha256=ctx_hash,report_sha256=hashes,
        verifier_sha256=deepcopy(expected_verifiers),status="CONTEXT_AND_REPORT_PINS_MATCH",
        upstream_authentication="EXTERNAL_REQUIRED",untouched_certification="NOT_PERFORMED")
    return dict(candidate=result,summary=dict(reports_bound=len(hashes),artifact_links=len(EVIDENCE)*len(hashes),
        witness_links=sum(len(v) for v in WITNESSES.values()),assertion_names=sum(len(v) for v in CHECKS.values()),
        source_authentication="NOT_PERFORMED_BY_BINDER",certified_untouched=0),
        limitation="A report can be self-consistent yet false. Source-verification execution, original raw evidence and clock provenance must be independently reviewed. This binder cannot establish them.")
