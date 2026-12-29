"""Produce one provider-content audit report from supplied pinned bytes. No fetching or database writes."""
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
import csv
import hashlib
import io
import json
from urllib.parse import urlparse
import nba_prospective_admission as a
import nba_audit_report_binding as binding

HEADERS=["sport","event_id","description","start_utc","live","physical_game","market","side","selection","line","odds_american","odds_decimal","quote_status","status_detail","market_id","outcome_id","price_id","snapshot_as_of_utc","cdn_age_seconds","source_attempt_id","source_variant"]
RECEIPT_FIELDS=("attempt_id","run_id","received_utc","requested_utc","snapshot_as_of_utc",
                "http_status","body_file","body_sha256","body_bytes","url")
CONTRACTS={("Moneyline","Away"),("Moneyline","Home"),("Spread","Away"),("Spread","Home"),
           ("Total","Over"),("Total","Under")}
TYPES={"Home":"H","Away":"A","Over":"O","Under":"U"}

class UnsupportedEvidence(ValueError):
    pass

def require(ok,message):
    if not ok:raise ValueError(message)

def decimal(value):
    try:n=Decimal(str(value))
    except (InvalidOperation,ValueError,TypeError):raise ValueError("invalid price/line")
    require(n.is_finite(),"nonfinite price/line")
    return n

def american(value):
    return Decimal(100) if str(value).strip().upper()=="EVEN" else decimal(value)

def only(items,message):
    values=list(items);require(len(values)==1,message);return values[0]

def blobcheck(blob,expected):
    require(isinstance(blob,bytes) and a.digest(expected),"raw bytes and pin required")
    require(hashlib.sha256(blob).hexdigest()==expected,"source-byte pin mismatch")

def produce(candidate,blobs,receipt_projection,verifier_sha256):
    ctx=binding.context(candidate)
    require(a.digest(verifier_sha256),"verifier version digest")
    require(isinstance(blobs,dict) and set(blobs)=={"provider","receipt_metadata","capture_quotes"},"provider file set")
    for name,blob in blobs.items():blobcheck(blob,candidate["evidence"][name])
    metadata=json.loads(blobs["receipt_metadata"].decode(),object_pairs_hook=binding.unique_object)
    require(isinstance(metadata,dict) and not a.has_outcomes_or_accounts(metadata),"receipt metadata")
    require(isinstance(receipt_projection,dict) and set(receipt_projection)=={"snapshot_sha256","fields"}
        and receipt_projection["snapshot_sha256"]==candidate["evidence"]["snapshot"],"snapshot receipt anchor")
    recorded=receipt_projection["fields"]
    require(isinstance(recorded,dict) and set(recorded)==set(RECEIPT_FIELDS),"projected receipt fields")
    require(all(k in metadata and metadata[k]==recorded[k] for k in RECEIPT_FIELDS),"receipt metadata/record mismatch")
    require(type(metadata["http_status"]) is int and metadata["http_status"]==200,"receipt HTTP status")
    require(metadata["attempt_id"]==candidate.get("provider_attempt_id") and
            metadata["run_id"]==candidate.get("provider_run_id") and
            all(isinstance(metadata[k],str) and metadata[k].strip() for k in ("attempt_id","run_id","body_file","url")),"provider origin identity")
    host=urlparse(metadata["url"]).hostname
    require(urlparse(metadata["url"]).scheme=="https" and host is not None and
            (host=="bovada.lv" or host.endswith(".bovada.lv")),"original provider URL")
    body=blobs["provider"]
    require(type(metadata["body_bytes"]) is int and metadata["body_bytes"]==len(body)
            and metadata["body_sha256"]==candidate["evidence"]["provider"],"receipt body hash/length")
    snapshot=a.timestamp(metadata["snapshot_as_of_utc"]);received=a.timestamp(metadata["received_utc"])
    requested=a.timestamp(metadata["requested_utc"]);started=a.timestamp(candidate["started"])
    require(snapshot<=received<=started and requested<=received and received==a.timestamp(candidate["received"]),"receipt clock mismatch")
    reader=csv.reader(io.StringIO(blobs["capture_quotes"].decode("utf-8-sig")))
    try:header=next(reader)
    except StopIteration:raise ValueError("empty captures")
    require(header==HEADERS and len(header)==len(set(header)),"capture schema")
    captures=[]
    for row in reader:
        require(len(row)==len(header),"capture row width")
        captures.append(dict(zip(header,row)))
    name=candidate["away"]+" @ "+candidate["home"]
    quotes=[q for q in captures if q["sport"]=="NBA" and q["description"]==name]
    require(len(quotes)==6 and {(q["market"],q["side"]) for q in quotes}==CONTRACTS,"six unique contracts")
    require(all(q["physical_game"]=="1" and q["live"]=="0" for q in quotes),"nonphysical/live capture")
    attempts={q["source_attempt_id"] for q in quotes}
    if len(attempts)!=1:raise UnsupportedEvidence("multiple source attempts need separate clocks/reports")
    require(attempts=={metadata["attempt_id"]},"capture attempt mismatch")
    require({q["event_id"] for q in quotes}=={candidate["physical_id"]},"capture physical identity")
    blocks=json.loads(body.decode(),parse_float=Decimal,object_pairs_hook=binding.unique_object)
    require(isinstance(blocks,list) and all(isinstance(b,dict) and isinstance(b.get("events"),list) for b in blocks),"provider event schema")
    event=only((ev for block in blocks for ev in block["events"] if str(ev.get("id"))==candidate["physical_id"]),"ambiguous/missing provider event")
    require(event.get("description")==name and event.get("live") is False,"provider physical/nonlive identity")
    millis=event["startTime"];require(not isinstance(millis,bool) and decimal(millis)>0,"provider start")
    tip=datetime.fromtimestamp(float(decimal(millis)/1000),timezone.utc)
    require(tip==a.timestamp(candidate["tip"]),"provider/candidate tip mismatch")
    contracts=[]
    for q in quotes:
        require(a.timestamp(q["snapshot_as_of_utc"])==snapshot and a.timestamp(q["start_utc"])==tip,"quote snapshot/tip mismatch")
        market=only((m for group in event["displayGroups"] for m in group["markets"] if str(m["id"])==q["market_id"]),"ambiguous/missing market")
        outcome=only((o for o in market["outcomes"] if str(o["id"])==q["outcome_id"]),"ambiguous/missing outcome")
        require(market["status"]==outcome["status"]=="O" and market["period"]["abbreviation"]=="G","not open full-game")
        price=outcome["price"]
        require(outcome["type"]==TYPES[q["side"]] and str(price["id"])==q["price_id"],"side/price identity")
        require(american(price["american"])==american(q["odds_american"]) and
                decimal(price["decimal"])==decimal(q["odds_decimal"]) and decimal(price["decimal"])>1,"price mismatch")
        require((q["line"]=="" and "handicap" not in price) if q["market"]=="Moneyline"
                else decimal(q["line"])==decimal(price["handicap"]),"line mismatch")
        contracts.append(dict(market=q["market"],side=q["side"],event_id=q["event_id"],
            market_id=q["market_id"],outcome_id=q["outcome_id"],price_id=q["price_id"]))
    proof=dict(protocol="NBA_PROVIDER_CONTENT_CHECK_V1",context_sha256=binding.digest(ctx),
        verified_sources={k:dict(sha256=candidate["evidence"][k],bytes=len(v)) for k,v in blobs.items()},
        snapshot_receipt_anchor=candidate["evidence"]["snapshot"],receipt_fields_compared=len(RECEIPT_FIELDS),
        provider_run_id=metadata["run_id"],model_run_id=candidate["run_id"],attempt_id=metadata["attempt_id"],
        selected_event=candidate["physical_id"],contracts=sorted(contracts,key=lambda x:(x["market"],x["side"])),
        original_snapshot_origin_and_clock_authenticity="EXTERNAL_REQUIRED")
    proof_bytes=a.canonical(proof).encode()
    kind="provider_contracts"
    report=dict(protocol=binding.PROTOCOL,kind=kind,context_sha256=proof["context_sha256"],
        artifacts={k:candidate["evidence"][k] for k in binding.EVIDENCE},verifier_sha256=verifier_sha256,
        verification_evidence_sha256=hashlib.sha256(proof_bytes).hexdigest(),status="PASS",
        checks={k:True for k in binding.CHECKS[kind]},
        witnesses={field:dict(value=candidate[field],artifact_sha256=candidate["evidence"][artifact],basis=basis)
                   for field,(artifact,basis) in binding.WITNESSES[kind].items()})
    return dict(private_report_bytes=a.canonical(report).encode(),private_proof_bytes=proof_bytes,
        summary=dict(category=kind,contracts_verified=len(contracts),receipt_fields_compared=len(RECEIPT_FIELDS),
            byte_sources_verified=3,other_audit_reports_produced=0,certified_untouched=0),
        limitation="Checks supplied content and equality. Original archival provenance, snapshot extraction authenticity, reused-input trace and independent clock authenticity require the separate audits. No live fetch or source existence attestation.")
