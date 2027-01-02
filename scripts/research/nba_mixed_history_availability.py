"""Mixed prior-history source checks. Frozen references are not provider or fit authentication."""
from copy import deepcopy
from datetime import date
from pathlib import Path
from zoneinfo import ZoneInfo
import hashlib,json
import nba_prospective_admission as a
import nba_audit_report_binding as b
import nba_history_availability_report as h
import nba_history_source_partition as partition
import nba_extension_identity_lineage as identity
import nba_frozen_base_lineage as base
import nba_extension_receipt_content as extension
import nba_pinned_receipt_projection as origin

PROTOCOL="NBA_MIXED_HISTORY_AVAILABILITY_V1"
CONTEXT_FIELD="history_reference_policy_sha256"
APPROVED_POLICY={
    "base": {
        "repository": "jbergmann56/sports-betting",
        "path": "legacy_models/nba_r4/data/history.csv",
        "commit": "39a8f89f2b7d33ab10f39145db87638083c866cd",
        "recorded_commit_utc": "2026-11-12T22:07:32Z",
        "blob_sha": "cd90e3464ee8403f9eb35ffbfd9ea44decd87551",
        "bytes": 1615763,
        "sha256": "a603842931998dfcbbfad3dd22bf9705de6f2770a14a8158ef1b29c190dbf607"
    },
    "selection": {
        "sha256": "6142d46b3330aea92e23794d8a15277ca4031d30c105cbbd83b540550328fa61",
        "recorded_available_at": "2026-12-17T18:23:03.889236Z",
        "recorded_basis": "MD_SOURCE_REGISTRATION",
        "recorded_source_run": "NBA_LIVE_20261217T182236Z_2026-12-17"
    },
    "archive": {
        "sha256": "52ed64a11d1befbe8d85f662bac5581edc2cccde8e02dfa2c6e027fe97f76e65",
        "member": "platform/live_platform/runs/0507e090db46448dbee606da/HISTORY_ASOF.csv",
        "member_sha256": "0c5b835a89fe104aef3271e366863f11d96c01ec790487809ff838997d3f443e",
        "recorded_pin_at": "2026-12-21T06:05:11Z",
        "recorded_pin_commit": "8ceb700acdf2add2c035c233ca45ed2bebc58752",
        "associated_run_at": "2026-11-22T19:48:30.740079Z"
    }
}
PAYLOAD={"base_bytes","extension_selection_bytes","archive_path"}
EASTERN=ZoneInfo("America/New_York")

def require(ok,message):
    if not ok:raise ValueError(message)

def policy_digest():
    return b.digest(APPROVED_POLICY)

def attach_context(candidate):
    require(CONTEXT_FIELD not in candidate,"caller reference-policy context prohibited")
    result=deepcopy(candidate)
    result[CONTEXT_FIELD]=policy_digest()
    return result

def reference_chronology(rows,available,started,label):
    at=a.timestamp(available)
    require(at<=a.timestamp(started),label+" recorded after scoring start")
    require(all(date.fromisoformat(row["date"])<=at.astimezone(EASTERN).date() for row in rows),
            label+" recorded availability predates its score dates")

def produce(candidate,snapshot,history_bytes,history_sources,verifier_sha256):
    require(candidate.get(CONTEXT_FIELD)==policy_digest(),"history reference-policy context")
    ctx=b.context(candidate);require(a.digest(verifier_sha256),"verifier digest")
    if not isinstance(history_sources,dict) or set(history_sources)!=PAYLOAD:
        raise h.UnsupportedHistory("complete approved history-reference payload unavailable")
    require(all(isinstance(history_sources[k],bytes) for k in ("base_bytes","extension_selection_bytes")),
            "raw history reference bytes")
    archive_path=Path(history_sources["archive_path"])
    if not archive_path.is_file():
        raise h.UnsupportedHistory("approved original history archive unavailable")
    policy=deepcopy(APPROVED_POLICY)
    rows=h.parse_common_history(candidate,history_bytes)
    original=base.authenticate_base(history_sources["base_bytes"],policy["base"])
    selection=partition.parse(history_sources["extension_selection_bytes"],policy["selection"]["sha256"],"selection reference")
    reference_chronology(original,policy["base"]["recorded_commit_utc"],candidate["started"],"base reference")
    reference_chronology(selection,policy["selection"]["recorded_available_at"],candidate["started"],"selection reference")
    require(a.timestamp(policy["archive"]["recorded_pin_at"])<=a.timestamp(candidate["started"]),
            "archive reference recorded after scoring start")
    require(origin.file_sha256(archive_path)==policy["archive"]["sha256"],"approved archive byte pin")
    reference_records={
        "base":dict(artifact_sha256=policy["base"]["sha256"],recorded_available_at=policy["base"]["recorded_commit_utc"],
                    record_reference_sha256=b.digest(policy["base"])),
        "extension":dict(artifact_sha256=policy["selection"]["sha256"],recorded_available_at=policy["selection"]["recorded_available_at"],
                         record_reference_sha256=b.digest(policy["selection"]))}
    try:
        mapped=partition.partition(history_bytes,{"base":history_sources["base_bytes"],
            "extension":history_sources["extension_selection_bytes"]},
            {"history":candidate["evidence"]["history"],"base":policy["base"]["sha256"],
             "extension":policy["selection"]["sha256"]},reference_records,
            slate_date=candidate["slate_date"],history_last=candidate["history_last"],
            scoring_start=candidate["started"],candidate_context_sha256=b.digest(ctx))
    except partition.UnsupportedSource as error:
        raise h.UnsupportedHistory(str(error)) from error
    mapping=json.loads(mapped["private_partition_bytes"],object_pairs_hook=b.unique_object)
    bykey={row["game_key"]:row for row in rows}
    groups={kind:[] for kind in partition.ROUTES}
    for record in mapping["rows"]:
        groups[record["route"]].append(bykey[record["game_key"]])
    scoreboard=h.verify_scoreboard_subset(candidate,snapshot,history_bytes,groups["ESPN_CAPTURE_REQUIRED"])
    frozen=groups["FROZEN_REFERENCE_CONTENT"]
    if frozen:
        compared=base.compare(original,frozen,candidate["slate_date"])
        require(compared["non_ESPN_missing_keys"]==0 and compared["non_ESPN_semantic_matches"]==len(frozen),
                "frozen reference model-input match")
    else:
        compared=dict(non_ESPN_semantic_matches=0,non_ESPN_missing_keys=0)
    requested=groups["EXTENSION_REFERENCE_CONTENT"]
    if requested:
        verified=extension.audit_archive(archive_path,policy["archive"]["sha256"],
            policy["archive"]["member"],policy["archive"]["member_sha256"],requested,
            policy["archive"]["associated_run_at"])
        require(verified["game_score_pairs_verified"]==len(requested),"extension complete row coverage")
    else:
        verified=dict(game_score_pairs_verified=0,receipts_byte_bound=0,source_pins=[],
                      independent_original_clock_authenticated=False)
    require(origin.file_sha256(archive_path)==policy["archive"]["sha256"],"archive changed during verification")
    require(origin.file_sha256(snapshot)==candidate["evidence"]["snapshot"],"snapshot changed during mixed verification")
    checked=[]
    for route,items in groups.items():
        if route=="FROZEN_REFERENCE_CONTENT":
            evidence_class="APPROVED_FROZEN_REFERENCE_CONTENT_NOT_PROVIDER_OR_FIT_AUTHENTICATION"
            require(compared["non_ESPN_semantic_matches"]==len(items),"base coverage")
        elif route=="EXTENSION_REFERENCE_CONTENT":
            evidence_class="ORIGINAL_ARCHIVED_PROVIDER_BODY_AND_RECORDED_CLOCKS"
            require(verified["game_score_pairs_verified"]==len(items),"extension coverage")
        else:
            evidence_class="ORIGINAL_SCOREBOARD_BODY_PARSED_OBSERVATION_AND_RECORDED_CLOCKS"
            require(len(scoreboard["matched"])==len(items),"scoreboard coverage")
        checked.extend(dict(game_key=row["game_key"],route=route,evidence_class=evidence_class,
                            row_content_sha256=partition.digest(partition.content(row))) for row in items)
    require(len(checked)==len(rows) and len({r["game_key"] for r in checked})==len(rows) and
            {r["game_key"] for r in checked}==set(bykey),"exact full-history checked union")
    proof=a.canonical(dict(protocol=PROTOCOL,context_sha256=b.digest(ctx),
        reference_policy_sha256=policy_digest(),reference_policy=policy,
        snapshot_sha256=candidate["evidence"]["snapshot"],history_sha256=candidate["evidence"]["history"],
        history_first=min(row["date"] for row in rows),history_last=candidate["history_last"],
        history_rows=len(rows),partition_sha256=hashlib.sha256(mapped["private_partition_bytes"]).hexdigest(),
        checked_rows=sorted(checked,key=lambda row:row["game_key"]),
        base_reference_result=compared,extension_result=verified,scoreboard_result=scoreboard,
        availability_cutoff=candidate["started"],availability_cutoff_basis="RECORDED_SCORING_START",
        independent_archival_and_clock_authenticity="EXTERNAL_REQUIRED",
        original_fit_or_selection_verified=False,certified_untouched=0)).encode()
    kind="history_availability"
    report=a.canonical(dict(protocol=b.PROTOCOL,kind=kind,context_sha256=b.digest(ctx),
        artifacts={k:candidate["evidence"][k] for k in b.EVIDENCE},verifier_sha256=verifier_sha256,
        verification_evidence_sha256=hashlib.sha256(proof).hexdigest(),status="PASS",
        checks={k:True for k in b.CHECKS[kind]},
        witnesses={field:dict(value=candidate[field],artifact_sha256=candidate["evidence"][artifact],basis=basis)
            for field,(artifact,basis) in b.WITNESSES[kind].items()})).encode()
    return dict(private_report_bytes=report,private_proof_bytes=proof,
        summary=dict(category=kind,history_rows=len(rows),checked_rows=len(checked),
            frozen_reference_matches=len(frozen),extension_provider_matches=len(requested),
            scoreboard_raw_and_parsed_matches=len(groups["ESPN_CAPTURE_REQUIRED"]),
            original_extension_receipts=verified["receipts_byte_bound"],
            original_scoreboard_captures=len(scoreboard["captures"]),certified_untouched=0),
        limitation="Approved frozen-reference content, archived extension bodies and scoreboard sources checked. Frozen rows are not provider or fit authentication; original archival/clock authenticity and untouched certification remain external.")

