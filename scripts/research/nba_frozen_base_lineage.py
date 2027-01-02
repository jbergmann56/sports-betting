"""Read-only frozen-base input lineage. No model forecasts, grades or target-final queries."""
from collections import Counter
from datetime import date
from decimal import Decimal,InvalidOperation
from pathlib import Path
import csv,hashlib,io,json,re,sqlite3
import nba_prospective_admission as a
import nba_pinned_receipt_projection as origin

HEADERS=["game_key","date","season","away","home","away_score","home_score","source","original_game_id","holdout_flag","market_model_eligible"]
CORE=("game_key","date","season","away","home","away_score","home_score")
RUNS="""SELECT i.run_id,m.input_cutoff_utc,m.created_utc FROM md_run_inputs i
JOIN md_model_runs m USING(run_id) WHERE i.stage_path=? AND i.source_sha256=?
AND m.sport='NBA' AND m.run_kind='LIVE'"""
META="SELECT bytes,registered_utc,provenance FROM md_source_files WHERE sha256=?"

def require(ok,message):
    if not ok:raise ValueError(message)

def sha(raw):return hashlib.sha256(raw).hexdigest()

def blob_id(raw):return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()

def number(value):
    try:n=Decimal(value)
    except (InvalidOperation,ValueError,TypeError):raise ValueError("score syntax")
    require(n.is_finite() and n>=0 and n==n.to_integral_value(),"score domain")
    return n

def parse(raw):
    require(isinstance(raw,bytes),"raw CSV bytes")
    reader=csv.reader(io.StringIO(raw.decode("utf-8-sig")))
    try:head=next(reader)
    except StopIteration:raise ValueError("empty CSV")
    require(head==HEADERS,"history schema")
    rows=[]
    for values in reader:
        require(len(values)==len(head),"history width")
        row=dict(zip(head,values))
        require(date.fromisoformat(row["date"]).isoformat()==row["date"],"history date")
        require(all(isinstance(row[k],str) and row[k] for k in ("game_key","away","home","source")) and row["away"]!=row["home"],"history identity")
        number(row["away_score"]);number(row["home_score"]);rows.append(row)
    require(bool(rows) and len({row["game_key"] for row in rows})==len(rows),"empty/duplicate game keys")
    return rows

def authenticate_base(raw,descriptor):
    fields={"repository","path","commit","recorded_commit_utc","blob_sha","bytes","sha256"}
    require(isinstance(descriptor,dict) and set(descriptor)==fields,"Git descriptor fields")
    require(all(isinstance(descriptor[k],str) and re.fullmatch("[0-9a-f]{40}",descriptor[k]) for k in ("commit","blob_sha")),"Git object identifiers")
    require(a.digest(descriptor["sha256"]) and type(descriptor["bytes"]) is int and
        descriptor["bytes"]==len(raw) and sha(raw)==descriptor["sha256"] and blob_id(raw)==descriptor["blob_sha"],"immutable Git base byte identity")
    a.timestamp(descriptor["recorded_commit_utc"])
    return parse(raw)

def source_label(value):
    if value.startswith("ESPN_SCOREBOARD:"):return "ESPN_SCOREBOARD"
    if value.startswith("https://www.espn.com/nba/game/"):return "ESPN_GAME_URL"
    if value.startswith("https://www.basketball-reference.com/"):return "BASKETBALL_REFERENCE_URL"
    return value

def compare(base,used,cutoff):
    require(date.fromisoformat(cutoff).isoformat()==cutoff,"slate cutoff")
    require(all(row["date"]<cutoff for row in (*base,*used)),"nonprior history")
    reference={row["game_key"]:row for row in base}
    non_espn=[row for row in used if not row["source"].startswith("ESPN_SCOREBOARD:")]
    exact=semantic=missing=0;columns=Counter();groups={};missing_dates=[]
    for row in non_espn:
        group=groups.setdefault(source_label(row["source"]),dict(rows=0,exact_matches=0,semantic_matches=0,missing_keys=0))
        group["rows"]+=1
        original=reference.get(row["game_key"])
        if original is None:missing+=1;group["missing_keys"]+=1;missing_dates.append(row["date"]);continue
        differences=[key for key in HEADERS if row[key]!=original[key]]
        columns.update(differences)
        match=not differences
        same=all(number(row[k])==number(original[k]) if k.endswith("_score") else row[k]==original[k] for k in CORE)
        exact+=match;semantic+=same;group["exact_matches"]+=match;group["semantic_matches"]+=same
    status="EXACT_BASE_ROWS_CONFIRMED" if non_espn and exact==len(non_espn) else "SEMANTIC_INPUTS_ONLY" if non_espn and semantic==len(non_espn) else "PARTIAL_OR_UNMATCHED"
    return dict(base_rows=len(base),base_first=min(r["date"] for r in base),base_last=max(r["date"] for r in base),
        base_source_labels=dict(sorted(Counter(source_label(r["source"]) for r in base).items())),
        used_rows=len(used),used_first=min(r["date"] for r in used),used_last=max(r["date"] for r in used),
        used_source_labels=dict(sorted(Counter(source_label(r["source"]) for r in used).items())),
        non_ESPN_rows=len(non_espn),non_ESPN_exact_matches=exact,non_ESPN_semantic_matches=semantic,
        non_ESPN_missing_keys=missing,non_ESPN_nonexact_rows=len(non_espn)-exact,
        differing_columns=dict(sorted(columns.items())),source_groups=dict(sorted(groups.items())),status=status,
        candidate_model_input_fields=len(non_espn)*len(CORE),compared_model_input_fields=(len(non_espn)-missing)*len(CORE),
        uncovered_first=min(missing_dates) if missing_dates else None,uncovered_last=max(missing_dates) if missing_dates else None,
        ESPN_rows_not_source_reaudited=len(used)-len(non_espn),
        model_games_evaluated=0,certified_untouched=0)

def audit(snapshot,expected_snapshot,base_bytes,history_bytes,base_descriptor,history_path,slate_date):
    base=authenticate_base(base_bytes,base_descriptor);used=parse(history_bytes)
    require(isinstance(history_path,str) and history_path=="inputs/nba_history_through_"+max(row["date"] for row in used)+".csv","history input path/date")
    path=Path(snapshot);require(a.digest(expected_snapshot) and origin.file_sha256(path)==expected_snapshot,"snapshot fingerprint")
    source=sha(history_bytes)
    db=sqlite3.connect(path.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)
    try:
        db.execute("pragma query_only=on")
        runs=db.execute(RUNS,(history_path,source)).fetchall()
        require(bool(runs) and len({row[0] for row in runs})==len(runs),"history source input membership")
        meta=db.execute(META,(source,)).fetchall();require(len(meta)==1 and len(meta[0])==3,"history source metadata")
        require(type(meta[0][0]) is int and meta[0][0]==len(history_bytes),"history source length")
        registered=a.timestamp(meta[0][1])
        require(all(len(row)==3 and a.timestamp(base_descriptor["recorded_commit_utc"])<a.timestamp(row[1]) and
            registered<=a.timestamp(row[2]) for row in runs),"recorded base/input availability")
    finally:db.close()
    require(origin.file_sha256(path)==expected_snapshot,"snapshot changed")
    result=compare(base,used,slate_date)
    return dict(protocol="NBA_FROZEN_BASE_LINEAGE_V1",base_descriptor=base_descriptor,
        snapshot_sha256=expected_snapshot,history_sha256=source,history_bytes=len(history_bytes),
        history_path=history_path,retrospective_slate_date=slate_date,source_run_references=len(runs),
        recorded_input_cutoff_first=min(row[1] for row in runs),recorded_input_cutoff_last=max(row[1] for row in runs),
        recorded_history_registration_utc=meta[0][1],source_metadata_provenance=meta[0][2],result=result,
        evidence_class="RETROSPECTIVE_FROZEN_INPUT_LINEAGE_NOT_MODEL_VALIDATION",
        limitation="Git descriptor provenance is independently retrieved outside this function;recorded commit/source clocks do not attest original fit membership or independent wall time. Exact base equality does not independently reauthenticate original official scores.")
