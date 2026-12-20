"""Read sealed R13 research runs. Publish only a separate, append-only research ledger."""
import csv
import json
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

from gambling.scoring.pricing import net_multiple
from .ncaafb_p6 import (MODEL_SHA, SIDES, VERSION, Model, freeze, inputs, priced,
                        ratings, read, sha, stamp)
from .ncaafb_p6_check import evaluate, summary

R13 = "01d61849512f9422078c7c451f17718b9da5c34fdf58d428da5479ea097fe247"
DEC15 = "262bcb1861752a4c2e94dcbc565217d4275e08d2cc750e68c08f30d997d8a5b7"


def now():
    return datetime.now(timezone.utc).isoformat()


def number(x):
    return float(x) if x not in ("", None) else None


def key(r):
    return r["event_id"], r["market"], r["side"]


def quotes(folder, digest):
    evidence = {}
    for p in folder.glob("*.meta.json"):
        meta = json.loads(p.read_bytes())
        if meta["body_file"] and meta["body_sha256"]:
            if sha(folder / meta["body_file"]) != meta["body_sha256"]:
                raise ValueError("Changed bookmaker body")
            evidence[meta["attempt_id"]] = meta
    index = {}
    for r in read(folder / "quotes.csv", digest):
        m = evidence[r["source_attempt_id"]]
        if (r["snapshot_as_of_utc"] != m["snapshot_as_of_utc"] or key(r) in index
                or r["sport"] != "NCAAFB" or m["sport"] != "NCAAFB"):
            raise ValueError("Ambiguous or mismatched source")
        r.update(received_utc=m["received_utc"], quote_source=m["url"], raw_sha256=m["body_sha256"])
        index[key(r)] = r
    return index


def eligible(q):
    if q["quote_status"] != "OFFERED_PREGAME":
        return q["quote_status"] or "Missing status"
    if (q["live"] != "0" or q["physical_game"] != "1" or
            not stamp(q["snapshot_as_of_utc"]) <= stamp(q["received_utc"]) < stamp(q["start_utc"])):
        return "Not pregame"
    if not all(q[k] for k in ("event_id", "market_id", "outcome_id", "price_id", "quote_source")):
        return "Missing evidence"
    return ""


def verify(r, q):
    fields = {"market_id": "market_id", "outcome_id": "outcome_id", "quote_id": "price_id",
              "quote_as_of_utc": "snapshot_as_of_utc", "source_attempt_id": "source_attempt_id",
              "quote_source": "quote_source", "received_utc": "received_utc", "start_utc": "start_utc",
              "quote_status": "quote_status"}
    if (r["period"] != "Full Game" or any(r[a] != q[b] for a, b in fields.items())
            or number(q["line"]) != number(r["line"]) or number(r["odds"]) != number(q["odds_american"])):
        raise ValueError("Contract or clock mismatch")


def load_run(run, captures):
    receipt = json.loads((run / "run_receipt.json").read_bytes())
    if (receipt["archive_sha256"] != R13 or receipt["scope"] != "R13_2026_BOWL_RESEARCH_V1"
            or receipt["mode"] != "RESEARCH_REFRESH" or receipt["production"] != "NO"):
        raise ValueError("Requires a sealed R13 research refresh")
    required = {"all.csv", "frozen_output.json", "board_input.json", "model_input.csv",
                "espn_bowls.json", "postseason.json"}
    if receipt["playoffs_added"]:
        required.add("playoff_input.csv")
    if not required.issubset(receipt["files"]):
        raise ValueError("Incomplete snapshot")
    for name, digest in receipt["files"].items():
        if sha(run / name) != digest:
            raise ValueError(f"Changed R13 evidence {name}")
    q = quotes(captures / receipt["capture"], receipt["quotes_sha256"])
    rows = read(run / "all.csv")
    if len(rows) != receipt["model_rows"]:
        raise ValueError("Missing original signals")
    for r in rows:
        verify(r, q[key(r)])
    def load(name):
        return json.loads((run / name).read_bytes())
    ref = {(g["tip"], g["away"] + " @ " + g["home"]): g["reference_id"]
           for g in load("board_input.json")}
    schedule = read(run / ("playoff_input.csv" if receipt["playoffs_added"] else "model_input.csv"))
    games = {r["game_id"]: r for r in schedule if r["completed"] == "False"}
    if any(r["away_points"] or r["home_points"] for r in games.values()):
        raise ValueError("Unmasked target")
    table = ratings([r for r in schedule if r["completed"] == "True"], stamp(receipt["feature_cutoff"]))
    post = {x["espn_id"]: x for x in load("postseason.json")}
    neutral = {e["id"]: e["competitions"][0]["neutralSite"] for e in load("espn_bowls.json")["events"]}
    return receipt, rows, q, ref, games, table, post, neutral


def context(model, table, fixture, event, neutral):
    a, h = fixture["a"], fixture["h"]
    if {a, h} != {event["away"], event["home"]}:
        raise ValueError("Wrong opponents")
    s, t = inputs(table, event["away"], event["home"], neutral)
    if a != event["away"]:
        s = -s
    weights, ess = model.weights(s, t)
    return weights, dict(strength_diff=s, expected_points_input=t, effective_games=ess)


def score(model, weights, q):
    prob = model.probability(weights, q["market"], q["side"], number(q["line"]))
    val = priced(prob, float(q["odds_american"]), q["price_id"])
    return dict(p_win=prob[0], p_push=prob[1], p_loss=prob[2], ev=val.ev,
                full_kelly=val.full_kelly, adjusted_kelly=0.0, ev_basis=val.ev_basis,
                full_kelly_basis=val.full_kelly_basis, break_even_decisive=val.break_even,
                adjustment="RESEARCH_ZERO_ALLOCATION")


def forecasts(model, loaded, time):
    receipt, rows, quotes_by_id, ref, games, table, post, neutral = loaded
    seen = set()
    for r in rows:
        k = key(r)
        if k in seen:
            continue
        seen.add(k)
        q = quotes_by_id[k]
        result = {f: r[f] for f in (
            "event_id espn_id matchup start_utc tip market side selection line odds quote_id market_id "
            "outcome_id source_attempt_id quote_as_of_utc received_utc quote_source quote_status"
        ).split()}
        result.update(raw_sha256=q["raw_sha256"], capture=receipt["capture"], model_version=VERSION,
                      feature_cutoff=receipt["feature_cutoff"], score_utc=time, production="NO",
                      role="Research", tier="Research only", status="BLOCKED", reason="",
                      basis="Retrospective", cash_status="NO_VERIFIED_PREBET_LINK")
        try:
            reason = eligible(q)
            if reason or r["matchup_status"] != "CONFIRMED":
                raise ValueError(reason or r["matchup_status"])
            event = post[r["espn_id"]]
            start = stamp(r["start_utc"])
            if (event["state"] != "pre" or stamp(event["start"]) != start or
                    not stamp(receipt["feature_cutoff"]) <= stamp(r["quote_as_of_utc"])
                    <= stamp(receipt["selection_utc"]) < start):
                raise ValueError("Ineligible schedule or time")
            fixture = games[ref[r["tip"], r["matchup"]]]
            weights, info = context(model, table, fixture, event, neutral[r["espn_id"]])
            result.update(score(model, weights, q), **info, status="SCORED_EV")
        except (ValueError, KeyError, TypeError) as exc:
            result["reason"] = str(exc) or "Unavailable input"
        yield result


def check_pairs(rows):
    paired = defaultdict(dict)
    for r in rows:
        if r["status"] == "SCORED_EV":
            paired[r["event_id"], r["market"]][r["side"]] = r
    for (_, market), pair in paired.items():
        if len(pair) == 2:
            a, b = (pair[k] for k in SIDES[market])
            if (market != "Moneyline" and float(a["line"]) != float(b["line"]) *
                    (-1 if market == "Spread" else 1)):
                raise ValueError("Mismatched lines")
            if abs(a["p_win"] - b["p_loss"]) + abs(a["p_push"] - b["p_push"]) > 1e-10:
                raise ValueError("Contradictory probabilities")

def december_check(model, loaded, captures):
    """Retrospective matched-price diagnostic only. Never use the target outcomes as inputs."""
    _, _, _, _, games, table, post, neutral = loaded
    quotes_by_id = quotes(captures / "20261215T222321Z_e9d24c", DEC15)
    for event in post.values():
        if event["status"] != "STATUS_FINAL":
            continue
        pair = {event["away"], event["home"]}
        matches = [f for f in games.values() if {f["a"], f["h"]} == pair
                   and stamp(f["start_date"]) == stamp(event["start"])]
        if len(matches) != 1:
            continue
        fixture = matches[0]
        weights, _ = context(model, table, fixture, event, neutral[event["espn_id"]])
        margin = event["away_points"] - event["home_points"]
        if fixture["a"] != event["away"]:
            margin *= -1
        total = event["away_points"] + event["home_points"]
        for market, sides in SIDES.items():
            pair_q = [quotes_by_id.get((fixture["game_id"], market, s)) for s in sides]
            if any(not q or eligible(q) or stamp(q["start_utc"]) != stamp(event["start"])
                   for q in pair_q):
                continue
            for q in pair_q:
                pred = score(model, weights, q)
                sign = 1 if q["side"] == sides[0] else -1
                edge = sign * (total - float(q["line"])) if market == "Total" else (
                    sign * margin + float(q["line"] or 0))
                odds = float(q["odds_american"])
                imp = [1 / (1 + net_multiple(float(t["odds_american"]))) for t in pair_q]
                yield dict(q, **pred, model_version=VERSION, espn_id=event["espn_id"],
                           actual_margin=margin, actual_total=total,
                           outcome="WIN" if edge > 0 else "LOSS" if edge < 0 else "PUSH",
                           paper_units=net_multiple(odds) if edge > 0 else -1 if edge < 0 else 0,
                           no_vig_decisive=pred["break_even_decisive"] / sum(imp),
                           model_decisive=pred["p_win"] / (1 - pred["p_push"]),
                           production="NO", basis="RETROSPECTIVE_PAPER_ONLY")


def diagnostics(rows):
    for market in SIDES:
        subset = [r for r in rows if r["market"] == market]
        test = [r for r in subset if r["side"] == SIDES[market][0] and r["outcome"] != "PUSH"]
        pos = [r for r in subset if r["ev"] > 0]
        def brier(field):
            if test:
                return sum((r[field] - (r["outcome"] == "WIN")) ** 2 for r in test) / len(test)
        yield market, dict(games=len(subset) // 2, decisive=len(test), positive=len(pos),
                           paper_net=sum(r["paper_units"] for r in pos),
                           model_brier=brier("model_decisive"), market_brier=brier("no_vig_decisive"))


def write(path, rows, schema=None):
    keys = list(dict.fromkeys(k for r in (schema or rows) for k in r))
    with path.open("x", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, keys)
        writer.writeheader()
        writer.writerows(rows)


def publish(history, captures, run, out):
    if out.exists():
        raise FileExistsError(out)
    started = now()
    parent_hash = sha(run / "run_receipt.json")
    loaded = load_run(run, captures)
    receipt, originals = loaded[:2]
    blob = freeze(history)
    model = Model(blob)
    validation = list(evaluate(model, history))
    current = list(forecasts(model, loaded, now()))
    check_pairs(current)
    paper = list(december_check(model, loaded, captures))
    # A wide, one-row-per-contract comparison keeps the original attribution intact.
    signals = defaultdict(dict)
    for r in originals:
        release = r["model_version"]
        if release + " ev" in signals[key(r)]:
            raise ValueError("Duplicate original model")
        for field in ("tier", "status", "p_win", "p_push", "p_loss", "ev", "conditional_ev",
                      "full_kelly", "adjusted_kelly", "production"):
            signals[key(r)][release + " " + field] = r[field]
    current.sort(key=lambda r: stamp(r["start_utc"]))
    paired = [dict(r, **signals[key(r)]) for r in current]
    positive = [r for r in paired if r.get("ev", 0) > 0]
    out.mkdir(exist_ok=False, parents=True)
    (out / "model.json").write_bytes(blob)
    write(out / "research.csv", current)
    write(out / "comparison.csv", paired)
    write(out / "positive_research.csv", positive, paired)
    write(out / "validation.csv", validation)
    write(out / "paper.csv", paper)
    if (sha(run / "run_receipt.json") != parent_hash or
            any(sha(run / name) != digest for name, digest in receipt["files"].items())):
        raise ValueError("Source evidence changed")
    info = dict(started=started, finished=now(), release=VERSION, production="NO",
                model_sha256=MODEL_SHA, parent_run=run.name, parent_receipt=sha(run / "run_receipt.json"),
                capture=receipt["capture"], quote_hash=receipt["quotes_sha256"],
                prior_quote_hash=DEC15, phase="RETROSPECTIVE", history=history.name,
                original_records=len(originals), original_files_verified=len(receipt["files"]),
                inputs={p.name: sha(p) for p in Path(__file__).parent.glob("ncaafb_p6*.*")},
                outputs={p.name: sha(p) for p in out.iterdir()},
                validation=dict(summary(validation)), paper=dict(diagnostics(paper)),
                coverage={k: dict(sides=sum(r["market"] == k for r in current),
                                  scored=sum(r["market"] == k and "ev" in r for r in current),
                                  positive=sum(r["market"] == k for r in positive)) for k in SIDES})
    (out / "receipt.json").write_text(json.dumps(info, indent=2, allow_nan=False), encoding="utf-8")
    return info
