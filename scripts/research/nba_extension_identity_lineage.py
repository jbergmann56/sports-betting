"""Pinned extension identity/source metadata only. Never compares score values or evaluates models."""
from collections import Counter,defaultdict
from datetime import date,datetime
from pathlib import Path,PurePosixPath
import csv,hashlib,io,re,zipfile
HEADERS=["game_key","date","season","away","home","away_score","home_score","source","original_game_id","holdout_flag","market_model_eligible"]
ARCHIVE_HEADERS=["game_key","physical_game_id","date","season","home","away","home_score","away_score","source","source_sha256","observed_utc","provenance","provider_event_id","source_url","receipt_sha256","start_utc"]

def require(ok,message):
    if not ok:raise ValueError(message)

def sha(raw):return hashlib.sha256(raw).hexdigest()

def parse(raw,expected,headers):
    require(isinstance(raw,bytes) and sha(raw)==expected,"source byte pin")
    reader=csv.reader(io.StringIO(raw.decode("utf-8-sig")))
    try:head=next(reader)
    except StopIteration:raise ValueError("empty metadata CSV")
    require(head==headers,"verified history schema")
    rows=[]
    for values in reader:
        require(len(values)==len(head),"metadata CSV width")
        row=dict(zip(head,values))
        require(date.fromisoformat(row["date"]).isoformat()==row["date"],"canonical metadata date")
        require(all(isinstance(row[k],str) and row[k].strip()==row[k] and row[k] for k in ("game_key","away","home","season")) and row["away"]!=row["home"],"metadata identity")
        require(row["game_key"]==row["date"]+"|"+row["away"]+"|"+row["home"],"metadata key/date/team consistency")
        rows.append(row)
    require(rows and len({r["game_key"] for r in rows})==len(rows),"empty/duplicate metadata keys")
    return rows

def team(value):return "LA Clippers" if value=="Los Angeles Clippers" else value

def identity(row):return row["date"],team(row["away"]),team(row["home"])

def label(source):
    return "ESPN_GAME_URL" if source.startswith("https://www.espn.com/nba/game/") else source

def gap(base,used):
    keys={row["game_key"] for row in base}
    return [row for row in used if not row["source"].startswith("ESPN_SCOREBOARD:") and row["game_key"] not in keys]

def inspect(requested,candidate,associated_run_at=None):
    bykey={row["game_key"]:row for row in candidate};byid=defaultdict(list)
    for row in candidate:byid[identity(row)].append(row)
    exact=alias=ambiguous=unmatched=conflicting=0;matched=[];groups={}
    for row in requested:
        group=groups.setdefault(label(row["source"]),dict(rows=0,exact_key=0,documented_alias=0,unmatched=0,ambiguous=0,conflicting_identity=0))
        group["rows"]+=1
        original=bykey.get(row["game_key"])
        if original is not None:
            if any(original[k]!=row[k] for k in ("date","season","away","home")):
                conflicting+=1;group["conflicting_identity"]+=1;continue
            exact+=1;group["exact_key"]+=1
        else:
            choices=byid[identity(row)]
            if len(choices)>1:ambiguous+=1;group["ambiguous"]+=1;continue
            if not choices:unmatched+=1;group["unmatched"]+=1;continue
            original=choices[0]
            if original["season"]!=row["season"]:
                conflicting+=1;group["conflicting_identity"]+=1;continue
            alias+=1;group["documented_alias"]+=1
        matched.append((row,original))
    observed=[];invalid=0
    for row,original in matched:
        value=original.get("observed_utc")
        if value:
            try:
                t=datetime.fromisoformat(value);require(t.utcoffset() is not None,"timezone missing")
                observed.append(t)
            except (ValueError,TypeError):invalid+=1
    run=datetime.fromisoformat(associated_run_at) if associated_run_at else None
    if run:require(run.utcoffset() is not None,"associated run timezone")
    return dict(candidate_rows=len(candidate),candidate_first=min(row["date"] for row in candidate),
        candidate_last=max(row["date"] for row in candidate),requested_extension_rows=len(requested),
        exact_key_matches=exact,documented_alias_matches=alias,matched_identity_metadata=len(matched),
        unmatched_rows=unmatched,ambiguous_rows=ambiguous,conflicting_identity_rows=conflicting,
        matching_source_labels=sum(row["source"]==original.get("source") for row,original in matched),
        candidate_source_label_empty=sum(not original.get("source") for row,original in matched),
        observed_utc_present=len(observed)+invalid,observed_utc_invalid=invalid,
        recorded_observed_first=min(observed).isoformat() if observed else None,
        recorded_observed_last=max(observed).isoformat() if observed else None,
        recorded_observed_by_associated_run=sum(t<=run for t in observed) if run else None,
        source_sha256_valid=sum(bool(re.fullmatch("[0-9a-f]{64}",original.get("source_sha256",""))) for row,original in matched),
        receipt_sha256_valid=sum(bool(re.fullmatch("[0-9a-f]{64}",original.get("receipt_sha256",""))) for row,original in matched),
        distinct_receipt_sha256=len({original["receipt_sha256"] for row,original in matched if re.fullmatch("[0-9a-f]{64}",original.get("receipt_sha256",""))}),
        provenance_present=sum(bool(original.get("provenance")) for row,original in matched),
        provider_event_id_present=sum(bool(original.get("provider_event_id")) for row,original in matched),
        source_groups=dict(sorted(groups.items())),
        status="IDENTITIES_COVERED_CONTENT_AND_RECEIPTS_UNVERIFIED" if len(matched)==len(requested) and requested else "PARTIAL_IDENTITY_COVERAGE",
        score_comparisons=0,receipt_bodies_authenticated=0,model_games_evaluated=0,certified_untouched=0)

def member_bytes(path,archive_sha256,member,member_sha256):
    p=Path(path);name=PurePosixPath(member)
    require(not name.is_absolute() and ".." not in name.parts and member.startswith("platform/live_platform/runs/") and member.endswith("/HISTORY_ASOF.csv"),"exact model-history member scope")
    with p.open("rb") as stream:require(hashlib.file_digest(stream,"sha256").hexdigest()==archive_sha256,"archive byte pin")
    with zipfile.ZipFile(p) as source:
        require(sum(info.filename==member for info in source.infolist())==1,"unique pinned history member")
        raw=source.read(member)
    require(sha(raw)==member_sha256,"history member byte pin")
    return raw
