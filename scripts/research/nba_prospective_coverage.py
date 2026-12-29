"""Outcome-blind research coverage by Central slate date. No model or admission changes."""
from collections import Counter
from datetime import date, datetime, timedelta
import json
import re
from zoneinfo import ZoneInfo

FIRST=date(2026,12,29)
LAST=date(2027,1,25)
CENTRAL=ZoneInfo("America/Chicago")
FIELDS={"run_id","slate_date","input_cutoff","manifest_sha256"}

def clock(value):
    if not isinstance(value,str):
        raise ValueError("clock type")
    result=datetime.fromisoformat(value)
    if result.utcoffset() is None:
        raise ValueError("timezone required")
    return result

def slate(value):
    if not isinstance(value,str):
        raise ValueError("slate type")
    result=date.fromisoformat(value)
    if result.isoformat()!=value:
        raise ValueError("canonical slate date required")
    return result

def coverage(records, snapshot_at, asof_at):
    """Summarize supplied manifest metadata only; never infer full slate/game coverage."""
    snapshot,asof=clock(snapshot_at),clock(asof_at)
    if snapshot>asof:
        raise ValueError("snapshot after report")
    if not isinstance(records,list):
        raise ValueError("metadata list required")
    seen={}
    duplicates=0
    for record in records:
        if not isinstance(record,dict) or set(record)!=FIELDS:
            raise ValueError("manifest-only metadata required")
        rid=record["run_id"]
        if not isinstance(rid,str) or not rid.strip() or rid!=rid.strip():
            raise ValueError("run identity")
        slate(record["slate_date"])
        cut=clock(record["input_cutoff"])
        if cut>snapshot:
            raise ValueError("input cutoff after snapshot")
        if not isinstance(record["manifest_sha256"],str) or not re.fullmatch("[0-9a-f]{64}",record["manifest_sha256"]):
            raise ValueError("manifest fingerprint")
        canonical=json.dumps(record,sort_keys=True,separators=(",",":"))
        if rid in seen:
            if seen[rid]!=canonical:
                raise ValueError("conflicting run metadata")
            duplicates+=1
        seen[rid]=canonical
    unique=[json.loads(v) for v in seen.values()]
    counts=Counter(r["slate_date"] for r in unique if FIRST<=slate(r["slate_date"])<=LAST)
    source_day=snapshot.astimezone(CENTRAL).date()
    today=asof.astimezone(CENTRAL).date()
    days=[]
    for i in range((LAST-FIRST).days+1):
        day=FIRST+timedelta(days=i)
        wall="FUTURE" if day>today else "CURRENT" if day==today else "PAST"
        state=("MANIFEST_PRESENT_UNAUDITED" if counts[str(day)] else
               "BEYOND_SNAPSHOT_DATE" if day>source_day else
               "SNAPSHOT_DAY_UNSEEN" if day==source_day else "PAST_SNAPSHOT_DAY_UNSEEN")
        days.append(dict(slate_date=str(day),wall_calendar=wall,source_coverage=state,
                         supplied_manifest_runs=counts[str(day)]))
    return dict(window_first=str(FIRST),window_last=str(LAST),window_days=len(days),
        snapshot_at=snapshot.isoformat(),asof_at=asof.isoformat(),
        snapshot_central_date=str(source_day),report_central_date=str(today),
        snapshot_age_hours=(asof-snapshot).total_seconds()/3600,
        supplied_unique_runs=len(unique),exact_duplicate_records=duplicates,
        target_manifest_runs=sum(counts.values()),target_dates_with_manifests=len(counts),
        outside_window_runs=len(unique)-sum(counts.values()),
        wall_calendar_counts=dict(sorted(Counter(d["wall_calendar"] for d in days).items())),
        source_coverage_counts=dict(sorted(Counter(d["source_coverage"] for d in days).items())),
        days=days,admission_evaluation="NOT_PERFORMED",outcomes_read=0,
        limitation="Manifest presence does not prove complete game coverage, authenticated source timing, eligibility or outcomes. Unseen dates do not establish capture failure.")
