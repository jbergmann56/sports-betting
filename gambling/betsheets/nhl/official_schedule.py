"""Normalize a saved official NHL date response for manual pasted-board intake."""
import argparse
import datetime as dt
import hashlib
import json
from pathlib import Path
from urllib.request import Request, urlopen
from .pasted_board import CT, TEAMS

def normalize(raw, date, captured_utc, *, source_url=None):
    requested_day=dt.date.fromisoformat(date)
    stamp=dt.datetime.fromisoformat(captured_utc.replace("Z","+00:00"))
    if stamp.tzinfo is None: raise ValueError("capture timezone required")
    obj=json.loads(raw)
    if obj.get("currentDate") is not None:
        if obj.get("currentDate")!=date: raise ValueError("wrong schedule date")
        source_games=[(date,g) for g in obj.get("games",[])]
    elif isinstance(obj.get("gameWeek"), list):
        source_games=[]
        for week_day in obj["gameWeek"]:
            day_date=week_day.get("date")
            if day_date==date:
                source_games.extend((day_date,g) for g in week_day.get("games",[]))
        if not source_games: raise ValueError("wrong schedule date or empty slate")
    else:
        raise ValueError("unsupported official schedule schema")
    games=[]; ids=set(); pairs=set()
    for game_date,g in source_games:
        if g.get("gameDate",game_date)!=date: raise ValueError("wrong game date")
        start=dt.datetime.fromisoformat(g["startTimeUTC"].replace("Z","+00:00"))
        if start.tzinfo is None or start.astimezone(CT).date()!=requested_day:
            raise ValueError("game outside requested Central date")
        a,h=g["awayTeam"]["abbrev"],g["homeTeam"]["abbrev"]
        gid=g["id"]
        if type(gid) is not int or gid<=0 or gid in ids or (a,h) in pairs or a==h or not {a,h}<=set(TEAMS.values()):
            raise ValueError("invalid or duplicate game identity")
        if g.get("gameState") not in ("FUT","PRE") or g.get("gameScheduleState")!="OK" or stamp>=start:
            raise ValueError("not a complete pregame slate")
        ids.add(gid);pairs.add((a,h))
        games.append(dict(away=a,home=h,start_utc=start.astimezone(dt.timezone.utc).isoformat().replace("+00:00","Z"),state="PRE",official_game_id=gid,source_game_state=g["gameState"]))
    if not games: raise ValueError("empty slate")
    source_url=source_url or f"https://api-web.nhle.com/v1/score/{date}"
    source_name="NHL official schedule API" if "/schedule/" in source_url else "NHL official score API"
    return dict(date_ct=date,full_slate_attested=True,source=source_name,
                source_url=source_url,
                captured_utc=captured_utc,raw_sha256=hashlib.sha256(raw).hexdigest(),
                games=sorted(games,key=lambda g:(g["start_utc"],g["official_game_id"])))

def verify_saved(raw, schedule):
    """Check that normalized schedule is exactly derived from the saved response."""
    if schedule.get("source")!="NHL official score API":
        raise ValueError("not an official schedule capture")
    expected=normalize(raw,schedule["date_ct"],schedule["captured_utc"],source_url=schedule.get("source_url"))
    if expected!=schedule:
        raise ValueError("official schedule evidence mismatch")
    return expected

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--date",required=True)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args(argv)
    date=dt.date.fromisoformat(a.date).isoformat()
    source_url=f"https://api-web.nhle.com/v1/schedule/{date}"
    # api-web.nhle.com rejects Python's default urllib user agent with 403;
    # identify the read-only client explicitly while retaining the raw body.
    request=Request(source_url,headers={"User-Agent":"sports-betting-plan-b/1.0","Accept":"application/json"})
    with urlopen(request,timeout=20) as response:
        raw=response.read(4_000_001)
    if len(raw)>4_000_000: raise ValueError("response too large")
    captured=dt.datetime.now(dt.timezone.utc).isoformat()
    normalized=normalize(raw,date,captured,source_url=source_url)
    a.output.mkdir(parents=True,exist_ok=False)
    (a.output/"official_raw.json").write_bytes(raw)
    (a.output/"schedule.json").write_text(json.dumps(normalized,indent=2),encoding="utf-8")
    return 0

if __name__=="__main__":
    raise SystemExit(main())
