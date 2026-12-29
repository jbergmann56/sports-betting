"""Research manifest assembly from independently audited pregame candidate records."""
from collections import Counter, defaultdict
from copy import deepcopy
from datetime import date, datetime, timedelta
import hashlib
import json
from pathlib import Path
import re
import sqlite3
from zoneinfo import ZoneInfo

FIRST = date(2026,12,29)
LAST = date(2027,1,25)
ZONE = ZoneInfo("America/Chicago")
RELEASES = {"R3":"NBA_AUTHORITATIVE_R3_20261029","R4":"NBA_PREVIOUS_PRODUCTION_R4_20261030"}
FINGERPRINTS = {
    "config":"df214c5ce427f4d39a86afd2fa301f3498e5eef77617a55e9b9e7b37f8d04771",
    "R3_core":"d416e0652cab1f25d3ff2b5cee2a4b52268f72b814d80d66a49eeb47343f376e",
    "R4_core":"774d6be233793179e86b8c818108ef0d2bdeb155d96eea0a2b0acde1d1c08864",
}
AUDITS = ("source_bytes","seal","provider_contracts","feature_parity","first_registration","history_availability")
DIGESTS = ("snapshot","manifest","provider","history","features_R3","features_R4",
           "forecasts_R3","forecasts_R4","registration_evidence")
FORBIDDEN = {"outcome","result","grade","home_score","away_score","actual_margin","actual_total",
             "accounts","balance","stakes","tickets","cash_pnl"}
IDENTITY = ("slate_date","away","home")
CLOCKS = ("input_cutoff","received","started","freeze_R3","freeze_R4",
          "registered_R3","registered_R4","inserted","tip")


def timestamp(s):
    if not isinstance(s,str):
        raise ValueError("missing clock")
    t=datetime.fromisoformat(s)
    if t.utcoffset() is None:
        raise ValueError("timezone missing")
    return t


def digest(s):
    return isinstance(s,str) and bool(re.fullmatch("[0-9a-f]{64}",s))


def canonical(r):
    return json.dumps(r,sort_keys=True,separators=(",",":"),allow_nan=False)


def has_outcomes_or_accounts(obj):
    if isinstance(obj,dict):
        return bool(FORBIDDEN.intersection(obj)) or any(has_outcomes_or_accounts(v) for v in obj.values())
    if isinstance(obj,(list,tuple)):
        return any(has_outcomes_or_accounts(v) for v in obj)
    return False


def identity(r):
    key=tuple(r.get(k) for k in IDENTITY)
    if not all(isinstance(k,str) and k.strip() for k in key) or key[1]==key[2]:
        raise ValueError("identity")
    date.fromisoformat(key[0])
    return key


def reasons(r):
    failures=[]
    if has_outcomes_or_accounts(r):
        failures.append("TARGET_OUTCOMES_OR_ACCOUNT_DATA")
    if r.get("physical") is not True or r.get("live") is not False:
        failures.append("LIVE_OR_NONPHYSICAL")
    if r.get("releases")!=RELEASES:
        failures.append("RELEASE_IDENTITY")
    if r.get("fingerprints")!=FINGERPRINTS:
        failures.append("FROZEN_FINGERPRINT")
    if not isinstance(r.get("physical_id"),str) or not r["physical_id"].strip():
        failures.append("PHYSICAL_ID_MISSING")
    evidence=r.get("evidence")
    if not isinstance(evidence,dict) or not all(digest(evidence.get(k)) for k in DIGESTS):
        failures.append("MISSING_EVIDENCE_DIGEST")
    audit=r.get("audits")
    audit=audit if isinstance(audit,dict) else {}
    for name in AUDITS:
        row=audit.get(name,{})
        if not isinstance(row,dict) or row.get("status")!="PASS" or not digest(row.get("report_sha256")):
            failures.append("AUDIT_"+name.upper())
    try:
        t={k:timestamp(r[k]) for k in CLOCKS}
        first=min(t["freeze_R3"],t["freeze_R4"])
        last=max(t["freeze_R3"],t["freeze_R4"])
        if not (t["input_cutoff"]<=t["received"]<=t["started"]<=first
                and last<=t["inserted"]<t["tip"]):
            failures.append("CLOCK_ORDER")
        for label in RELEASES:
            if not t["freeze_"+label]<=t["registered_"+label]<=t["inserted"]:
                failures.append("REGISTRATION_"+label)
        if t["tip"].astimezone(ZONE).date()!=date.fromisoformat(r["slate_date"]):
            failures.append("TIP_DATE")
        history=date.fromisoformat(r["history_last"])
        age=(date.fromisoformat(r["slate_date"])-history).days
        if not 0<age<=7:
            failures.append("HISTORY_CUTOFF")
    except (ValueError,TypeError,KeyError,OverflowError):
        failures.append("MISSING_OR_INVALID_CLOCK")
    return sorted(set(failures))


def assemble(records):
    """Return private game-level decisions plus a public aggregate; never inspect target outcomes."""
    groups=defaultdict(list)
    invalid=0
    outside=0
    duplicate=0
    for record in records:
        try:
            key=identity(record)
            canonical(record)
        except (ValueError,TypeError,AttributeError):
            invalid+=1
            continue
        if not FIRST<=date.fromisoformat(key[0])<=LAST:
            outside+=1
            continue
        groups[key].append(record)
    physical=defaultdict(set)
    for key,items in groups.items():
        for r in items:
            p=r.get("physical_id")
            if isinstance(p,str) and p:
                physical[p].add(key)
    decisions=[]
    for key,items in sorted(groups.items()):
        unique={}
        for r in items:
            token=canonical(r)
            if token in unique:
                duplicate+=1
            else:
                unique[token]=r
        items=list(unique.values())
        same_run=defaultdict(set)
        ordering_bad=False
        for r in items:
            run=r.get("run_id")
            if not isinstance(run,str) or not run.strip():
                ordering_bad=True
                continue
            same_run[run].add(canonical(r))
            try:
                timestamp(r["input_cutoff"])
            except (KeyError,ValueError,TypeError):
                ordering_bad=True
        if ordering_bad or any(len(x)>1 for x in same_run.values()):
            decisions.append(dict(identity=key,status="REJECTED",reasons=["AMBIGUOUS_FIRST_CAPTURE"],
                                  source_run=None,outcome_status="PENDING"))
            continue
        items.sort(key=lambda r:(timestamp(r["input_cutoff"]),r["run_id"]))
        chosen=items[0]
        reject=reasons(chosen)
        if any(isinstance(r.get("physical_id"),str) and len(physical.get(r["physical_id"],set()))>1 for r in items):
            reject.append("PHYSICAL_ID_COLLISION")
        decisions.append(dict(identity=key,source_run=chosen["run_id"],
            source_record_sha256=hashlib.sha256(canonical(chosen).encode()).hexdigest(),
            input_cutoff=chosen.get("input_cutoff"),
            evidence={k:chosen["evidence"].get(k) for k in DIGESTS} if isinstance(chosen.get("evidence"),dict) else {},
            status="REJECTED" if reject else "ADMITTED",
            reasons=sorted(set(reject)),outcome_status="PENDING"))
    reason_counts=Counter(k for d in decisions for k in d["reasons"])
    summary=dict(window_first=str(FIRST),window_last=str(LAST),candidate_games=len(decisions),
        admitted=sum(d["status"]=="ADMITTED" for d in decisions),
        rejected=sum(d["status"]=="REJECTED" for d in decisions),outside_window=outside,
        invalid_identity_records=invalid,exact_duplicates=duplicate,reasons=dict(sorted(reason_counts.items())),
        certified_untouched=0,outcomes_read=0)
    return dict(summary=summary,private_decisions=decisions,
                limitation="Audit digests reference separate source-authentication reports; this assembler does not authenticate raw artifacts.")


def inventory(snapshot, expected_sha256):
    """Read only model manifests, giving coverage before any source admission or outcome evaluation."""
    with Path(snapshot).open("rb") as stream:
        if not digest(expected_sha256) or hashlib.file_digest(stream,"sha256").hexdigest()!=expected_sha256:
            raise ValueError("snapshot mismatch")
    db=sqlite3.connect(Path(snapshot).resolve().as_uri()+"?mode=ro&immutable=1",uri=True)
    db.execute("pragma query_only=on")
    counts=Counter()
    selected=[]
    try:
        for rid,cut in db.execute("""select run_id,input_cutoff_utc from md_model_runs
            where sport='NBA' and run_kind='LIVE' order by input_cutoff_utc,run_id"""):
            hashes=list(db.execute("select source_sha256 from md_run_inputs where run_id=? and stage_path='manifest.json'",(rid,)))
            if len(hashes)!=1:
                counts["missing_manifest"]+=1
                continue
            h=hashes[0][0]
            body=b"".join(r[0] for r in db.execute("select data from md_source_file_chunks where sha256=? order by chunk_no",(h,)))
            if hashlib.sha256(body).hexdigest()!=h:
                raise ValueError("manifest digest mismatch")
            m=json.loads(body)
            day=date.fromisoformat(m["slate_date"])
            counts["verified_live_manifests"]+=1
            if FIRST<=day<=LAST:
                counts["target_window_runs"]+=1
                selected.append(dict(run_id=rid,input_cutoff=cut,slate_date=str(day),manifest_sha256=h))
    finally:
        db.close()
    return dict(counts=dict(counts),private_candidates=selected,outcomes_read=0)


def extend_locked(previous, fresh):
    """Append decisions. Never replace an earlier admission or rejection after a snapshot refresh."""
    if previous["summary"]["window_first"]!=fresh["summary"]["window_first"] or previous["summary"]["window_last"]!=fresh["summary"]["window_last"]:
        raise ValueError("window changed")
    decisions={tuple(d["identity"]):deepcopy(d) for d in previous["private_decisions"]}
    if len(decisions)!=len(previous["private_decisions"]):
        raise ValueError("duplicate locked identity")
    conflicts={canonical(x):deepcopy(x) for x in previous.get("selection_conflicts",[])}
    for row in fresh["private_decisions"]:
        key=tuple(row["identity"])
        if key not in decisions:
            decisions[key]=deepcopy(row)
        elif canonical(decisions[key])!=canonical(row):
            conflict=dict(identity=key,locked_run=decisions[key]["source_run"],new_run=row["source_run"],
                          reason="CHANGED_SOURCE_AFTER_SELECTION_LOCK")
            conflicts[canonical(conflict)]=conflict
    rows=[decisions[k] for k in sorted(decisions)]
    summary=dict(fresh["summary"])
    summary.update(candidate_games=len(rows),admitted=sum(d["status"]=="ADMITTED" for d in rows),
        rejected=sum(d["status"]=="REJECTED" for d in rows),
        reasons=dict(sorted(Counter(k for d in rows for k in d["reasons"]).items())),
        locked_source_conflicts=len(conflicts))
    return dict(summary=summary,private_decisions=rows,
        selection_conflicts=[conflicts[k] for k in sorted(conflicts)],
        limitation=fresh["limitation"])
