"""Read-only N28-04 audit of one existing paired forecast. No outcomes or account fields."""
import csv
import hashlib
import io
import json
import sqlite3
from datetime import datetime, timezone
from decimal import Decimal


SNAPSHOT = "cc5c0384e97f20b293f0605986ec1574f509c1830a4845d107215337165a2056"
BODY = "ba4ccf19f377d837046e2db9b9c12165e14ec4280fa7477597dbcf3877ba2fc2"
INDEX = "run_archive.json"
HISTORY = "inputs/nba_history_through_2026-12-14.csv"
QUOTES = "inputs/capture_quotes.csv"
TARGET = "2026-12-15"
FILES = (INDEX, "manifest.json", HISTORY, QUOTES, "features_r3.csv",
         "features_r4.csv", "forecasts_r3.csv", "forecasts.csv")


def require(ok):
    if not ok:
        raise ValueError("Receipt check failed")


def clock(s):
    require(isinstance(s, str))
    t = datetime.fromisoformat(s)
    require(t.utcoffset() is not None)
    return t


def compare(data, digest, n):
    require(len(data) == n and hashlib.sha256(data).hexdigest() == digest)


def rows(data):
    return list(csv.DictReader(io.StringIO(data.decode("utf-8-sig"))))


def timing(received, start, freeze, registered, tip):
    require(received <= start <= freeze <= registered < tip)


def negative_controls(data, digest, received, start, freeze, registered, tip):
    cases = [lambda: compare(data + b"x", digest, len(data)),
             lambda: compare(bytes([data[0] ^ 1]) + data[1:], digest, len(data)),
             lambda: clock(None), lambda: clock("2026-12-15T14:00:00"),
             lambda: timing(received, start, freeze, tip, tip),
             lambda: timing(received, start, freeze, start, tip),
             lambda: timing(registered, start, freeze, registered, tip)]
    for test in cases:
        try:
            test()
        except ValueError:
            continue
        raise AssertionError("Accepted invalid evidence")
    return len(cases)


def verify(path, copies, body_path, metadata_path):
    with path.open("rb") as stream:
        require(hashlib.file_digest(stream, "sha256").hexdigest() == SNAPSHOT)
    require(len(copies) == 2 and copies[0].resolve() != copies[1].resolve())
    db = sqlite3.connect(path.resolve().as_uri() + "?mode=ro&immutable=1", uri=True)
    db.row_factory = sqlite3.Row
    db.execute("pragma query_only=on")
    run = db.execute("""select run_id,input_cutoff_utc,created_utc from md_model_runs
        where sport='NBA' and run_kind='LIVE' and input_cutoff_utc >= '2026-12-15'
        order by input_cutoff_utc,run_id limit 1""").fetchone()
    files, stamps, pinned = {}, {}, {}
    for key in FILES:
        matches = list(db.execute("""select sha256,bytes,registered_utc,provenance,chunk_count
          from md_run_inputs join md_source_files on source_sha256=sha256
          where run_id=? and stage_path=?""", (run["run_id"],key)))
        require(len(matches)==1)
        row = matches[0]
        pieces = list(db.execute("select data from md_source_file_chunks where sha256=? order by chunk_no",
                                 (row["sha256"],)))
        require(len(pieces)==row["chunk_count"])
        data = b"".join(p[0] for p in pieces)
        compare(data, row["sha256"], row["bytes"])
        for root in copies:
            require((root/key).read_bytes() == data)
        files[key] = data
        stamps[key] = clock(row["registered_utc"])
        pinned[key] = row["provenance"] == f"NBA live run {run['run_id']}: {key}"
    seal = json.loads(files[INDEX])
    for key in FILES[1:]:
        entry, = [s for s in seal["files"] if s["path"] == key]
        compare(files[key], entry["sha256"], entry["bytes"])
    trigger_count = 0
    for table in ("md_source_files","md_source_file_chunks","md_model_runs","md_run_inputs"):
        triggers = list(db.execute("select sql from sqlite_master where type='trigger' and tbl_name=?", (table,)))
        for operation in ("UPDATE","DELETE"):
            require(any("BEFORE "+operation in t[0].upper() and "RAISE(ABORT" in t[0].upper() for t in triggers))
            trigger_count += 1
    m = json.loads(files["manifest.json"])
    require(m["run_id"]=="20261216T015112Z" and m["slate_date"]==TARGET)
    require(m["code_commit"]=="895bb76ae4a3e09e01b4620641457542437c1560")
    require(m["full_market"]["release_id"]=="NBA_V3_FULL_MARKET_20261122")
    start = clock(m["started_utc"])
    require(start == clock(m["finished_utc"]) == clock(seal["sealed_utc"]))
    hist = rows(files[HISTORY])
    last = max(g["date"] for g in hist)
    require(last == "2026-12-14" < TARGET)
    feat, = rows(files["features_r3.csv"])
    game = feat["Game"]
    quotes = [g for g in rows(files[QUOTES]) if g["sport"]=="NBA" and g["description"]==game
              and g["physical_game"]=="1" and g["live"]=="0"]
    require(len(quotes)==6)
    aid, = {q["source_attempt_id"] for q in quotes}
    receipt = db.execute("select * from fetch_attempts where attempt_id=? and sport='NBA'",(aid,)).fetchone()
    db.close()
    meta = json.loads(metadata_path.read_bytes())
    for k in ("attempt_id","run_id","http_status","body_bytes","body_sha256","received_utc",
              "requested_utc","snapshot_as_of_utc","body_file","url"):
        require(meta[k]==receipt[k])
    require(receipt["run_id"]=="20261216T015109Z_7072be" and receipt["http_status"]==200)
    require(receipt["body_sha256"]==BODY and body_path.name==receipt["body_file"])
    body = body_path.read_bytes()
    compare(body,BODY,receipt["body_bytes"])
    snapshot = clock(meta["snapshot_as_of_utc"])
    received = clock(meta["received_utc"])
    require(snapshot == clock(run["input_cutoff_utc"]) <= received <= start)
    require(clock(meta["requested_utc"]) <= received)
    eid, = {q["event_id"] for q in quotes}
    event, = [e for block in json.loads(body) for e in block["events"] if str(e["id"])==eid]
    require(not event["live"] and event["description"]==game)
    tip = datetime.fromtimestamp(event["startTime"]/1000, timezone.utc)
    sides = {"Away":"A","Home":"H","Over":"O","Under":"U"}
    require({(q["market"],q["side"]) for q in quotes} ==
            {(m,s) for m in ("Spread","Moneyline","Total")
             for s in (("Under","Over") if m=="Total" else ("Away","Home"))})
    for q in quotes:
        require(clock(q["start_utc"])==tip and clock(q["snapshot_as_of_utc"])==snapshot)
        market, = [mk for group in event["displayGroups"] for mk in group["markets"]
                   if str(mk["id"])==q["market_id"]]
        outcome, = [o for o in market["outcomes"] if str(o["id"])==q["outcome_id"]]
        price = outcome["price"]
        require(market["status"]==outcome["status"]=="O" and market["period"]["abbreviation"]=="G")
        require(outcome["type"]==sides[q["side"]] and str(price["id"])==q["price_id"])
        require(Decimal(price["american"])==Decimal(q["odds_american"]))
        if q["market"]=="Moneyline":
            require(not q["line"] and "handicap" not in price)
        else:
            require(Decimal(price["handicap"])==Decimal(q["line"]))
    result = {}
    for label,key,release in (("R3","forecasts_r3.csv","NBA_AUTHORITATIVE_R3_20261029"),
                              ("R4","forecasts.csv","NBA_PREVIOUS_PRODUCTION_R4_20261030")):
        preds = rows(files[key])
        features, = rows(files["features_"+label.lower()+".csv"])
        require(len(preds)==3 and {r["Market"] for r in preds}=={"Spread","Moneyline","Total"})
        require(all(r["Date"]==TARGET and r["Game"]==game and r["Release"]==release
                    for r in [features,*preds]))
        freeze, = {clock(r["Frozen_UTC"]) for r in preds}
        timing(received,start,freeze,stamps[key],tip)
        require(pinned[key] and stamps[key] <= stamps[INDEX] <= clock(run["created_utc"]) < tip)
        result[label] = dict(freeze=freeze.isoformat(), registered=stamps[key].isoformat(),
            registration_lag_seconds=(stamps[key]-freeze).total_seconds(),
            pretip_seconds=(tip-stamps[key]).total_seconds())
    tests = negative_controls(body,BODY,received,start,freeze,stamps[key],tip)
    return dict(archive_comparisons=16, seal_entries=7, append_guards=trigger_count,
        history_n=len(hist), history_last=last, snapshot=snapshot.isoformat(),
        received=received.isoformat(), start=start.isoformat(), tip=tip.isoformat(),
        body_bytes=len(body), contracts=len(quotes), forecasts=result,
        archive_registration=stamps[INDEX].isoformat(), negative_tests=tests)
