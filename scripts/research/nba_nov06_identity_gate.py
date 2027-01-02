"""Official NBA identity and final-source coverage. No forecast-error calculation."""
import copy
import csv
import datetime
import hashlib
import io
import json
import math
import sqlite3
from pathlib import Path
from zipfile import ZipFile
from zoneinfo import ZoneInfo
DB="0e903234109cf8f44f04fcbdde4b5b7b720ba1483b3c1e18c2a29735e742dc0f"
ZIP="09a2c9837121da564771beea093705cbe406bf790ebf6cea07708f44699813ef"
BODY="a4e5d91aeb6f82606a57d6003c2a20887b15c447861892c982cfda4110ea6232"
URL="https://site.api.espn.com/apis/site/v2/sports/basketball/nba/scoreboard?dates=20261106&limit=1000"


def check(ok,message):
    if not ok:raise ValueError(message)


def sha(b):return hashlib.sha256(b).hexdigest()


def aware(s):
    t=datetime.datetime.fromisoformat(s.replace("Z","+00:00"))
    check(t.utcoffset() is not None,"naive timestamp")
    return t


def classify(event,day,away,home):
    check(len(event["competitions"])==1,"competition ambiguity")
    competitors=event["competitions"][0]["competitors"]
    a=[x for x in competitors if x.get("homeAway")=="away"]
    h=[x for x in competitors if x.get("homeAway")=="home"]
    check(len(a)==len(h)==1,"side ambiguity")
    a,h=a[0],h[0]
    local=aware(event["date"]).astimezone(ZoneInfo("America/Chicago")).date().isoformat()
    check((local,a["team"]["displayName"],h["team"]["displayName"])==(day,away,home),"identity")
    ids=(str(event["id"]),str(a["team"]["id"]),str(h["team"]["id"]))
    check(all(ids) and ids[1]!=ids[2],"provider IDs")
    final=event["status"]["type"]
    if final["name"]!="STATUS_FINAL" or final["completed"] is not True:return "nonfinal",ids
    scores=[float(x["score"]) for x in [a,h]]
    if not all(math.isfinite(s) and s>=0 and s.is_integer() for s in scores) or scores[0]==scores[1]:
        return "invalid_final_scores",ids
    return "official_final_valid",ids


def match(board,payload):
    events=payload["events"];records=[];used=set();boardkeys=set()
    for r in board:
        key=("2026-11-06",r["away"],r["home"])
        check(key not in boardkeys,"duplicate candidate");boardkeys.add(key)
        found=[]
        for e in events:
            if len(e.get("competitions",[]))!=1:continue
            c=e["competitions"][0].get("competitors",[])
            a=[x for x in c if x.get("homeAway")=="away"];h=[x for x in c if x.get("homeAway")=="home"]
            if len(a)!=1 or len(h)!=1:continue
            if (a[0]["team"]["displayName"],h[0]["team"]["displayName"])==key[1:]:
                found.append(e)
        if len(found)!=1:
            records.append(dict(date=key[0],away=key[1],home=key[2],
                                status="missing" if not found else "ambiguous"))
            continue
        status,ids=classify(found[0],*key)
        check(ids[0] not in used,"reused provider event");used.add(ids[0])
        records.append(dict(date=key[0],away=key[1],home=key[2],status=status,
                            official_game_id=ids[0],away_provider_id=ids[1],home_provider_id=ids[2]))
    return records


def audit(database,archive,body,receipt):
    db=Path(database);raw=Path(body).read_bytes();meta=json.loads(Path(receipt).read_bytes())
    check(sha(db.read_bytes())==DB and sha(Path(archive).read_bytes())==ZIP,"input pins")
    check(sha(raw)==BODY and len(raw)==216315 and meta["sha256"]==BODY and
          meta["status"]==200 and meta["bytes"]==len(raw) and meta["url"]==URL and
          meta["original_capture"] is False,"receipt")
    aware(meta["request_started_utc"])
    with ZipFile(archive) as z:
        board=list(csv.DictReader(io.StringIO(z.read("quotes/nba_game_lines.csv").decode())))
    check(len(board)==9 and len({r["event_id"] for r in board})==9,"cohort")
    c=sqlite3.connect(db.resolve().as_uri()+"?mode=ro",uri=True)
    try:
        c.execute("pragma query_only=on")
        queries={
            "official_result_rows":"""select count(*) from official_result_rows r join official_result_captures c using(capture_id) where c.sport='NBA' and r.game_date=?""",
            "official_result_captures":"select count(*) from official_result_captures where sport='NBA' and date_ct=?",
            "official_game_results":"select count(*) from official_game_results where sport='NBA' and game_date=?",
            "espn_result_observations":"select count(*) from espn_result_observations where sport='NBA' and game_date=?",
            "espn_result_captures":"select count(*) from espn_result_captures where sport='NBA' and requested_date=?"}
        retained={k:c.execute(q,("2026-11-06",)).fetchone()[0] for k,q in queries.items()}
    finally:c.close()
    payload=json.loads(raw);records=match(board,payload)
    check(sha(db.read_bytes())==DB,"database unchanged")
    return dict(evidence_class="new retrospective official ESPN receipt; original capture unavailable",
                database_sha256=DB,quote_archive_sha256=ZIP,body_sha256=BODY,body_bytes=len(raw),
                endpoint=URL,request_started_utc=meta["request_started_utc"],
                retained_body_library_id="libfile_e740c0592acc819192a2642a051501fb",
                retained_receipt_library_id="libfile_5523459cfd648191a7baa865cfc63b05",
                original_capture=False,retained_date_counts=retained,official_events=len(payload["events"]),
                candidates=len(board),coverage={s:sum(r["status"]==s for r in records) for s in
                ["official_final_valid","nonfinal","invalid_final_scores","missing","ambiguous"]},
                records=records,forecast_errors_computed=False,new_evaluation_games=0,new_certified_oos_games=0)


def validate(database,archive,body,receipt):
    result=audit(database,archive,body,receipt)
    check(result==audit(database,archive,body,receipt),"repeat")
    e=dict(id="1",date="2026-11-07T01:00:00Z",competitions=[dict(competitors=[
        dict(homeAway="away",team=dict(id="2",displayName="A"),score="90"),
        dict(homeAway="home",team=dict(id="3",displayName="B"),score="100")])],
        status=dict(type=dict(name="STATUS_FINAL",completed=True)))
    b=[dict(away="A",home="B")]
    check(match(b,dict(events=[e]))[0]["status"]=="official_final_valid","positive")
    cases=[]
    for kind in ["missing","duplicate","alias","nonfinal","invalid"]:
        x=copy.deepcopy(e)
        if kind=="alias":x["competitions"][0]["competitors"][0]["team"]["displayName"]="Alias"
        if kind=="nonfinal":x["status"]["type"]=dict(name="STATUS_SCHEDULED",completed=False)
        if kind=="invalid":x["competitions"][0]["competitors"][0]["score"]="nan"
        events=[] if kind=="missing" else [x,x] if kind=="duplicate" else [x]
        status=match(b,dict(events=events))[0]["status"]
        expected={"missing":"missing","duplicate":"ambiguous","alias":"missing","nonfinal":"nonfinal","invalid":"invalid_final_scores"}[kind]
        check(status==expected,"fixture "+kind);cases.append(kind)
    bad=copy.deepcopy(e);bad["date"]="2026-11-08T01:00:00Z"
    try:match(b,dict(events=[bad]))
    except ValueError:cases.append("wrong local date")
    else:raise AssertionError("wrong date")
    result["tests"]=dict(deterministic=True,database_unchanged=True,positive_fixtures=1,
                         negative_fixtures=cases)
    return result
