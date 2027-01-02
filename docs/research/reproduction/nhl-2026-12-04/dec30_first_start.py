"""Verify first Dec 30 start and keep the original five forecast enrollments sealed."""
from datetime import datetime as dt, timedelta
from html import unescape
import json
from pathlib import Path
import re
import sys

import dec30_export
from count_forward import HERE, local, records, table
from november_linkage import pin, write_once

STAMP = "20261230T214706Z"
CHECK = "2026-12-30T21:47:11.514748+00:00"
PREVIOUS = "d6f603fd317da07c339ae66b8c3f59e1eb627a3004e30c921cca75256dafe21b"
GAMES = "5f1bb0af81bcecdbfa7eb1865751c83fcfd30771b81410bf8828721e99dfa082"
PAIRS = "cb3e0fd8a4d3bc78d61cf995da3cbba9eac205ba6ecc25066e0b1bc63046f239"
RECEIPTS = "dd3706e147511839c31f6c8aea74eb675398c066b412779e4bd52413d3cb3a12"
DELIVERY = "afe6aaca6d7411241054ebe3f3d994ade485b696cb096cc32c90f8795bc9c6fd"
CI = "da1d228a00c30cb67cd9df43564e39732d0d5d4a383abe47fd8e0db75a64f02c"
GAME = "2026020637"


def start(body,scheduled):
    text = " ".join(unescape(re.sub("<[^>]+>"," ",body.decode("latin1"))).split())
    assert all(x in text for x in ("WASHINGTON CAPITALS","NEW YORK ISLANDERS","December 30, 2026"))
    (hour,minute), = re.findall(r"Start (\d+):(\d\d) EST Game 0637\b",text)
    # The report uses a 12-hour clock. Accept only an unambiguous time near this start.
    assert 1<=int(hour)<=12 and 0<=int(minute)<60
    candidates = [dt.fromisoformat("2026-12-30T00:00:00-05:00")+
                  timedelta(hours=int(hour)%12+i,minutes=int(minute)) for i in (0,12)]
    actual, = [x for x in candidates if abs(x-dt.fromisoformat(scheduled))<timedelta(hours=3)]
    return actual.astimezone(dt.fromisoformat(scheduled).tzinfo)


def advance(row,state,checked,actual=None):
    assert dt.fromisoformat(row["last_check"])<dt.fromisoformat(checked)
    result = dict(row,state=state,last_check=checked)
    if actual is not None:
        assert state in ("LIVE","CRIT","OFF","FINAL")
        assert dt.fromisoformat(row["last_pregame_check"])<actual<=dt.fromisoformat(checked)
        result["status"] = "START_CONFIRMED_SETTLEMENT_SEALED"
    elif state in ("FUT","PRE") and dt.fromisoformat(checked)<dt.fromisoformat(row["start_utc"]):
        assert row["state"] in ("FUT","PRE")
        result["last_pregame_check"] = checked
    else:
        result["status"] = "PENDING_ACTUAL_START_EVIDENCE_SEALED"
    return result


def identity(g):
    return g["awayTeam"]["abbrev"],g["homeTeam"]["abbrev"],g["startTimeUTC"],g["gameScheduleState"]


def run(root):
    frozen = dec30_export.run(root)["dec30_export_pairs"]
    assert table(frozen).encode()==local(HERE/"dec30_export_pairs.csv",PAIRS)
    ci = json.loads(pin((root/dec30_export.ROOT/"github_checks.json").read_bytes(),CI))["check_runs"]
    assert len(ci)==4 and all(r["head_sha"]=="a154acc545b6e4f0ce3f3210688ca2dba81b27ff" for r in ci)
    remote = min(r["started_at"] for r in ci)
    folder = root/("NHL_WINDOW_CHECK_"+STAMP)
    receipts = json.loads(pin((folder/"receipts.json").read_bytes(),RECEIPTS))
    files = {}
    for name,r in zip(("score.json","schedule.json","jan06.json","jan13.json","GS020637.HTM"),receipts,strict=True):
        assert r["status"]==200 and r["requested"]<=r["received"]
        files[name] = pin((folder/name).read_bytes(),r["sha256"])
    league = {r["game_id"]:r for r in records(local(HERE/"prospective_totals_dec22_jan17_schedule.csv",GAMES))
              if r["league_date"]>="2026-12-30"}
    for name in ("schedule.json","jan06.json","jan13.json"):
        for day in json.loads(files[name])["gameWeek"]:
            if day["date"]>"2027-01-17":
                continue
            for g in day["games"]:
                ref = league.pop(str(g["id"]))
                assert day["date"]==ref["league_date"]
                assert identity(g)==(ref["away"],ref["home"],ref["scheduled_start_utc"],"OK")
    assert not league
    slate = json.loads(files["score.json"])["games"]
    prior = records(local(HERE/"dec30_slate_enrollment_20261230T124219Z.csv",PREVIOUS))
    assert len(slate)==len(frozen)==len(prior)==5
    history,starts = [],[]
    for row in prior:
        gid = row["id"]
        game, = [g for g in slate if str(g["id"])==gid]
        f, = [p for p in frozen if p["id"]==gid]
        assert identity(game)==(row["away"],row["home"],row["start_utc"],"OK")
        assert all(row[k]==f[k] for k in ("away","home","start_utc"))
        actual = start(files["GS020637.HTM"],row["start_utc"]) if gid==GAME else None
        cutoff = actual or dt.fromisoformat(row["start_utc"])
        assert max(dt.fromisoformat(f[k]) for k in ("delivery_received","day0_received","v15_received"))<dt.fromisoformat(remote)<cutoff
        current = advance(row,game["gameState"],CHECK,actual)
        history.append(current)
        if actual:
            source = receipts[-1]
            starts.append(dict(id=gid,away=row["away"],home=row["home"],scheduled=row["start_utc"],
                               reported=actual.isoformat(),remote=remote,settlement="SEALED",**source,
                               first_check=row["first_check"],last_pregame_check=row["last_pregame_check"],
                               last_check=source["received"],lead_seconds=int((actual-dt.fromisoformat(remote)).total_seconds()),
                               verification=current["status"]))
    # Confirm the later display is a distinct price edition. Do not derive a forecast from EV.
    msg = json.loads(pin((folder/"delivery.json").read_bytes(),DELIVERY))[0]
    assert msg["answer_id"]=="215ef93b-e6a1-59db-aea7-fd59b27ae15e"
    assert "o 6\n-108\nu 6\n-112" in msg["request"] and "Washington Capitals" in msg["request"]
    assert dt.fromisoformat(remote)<dt.fromisoformat(msg["completed"])<dt.fromisoformat(starts[0]["reported"])
    assert len(starts)==1 and sum(r["last_pregame_check"]==CHECK for r in history)==4
    return {"dec30_slate_enrollment_"+STAMP:history,"dec30_starts_2147":starts}


if __name__=="__main__":
    for name,rows in run(Path(sys.argv[1])).items():
        if "--save" in sys.argv:
            write_once(name,table(rows))
        print(name,len(rows))
