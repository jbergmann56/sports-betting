"""Reconcile Jan 1 NHL clocks with frozen totals receipts. No result grading."""
from datetime import datetime as dt, timedelta, timezone
from html import unescape
import json
from pathlib import Path
import re
import sys
import unicodedata

import jan01_native as native
from dec30_first_start import HERE, advance, identity, local, records, table
from november_linkage import pin, write_once

STAMP = "20270101T192310Z"
PINS = (
    "f0826e61666e73b5d80560f3f5fae670c7e186c1d100e78cb127b3fbb6ab22cb",
    "326f4d4676b54f057abe73402b844ba35769ff4b3aecae121ba8af4b178c4a34",
    "f428dee1ba29bd04f8ec033241da9ba3cf2caabfdc3b5bb27942652d20aa3d1c",
    "e480850dfb3d61b37d9051d4244e8124b26a8c91671ec772b64a75b8ff901987",
)
PRIOR = ("20270101T185309Z", "4c44b1cd632f5fcd19f4a5c316481d1141f3fbf749dbd9b7a71e222161ec8401")
CI = "5a345dc20b8dd2c2666c01d8eb9bd61f8079873985cb99ed4f5e994a5e5fd2e4"
PAIRS = "090ab5c66861c861e7680c1853c2dff16f96485d92bb50794706e3580a48d2b7"
VENUES = "a98e597d449f41550f9913b58b948814aea9726c0ff197ccfcdfeb5572fd18d3"
TEAMS = {
    "FLA": "FLORIDA PANTHERS", "NSH": "NASHVILLE PREDATORS",
    "BOS": "BOSTON BRUINS", "CHI": "CHICAGO BLACKHAWKS",
    "NJD": "NEW JERSEY DEVILS", "ANA": "ANAHEIM DUCKS",
    "PHI": "PHILADELPHIA FLYERS", "SJS": "SAN JOSE SHARKS",
    "MIN": "MINNESOTA WILD", "PIT": "PITTSBURGH PENGUINS",
}
ZONES = {"-05:00": {"EST"}, "-08:00": {"PST"}, "-07:00": {"MST"},
         "-06:00": {"CST", "MDT", "ABT"}}
utc = dt.fromisoformat


def reported(body, row, offset):
    raw = unescape(re.sub("<[^>]+>", " ", body.decode("utf-8")))
    text = " ".join(unicodedata.normalize("NFKD", raw).encode("ascii", "ignore").decode().split())
    assert all(word in text for word in (TEAMS[row["away"]], TEAMS[row["home"]], "January 1, 2027"))
    (hour, minute, zone, number), = re.findall(
        r"Start (\d+):(\d\d) ([A-Z]+)(?:; End \d+:\d\d [A-Z]+)? Game (\d{4})\b", text)
    assert number == row["id"][-4:] and zone in ZONES[offset]
    assert 1 <= int(hour) <= 12 and 0 <= int(minute) < 60
    # Use the NHL venue offset.
    zero = utc("2027-01-01T00:00:00" + offset)
    times = [zero + timedelta(hours=int(hour) % 12 + h, minutes=int(minute)) for h in (0, 12)]
    actual, = [t for t in times if abs(t - utc(row["start_utc"])) < timedelta(hours=3)]
    return actual.astimezone(timezone.utc)


def run(root, stamp=STAMP, pins=PINS, prior=PRIOR):
    if not __debug__:
        raise RuntimeError("Assertions required")
    folder = root / ("NHL_WINDOW_CHECK_" + stamp)
    def read(name, r):
        assert r["status"] == 200 and utc(r["requested"]) <= utc(r["received"])
        return pin((folder/name).read_bytes(), r["sha256"])
    names = ("receipts", "score01_receipt", "starts01_receipts", "source_check")
    rr, sr, reports, src = [json.loads(pin((folder/(name+".json")).read_bytes(), digest))
                             for name, digest in zip(names, pins, strict=True)]
    assert src["jan01_run"] == native.RUN and len(src["jan01_catalog"]) == 44
    checked = src["time"]
    assert utc(rr[1]["received"]) <= utc(sr["received"]) <= utc(checked)
    days = json.loads(read("schedule.json", rr[1]))["gameWeek"]
    scheduled, = [d["games"] for d in days if d["date"] == native.DAY]
    scores = json.loads(read("score01.json", sr))["games"]
    old = records(local(HERE/("jan01_slate_enrollment_"+prior[0]+".csv"), prior[1]))
    pairs = records(local(HERE/"jan01_native_pairs.csv", PAIRS))
    venues = records(local(HERE/"dec31_jan17_venue_offsets_1715.csv", VENUES))
    ci = root/("NHL_WINDOW_CHECK_"+native.CHECK)/"github_checks.json"
    checks = json.loads(pin(ci.read_bytes(), CI))["check_runs"]
    assert len(checks) == 4 and all(x["head_sha"] == "4784508abbda2590f827aad4b922b85c9090dadc" for x in checks)
    remote = min(x["started_at"] for x in checks)
    assert sr["url"].split("?")[0] == "https://api-web.nhle.com/v1/score/"+native.DAY
    assert rr[1]["url"].split("?")[0] == "https://api-web.nhle.com/v1/schedule/2026-12-30"
    assert len(old) == len(scheduled) == len(scores) == len(pairs) == len({x["id"] for x in old}) == 5
    history, starts = [], []
    for row in old:
        gid = row["id"]
        pair, = [p for p in pairs if p["id"] == gid]
        v, = [x for x in venues if x["id"] == gid]
        g, = [x for x in scheduled if str(x["id"]) == gid]
        s, = [x for x in scores if str(x["id"]) == gid]
        assert all(identity(g) == (x["away"], x["home"], x["start_utc"], "OK") for x in (row, pair, v))
        assert identity(g) == identity(s) and g["gameState"] == s["gameState"]
        assert g["venueUTCOffset"] == s["venueUTCOffset"] == v["nhl_venue"][-6:]
        assert pair["day0_release"] == native.D0 and pair["v15_release"] == native.V15
        assert all(utc(pair[k]) < utc(remote) for k in ("delivery_received", "day0_received", "v15_received"))
        for key in ("day0", "v15"):
            path = native.S+key+"_all.csv"
            assert src["jan01_catalog"][path] == pair[key+"_sha256"]
            assert pair[key+"_sha256"] in src["jan01_verified"]
        state = g["gameState"]
        actual = None
        if state in ("LIVE", "CRIT", "FINAL", "OFF"):
            name = "GS"+gid[4:]+".HTM"
            r, = [r for r in reports if r["url"] == "https://www.nhl.com/scores/htmlreports/20262027/"+name]
            actual = reported(read(name, r), row, g["venueUTCOffset"])
            assert actual <= utc(r["received"]) <= utc(checked)
        else:
            assert state in ("PRE", "FUT") and row["state"] in ("PRE", "FUT")
        assert utc(remote) < (actual or utc(row["start_utc"]))
        current = advance(row, state, checked, actual)
        history.append(current)
        if actual:
            assert current["last_pregame_check"] == row["last_pregame_check"]
            starts.append(dict(id=gid, event_id=pair["event_id"], line=pair["line"], away=row["away"], home=row["home"], scheduled=row["start_utc"],
                               reported=actual.isoformat(), remote=remote, settlement="SEALED", **r,
                               first_check=row["first_check"], last_pregame_check=row["last_pregame_check"],
                               last_check=r["received"], lead_seconds=int((actual-utc(remote)).total_seconds()),
                               last_pregame_lead=int((actual-utc(row["last_pregame_check"])).total_seconds()),
                               verification=current["status"]))
    assert len(starts) == len(reports)
    return history, starts


if __name__ == "__main__":
    history, starts = run(Path(sys.argv[1]))
    write_once("jan01_slate_enrollment_"+STAMP, table(history))
    write_once("jan01_starts_1323", table(starts))
