"""Price-level audit for Phase 7. Keep hindsight tests separate from the locked cohort."""
import json
import math
import re
from collections import defaultdict

import numpy as np

from gambling.scoring.pricing import break_even, net_multiple
from .ncaafb_p6 import SIDES, read, sha, stamp
from .ncaafb_p6_report import context, eligible, load_run, score
from .ncaafb_p7 import VERSION, compare, tilted

ALIASES = dict(ullafayette="louisiana", ulmonroe="louisianamonroe", pittsburgh="pitt",
               miamiflorida="miamifl", samhoustonstate="samhouston",
               centralflorida="ucf", mississippi="olemiss")


def code(name):
    value = re.sub("[^a-z]", "", name.lower())
    return ALIASES.get(value, value)


def forecast(model, params, q, s, t):
    w, _ = model.weights(s, t)
    u = tilted(model, w, s, t, params)
    output = {"candidate": VERSION, "production": "NO"}
    for role, weights in (("raw", w), ("cal", u)):
        v = score(model, weights, q)
        output.update({role + "_" + k: v[k] for k in (
            "p_win", "p_loss", "p_push", "ev", "full_kelly", "adjusted_kelly")})
    return output


def grade(row, margin, total):
    if margin == 0 or abs(margin) > total or (margin + total) % 2 or int(total) != total:
        raise ValueError("Invalid final")
    r = row.copy()
    sign = 1 if r["side"] == SIDES[r["market"]][0] else -1
    edge = (sign * (total - float(r["line"])) if r["market"] == "Total"
            else sign * margin + float(r["line"] or 0))
    r.update(margin=margin, total=total, result="WIN" if edge > 0 else "LOSS" if edge < 0 else "PUSH",
             unit_return=net_multiple(float(r["odds"])) if edge > 0 else -1 if edge < 0 else 0)
    return r


def pair(rows):
    by = defaultdict(dict)
    for r in rows:
        sides = by[r["espn_id"], r["market"]]
        if r["side"] in sides:
            raise ValueError("Duplicate side")
        sides[r["side"]] = r
    for (_, market), sides in by.items():
        first, second = (sides[k] for k in SIDES[market])
        if any(first[k] != second[k] for k in ("event_id", "start_utc", "quote_as_of_utc")):
            raise ValueError("Unpaired quote")
        if market != "Moneyline" and float(first["line"]) != (
                float(second["line"]) * (-1 if market == "Spread" else 1)):
            raise ValueError("Conflicting lines")
        for role in ("raw", "cal"):
            for k, other in (("win", "loss"), ("loss", "win"), ("push", "push")):
                if not math.isclose(float(first[f"{role}_p_{k}"]), float(second[f"{role}_p_{other}"]),
                                    abs_tol=1e-10):
                    raise ValueError("Inconsistent distributions")
        yield first, second


def results(rows):
    stats = []
    for r, b in pair(rows):
        outcome = r["result"]
        y = np.array([outcome == x for x in ("WIN", "PUSH", "LOSS")])
        obs = dict(market=r["market"], event=r["espn_id"], observed=int(y[0]), push_rate=int(y[1]))
        imp = [break_even(float(v["odds"])) for v in (r, b)]
        if not y[1]:
            obs["book"] = (imp[0] / sum(imp) - int(y[0])) ** 2
        for label in ("raw", "cal"):
            p = np.array([float(r[label + "_p_" + k]) for k in ("win", "push", "loss")])
            obs[label] = float(((p - y)**2).sum()/2)
            obs[label + "_log"] = float(-np.log(p[y][0]))
            obs[label + "_win"], obs[label + "_push"] = p[:2]
            if not y[1]:
                obs[label + "_decisive"] = (p[0]/(1-p[1]) - int(y[0]))**2
        stats.append(obs)
    for group in compare(stats, ("market",)):
        market = group["market"]
        decisions = [r for r in stats if r["market"] == market and "book" in r]
        group["decisive"] = len(decisions)
        for field in ("raw_decisive", "cal_decisive", "book"):
            group[field] = float(np.mean([r[field] for r in decisions])) if decisions else None
        for label in ("raw", "cal"):
            selected = [r for r in rows if r["market"] == market and float(r[label + "_ev"]) > 0]
            group[label + "_positive"] = len(selected)
            group[label + "_units"] = sum(r["unit_return"] for r in selected)
        yield group


def retrospective(model, params, q, game, s, t, margin, total):
    if eligible(q):
        raise ValueError("Ineligible quote")
    r = {k: q[k] for k in ("event_id", "description", "start_utc", "market", "side", "selection",
                            "line", "market_id", "outcome_id", "source_attempt_id", "received_utc",
                            "quote_source", "raw_sha256")}
    r.update(espn_id=game, odds=q["odds_american"], quote_id=q["price_id"],
             quote_as_of_utc=q["snapshot_as_of_utc"], basis="RETROSPECTIVE",
             **forecast(model, params, q, s, t))
    return grade(r, margin, total)


def november(model, params, data, walk_rows):
    cap = data / "captures/20261111T190119Z_dd69e0"
    sources = data / "daily/NCAAFB/phase7_sources_20261219"
    receipt = json.loads((sources / "week11_receipt.json").read_bytes())
    if (sha(sources / "week11.json") != receipt["sha256"] or
            receipt["sha256"] != "5c210586eea4c2883e9b9c380df9f2743c7670a95e65b0fbbd38368491f8358d"):
        raise ValueError("Week 11 snapshot mismatch")
    espn = {e["id"]: e for e in json.loads((sources / "week11.json").read_bytes())["events"]}
    schedule = read(data / "daily/NCAAFB/2026-12-19/20261220T034301Z_f480a9cb/model_input.csv",
                    "df354741739a4d114e28494d97562b7bc97f164cf77d04d319d05c3b4ddfd681")
    fixture = {(r["a"], r["h"]): r["game_id"] for r in schedule if r["week"] == "11"}
    feature = {r["event"]: r for r in walk_rows if r["year"] == 2026 and r["week"] == 11}
    if sha(cap / "board.json") != "899f82101721c93797ad1a4e0092d74f0469758cf47760fa72aa48964d014ad6":
        raise ValueError("Unrecognized board")
    board = {r["event_id"]: r for r in json.loads((cap / "board.json").read_bytes()) if r["sport"] == "NCAAFB"}
    meta = json.loads((cap / "0005_NCAAFB_coupon_prematch.meta.json").read_bytes())
    if sha(cap / meta["body_file"]) != meta["body_sha256"] or meta["body_sha256"] != (
            "089f52d00fd58966e4ff5dec7833e2c4204817cbb750ab262c01cafcf72bb114"):
        raise ValueError("Unrecognized source")
    audit, graded = [], []
    for q in read(cap / "quotes.csv", "e24e2054d3d6a37cdbe2e95a09eaf7859c62100ae9b83d143007dc2351fc1ae1"):
        if q["sport"] != "NCAAFB":
            continue
        b = board[q["event_id"]]
        key = fixture[code(b["away"]), code(b["home"])]
        event, x = espn[key], feature[key]
        if (meta["attempt_id"] != q["source_attempt_id"] or meta["snapshot_as_of_utc"] != q["snapshot_as_of_utc"]
                or event["status"]["type"]["name"] != "STATUS_FINAL"):
            raise ValueError("Unverified event")
        q.update(physical_game="1", quote_source=meta["url"], raw_sha256=meta["body_sha256"],
                 received_utc=meta["received_utc"])
        reason = eligible(q)
        if stamp(q["start_utc"]) != stamp(event["date"]):
            reason = "START_MISMATCH"
        if reason:
            audit.append(dict(q, espn_id=key, reason=reason, espn_start=event["date"]))
            continue
        scores = {t["homeAway"]: int(t["score"]) for t in event["competitions"][0]["competitors"]}
        if (scores["away"] - scores["home"], sum(scores.values())) != (x["margin"], x["total"]):
            raise ValueError("Outcome mismatch")
        graded.append(retrospective(model, params, q, key, x["strength"], x["points"], x["margin"], x["total"]))
    return audit, graded


def december(model, params, data, run, p6):
    _, _, _, _, games, table, post, neutral = load_run(run, data / "captures")
    for q in read(p6 / "paper.csv"):
        e = post[q["espn_id"]]
        _, info = context(model, table, games[q["event_id"]], e, neutral[q["espn_id"]])
        row = retrospective(model, params, q, e["espn_id"], info["strength_diff"],
                            info["expected_points_input"], int(q["actual_margin"]), int(q["actual_total"]))
        if row["result"] != q["outcome"] or abs(row["raw_ev"] - float(q["ev"])) > 1e-10:
            raise ValueError("Changed original record")
        yield row
