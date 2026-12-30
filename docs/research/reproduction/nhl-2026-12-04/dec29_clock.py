"""Check start times only. Do not read scoring or settlement fields."""
from datetime import datetime,timedelta,timezone
from hashlib import sha256
import json
from pathlib import Path
import re
import sys

from count_forward import HERE,local,records,table
from november_linkage import write_once

CACHE = "NHL_WINDOW_CHECK_20261230T021129Z"
REMOTE = "2026-12-29T13:27:28Z"
PINS = {"schedule.json":"c55828d857a8bf8ce27e9c915a4577dba49be2aee7cf47ff5c4ca9976de66efc",
        "2027-01-05.raw":"3bd8097abe5b12cce508c8f3aa8b9abc3f5a0e236c947e443458696a9e923a69",
        "2027-01-12.raw":"8b5b02f09c56a2820c7238e34c46b74b8c86a585f033535f3b365b51b6c19dad"}


def start(raw,key,g):
    text = raw.decode("latin1").replace("&nbsp;"," ")
    assert "Game "+key[-4:]+"<" in text
    (hours,minutes,zone), = re.findall(r"Start (\d+):(\d\d) ([A-Z]{3})",text)
    offset = g["venueUTCOffset"]
    assert dict(EST="-05:00",CST="-06:00",ABT="-06:00",MST="-07:00")[zone]==offset
    if zone=="ABT":
        assert g["homeTeam"]["abbrev"]=="CGY"
    assert hours=="7"
    actual = datetime.fromisoformat("2026-12-29T19:"+minutes+offset).astimezone(timezone.utc)
    scheduled = datetime.fromisoformat(g["startTimeUTC"])
    assert abs(actual-scheduled)<timedelta(hours=1)
    assert datetime.fromisoformat(REMOTE)<min(scheduled,actual)
    return actual.isoformat()


def check(root):
    folder = root/CACHE
    days = [d for name,pin in PINS.items() for d in json.loads(local(folder/name,pin))["gameWeek"]
            if d["date"]<="2027-01-17"]
    games = {str(g["id"]):g for d in days for g in d["games"]}
    prior = {x["game_id"]:x for x in records((HERE/"prospective_totals_dec22_jan17_schedule.csv").read_bytes())
             if x["league_date"]>="2026-12-29"}
    assert len(days)==20 and len(games)==len(prior)==sum(len(d["games"]) for d in days)==150
    for key,g in games.items():
        a = prior[key]
        assert g["gameScheduleState"]==a["schedule_state"]=="OK"
        assert (g["awayTeam"]["abbrev"],g["homeTeam"]["abbrev"],g["startTimeUTC"])==(
            a["away"],a["home"],a["scheduled_start_utc"])
    native = records(local(HERE/"dec29_native_pairs.csv",
                     "83fcce803d16f8cdc3a53ed6b6bb30335bad11493a1dbfb9be60b662b7397eb8"))
    watch = records((HERE/"dec29_slate_enrollment_20261230T021129Z.csv").read_bytes())
    official = json.loads(local(folder/"score.json","fa5dbc9d13ecde15ceb23ea7000619a8d41ade3c16a852f092267e9fd501fe2c"))
    assert len(watch)==len(native)==len(official["games"])==11
    reports = []
    for r in watch:
        key = r["id"]
        pair, = [p for p in native if p["id"]==key]
        info, = [g for g in official["games"] if str(g["id"])==key]
        assert r["state"]==info["gameState"]
        assert all(r[k]==pair[k] for k in ("away","home","start_utc"))
        assert pair["registered"]<REMOTE<r["last_pregame_check"]<r["start_utc"]
        if r["state"] in ("PRE","FUT"):
            assert r["last_pregame_check"]==r["last_check"]
            continue
        assert r["state"]=="LIVE" and r["last_check"]>r["start_utc"]
        meta = json.loads((folder/(key+".meta.json")).read_bytes())
        assert meta["url"]=="https://www.nhl.com/scores/htmlreports/20262027/GS"+key[4:]+".HTM"
        assert meta["status"]==200 and meta["requested"]<=meta["received"]
        raw = (folder/(key+".raw")).read_bytes()
        assert sha256(raw).hexdigest()==meta["sha256"]
        actual = start(raw,key,games[key])
        assert r["last_pregame_check"]<actual<meta["received"]
        reports.append(dict(id=key,away=r["away"],home=r["home"],scheduled=r["start_utc"],
                            reported=actual,remote=REMOTE,settlement="SEALED",**meta))
    assert len(reports)==9
    return reports


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Assertions required")
    write_once("dec29_starts_0211",table(check(Path(sys.argv[1]))))
