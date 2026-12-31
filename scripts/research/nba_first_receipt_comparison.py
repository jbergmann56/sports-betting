"""Read-only exact receipt equality; no source bodies, outcomes or admission."""
import hashlib,json,sqlite3
from pathlib import Path
FIELDS=("attempt_id","run_id","received_utc","requested_utc","snapshot_as_of_utc","http_status","body_file","body_sha256","body_bytes","url")
SQL="SELECT "+",".join(FIELDS)+" FROM fetch_attempts WHERE attempt_id=? AND sport=?"
def fingerprint(p):
    with Path(p).open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def differences(left,right):
    if set(right)!=set(FIELDS) or not all(k in left for k in FIELDS):raise ValueError("receipt fields")
    return [k for k in FIELDS if type(left[k]) is not type(right[k]) or left[k]!=right[k]]
def compare(snapshot,pin,metadata):
    if hashlib.sha256(metadata).hexdigest()!="9974fa01c1215c128349692597f127288502590982d86cef3702ffdc0d531973":raise ValueError("metadata pin")
    if fingerprint(snapshot)!=pin:raise ValueError("snapshot pin")
    m=json.loads(metadata);attempt="20261229T130614Z_4b3b8d:0003"
    if m["attempt_id"]!=attempt:raise ValueError("attempt")
    db=sqlite3.connect(Path(snapshot).resolve().as_uri()+"?mode=ro&immutable=1",uri=True)
    try:
        db.execute("pragma query_only=on")
        rows=db.execute(SQL,(attempt,"NBA")).fetchall()
    finally:db.close()
    if fingerprint(snapshot)!=pin:raise ValueError("snapshot changed")
    if len(rows)!=1 or len(rows[0])!=len(FIELDS):raise ValueError("missing/ambiguous receipt")
    record=dict(zip(FIELDS,rows[0]));bad=differences(m,record)
    controls=0
    for field in FIELDS:
        altered=dict(m);v=altered[field]
        altered[field]=v+1 if type(v) is int else str(v)+"#CORRUPT"
        if field not in differences(altered,record):raise AssertionError("field mismatch accepted")
        controls+=1
    projection=json.dumps(dict(snapshot_sha256=pin,fields=record),sort_keys=True,separators=(",",":")).encode()
    return dict(attempt_id=attempt,table="fetch_attempts",sport="NBA",rows=1,fields_compared=len(FIELDS),
        matched_fields=[k for k in FIELDS if k not in bad],mismatched_fields=bad,
        exact_receipt_match=not bad,private_projection_sha256=hashlib.sha256(projection).hexdigest(),
        snapshot_sha256=pin,snapshot_before_after_match=True,metadata_sha256=hashlib.sha256(metadata).hexdigest(),
        field_mutation_controls_rejected=controls,admissions=0,graded_games=0,certified_untouched=0,
        limitation="Recorded receipt equality only; no independent archival clock, original training exclusion, full provider audit/report binding or admission.")
