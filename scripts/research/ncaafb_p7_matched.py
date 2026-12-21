"""Read-only supplement for one paired decision per game and market. No fitting."""
from collections import Counter, defaultdict
from itertools import combinations
import json
import math
from pathlib import Path
from statistics import fmean
from tempfile import TemporaryDirectory

import numpy as np

from .ncaafb_p6 import SIDES, read, sha
from .ncaafb_p7_forward import final_state, review
from .ncaafb_p7_prices import pair
from .verify_ncaafb_p7 import check

PIN = "c469dcf1ce1498920bdef2797ac95e05f7403af9fc574581e34aa3d50be3c10b"
ROLES = ("cal", "raw", "book")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def implied(price):
    odds = float(price)
    require(math.isfinite(odds) and abs(odds) >= 100, "Invalid American odds")
    return 100 / (100 + odds) if odds > 0 else -odds / (100 - odds)


def outcome(row):
    margin, total = int(row["margin"]), int(row["total"])
    require(0 < abs(margin) <= total and (margin + total) % 2 == 0, "Bad score")
    first = row["side"] == SIDES[row["market"]][0]
    if row["market"] == "Total":
        diff = total - float(row["line"])
        edge = diff if first else -diff
    else:
        edge = (margin if first else -margin) + float(row["line"] or 0)
    return "WIN" if edge > 0 else "LOSS" if edge < 0 else "PUSH"


def paired_interval(delta):
    if len(delta) < 2:
        return None
    sims = np.random.default_rng(71219).choice(delta, (4000, len(delta))).mean(axis=1)
    return np.quantile(sims, [.025, .975]).tolist()


def measure(matches):
    """Condition the first side on a decision. Do not invent a market push rate."""
    decisions = []
    for a, b in matches:
        require(a["result"] == outcome(a) and b["result"] == outcome(b), "Grade mismatch")
        require((a["margin"], a["total"]) == (b["margin"], b["total"]), "Score mismatch")
        if a["result"] == "PUSH":
            continue
        p, q = implied(a["odds"]), implied(b["odds"])
        row = dict(book=p / (p + q), y=int(a["result"] == "WIN"))
        for role in ("raw", "cal"):
            win, loss, push = (float(a[role + "_p_" + k]) for k in ("win", "loss", "push"))
            require(win > 0 and loss > 0 and push >= 0 and
                    math.isclose(win + loss + push, 1, abs_tol=1e-10), "Bad distribution")
            row[role] = win / (win + loss)
        decisions.append(row)
    report = dict(games=len(matches), pushes=len(matches)-len(decisions), decisions=len(decisions),
                  observed=None, estimates=None, differences=None)
    if not decisions:
        return report
    observed = fmean(d["y"] for d in decisions)
    report.update(observed=observed, estimates={}, differences={})
    losses = {}
    for role in ROLES:
        avg = fmean(d[role] for d in decisions)
        losses[role] = dict(brier=[(d[role] - d["y"])**2 for d in decisions],
                            log_loss=[-math.log(d[role] if d["y"] else 1-d[role]) for d in decisions])
        report["estimates"][role] = dict(mean_probability=avg, calibration_gap=avg-observed,
                                         **{k: fmean(v) for k, v in losses[role].items()})
    for a, b in combinations(ROLES, 2):
        diffs = report["differences"][a + "_minus_" + b] = {}
        for metric in ("brier", "log_loss"):
            delta = np.subtract(losses[a][metric], losses[b][metric])
            diffs[metric] = dict(change=float(delta.mean()), paired_95=paired_interval(delta))
    return report


def summarize(rows, reference):
    groups = defaultdict(list)
    finals = {}
    for a, b in pair(rows):
        score = (a["margin"], a["total"])
        require(finals.setdefault(a["espn_id"], score) == score, "Cross-market score conflict")
        groups[a["market"]].append((a, b))
    expected = {r["market"]: r for r in reference}
    require(groups.keys() == expected.keys(), "Missing market")
    result = {}
    for market in SIDES:
        scores = result[market] = measure(groups.get(market, []))
        if not scores["games"]:
            continue
        ref = expected[market]
        require((ref["n"], ref["decisive"]) == (scores["games"], scores["decisions"]), "Count mismatch")
        if scores["decisions"]:
            for role, col in (("raw", "raw_decisive"), ("cal", "cal_decisive"), ("book", "book")):
                require(math.isclose(scores["estimates"][role]["brier"], ref[col], abs_tol=1e-12),
                        "Decisive Brier mismatch")
    return result


def check_history(runs, proofs, locked, sealed):
    """A later matching fixture cannot erase earlier evidence of an identity change."""
    roster = {r["espn_id"]: r for r in locked}
    by_run = {p.name: p for p in runs}
    require(len(by_run) == len(runs), "Ambiguous source run")
    for proof in proofs:
        path = by_run[proof["run"]] / "espn_bowls.json"
        require(sha(path) == proof["sha256"], "Changed snapshot")
        for event in json.loads(path.read_bytes())["events"]:
            key = event["id"]
            if key not in roster:
                continue
            state, _ = final_state(roster[key], event, proof["observed"], sealed)
            if state in {"IDENTITY_OR_START_CHANGED", "CLOCK_CONFLICT", "INVALID_SCORE"}:
                raise ValueError(f"{state} for ESPN {key} in {proof['run']}")


def assess(root, dest):
    """Use a fresh destination under the private Phase 7 directory. Never reuse a review."""
    folder = root / "phase7_20261219/commitment"
    require(sha(folder / "lock.json") == PIN, "Wrong lock")
    require(check(root / "phase6_20261219_verified", folder) == 204, "Incomplete reconstruction")
    runs = [p.parent for p in root.glob("202*-*-*/2*/run_receipt.json")]
    summary = review(folder, PIN, runs, dest)
    states = read(dest / "games.csv", summary["hashes"]["games.csv"])
    complete = {r["espn_id"] for r in states if r["state"] == "FINAL"}
    locked = read(folder / "forward.csv")
    check_history(runs, summary["observations"], locked, json.loads((folder / "lock.json").read_bytes())["sealed"])
    require(len(states) == len({r["espn_id"] for r in states}) == 34 and
            {r["espn_id"] for r in states} == {r["espn_id"] for r in locked}, "Roster mismatch")
    grades = read(dest / "grades.csv", summary["hashes"]["grades.csv"]) if complete else []
    require(len(grades) == summary["settled_sides"] == len(complete)*6, "Incomplete grades")
    expected = {r["quote_id"]: r for r in locked if r["espn_id"] in complete}
    for row in grades:
        original = expected.pop(row["quote_id"])
        require(all(row[k] == v for k, v in original.items()), "Quote or prediction changed")
    require(not expected, "Missing quote")
    forward = summarize(grades, summary["markets"])
    require(all(v["games"] == len(complete) for v in forward.values()), "Incomplete markets")
    history = json.loads((folder / "evaluation.json").read_bytes())
    past = {k: summarize(read(folder / (k + ".csv")), history[k]) for k in ("november", "bowls")}
    output = dict(lock=PIN, checked=summary["checked"], review_sha256=sha(dest / "review.json"),
                  implementation=sha(Path(__file__)), production="NO", screened_runs=len(runs),
                  states=dict(Counter(r["state"] for r in states)), settled_sides=len(grades),
                  all_graded=len(complete) == 34, forward=forward, retrospective=past)
    with (dest / "matched.json").open("x", encoding="utf-8") as f:
        json.dump(output, f, allow_nan=False, indent=2)
    return output


def verify_review(root, source, output):
    """Replay in isolation. Write a new companion file only for an exact evidence match."""
    if output.exists():
        raise FileExistsError(output)
    original = source / "review.json"
    digest = sha(original)
    report = json.loads(original.read_bytes())
    with TemporaryDirectory() as tmp:
        replay = Path(tmp) / "replay"
        matched = assess(root, replay)
        repeated = json.loads((replay / "review.json").read_bytes())
        require(report == dict(repeated, checked=report["checked"]), "Review differs from current evidence")
        for name, expected in repeated["hashes"].items():
            require(sha(source / name) == expected, "Changed review evidence")
        require(("grades.csv" in repeated["hashes"]) == (source / "grades.csv").exists(), "Unexpected grades")
        require(sha(original) == digest, "Review changed during verification")
        matched.update(verified_utc=matched["checked"], checked=report["checked"], review_sha256=digest)
        with output.open("x", encoding="utf-8") as f:
            json.dump(matched, f, allow_nan=False, indent=2)
    return matched
