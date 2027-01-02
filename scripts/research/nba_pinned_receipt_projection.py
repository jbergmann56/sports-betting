"""Read-only receipt metadata projection from an exact model snapshot; no game-result/account queries."""
from pathlib import Path
import hashlib
import json
import sqlite3
import nba_prospective_admission as a
import nba_audit_report_binding as binding
import nba_provider_contract_report as provider

COLUMNS=provider.RECEIPT_FIELDS
SQL="SELECT "+",".join(COLUMNS)+" FROM fetch_attempts WHERE attempt_id=? AND sport=?"

def file_sha256(path):
    with Path(path).open("rb") as stream:return hashlib.file_digest(stream,"sha256").hexdigest()

def extract_receipt(snapshot,expected_sha256,attempt_id):
    if not a.digest(expected_sha256):raise ValueError("expected snapshot fingerprint")
    if not isinstance(attempt_id,str) or not attempt_id or attempt_id.strip()!=attempt_id:
        raise ValueError("exact attempt identity")
    path=Path(snapshot)
    if not path.is_file():raise ValueError("snapshot missing")
    if file_sha256(path)!=expected_sha256:raise ValueError("snapshot fingerprint mismatch")
    db=sqlite3.connect(path.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)
    try:
        db.execute("pragma query_only=on")
        rows=db.execute(SQL,(attempt_id,"NBA")).fetchall()
    finally:
        db.close()
    if file_sha256(path)!=expected_sha256:raise ValueError("snapshot changed during projection")
    if len(rows)!=1 or len(rows[0])!=len(COLUMNS):raise ValueError("missing/ambiguous receipt row")
    fields=dict(zip(COLUMNS,rows[0]))
    if fields["attempt_id"]!=attempt_id:raise ValueError("returned receipt identity")
    return dict(snapshot_sha256=expected_sha256,fields=fields)

def produce_from_snapshot(candidate,blobs,snapshot,verifier_sha256):
    # Validate outcome-blind candidate context before opening the metadata source.
    binding.context(candidate)
    projection=extract_receipt(snapshot,candidate["evidence"]["snapshot"],candidate.get("provider_attempt_id"))
    result=provider.produce(candidate,blobs,projection,verifier_sha256)
    proof=json.loads(result["private_proof_bytes"])
    proof.pop("original_snapshot_origin_and_clock_authenticity",None)
    proof["snapshot_receipt_origin"]=dict(protocol="NBA_PINNED_RECEIPT_PROJECTION_V1",
        snapshot_sha256=projection["snapshot_sha256"],table="fetch_attempts",sport="NBA",
        attempt_id=projection["fields"]["attempt_id"],columns=list(COLUMNS),query_only=True,
        open_mode="ro&immutable=1",fingerprint_before_after="MATCH")
    proof["original_archival_provenance_and_clock_authenticity"]="EXTERNAL_REQUIRED"
    proof_bytes=a.canonical(proof).encode()
    report=json.loads(result["private_report_bytes"])
    report["verification_evidence_sha256"]=hashlib.sha256(proof_bytes).hexdigest()
    result["private_proof_bytes"]=proof_bytes
    result["private_report_bytes"]=a.canonical(report).encode()
    result["summary"]["receipt_origin"]="READ_ONLY_HASH_PINNED_SNAPSHOT"
    result["limitation"]="Receipt fields were queried from matching snapshot bytes, not accepted as a caller projection. Original archival provenance, independent clock authenticity, other source/audit categories and untouched status remain external."
    return result
