"""Reconcile Dec 31 NHL clocks with frozen totals receipts. No result grading."""
from datetime import datetime as dt, timedelta, timezone
from html import unescape
import json
from pathlib import Path
import re
import sys
import unicodedata

import dec31_native as native
from dec30_first_start import HERE, advance, identity, local, records, table
from november_linkage import pin, write_once

STAMP = "20261231T191529Z"
PINS = (
    "4a50a86ff671997f7ebd472d23b1ff8c033580c0e4d5ab1b064f2fcf78d1f3d7",
    "341014384e52cf17204e1469e1cd823136a97b8970e08eb6afc44b752d8fee82",
    "91a9253896536087611983de4c5ac9f60e9ae626194912f1d7d9cd3c1bbf2eae",
    "ead31b3cd380624bfab8e5ecb93d92a74f64bdbf5615e7060da23157de026e4b",
)
PRIOR = ("20261231T184544Z", "8853e8e3b1be055476fd2a29b55a21bbb82d3b6f26848432783e4d838b1acf2b")
CI = "8d81bd343da87ce03c66c7b34fcc2f0fac6cd5701e3aaf84712abf3ccafcdd2d"
PAIRS = "abb3b604457076f954ef826906f72391337652226be837e4107684ec9fa6e008"
VENUES = "a98e597d449f41550f9913b58b948814aea9726c0ff197ccfcdfeb5572fd18d3"
TEAMS = {
    "PIT": "PITTSBURGH PENGUINS", "OTT": "OTTAWA SENATORS",
    "CAR": "CAROLINA HURRICANES", "DET": "DETROIT RED WINGS",
    "MTL": "MONTREAL CANADIENS", "TBL": "TAMPA BAY LIGHTNING",
    "WSH": "WASHINGTON CAPITALS", "CBJ": "COLUMBUS BLUE JACKETS",
    "STL": "ST. LOUIS BLUES", "VGK": "VEGAS GOLDEN KNIGHTS",
    "COL": "COLORADO AVALANCHE", "UTA": "UTAH MAMMOTH",
    "WPG": "WINNIPEG JETS", "CGY": "CALGARY FLAMES",
    "NYR": "NEW YORK RANGERS", "DAL": "DALLAS STARS",
}
ZONES = {"-05:00": {"EST"}, "-08:00": {"PST"}, "-07:00": {"MST"},
         "-06:00": {"CST", "MDT", "ABT"}}
utc = dt.fromisoformat


def reported(body, row, offset):
    raw = unescape(re.sub("<[^>]+>", " ", body.decode("utf-8")))
    text = " ".join(unicodedata.normalize("NFKD", raw).encode("ascii", "ignore").decode().split())
    assert all(word in text for word in (TEAMS[row["away"]], TEAMS[row["home"]], "December 31, 2026"))
    (hour, minute, zone, number), = re.findall(
        r"Start (\d+):(\d\d) ([A-Z]+)(?:; End \d+:\d\d [A-Z]+)? Game (\d{4})\b", text)
    assert number == row["id"][-4:] and zone in ZONES[offset]
    assert 1 <= int(hour) <= 12 and 0 <= int(minute) < 60
    # Use the NHL venue offset. The host's 2025.1 rules are stale for Calgary.
    zero = utc("2026-12-31T00:00:00" + offset)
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
    names = ("receipts", "score31_receipt", "starts31_receipts", "source_check")
    rr, sr, reports, src = [json.loads(pin((folder/(name+".json")).read_bytes(), digest))
                             for name, digest in zip(names, pins, strict=True)]
    assert src["model_run"] == native.RUN and len(src["catalog"]) == 44
    checked = src["time"]
    assert utc(rr[1]["received"]) <= utc(sr["received"]) <= utc(checked)
    days = json.loads(read("schedule.json", rr[1]))["gameWeek"]
    scheduled, = [d["games"] for d in days if d["date"] == native.DAY]
    scores = json.loads(read("score31.json", sr))["games"]
    old = records(local(HERE/("dec31_slate_enrollment_"+prior[0]+".csv"), prior[1]))
    pairs = records(local(HERE/"dec31_native_pairs.csv", PAIRS))
    venues = records(local(HERE/"dec31_jan17_venue_offsets_1715.csv", VENUES))
    ci = root/("NHL_WINDOW_CHECK_"+native.CHECK)/"github_checks.json"
    checks = json.loads(pin(ci.read_bytes(), CI))["check_runs"]
    assert len(checks) == 4 and all(x["head_sha"] == "5d56bb35d54a81dd9118468b940256e0dee16c1f" for x in checks)
    remote = min(x["started_at"] for x in checks)
    assert len(old) == len(scheduled) == len(scores) == len(pairs) == len({x["id"] for x in old}) == 8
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
        state = g["gameState"]
        actual = None
        if state in ("LIVE", "CRIT", "FINAL", "OFF"):
            name = "GS"+gid[4:]+".HTM"
            r, = [r for r in reports if r["url"] == "https://www.nhl.com/scores/htmlreports/20262027/"+name]
            actual = reported(read(name, r), row, g["venueUTCOffset"])
            assert actual <= utc(r["received"]) <= utc(checked)
        else:
            assert state in ("PRE", "FUT")
        assert utc(remote) < (actual or utc(row["start_utc"]))
        current = advance(row, state, checked, actual)
        history.append(current)
        if actual:
            assert current["last_pregame_check"] == row["last_pregame_check"]
            starts.append(dict(id=gid, away=row["away"], home=row["home"], scheduled=row["start_utc"],
                               reported=actual.isoformat(), remote=remote, settlement="SEALED", **r,
                               first_check=row["first_check"], last_pregame_check=row["last_pregame_check"],
                               last_check=r["received"], lead_seconds=int((actual-utc(remote)).total_seconds()),
                               verification=current["status"]))
    assert len(starts) == len(reports)
    return history, starts


if __name__ == "__main__":
    history, starts = run(Path(sys.argv[1]))
    write_once("dec31_slate_enrollment_"+STAMP, table(history))
    write_once("dec31_starts_1915", table(starts))
