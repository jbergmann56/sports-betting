"""Normalize a saved official NHL date response for manual pasted-board intake."""
import argparse
import datetime as dt
import hashlib
import json
from pathlib import Path
from urllib.request import Request, urlopen
from .pasted_board import CT, TEAMS

SCORE_SOURCE="NHL official score API"
SCHEDULE_SOURCE="NHL official schedule API"
# api-web.nhle.com answers Python's default urllib user agent with HTTP 403
# (GitHub Actions run 2026-12-01); identify the read-only client explicitly.
REQUEST_HEADERS={"User-Agent":"Mozilla/5.0 (sports-betting NHL schedule capture)",
                 "Accept":"application/json","Referer":"https://www.nhl.com/"}

def _source_games(obj, date):
    """Games for `date` from the score endpoint (`currentDate`/`games`) or the
    schedule endpoint (`gameWeek` list of days)."""
    if "currentDate" in obj:
        if obj.get("currentDate")!=date: raise ValueError("wrong schedule date")
        return [(date,g) for g in obj.get("games",[])]
    if isinstance(obj.get("gameWeek"),list):
        games=[(d.get("date"),g) for d in obj["gameWeek"] if d.get("date")==date for g in d.get("games",[])]
        if not games: raise ValueError("wrong schedule date or empty slate")
        return games
    raise ValueError("unsupported official schedule schema")

def normalize(raw, date, captured_utc, *, allow_partial=False, source_url=None):
    day=dt.date.fromisoformat(date)
    stamp=dt.datetime.fromisoformat(captured_utc.replace("Z","+00:00"))
    if stamp.tzinfo is None: raise ValueError("capture timezone required")
    obj=json.loads(raw)
    games=[]; ids=set(); pairs=set()
    for game_date,g in _source_games(obj,date):
        if g.get("gameDate",game_date)!=date: raise ValueError("wrong game date")
        start=dt.datetime.fromisoformat(g["startTimeUTC"].replace("Z","+00:00"))
        if start.tzinfo is None or start.astimezone(CT).date()!=day:
            raise ValueError("game outside requested Central date")
        a,h=g["awayTeam"]["abbrev"],g["homeTeam"]["abbrev"]
        gid=g["id"]
        if type(gid) is not int or gid<=0 or gid in ids or (a,h) in pairs or a==h or not {a,h}<=set(TEAMS.values()):
            raise ValueError("invalid or duplicate game identity")
        source_state=g.get("gameState")
        if g.get("gameScheduleState")!="OK" or source_state not in ("FUT","PRE","LIVE","CRIT","FINAL","OFF"):
            raise ValueError("invalid or unsupported schedule state")
        pregame=source_state in ("FUT","PRE") and stamp<start
        if not pregame and not allow_partial:
            raise ValueError("not a complete pregame slate")
        ids.add(gid);pairs.add((a,h))
        games.append(dict(away=a,home=h,start_utc=start.astimezone(dt.timezone.utc).isoformat().replace("+00:00","Z"),state="PRE" if pregame else "STARTED",official_game_id=gid,source_game_state=source_state))
    if not games: raise ValueError("empty slate")
    source_url=source_url or f"https://api-web.nhle.com/v1/score/{date}"
    result = dict(date_ct=date,full_slate_attested=True,
                source=SCHEDULE_SOURCE if "/v1/schedule/" in source_url else SCORE_SOURCE,
                source_url=source_url,
                captured_utc=captured_utc,raw_sha256=hashlib.sha256(raw).hexdigest(),
                games=sorted(games,key=lambda g:(g["start_utc"],g["official_game_id"])))
    if allow_partial:
        result["partial_update"] = True
    return result

def verify_saved(raw, schedule):
    """Check that normalized schedule is exactly derived from the saved response."""
    if schedule.get("source") not in (SCORE_SOURCE,SCHEDULE_SOURCE):
        raise ValueError("not an official schedule capture")
    expected=normalize(raw,schedule["date_ct"],schedule["captured_utc"],
                       allow_partial=schedule.get("partial_update") is True,
                       source_url=schedule.get("source_url"))
    if expected!=schedule:
        raise ValueError("official schedule evidence mismatch")
    return expected

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--date",required=True)
    p.add_argument("--output",type=Path,required=True)
    p.add_argument("--allow-partial",action="store_true",help="Retain started games as excluded schedule evidence")
    a=p.parse_args(argv)
    date=dt.date.fromisoformat(a.date).isoformat()
    request=Request(f"https://api-web.nhle.com/v1/score/{date}",headers=REQUEST_HEADERS)
    with urlopen(request,timeout=20) as response:
        raw=response.read(4_000_001)
    if len(raw)>4_000_000: raise ValueError("response too large")
    captured=dt.datetime.now(dt.timezone.utc).isoformat()
    normalized=normalize(raw,date,captured,allow_partial=a.allow_partial)
    a.output.mkdir(parents=True,exist_ok=False)
    (a.output/"official_raw.json").write_bytes(raw)
    (a.output/"schedule.json").write_text(json.dumps(normalized,indent=2),encoding="utf-8")
    return 0

if __name__=="__main__":
    raise SystemExit(main())
