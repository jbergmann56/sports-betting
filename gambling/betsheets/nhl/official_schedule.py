"""Normalize a saved official NHL date response for manual pasted-board intake."""
import argparse
import datetime as dt
import hashlib
import json
from pathlib import Path
from urllib.request import urlopen
from .pasted_board import CT, TEAMS

def normalize(raw, date, captured_utc):
    day=dt.date.fromisoformat(date)
    stamp=dt.datetime.fromisoformat(captured_utc.replace("Z","+00:00"))
    if stamp.tzinfo is None: raise ValueError("capture timezone required")
    obj=json.loads(raw)
    if obj.get("currentDate")!=date: raise ValueError("wrong schedule date")
    games=[]; ids=set(); pairs=set()
    for g in obj["games"]:
        if g.get("gameDate")!=date: raise ValueError("wrong game date")
        start=dt.datetime.fromisoformat(g["startTimeUTC"].replace("Z","+00:00"))
        if start.tzinfo is None or start.astimezone(CT).date()!=day:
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
    return dict(date_ct=date,full_slate_attested=True,source="NHL official score API",
                source_url=f"https://api-web.nhle.com/v1/score/{date}",
                captured_utc=captured_utc,raw_sha256=hashlib.sha256(raw).hexdigest(),
                games=sorted(games,key=lambda g:(g["start_utc"],g["official_game_id"])))

def verify_saved(raw, schedule):
    """Check that normalized schedule is exactly derived from the saved response."""
    if schedule.get("source")!="NHL official score API":
        raise ValueError("not an official schedule capture")
    expected=normalize(raw,schedule["date_ct"],schedule["captured_utc"])
    if expected!=schedule:
        raise ValueError("official schedule evidence mismatch")
    return expected

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--date",required=True)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args(argv)
    date=dt.date.fromisoformat(a.date).isoformat()
    with urlopen(f"https://api-web.nhle.com/v1/score/{date}",timeout=20) as response:
        raw=response.read(4_000_001)
    if len(raw)>4_000_000: raise ValueError("response too large")
    captured=dt.datetime.now(dt.timezone.utc).isoformat()
    normalized=normalize(raw,date,captured)
    a.output.mkdir(parents=True,exist_ok=False)
    (a.output/"official_raw.json").write_bytes(raw)
    (a.output/"schedule.json").write_text(json.dumps(normalized,indent=2),encoding="utf-8")
    return 0

if __name__=="__main__":
    raise SystemExit(main())
