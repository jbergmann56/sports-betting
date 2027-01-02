"""Compare four later, ineligible editions with the immutable December 30 NHL pairs."""
from datetime import datetime as dt, timezone, timedelta
import json
from pathlib import Path
import sys

from dec29_native import D0, V15, S, vector
from dec30_first_start import HERE, PAIRS, GAMES, advance, identity, local, start
from count_forward import records, table
from november_linkage import pin, write_once

STAMP = "20261230T224536Z"
DAY = "2026-12-30"
RUN = "NHL_V11_RESEARCH_2026-12-30_06edafc3d7a9"
INDEX = "c5069d122763c03b20997f085c20ece804cb243cbc43abef4cc223bd6a8c282c"
BODY = "65a3528b1ddc62f55ba6ddbe9de6a8e4391ae97c9b9fb83ce7a5340167167a86"
META = "bcd991e077256614a5267233e46535003140c317a0316dec6dbb3f71b7cbc2e5"
PRIOR = "97c71dc4b4ddae7b31b7da32ee6b67fe7136cadc40a043aabe5975840bfd8762"
RECEIPTS = "5ea14695ba3730b5d80d5d3ce47bfa413bf2a96a9d29a6708d08bd73a8a8574f"
utc = dt.fromisoformat


def classify(first, line, registered, received):
    assert utc(first["delivery_received"]) < utc(registered) < utc(received) < utc(first["start_utc"])
    assert first["date"] == DAY and first["authorization"] == "RESEARCH_ONLY"
    return "LATER_SAME_LINE" if float(first["line"]) == float(line) else "LATER_DIFFERENT_LINE"


def clocks(event, proof, game):
    book = dt.fromtimestamp(event["startTime"]/1000, timezone.utc)
    assert book == utc(proof["book_start_utc"])
    assert proof["schedule_start_utc"] == game["startTimeUTC"]
    # Observed on this edition only. Never advance an enrollment cutoff to book time.
    assert book - utc(game["startTimeUTC"]) == timedelta(minutes=10)
    assert game["gameState"] == "FUT" and event["status"] == "U" and event["live"] is False


def american(raw):
    return 100 if raw == "EVEN" else int(raw)


def quotes(event, proof, game, meta):
    clocks(event, proof, game)
    assert event["id"] == proof["event_id"] and proof["source_url"] == meta["url"]
    assert meta["attempt_id"] == proof["attempt_id"]
    for key in ("received_utc", "snapshot_as_of_utc"):
        assert utc(proof[key]) == utc(meta[key])
    assert len(event["competitors"]) == 2 and {x["home"] for x in event["competitors"]} == {True, False}
    for x in event["competitors"]:
        assert x["name"].endswith(game["homeTeam" if x["home"] else "awayTeam"]["name"]["default"])
    group, = [x for x in event["displayGroups"] if x["description"] == "Game Lines"]
    market, = [x for x in group["markets"] if x["description"] == "Total" and x["period"]["main"]]
    assert market["key"] == "2W-OU" and market["status"] == "O" and len(market["outcomes"]) == 2
    assert not market["period"]["live"] and market["period"]["description"] == "Game"
    result = {}
    for x in market["outcomes"]:
        side = x["description"]
        q, = [y for y in proof["quotes"] if y["market"] == "Total" and y["side"] == side]
        assert q["quote_status"] == "OFFERED_PREGAME" and q["period"] == "Game" and x["status"] == "O"
        assert (market["id"], x["id"], x["price"]["id"]) == (q["market_id"], q["outcome_id"], q["price_id"])
        assert float(x["price"]["handicap"]) == q["line"] and american(x["price"]["american"]) == q["odds_american"]
        result[side] = q
    assert result["Over"]["line"] == result["Under"]["line"]
    return result


def score(models, game, b, q, version):
    assert version in (D0, V15)
    source = models["day0_all" if version == D0 else "v15_all"]
    rows = {}
    for side, quote in q.items():
        r, = [x for x in source if x["game_id"] == b["game_id"] and x["market"] == "OU"
              and x["selection"] == side and x["model_version"] == version]
        y, = [x for x in models["all_scored"] if x["game"] == game and x["market"] == "OU"
              and x["selection"] == side and x["forecast_version"] == version]
        assert r["date"] == DAY and r["game"] == game and y["start_utc"] == b["start_utc"]
        assert float(r["line"]) == float(y["line"]) == quote["line"]
        assert float(r["american_odds"]) == float(y["american_odds"]) == quote["odds_american"]
        assert float(r["authorized_stake_usd"]) == float(y["authorized_stake_usd"]) == 0
        for k in ("p_win","p_push"):
            assert abs(float(r["model_"+k]) - float(y[k])) < 1e-10
        rows[side] = r["model_p_win"], r["model_p_push"], r["model_p_loss"]
    return vector(rows, q["Over"]["line"])


def run(root):
    folder = root / ("NHL_WINDOW_CHECK_" + STAMP)
    receipts = json.loads(pin((folder/"receipts.json").read_bytes(), RECEIPTS))
    files = {}
    for name, r in zip(("score.json","schedule.json","jan06.json","jan13.json","GS020637.HTM"), receipts, strict=True):
        assert r["status"] == 200 and utc(r["requested"]) <= utc(r["received"])
        files[name] = pin((folder/name).read_bytes(), r["sha256"])
    league = {r["game_id"]: r for r in records(local(HERE/"prospective_totals_dec22_jan17_schedule.csv", GAMES))
              if r["league_date"] >= DAY}
    assert len(league) == 139
    for name in ("schedule.json","jan06.json","jan13.json"):
        for day in json.loads(files[name])["gameWeek"]:
            if day["date"] <= "2027-01-17":
                for g in day["games"]:
                    ref = league.pop(str(g["id"]))
                    assert day["date"] == ref["league_date"]
                    assert identity(g) == (ref["away"], ref["home"], ref["scheduled_start_utc"], "OK")
    assert not league
    slate = json.loads(files["score.json"])["games"]
    previous = records(local(HERE/"dec30_slate_enrollment_20261230T223059Z.csv", PRIOR))
    original = records(local(HERE/"dec30_export_pairs.csv", PAIRS))
    assert len(slate) == len(previous) == len(original) == 5
    index = json.loads(pin((folder/"native45.json").read_bytes(), INDEX))
    sources = {r["stage_path"]: r for r in index}
    assert len(sources) == len(index) == 19
    blobs = {k: pin((folder/"native45"/k).read_bytes(), r["sha256"]) for k,r in sources.items()}
    manifest = json.loads(blobs["PIN_MANIFEST.json"])
    assert manifest["run_id"] == RUN and manifest["release_id"] == "NHL_V11_BETSHEET_AUTHORITY_20261128"
    names = {x["path"]: x["sha256"] for x in manifest["files"]}
    assert all(names[k] == r["sha256"] for k,r in sources.items() if k != "PIN_MANIFEST.json")
    daily = json.loads(blobs["native/daily_receipt.json"])
    assert daily["date"] == DAY and daily["status"] == "COMPLETE_OFFLINE_RESEARCH"
    assert daily["frozen_assets_verified"] == 8 and not daily["mutates_authority"] and not daily["live_certified"]
    audit = json.loads(pin(blobs[S+"audit.json"], daily["outputs"]["audit.json"]))
    assert audit["frozen_day0_sha256"] == "ae1f9c5bf3b26deb5b421a235c14bbb28a259429edfa198db422f05265107579"
    assert audit["v15_artifact_sha256"] == "88dde89dcd47d4264e455bbc313cc79571eaf4be3547faf9ef7ce6fd4f1166ff"
    board = json.loads(pin(blobs["native/intake/board.json"], daily["intake"]["normalized_sha256"]))
    feed = json.loads(blobs["paste_intake/capture_evidence.json"])
    assert len(board) == len(feed["accepted"]) == 4 and feed["slate_mode"] == "PARTIAL"
    assert [x["game"] for x in feed["excluded_started"]] == ["WSH @ NYI"]
    state = json.loads(blobs["native/run/asof/state_receipt.json"])
    assert state["cutoff_exclusive"] == DAY and state["games"] == 636
    prefix = "0004_NHL_v2_league_prematch."
    meta = json.loads(pin((folder/(prefix+"meta.json")).read_bytes(), META))
    assert meta["http_status"] == 200 and meta["body_sha256"] == BODY
    events = [e for b in json.loads(pin((folder/(prefix+"body")).read_bytes(), BODY)) for e in b["events"]]
    assert len(events) == len({x["id"] for x in events}) == 12
    assert utc(meta["snapshot_as_of_utc"]) <= utc(meta["received_utc"]) < utc(daily["started_utc"])
    models = {k: records(blobs[S+k+".csv"]) for k in ("day0_all","v15_all","all_scored","pregame_features","v15_features")}
    history, later = [], []
    for old in previous:
        gid = old["id"]
        g, = [x for x in slate if str(x["id"]) == gid]
        first, = [x for x in original if x["id"] == gid]
        a, h, scheduled = old["away"], old["home"], old["start_utc"]
        assert identity(g) == (a,h,scheduled,"OK") == (first["away"], first["home"], first["start_utc"], "OK")
        actual = start(files["GS020637.HTM"], scheduled) if gid == "2026020637" else None
        current = advance(old, g["gameState"], receipts[3]["received"], actual)
        assert current["status"] == old["status"]
        history.append(current)
        if actual:
            assert current["last_pregame_check"] == old["last_pregame_check"]
            continue
        game = a+" @ "+h
        b, = [x for x in board if (x["away"], x["home"], x["start_utc"]) == (a,h,scheduled)]
        assert b["game_id"] == first["local_event"]
        proof, = [x for x in feed["accepted"] if x["game"] == game]
        event, = [x for x in events if x["id"] == b["event_id"]]
        q = quotes(event, proof, g, meta)
        f, = [x for x in models["pregame_features"] if x["event_id"] == b["event_id"]]
        v, = [x for x in models["v15_features"] if x["game"] == b["game_id"]]
        assert f["feature_cutoff_exclusive"] == f["date"] == DAY and (f["away"], f["home"]) == (a,h)
        assert not any(f[k] for k in ("away_goals","home_goals","outcome"))
        assert all("2026-09-01" <= f[t+"_history_through"] == first[t+"_through"] < DAY for t in ("away","home"))
        line = q["Over"]["line"]
        assert float(v["market_total_line"]) == float(f["total_line"]) == line
        row = dict(id=gid,game=game,event_id=b["event_id"],scheduled=scheduled,book_start=proof["book_start_utc"],
                   first_line=first["line"],later_line=line,run=RUN,feature_cutoff_exclusive=DAY,
                   away_through=first["away_through"],home_through=first["home_through"],
                   attempt=meta["attempt_id"],url=meta["url"],response_sha256=BODY,as_of=meta["snapshot_as_of_utc"],
                   book_received=meta["received_utc"],market_id=q["Over"]["market_id"],enrolled=False)
        for side in ("Over","Under"):
            for key in ("outcome_id","price_id","odds_american"):
                row[side.lower()+"_"+key] = q[side][key]
        for key, version in (("day0",D0),("v15",V15)):
            source = sources[S+key+"_all.csv"]
            assert utc(daily["started_utc"]) < utc(source["registered_utc"])
            row["reason"] = classify(first, line, source["registered_utc"], source["received"])
            row[key+"_release"] = version
            for k in ("registered_utc","received","sha256"):
                row[key+"_"+k] = source[k]
            row[key+"_over"], row[key+"_push"], row[key+"_under"] = score(models,game,b,q,version)
        later.append(row)
    assert len(later) == 4 and [r["game"] for r in later if r["reason"] == "LATER_DIFFERENT_LINE"] == ["EDM @ BOS"]
    return {"dec30_slate_enrollment_"+STAMP: history, "dec30_later_editions": later, "dec30_later_sources": index}


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Assertions required")
    for name, rows in run(Path(sys.argv[1])).items():
        print(name, len(rows))
        if "--save" in sys.argv:
            write_once(name, table(rows))
