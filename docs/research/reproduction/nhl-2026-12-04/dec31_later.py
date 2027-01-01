"""Clock-only audit of the missed Dec 31 rechecks and the later edition. Never enroll."""
from datetime import datetime, timezone
import json
from pathlib import Path
import sqlite3
import sys

import dec31_starts as clocks
from dec31_native import DAY, D0, V15, S, score
from november_linkage import pin, write_once
from count_forward import records, table

STAMP = "20270101T031831Z"
PINS = ("44400bc8163e09f911a702c30320bfc1922e552796e9e2d89bea38e96acd2d08",
        "31f4b4fb7cc340541bf5b100068767a8ce406d45318196d0109219868f212f10",
        "058ee78504cd776bcbe4518adfadbc6af3bcf0e42bd71bdd55512c6831ae9b8b",
        "2afec9754e8759643634c74db63ee4b92a183da17dab1385bd13bbfabfa9a935")
PRIOR = ("20261231T221519Z", "7a693027cd9cec44e5ead977fa85a6720cf8acf97bd54ac5399f78dd7aa17283")
RUN = "NHL_V11_RESEARCH_2026-12-31_fdc3e1b4d160"
INDEX = "59b61cc80697288bdeb9fd536335e875069dca389e263a49b8c2995da527116c"
META = "cc087fdf1df8b5133454a621c13908622a138949679504fefab3edbb3cc4230d"
BODY = "013ced3d5e101dac069ea0cf3a5160ca207310caff2f4f0bf00d59fd58b811f4"
utc = datetime.fromisoformat


def exclusion(first, last, registered, start, seen, line):
    assert utc(first["delivery_received"]) < utc(last) < utc(registered)
    assert utc(registered) < utc(first["start_utc"]) <= utc(start) < utc(seen)
    return "EXCLUDED_LATER_SAME_LINE" if float(first["line"]) == float(line) else "EXCLUDED_LATER_CHANGED_LINE"


def later_files(data, catalog):
    db = sqlite3.connect((data/"gambling.sqlite").resolve().as_uri()+"?mode=ro", uri=True)
    try:
        db.execute("BEGIN")
        (registered,), = db.execute("SELECT created_utc FROM md_model_runs WHERE run_id=? "
                                    "AND sport='NHL' AND run_kind='RESEARCH'", (RUN,))
        (release,), = db.execute("SELECT release_id FROM md_run_releases WHERE run_id=?", (RUN,))
        assert release == "NHL_V11_BETSHEET_AUTHORITY_20261128"
        items = dict(db.execute("SELECT stage_path,source_sha256 FROM md_run_inputs WHERE run_id=?", (RUN,)))
        assert items == catalog and len(items) == 42 and items["PIN_MANIFEST.json"] == INDEX
        blobs = {}
        for path, digest in items.items():
            rows = db.execute("SELECT data FROM md_source_file_chunks WHERE sha256=? ORDER BY chunk_no", (digest,))
            blobs[path] = pin(b"".join(r[0] for r in rows), digest)
        manifest = json.loads(blobs.pop("PIN_MANIFEST.json"))
        assert (manifest["run_id"], manifest["release_id"], manifest["run_date"]) == (RUN, release, DAY)
        assert len(manifest["files"]) == len(blobs) == 41
        assert {x["path"]: x["sha256"] for x in manifest["files"]} == {
            k: items[k] for k in blobs}
        return registered, blobs
    finally:
        db.close()


def totals(proof, meta, event):
    assert proof["source_url"] == meta["url"] and proof["attempt_id"] == meta["attempt_id"]
    for key in ("received_utc", "snapshot_as_of_utc"):
        assert utc(proof[key]) == utc(meta[key])
    assert event["status"] == "U" and event["live"] is False and event["id"] == proof["event_id"]
    book = datetime.fromtimestamp(event["startTime"]/1000, timezone.utc)
    assert book == utc(proof["book_start_utc"])
    assert (book - utc(proof["schedule_start_utc"])).total_seconds() == 480
    group, = [x for x in event["displayGroups"] if x["description"] == "Game Lines"]
    market, = [m for m in group["markets"] if m["description"] == "Total" and m["period"]["main"]]
    assert market["status"] == "O" and market["key"] == "2W-OU"
    assert market["period"]["description"] == "Game" and not market["period"]["live"]
    out = {}
    for side in ("Over", "Under"):
        q, = [r for r in proof["quotes"] if r["market"] == "Total" and r["side"] == side]
        raw, = [r for r in market["outcomes"] if r["description"] == side]
        assert raw["status"] == "O" and q["quote_status"] == "OFFERED_PREGAME" and q["period"] == "Game"
        assert (market["id"], raw["id"], raw["price"]["id"]) == (q["market_id"], q["outcome_id"], q["price_id"])
        assert float(raw["price"]["handicap"]) == q["line"]
        price = raw["price"]["american"]
        assert (100 if price == "EVEN" else int(price)) == q["odds_american"]
        out[side] = q
    assert out["Over"]["line"] == out["Under"]["line"]
    return out


def run(root, data):
    if not __debug__:
        raise RuntimeError("Assertions required")
    history, starts = clocks.run(root, STAMP, PINS, PRIOR)
    assert len(starts) == 8 and all(x["settlement"] == "SEALED" for x in starts)
    source = json.loads(pin((root/("NHL_WINDOW_CHECK_"+STAMP)/"source_check.json").read_bytes(), PINS[-1]))
    assert source["extra_run"] == RUN
    catalog = source["extra_catalog"]
    registered, files = later_files(data, catalog)
    folder = data/"daily/NHL/runs/2026-12-31/20261231T223133Z/capture/captures/20261231T223149Z_07e470"
    meta = json.loads(pin((folder/"0004_NHL_v2_league_prematch.meta.json").read_bytes(), META))
    assert meta["http_status"] == 200 and meta["body_sha256"] == BODY
    blocks = json.loads(pin((folder/"0004_NHL_v2_league_prematch.body").read_bytes(), BODY))
    evidence = json.loads(files["paste_intake/capture_evidence.json"])["accepted"]
    board = json.loads(files["native/intake/board.json"])
    models = {k: records(files[S+k+".csv"]) for k in ("day0_all", "v15_all", "all_scored")}
    originals = records(clocks.local(clocks.HERE/"dec31_native_pairs.csv", clocks.PAIRS))
    assert len(evidence) == len(board) == 3
    excluded = []
    for x in starts[-3:]:
        first, = [r for r in originals if r["id"] == x["id"]]
        proof, = [r for r in evidence if r["event_id"] == first["event_id"]]
        b, = [r for r in board if r["event_id"] == first["event_id"]]
        event, = [e for block in blocks for e in block["events"] if e["id"] == first["event_id"]]
        assert b["start_utc"] == proof["schedule_start_utc"] == first["start_utc"]
        assert (b["away"], b["home"]) == (first["away"], first["home"])
        assert proof["game"] == b["away"]+" @ "+b["home"]
        q = totals(proof, meta, event)
        for version in D0, V15:
            score(models, proof["game"], b, q, version)
        o, u = q["Over"], q["Under"]
        last = x["last_pregame_check"]
        assert utc(last) < utc(meta["snapshot_as_of_utc"]) <= utc(meta["received_utc"]) < utc(registered)
        reason = exclusion(first, last, registered, x["reported"], source["time"], o["line"])
        excluded.append(dict(id=x["id"], game=proof["game"], event_id=b["event_id"], original_line=first["line"],
            later_line=o["line"], disposition=reason, last_pregame_check=last, actual_start=x["reported"],
            missed_recheck=True, observed_by_watch=source["time"], registered=registered, run=RUN, manifest=INDEX,
            as_of=meta["snapshot_as_of_utc"], received=meta["received_utc"], attempt=meta["attempt_id"],
            url=meta["url"], response_sha256=BODY, market=o["market_id"], over_outcome=o["outcome_id"],
            under_outcome=u["outcome_id"], over_price=o["price_id"], under_price=u["price_id"],
            day0_release=D0, day0_sha256=catalog[S+"day0_all.csv"], v15_release=V15,
            v15_sha256=catalog[S+"v15_all.csv"], settlement="SEALED"))
    return {"dec31_slate_enrollment_"+STAMP: history, "dec31_starts_0318": starts, "dec31_later_exclusions": excluded}


if __name__ == "__main__":
    for name, rows in run(*map(Path, sys.argv[1:])).items():
        write_once(name, table(rows))
