"""Audit original actual-phase schedule and compatibility transform."""
import csv,hashlib,json,sys
from collections import Counter
from datetime import datetime,timezone
from pathlib import Path
ACTUAL="456f8dfae41886df54a564dcc1119ef291bd20af220daf17e7f0f8c1393ea580"
RECEIPTS="93235136dbd8957bc7cb6697cae4e2cbc4385be0a02254f92d0faecd4f828adf"
def sha(b):return hashlib.sha256(b).hexdigest()
def utc(s):
    d=datetime.fromisoformat(s.replace("Z","+00:00"))
    if d.utcoffset() is None:raise ValueError("missing timezone")
    return d.astimezone(timezone.utc)
def index(rows):
    out={r["game_id"]:r for r in rows}
    if len(out)!=len(rows):raise ValueError("duplicate game")
    return out
def compare(actual,compat):
    if actual.keys()!=compat.keys():raise ValueError("population mismatch")
    changed=Counter()
    for k,a in actual.items():
        c=compat[k]
        if set(c)!=set(a)|{"actual_season_phase"}:raise ValueError("schema")
        if c["actual_season_phase"]!=a["season_type"] or c["season_type"]!="regular":raise ValueError("phase")
        for field in a:
            if a[field]!=c[field]:
                changed[field]+=1
                if field!="season_type":raise ValueError("altered "+field)
    return dict(changed)
def audit(inputs,origin):
    raw=(inputs/"schedule_research_week16_v2.csv").read_bytes()
    if sha(raw)!=ACTUAL:raise ValueError("wrong actual schedule")
    receipt=json.loads((origin/"run_receipt.json").read_bytes())
    if receipt["actual_schedule_sha256"]!=ACTUAL:raise ValueError("receipt schedule")
    cb=(origin/"model_compatibility_schedule.csv").read_bytes()
    if sha(cb)!=receipt["files"]["model_compatibility_schedule.csv"]:raise ValueError("changed compatibility")
    actual=index(list(csv.DictReader(raw.decode("utf-8-sig").splitlines())))
    compat=index(list(csv.DictReader(cb.decode("utf-8-sig").splitlines())))
    changed=compare(actual,compat)
    rb=(inputs/"source_receipts.json").read_bytes()
    if sha(rb)!=RECEIPTS:raise ValueError("changed source receipts")
    sources=json.loads(rb);events={};source_info=[]
    for r in sources:
        name="espn_"+r["day"]+".json" if "day" in r else "espn_event_"+r["event_id"]+".json"
        b=(inputs/name).read_bytes()
        if sha(b)!=r["sha256"]:raise ValueError("changed source "+name)
        obj=json.loads(b);es=obj["events"] if "events" in obj else [obj["header"]]
        if "events" in r and len(es)!=r["events"]:raise ValueError("source count")
        for e in es:
            if e["id"] in events:raise ValueError("duplicate source")
            events[e["id"]]=(e,name)
        source_info.append(dict(name=name,**r))
    clocks=[];field_matches=0
    for key,(e,name) in events.items():
        a=actual[key];comp,=e["competitions"]
        t=comp["status"]["type"]
        if not t["completed"] or t["name"]!="STATUS_FINAL" or a["completed"]!="True":raise ValueError("final input status")
        sides={c["homeAway"]:c for c in comp["competitors"]}
        if len(comp["competitors"])!=2 or set(sides)!={"away","home"}:raise ValueError("orientation")
        for side in ("away","home"):
            c=sides[side]
            if int(float(a[side+"_id"]))!=int(c["team"]["id"]):raise ValueError("team ID")
            if float(a[side+"_points"])!=float(c["score"]):raise ValueError("source score mismatch")
            field_matches+=1
        source_start=e.get("date") or comp.get("date")
        cutoff=receipt["feature_receipt"]["cutoff"]
        clocks.append(dict(game_id=key,week=a["week"],source_file=name,
            retained_start=a["start_date"],source_start=source_start,
            retained_tbd=a["start_time_tbd"]=="True",
            exact_start_agrees=utc(a["start_date"])==utc(source_start) if source_start else None,
            retained_before_cutoff=utc(a["start_date"])<utc(cutoff),
            source_before_cutoff=utc(source_start)<utc(cutoff) if source_start else None))
    target=[r for r in actual.values() if r["week"]=="16"]
    if len(actual)!=819 or len(target)!=48 or len(events)!=76:raise ValueError("coverage")
    if any(r["completed"]!="False" or r["away_points"] or r["home_points"] for r in target):raise ValueError("target outcomes populated")
    return dict(actual_sha256=ACTUAL,compatibility_sha256=sha(cb),source_receipts_sha256=RECEIPTS,
        rows=len(actual),phases=dict(Counter(r["season_type"] for r in actual.values())),
        targets=len(target),changed_fields=changed,source_responses=len(sources),source_events=len(events),
        matched_score_fields=field_matches,clocks=clocks,
        clock_counts=dict(Counter(("TBD" if r["retained_tbd"] else "NON_TBD")+"/"+("AGREES" if r["exact_start_agrees"] else "DIFFERS") for r in clocks)),
        source_observed_first=min(r["retrieved_utc"] for r in sources),
        source_observed_last=max(r["retrieved_utc"] for r in sources),sources=source_info,
        feature_receipt=receipt["feature_receipt"],model_fits=0,new_performance_games=0,prospective_admissions=0)
if __name__=="__main__":
    print(json.dumps(audit(Path(sys.argv[1]),Path(sys.argv[2])),indent=2,allow_nan=False))
