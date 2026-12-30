"""Finish December 29 start verification using game headers only. Outcomes stay sealed."""
from datetime import datetime, timedelta
from hashlib import sha256
import json
from pathlib import Path
import re
import sys

from count_forward import HERE, local, records, table
from dec29_clock import REMOTE, check
from november_linkage import write_once

STAMP = "20261230T031124Z"
PINS = {"2026020635":"b0f5074070dbe2090f64a991ec7d6917a42ba56120375086a148f2b0839756f0",
        "2026020636":"21146f5a430ad1a57165e96cf2eb6102d387f83c93413b33beabd7b94bf3ac5b"}
dt = datetime.fromisoformat


def pacific(key,body,offset,scheduled):
    assert key in PINS and offset=="-08:00"
    text = body.decode("latin1").replace("&nbsp;"," ")
    assert "Game "+key[-4:]+"<" in text
    (h,m), = re.findall(r"Start ([67]):([0-5]\d) PST<",text)
    actual = dt("2026-12-29T"+str(12+int(h))+":"+m+offset).astimezone(dt(REMOTE).tzinfo)
    assert abs(actual-dt(scheduled))<timedelta(hours=1)
    return actual.isoformat()


def run(root):
    if not __debug__:
        raise RuntimeError("Assertions required")
    earlier = local(HERE/"dec29_starts_0211.csv","d9bd4b463f4ba22de76ae3b7f8dfc9f409622dbdc0a2c4910d89a70acd80219e")
    assert table(check(root)).encode()==earlier
    reports = {r["id"]:r for r in records(earlier)}
    folder = root/("NHL_WINDOW_CHECK_"+STAMP)
    slate = json.loads(local(folder/"schedule.json","ac60263a635786aa0f015335869a8c1f72c43b790e7b6977f321643d71a2b99f"))
    status = json.loads(local(folder/"score.json","87b6a040995de5690342a6e214769fb2842368f6ce1522ada76180ec59350670"))
    pairs = records(local(HERE/"dec29_native_pairs.csv",
                    "83fcce803d16f8cdc3a53ed6b6bb30335bad11493a1dbfb9be60b662b7397eb8"))
    current = records(local(HERE/("dec29_slate_enrollment_"+STAMP+".csv"),
                      "156a932da6f37cfbd2f9656f7bcc51e8b5d664051f2d854dc1a86be044df8983"))
    prior = records((HERE/"dec29_slate_enrollment_20261230T024129Z.csv").read_bytes())
    assert len(current)==len(prior)==len(pairs)==len(status["games"])==11
    result = []
    for r in current:
        key = r["id"]
        prev, = [x for x in prior if x["id"]==key]
        pair, = [x for x in pairs if x["id"]==key]
        g, = [x for x in slate["gameWeek"][0]["games"] if str(x["id"])==key]
        info, = [x for x in status["games"] if str(x["id"])==key]
        assert info["gameState"]==r["state"] in ("OFF","FINAL","LIVE")
        assert all(r[k]==prev[k]==pair[k] for k in ("away","home","start_utc"))
        assert (g["awayTeam"]["abbrev"],g["homeTeam"]["abbrev"],g["startTimeUTC"])==(
            r["away"],r["home"],r["start_utc"])
        assert prev["last_pregame_check"]==r["last_pregame_check"] and prev["first_check"]==r["first_check"]
        if key in PINS:
            meta = json.loads((folder/(key+".meta.json")).read_bytes())
            assert meta["url"]=="https://www.nhl.com/scores/htmlreports/20262027/GS"+key[4:]+".HTM"
            assert meta["status"]==200 and meta["sha256"]==PINS[key]
            assert dt(r["last_check"])<dt(meta["requested"])<=dt(meta["received"])
            raw = (folder/(key+".raw")).read_bytes()
            assert sha256(raw).hexdigest()==PINS[key]
            reported = pacific(key,raw,g["venueUTCOffset"],r["start_utc"])
            reports[key] = dict(id=key,away=r["away"],home=r["home"],scheduled=r["start_utc"],
                                reported=reported,remote=REMOTE,settlement="SEALED",**meta)
        item = reports[key]
        assert dt(r["first_check"])<dt(pair["registered"])<dt(REMOTE)<dt(r["last_pregame_check"])
        cutoff = min(dt(item["reported"]),dt(r["start_utc"]))
        assert dt(r["last_pregame_check"])<cutoff<=dt(item["reported"])<dt(r["last_check"])
        result.append(dict(**item,first_check=r["first_check"],last_pregame_check=r["last_pregame_check"],
                      last_check=r["last_check"],lead_seconds=int((cutoff-dt(REMOTE)).total_seconds()),
                      verification="START_CONFIRMED_SETTLEMENT_SEALED"))
    assert len(reports)==len({r["id"] for r in result})==11
    return result


if __name__=="__main__":
    write_once("dec29_starts_0311",table(run(Path(sys.argv[1]))))
