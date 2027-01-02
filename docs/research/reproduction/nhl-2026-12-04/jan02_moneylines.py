"""January 2 pregame moneyline evidence. No scoring of outcomes or retrospective admissions."""
import json
from datetime import datetime as dt
from decimal import Decimal as D

import jan02_native as native
from jan01_moneylines import quote, validate_pair
import jan02_publishers as external
from momentum_editions import index, render
from november_linkage import write_once
from publisher_ranks import pinned

DAY0 = "NHL-ML-DAY0-V1-2026-10-25"
WEEK = native.W8
PLAN = "e111b324e92e46e114b97eb19905db73ccb17793cbedd60d29fcbad6bb49483e"
VERSIONS = {DAY0: ("Day-0 Champion", "day0", "ae1f9c5bf3b26deb5b421a235c14bbb28a259429edfa198db422f05265107579"),
            WEEK: ("Week 8 Structural", "week8", "88002c603be3a74feb3b0f3e3d5b1fa891a0a45b7c369ee72a8ddb347c19f3e0")}


def lead_seconds(start, registration, day0, week8, combined, delivery, puck, momentum):
    reg, d, w, c, delivered, p, m, deadline = map(dt.fromisoformat,
        (registration, day0, week8, combined, delivery, puck, momentum, start))
    if not (reg < min(d, w, c) and d != w and max(d, w, c) <= delivered
            and max(delivered, p, m) < deadline):
        raise ValueError("Missing independent pregame evidence")
    return int((deadline-max(delivered, p, m)).total_seconds())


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
        assert r["feature_asof"] == "2027-01-01" and r["feature_cutoff_exclusive"] == pair["date"]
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
    pinned("../../decisions/2027-01-02-nhl-ml-paste-coverage.md", PLAN)
    pinned("jan02_native.py", "cef115199886ab8d27117657551860b2cce075af40f67d092954950883507423")
    pinned("jan02_publishers.py", "977e2264d87858894abceeef81c7d9913a20889151d01bf34558ceacb9fc6ac1")
    pinned("jan01_moneylines.py", "96e256733d8b6e7bafcff00449bb7f522091c3fd8a99ae39f0f5cb3e895ee847")
    run = native.run(root, data)
    pairs = run["jan02_native_pairs"]
    pub = external.replay(root)
    assert native.table(pairs).encode() == pinned("jan02_native_pairs.csv",
        "928e135a6d39cedf8fabd5ff737e6f4683970dbc756dc3e5f2ccd0bacb5ee698")
    native.pin(render(pub).encode(), "c6454c6796d26eafa68cc586f05d8b83718ad98738229fd58b046e90229112cd")
    publishers = index(pub, lambda r: r["game_id"])
    assert len(pairs) == len(publishers) == 14
    files, _, created = native.fetch(data)
    sources = index(run["jan02_native_sources"], lambda r: r["stage_path"])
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
            lead = lead_seconds(pair["start_utc"], created, pair["day0_received"], pair["week8_received"],
                                delivery["read_utc"], pair["delivery_received"],
                                p["puckcast_received"], p["momentum_received"])
            values = {s: selection(models, pair, pair[s], version, q["odds_american"]) for s, q in quotes.items()}
            validate_pair(values)
            for side, q in quotes.items():
                win, push, loss = values[side]
                rows.append(dict(game_id=pair["id"], start_utc=pair["start_utc"], event_id=event["id"],
                                 side=side, team=pair[side], market_id=q["market_id"], outcome_id=q["outcome_id"],
                                 odds_american=q["odds_american"], quote_received=pair["received"],
                                 book_url=pair["url"], response_sha=pair["response_sha256"],
                                 attempt=pair["attempt"], run_registered=created,
                                 price_id=q["price_id"], quote_status="SAVED_INPUT_UNVERIFIED", model=label,
                                 release=version, artifact_sha=digest, win=win, push=push, loss=loss,
                                 run=native.RUN, cutoff_exclusive=pair["cutoff"], history_through=pair[side+"_through"],
                                 file_sha=source["sha256"], registered=source["registered_utc"],
                                 read_utc=source["read_utc"], delivery_sha=delivery["sha256"],
                                 scored_read_utc=delivery["read_utc"], delivery_check_utc=pair["delivery_received"],
                                 puckcast_read_utc=p["puckcast_received"],
                                 momentum_read_utc=p["momentum_received"], common_lead_seconds=lead,
                                 status="RESEARCH_ONLY_PENDING_START"))
    assert not publishers and not events and len(rows) == 56
    assert len({(r["event_id"], r["market_id"], r["outcome_id"], r["price_id"]) for r in rows}) == 28
    assert len({(r["game_id"], r["release"], r["side"]) for r in rows}) == 56
    return pub, rows


def reproduce(root, data):
    pub, rows = replay(root, data)
    write_once("jan02_publishers", render(pub))
    write_once("jan02_moneylines", render(rows))
