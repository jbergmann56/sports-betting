"""January 1 pregame moneyline evidence. No scoring of outcomes or retrospective admissions."""
import json
from datetime import datetime as dt
from decimal import Decimal as D

import jan01_native as native
import jan01_publishers as external
from momentum_editions import index, render
from november_linkage import write_once
from publisher_ranks import pinned

DAY0 = "NHL-ML-DAY0-V1-2026-10-25"
WEEK = native.W8
PLAN = "df9500f1844233eed163517b02f2340daeaa136757007df5ba74471a3e884913"
VERSIONS = {DAY0: ("Day-0 Champion", "day0", "ae1f9c5bf3b26deb5b421a235c14bbb28a259429edfa198db422f05265107579"),
            WEEK: ("Week 8 Structural", "week8", "88002c603be3a74feb3b0f3e3d5b1fa891a0a45b7c369ee72a8ddb347c19f3e0")}


def timing(start, registered, received, delivered, puck, momentum):
    times = list(map(dt.fromisoformat, (registered, received, delivered, puck, momentum)))
    deadline = dt.fromisoformat(start)
    if not (times[0] < times[1] <= times[2] and max(times) < deadline):
        raise ValueError("Late receipt or inconsistent native chronology")
    return int((deadline-max(times)).total_seconds())


def validate_pair(sides):
    if set(sides) != {"home", "away"}:
        raise ValueError("Both observed selections required")
    for side, other in (("away", "home"), ("home", "away")):
        win, push, loss = map(D, sides[side])
        if not (0 < win < 1 and push == 0 and 0 < loss < 1 and abs(win+loss-1) < D("1e-10")
                and abs(loss-D(sides[other][0])) < D("1e-10")):
            raise ValueError("Inconsistent moneyline pair")


def quote(event, evidence, side):
    lines, = [x for x in event["displayGroups"] if x["description"] == "Game Lines"]
    market, = [x for x in lines["markets"] if x["description"] == "Moneyline" and x["period"]["main"]]
    assert market["status"] == "O" and market["key"] == "2W-12" and len(market["outcomes"]) == 2
    assert market["period"]["description"] == "Game" and not market["period"]["live"]
    team, = [t for t in event["competitors"] if t["home"] == (side == "home")]
    out, = [o for o in market["outcomes"] if o["competitorId"] == team["id"]]
    q, = [r for r in evidence["quotes"] if r["market"] == "Moneyline" and r["side"] == side.title()]
    assert out["type"] == side[0].upper() and out["status"] == "O"
    assert q["selection"] == team["name"] == out["description"]
    assert q["quote_status"] == "OFFERED_PREGAME" and q["period"] == "Game" and q["line"] is None
    assert (q["market_id"], q["outcome_id"], q["price_id"]) == (market["id"], out["id"], out["price"]["id"])
    assert int(out["price"]["american"]) == q["odds_american"]
    return q


def selection(models, pair, team, version, price):
    game = pair["away"]+" @ "+pair["home"]
    label, key, digest = VERSIONS[version]
    x, = [r for r in models["all_scored"] if r["market"] == "ML" and r["game"] == game
          and r["selection"] == team and r["forecast_version"] == version]
    assert x["model"] == label and x["start_utc"] == pair["start_utc"] and not x["line"]
    assert x["quote_status"] == "SAVED_INPUT_UNVERIFIED" and D(x["authorized_stake_usd"]) == 0
    if version == WEEK:
        r, = [v for v in models[key] if v["family"] == "ML" and v["event_id"] == pair["event_id"]
              and v["model"] == version and v["selection"] == team]
        assert r["matchup"] == game and r["model_package_sha256"] == digest and not r["handicap"]
        assert r["feature_asof"] == "2026-12-31" and r["feature_cutoff_exclusive"] == pair["date"]
        assert r["base_model_fit_through"] == r["segment_champion_fit_through"] == "2024"
        assert r["authorization"] == "NOT_AUTHORIZED"
        vec = r["probability_win"], r["probability_push"], r["probability_lose"]
    else:
        r, = [v for v in models[key] if v["market"] == "ML" and v["game"] == game
              and v["model_version"] == version and v["selection"] == team]
        assert r["game_id"] == "NHL:"+pair["date"]+":"+game.replace(" ", "")
        assert r["start_utc"] == pair["start_utc"] and not r["line"] and D(r["authorized_stake_usd"]) == 0
        assert r["research_status"] == "FROZEN_THROUGH_2025__COHERENCE_ROUTER_REV1__UNAPPROVED"
        vec = r["model_p_win"], r["model_p_push"], r["model_p_loss"]
    assert r["date"] == pair["date"] and int(r["american_odds"]) == int(x["american_odds"]) == price
    assert abs(D(x["p_win"])-D(vec[0])) < D("1e-10") and D(x["p_push"]) == D(vec[1])
    return vec


def replay(root, data):
    if not __debug__:
        raise RuntimeError("Requires assertions")
    pinned("../../decisions/2027-01-01-nhl-ml-omissions.md", PLAN)
    pinned("jan01_native.py", "867f24d43886c09d880ae20f86b77e850c467abaddf560bea1e43f1de189d02b")
    pinned("jan01_publishers.py", "80f92c3b7897997f8cbe2a77b2b9bfe46991566ac4671dbbb4e9a7e28de470ef")
    run = native.run(root, data)
    pairs = run["jan01_native_pairs"]
    pub = external.replay(root)
    assert native.table(pairs).encode() == pinned("jan01_native_pairs.csv",
        "090ab5c66861c861e7680c1853c2dff16f96485d92bb50794706e3580a48d2b7")
    assert render(pub).encode() == pinned("jan01_publishers.csv",
        "bb2fd3c446b44084c43be38631ef0574c45377c2b0047b3a3e47e9015c26addf")
    publishers = index(pub, lambda r: r["game_id"])
    assert len(pairs) == len(publishers) == 5
    files, _, created = native.fetch(data)
    sources = index(run["jan01_native_sources"], lambda r: r["stage_path"])
    feed = json.loads(files["paste_intake/capture_evidence.json"])["accepted"]
    _, events = native.capture(data)
    models = {}
    for key in ("day0", "week8", "all_scored"):
        path = native.S+key+("_all" if key != "all_scored" else "")+".csv"
        models[key] = native.records(native.pin(files[path], sources[path]["sha256"]))
    delivery = sources[native.S+"all_scored.csv"]
    rows = []
    for pair in pairs:
        p = publishers.pop(pair["id"])
        assert all(p[k] == pair[k] for k in ("away", "home", "start_utc"))
        assert created == pair["registered"]
        assert dt.fromisoformat(delivery["read_utc"]) < dt.fromisoformat(pair["delivery_received"])
        event = events.pop(pair["event_id"])
        proof, = [v for v in feed if v["event_id"] == pair["event_id"]]
        quotes = {side: quote(event, proof, side) for side in ("away", "home")}
        for version, (label, key, digest) in VERSIONS.items():
            source = sources[native.S+key+"_all.csv"]
            assert source["read_utc"] == pair[key+"_received"] and source["sha256"] == pair[key+"_sha256"]
            lead = timing(pair["start_utc"], created, source["read_utc"], delivery["read_utc"],
                          p["puckcast_received"], p["momentum_received"])
            values = {s: selection(models, pair, pair[s], version, q["odds_american"]) for s, q in quotes.items()}
            validate_pair(values)
            for side, q in quotes.items():
                win, push, loss = values[side]
                rows.append(dict(game_id=pair["id"], start_utc=pair["start_utc"], event_id=event["id"],
                                 side=side, team=pair[side], market_id=q["market_id"], outcome_id=q["outcome_id"],
                                 price_id=q["price_id"], quote_status="SAVED_INPUT_UNVERIFIED", model=label,
                                 release=version, artifact_sha=digest, win=win, push=push, loss=loss,
                                 run=native.RUN, cutoff_exclusive=pair["cutoff"], history_through=pair[side+"_through"],
                                 file_sha=source["sha256"], registered=source["registered_utc"],
                                 read_utc=source["read_utc"], delivery_sha=delivery["sha256"],
                                 scored_read_utc=delivery["read_utc"], delivery_check_utc=pair["delivery_received"],
                                 puckcast_read_utc=p["puckcast_received"],
                                 momentum_read_utc=p["momentum_received"], common_lead_seconds=lead,
                                 status="RESEARCH_ONLY_PENDING_START"))
    assert not publishers and not events and len(rows) == 20
    return rows


if __name__ == "__main__":
    import sys
    from pathlib import Path
    write_once("jan01_moneylines", render(replay(Path(sys.argv[1]), Path(sys.argv[2]))))
