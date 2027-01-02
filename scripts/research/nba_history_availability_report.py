"""ESPN-only history availability reports. Unsupported base sources never silently pass."""
from datetime import date
from decimal import Decimal,InvalidOperation
from pathlib import Path
from zoneinfo import ZoneInfo
from urllib.parse import urlparse,parse_qs
import csv,hashlib,io,json,re,sqlite3
import nba_prospective_admission as a
import nba_audit_report_binding as b
import nba_source_seal_reports as s
import nba_pinned_receipt_projection as origin

HEADERS=["game_key","date","season","away","home","away_score","home_score","source","original_game_id","holdout_flag","market_model_eligible"]
META="""SELECT capture_id,url,requested_date,retrieved_utc,body_sha256,bytes
FROM espn_result_captures WHERE capture_id LIKE ? AND sport='NBA'"""
BODY="SELECT body FROM espn_result_captures WHERE capture_id=? AND sport='NBA'"
OBS="""SELECT start_utc,game_date,completed,away_team,home_team,away_score,home_score
FROM espn_result_observations WHERE capture_id=? AND espn_game_id=? AND sport='NBA'"""
CONFLICT="SELECT detected_utc FROM espn_result_conflicts WHERE sport='NBA' AND espn_game_id=?"
EASTERN=ZoneInfo("America/New_York")
PROTOCOL="NBA_ESPN_HISTORY_AVAILABILITY_V1"

class UnsupportedHistory(ValueError):
    pass

def require(ok,message):
    if not ok:raise ValueError(message)

def team(value):
    require(isinstance(value,str) and value==value.strip() and bool(value),"team identity")
    return "LA Clippers" if value=="Los Angeles Clippers" else value

def score(value):
    if isinstance(value,dict):
        require("value" in value or "displayValue" in value,"score object")
        value=value.get("value",value.get("displayValue"))
    require(not isinstance(value,bool),"boolean score")
    try:n=Decimal(str(value))
    except (InvalidOperation,ValueError,TypeError):raise ValueError("score value")
    require(n.is_finite() and n>=0 and n==n.to_integral_value(),"noninteger/nonfinite/negative score")
    return int(n)

def parse_common_history(candidate,raw):
    require(isinstance(raw,bytes) and hashlib.sha256(raw).hexdigest()==candidate["evidence"]["history"],"history byte pin")
    reader=csv.reader(io.StringIO(raw.decode("utf-8-sig")))
    try:header=next(reader)
    except StopIteration:raise ValueError("empty history")
    require(header==HEADERS,"unsupported history schema")
    records=[]
    for values in reader:
        require(len(values)==len(HEADERS),"history row width")
        row=dict(zip(HEADERS,values));day=date.fromisoformat(row["date"])
        require(day.isoformat()==row["date"] and day<date.fromisoformat(candidate["slate_date"]),"history date cutoff")
        away,home=team(row["away"]),team(row["home"]);require(away!=home,"self matchup")
        require(row["game_key"]==row["date"]+"|"+row["away"]+"|"+row["home"],"history game key")
        start=day.year if day.month>=8 else day.year-1
        require(row["season"]==f"{start}/{start+1}","history season")
        require(row["holdout_flag"] in {"True","False"} and row["market_model_eligible"] in {"True","False"},"history flag encoding")
        score(row["away_score"]);score(row["home_score"])
        records.append(row)
    require(bool(records),"empty history")
    require(len({row["game_key"] for row in records})==len(records) and
        len({(row["date"],team(row["away"]),team(row["home"])) for row in records})==len(records),"duplicate history identities")
    last=max(row["date"] for row in records)
    require(last==candidate["history_last"] and 0<(date.fromisoformat(candidate["slate_date"])-date.fromisoformat(last)).days<=7,"history recency")
    return records

def require_scoreboard_rows(records):
    if any(not re.fullmatch(r"ESPN_SCOREBOARD:([0-9a-f]{16}|[0-9a-f]{64})",row["source"]) for row in records):
        raise UnsupportedHistory("non-ESPN or unsupported history source needs its own original-source adapter; no full-history report")
    require(all(row["holdout_flag"]=="False" and row["market_model_eligible"]=="False" for row in records),"unsupported ESPN history flags")
    require(all(re.fullmatch(r"ESPN-[0-9]+",row["original_game_id"]) for row in records),"ESPN game identifier")
    require(len({row["original_game_id"] for row in records})==len(records),"duplicate ESPN history IDs")


def parse_history(candidate,raw):
    records=parse_common_history(candidate,raw)
    require_scoreboard_rows(records)
    return records

def verify_scoreboard_subset(candidate,snapshot,history_bytes,records):
    """Verify selected ESPN rows against the ORIGINAL complete history pin. No audit report."""
    b.context(candidate)
    full=parse_common_history(candidate,history_bytes)
    require(isinstance(records,list),"selected scoreboard row collection")
    original={row["game_key"]:row for row in full}
    require(all(isinstance(row,dict) and set(row)==set(HEADERS) for row in records),"selected scoreboard row schema")
    require(len({row["game_key"] for row in records})==len(records),"duplicate selected scoreboard rows")
    require(all(row["game_key"] in original and row==original[row["game_key"]] for row in records),
            "selected scoreboard row not in original full history")
    require_scoreboard_rows(records)
    path=Path(snapshot);expected=candidate["evidence"]["snapshot"]
    require(path.is_file() and origin.file_sha256(path)==expected,"snapshot fingerprint")
    db=sqlite3.connect(path.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)
    groups={}
    for row in records:groups.setdefault(row["source"].split(":",1)[1],[]).append(row)
    captures=[];matched=[]
    try:
        db.execute("pragma query_only=on")
        run=s.one(db.execute(s.RUN,(candidate["run_id"],)).fetchall(),"selected NBA LIVE run")
        require(len(run)==2 and a.timestamp(run[0])==a.timestamp(candidate["input_cutoff"]) and
            a.timestamp(run[1])==a.timestamp(candidate["inserted"]),"history selected-run clocks")
        inputs=db.execute(s.INPUTS,(candidate["run_id"],)).fetchall()
        pins=[(p,h) for p,h in inputs if isinstance(p,str) and p.startswith("inputs/nba_history_through_")]
        pin=s.one(pins,"unique history input")
        require(pin==("inputs/nba_history_through_"+candidate["history_last"]+".csv",candidate["evidence"]["history"]),"selected history source pin")
        for ref,rows in sorted(groups.items()):
            meta=s.one(db.execute(META,(ref+"%",)).fetchall(),"unique prior capture metadata")
            require(len(meta)==6,"capture metadata schema")
            cid,url,requested,retrieved,digest,n=meta
            require(a.digest(cid) and cid.startswith(ref) and a.digest(digest) and type(n) is int and n>=0,"capture metadata values")
            require(date.fromisoformat(requested).isoformat()==requested and requested<candidate["slate_date"],"prior capture requested date")
            parsed=urlparse(url)
            require(parsed.scheme=="https" and parsed.netloc=="site.api.espn.com" and
                parsed.path=="/apis/site/v2/sports/basketball/nba/scoreboard" and
                parse_qs(parsed.query)=={"dates":[requested.replace("-","")]},"NBA scoreboard URL/date")
            require(a.timestamp(retrieved)<=a.timestamp(candidate["started"]),"score capture retrieved after scoring start")
            raw=s.one(db.execute(BODY,(cid,)).fetchall(),"capture body row")
            require(len(raw)==1 and isinstance(raw[0],(str,bytes,bytearray,memoryview)),"capture body type")
            blob=raw[0].encode() if isinstance(raw[0],str) else bytes(raw[0])
            require(len(blob)==n and hashlib.sha256(blob).hexdigest()==digest and
                hashlib.sha256(blob+retrieved.encode()).hexdigest()==cid,"capture body hash/length/identity")
            body=json.loads(blob,object_pairs_hook=b.unique_object)
            require(isinstance(body,dict) and isinstance(body.get("events"),list),"scoreboard schema")
            events=body["events"]
            require(all(isinstance(e,dict) and isinstance(e.get("id"),str) for e in events) and
                len({e["id"] for e in events})==len(events),"duplicate/invalid scoreboard IDs")
            byid={e["id"]:e for e in events}
            for row in sorted(rows,key=lambda x:x["game_key"]):
                gid=row["original_game_id"][5:]
                require(gid in byid,"history event absent")
                event=byid[gid];day=a.timestamp(event["date"]).astimezone(EASTERN).date().isoformat()
                require(day==row["date"]==requested,"score event Eastern date")
                require(a.timestamp(event["date"])<=a.timestamp(retrieved),"final observed before game start")
                comp=s.one(event["competitions"],"single score competition")
                statuses=[x["type"] for x in (event.get("status"),comp.get("status")) if x is not None]
                require(bool(statuses) and all(x.get("completed") is True and x.get("state")=="post" for x in statuses),"not completed prior final")
                teams=comp["competitors"]
                require(len(teams)==2 and {x["homeAway"] for x in teams}=={"home","away"},"score competitor identity")
                sides={x["homeAway"]:x for x in teams}
                for side in ("away","home"):
                    require(team(sides[side]["team"]["displayName"])==team(row[side]) and
                        score(sides[side]["score"])==score(row[side+"_score"]),"raw prior identity/score mismatch")
                obs=s.one(db.execute(OBS,(cid,gid)).fetchall(),"unique prior observation")
                require(len(obs)==7 and a.timestamp(obs[0])==a.timestamp(event["date"]) and
                    obs[1]==row["date"] and type(obs[2]) is int and obs[2]==1 and
                    team(obs[3])==team(row["away"]) and team(obs[4])==team(row["home"]) and
                    score(obs[5])==score(row["away_score"]) and score(obs[6])==score(row["home_score"]),"parsed prior observation mismatch")
                conflicts=db.execute(CONFLICT,(gid,)).fetchall()
                require(all(len(x)==1 and a.timestamp(x[0])>a.timestamp(candidate["started"]) for x in conflicts),"conflict known before scoring")
                matched.append(dict(game_key=row["game_key"],capture_id=cid,espn_game_id=gid))
            captures.append(dict(capture_id=cid,body_sha256=digest,bytes=n,retrieved_utc=retrieved,requested_date=requested,matched_games=len(rows)))
    finally:
        db.close()
    require(origin.file_sha256(path)==expected,"snapshot changed during history verification")
    return dict(captures=captures,matched=matched,full_history_sha256=candidate["evidence"]["history"],
                full_history_rows=len(full),selected_scoreboard_rows=len(records),
                scope="SELECTED_ESPN_SOURCE_CHECKS",produces_history_report=False)

def produce(candidate,snapshot,history_bytes,verifier_sha256):
    ctx=b.context(candidate);require(a.digest(verifier_sha256),"verifier digest")
    records=parse_history(candidate,history_bytes)
    checked=verify_scoreboard_subset(candidate,snapshot,history_bytes,records)
    captures,matched=checked["captures"],checked["matched"]
    expected=candidate["evidence"]["snapshot"]
    proof=a.canonical(dict(protocol=PROTOCOL,context_sha256=b.digest(ctx),snapshot_sha256=expected,
        history_sha256=candidate["evidence"]["history"],history_first=min(x["date"] for x in records),
        history_last=candidate["history_last"],rows=len(records),captures=captures,
        matched_games=sorted(matched,key=a.canonical),availability_cutoff=candidate["started"],
        availability_cutoff_basis="RECORDED_SCORING_START",unsupported_rows=0,
        independent_archival_and_clock_authenticity="EXTERNAL_REQUIRED",certified_untouched=0)).encode()
    kind="history_availability"
    report=a.canonical(dict(protocol=b.PROTOCOL,kind=kind,context_sha256=b.digest(ctx),
        artifacts={k:candidate["evidence"][k] for k in b.EVIDENCE},verifier_sha256=verifier_sha256,
        verification_evidence_sha256=hashlib.sha256(proof).hexdigest(),status="PASS",
        checks={k:True for k in b.CHECKS[kind]},witnesses={f:dict(value=candidate[f],
            artifact_sha256=candidate["evidence"][artifact],basis=basis) for f,(artifact,basis) in b.WITNESSES[kind].items()})).encode()
    return dict(private_report_bytes=report,private_proof_bytes=proof,
        summary=dict(category=kind,history_rows=len(records),raw_source_captures=len(captures),
            raw_and_parsed_matches=len(matched),unsupported_rows=0,certified_untouched=0),
        limitation="Complete ESPN-only supplied history verified against recorded pre-start captures. Other historical base sources require a separate adapter; original archive/clock authenticity and feature truth remain external.")
