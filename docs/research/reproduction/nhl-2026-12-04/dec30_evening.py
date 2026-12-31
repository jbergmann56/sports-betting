"""Reconcile Dec 30 pregame clocks with NHL reports. No result extraction."""
from datetime import datetime as dt, timedelta, timezone
from html import unescape
import json
from pathlib import Path
import re
import sys

from dec30_first_start import HERE, GAMES, PAIRS, CI, advance, identity, local, records, table
from november_linkage import pin, write_once

STAMP = "20261231T001538Z"
RECEIPTS = "f6c2d526dfab019a778b836a500f4f748636ad9ba0c3a1ccd6daf2445d97c5da"
PRIOR = "20261230T234538Z"
PREV = "feb8a6ba0edf8044c7c90da2d5b8f33d826f3845905728b2a91f0d396234a1fc"
TEAMS = {
    "2026020637": ("WASHINGTON CAPITALS", "NEW YORK ISLANDERS"),
    "2026020638": ("BUFFALO SABRES", "FLORIDA PANTHERS"),
    "2026020639": ("EDMONTON OILERS", "BOSTON BRUINS"),
    "2026020640": ("SEATTLE KRAKEN", "VANCOUVER CANUCKS"),
    "2026020641": ("TORONTO MAPLE LEAFS", "LOS ANGELES KINGS"),
}


def reported(body, gid, game):
    text = " ".join(unescape(re.sub("<[^>]+>", " ", body.decode("latin1"))).split())
    assert all(k in text for k in (*TEAMS[gid], "December 30, 2026"))
    pattern = r"Start (\d+):(\d\d) ([A-Z]+)(?:; End \d+:\d\d [A-Z]+)? Game (\d{4})\b"
    (hour, minute, zone, number), = re.findall(pattern, text)
    assert number == gid[-4:] and 1 <= int(hour) <= 12 and 0 <= int(minute) < 60
    offset = game["venueUTCOffset"]
    if zone == "PCT":
        # GS020640 uses this label. Use the venue offset in both NHL feeds.
        assert gid == "2026020640" and offset == "-07:00"
        assert game.get("venueTimezone") == "America/Vancouver"
    else:
        assert zone in {"-05:00": {"EST"}, "-07:00": {"PDT", "MST", "PT"}, "-08:00": {"PST"}}[offset]
    midnight = dt.fromisoformat("2026-12-30T00:00:00" + offset)
    choices = [midnight + timedelta(hours=int(hour) % 12 + h, minutes=int(minute)) for h in (0, 12)]
    scheduled = dt.fromisoformat(game["startTimeUTC"])
    actual, = [t for t in choices if abs(t - scheduled) < timedelta(hours=3)]
    return actual.astimezone(timezone.utc)


def verify(root, stamp, receipts, prior, prev):
    folder = root / ("NHL_WINDOW_CHECK_" + stamp)
    def read(name, r):
        if name.endswith(".HTM"):
            assert r["url"] == "https://www.nhl.com/scores/htmlreports/20262027/" + name
        assert r["status"] == 200 and dt.fromisoformat(r["requested"]) <= dt.fromisoformat(r["received"])
        return pin((folder/name).read_bytes(), r["sha256"])
    rr = json.loads(pin((folder/"receipts.json").read_bytes(), receipts))
    games = json.loads(read("score.json", rr[0]))["games"]
    checked = rr[3]["received"]
    refs = {x["game_id"]: x for x in records(local(HERE/"prospective_totals_dec22_jan17_schedule.csv", GAMES))
            if x["league_date"] >= "2026-12-30"}
    assert len(refs) == 139
    states = {}
    for filename, r in zip(("schedule.json","jan06.json","jan13.json"), rr[1:4], strict=True):
        for day in json.loads(read(filename, r))["gameWeek"]:
            if day["date"] > "2027-01-17":
                continue
            for g in day["games"]:
                ref = refs.pop(str(g["id"]))
                assert (day["date"], identity(g)) == (ref["league_date"], (ref["away"],ref["home"],ref["scheduled_start_utc"],"OK"))
                if day["date"] == "2026-12-30":
                    states[str(g["id"])] = g["gameState"]
                    if str(g["id"]) == "2026020640":
                        live, = [x for x in games if x["id"] == g["id"]]
                        assert (g["venueUTCOffset"], g["venueTimezone"]) == (live["venueUTCOffset"], live["venueTimezone"])
    assert not refs and states == {str(g["id"]):g["gameState"] for g in games}
    previous = records(local(HERE/("dec30_slate_enrollment_"+prior+".csv"), prev))
    pairs = records(local(HERE/"dec30_export_pairs.csv", PAIRS))
    assert len(games) == len(previous) == len(pairs) == len(states) == 5
    assert set(states) == set(TEAMS) == {x["id"] for x in previous}
    ci = root/"NHL_DEC30_PAIR_FREEZE_20261230T064313Z"/"github_checks.json"
    checks = json.loads(pin(ci.read_bytes(), CI))["check_runs"]
    assert len(checks) == 4 and all(x["head_sha"] == "a154acc545b6e4f0ce3f3210688ca2dba81b27ff" for x in checks)
    remote = min(x["started_at"] for x in checks)
    history, starts = [], []
    for row in previous:
        gid = row["id"]
        game, = [g for g in games if str(g["id"]) == gid]
        pair, = [p for p in pairs if p["id"] == gid]
        assert identity(game) == (row["away"],row["home"],row["start_utc"],"OK") == (pair["away"],pair["home"],pair["start_utc"],"OK")
        actual = None
        if states[gid] not in ("FUT", "PRE"):
            name = "GS"+gid[4:]+".HTM"
            source, = [r for r in rr[4:] if r["url"].endswith("/"+name)]
            actual = reported(read(name, source), gid, game)
            assert actual <= dt.fromisoformat(source["received"])
        cutoff = actual or dt.fromisoformat(row["start_utc"])
        assert max(dt.fromisoformat(pair[k]) for k in ("day0_received","v15_received","delivery_received")) < dt.fromisoformat(remote) < cutoff
        current = advance(row, states[gid], checked, actual)
        if actual:
            assert current["last_pregame_check"] == row["last_pregame_check"]
            starts.append(dict(id=gid,away=row["away"],home=row["home"],scheduled=row["start_utc"],
                               reported=actual.isoformat(),remote=remote,settlement="SEALED",**source,
                               first_check=row["first_check"],last_pregame_check=row["last_pregame_check"],
                               last_check=source["received"],lead_seconds=int((actual-dt.fromisoformat(remote)).total_seconds()),
                               verification=current["status"]))
        history.append(current)
    assert len(starts) == len(rr)-4
    return history, starts


def run(root):
    history, starts = verify(root, STAMP, RECEIPTS, PRIOR, PREV)
    assert [x["state"] for x in history] == ["OFF","LIVE","PRE","FUT","FUT"]
    old, = records(local(HERE/"dec30_starts_2147.csv","b61ce52ca77f4e3b4874fe19c83f3d76e3155c5435b414cb4553e38eb5060264"))
    assert all(starts[0][key] == old[key] for key in ("id","reported","last_pregame_check"))
    assert len(starts) == 2 and sum(r["last_pregame_check"] == r["last_check"] for r in history) == 3
    return {"dec30_slate_enrollment_"+STAMP:history, "dec30_starts_0015":starts}


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Assertions required")
    for name, rows in run(Path(sys.argv[1])).items():
        print(name, len(rows))
        if "--save" in sys.argv:
            write_once(name, table(rows))
