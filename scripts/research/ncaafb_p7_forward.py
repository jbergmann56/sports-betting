"""Phase 7 research ledger and read-only grading of later, sealed scoreboard evidence."""
from collections import Counter, defaultdict
import json
import math
from pathlib import Path

from .ncaafb_p6 import MODEL_SHA, read, sha, stamp
from .ncaafb_p6_report import now, write
from .ncaafb_p7 import P6_RECEIPT, VERSION, compare, sources, walk
from .ncaafb_p7_prices import december, forecast, grade, november, pair, results

FEED = ("https://site.api.espn.com/apis/site/v2/sports/football/college-football/scoreboard"
        "?dates=2026&seasontype=3&week=1&groups=80&limit=500")


def save(path, value):
    with path.open("x", encoding="utf-8") as f:
        json.dump(value, f, allow_nan=False, indent=2)


def fixture(e):
    comp, = e["competitions"]
    teams = {t["homeAway"]: t["id"] for t in comp["competitors"]}
    if len(comp["competitors"]) != 2 or not teams["away"] or not teams["home"] or teams["away"] == teams["home"]:
        raise ValueError("Ambiguous game")
    return teams["away"], teams["home"]


def pending(model, params, run, p6, prepared):
    espn = {e["id"]: e for e in json.loads((run / "espn_bowls.json").read_bytes())["events"]}
    if params["target_year"] != 2026 or params["train_years"] != [2023, 2024, 2025]:
        raise ValueError("Wrong vintage")
    for r in read(p6 / "research.csv"):
        if r["status"] != "SCORED_EV":
            if r["status"] != "BLOCKED" or r["p_win"] or r["ev"]:
                raise ValueError("Unexpected original status")
            continue
        e = espn[r["espn_id"]]
        kickoff = stamp(r["start_utc"])
        if (r["quote_status"] != "OFFERED_PREGAME" or stamp(e["date"]) != kickoff or
                e["status"]["type"]["state"] != "pre" or
                not stamp(r["quote_as_of_utc"]) <= stamp(r["received_utc"]) <= stamp(r["score_utc"])
                <= stamp(prepared) < kickoff):
            raise ValueError("Not a pregame commitment")
        a, h = fixture(e)
        q = dict(r, odds_american=r["odds"], price_id=r["quote_id"])
        values = forecast(model, params, q, float(r["strength_diff"]), float(r["expected_points_input"]))
        for k in ("p_win", "p_loss", "p_push", "ev", "full_kelly", "adjusted_kelly"):
            if not math.isclose(values["raw_" + k], float(r[k]), abs_tol=1e-10):
                raise ValueError("Nonreproducing original")
        row = {k: r[k] for k in (
            "event_id espn_id matchup start_utc tip market side selection line odds quote_id market_id "
            "outcome_id source_attempt_id quote_as_of_utc received_utc quote_source quote_status "
            "raw_sha256 capture model_version feature_cutoff score_utc").split()}
        yield dict(row, **values, candidate_score_utc=prepared, away_id=a, home_id=h,
                   status="PENDING", basis="PRE_KICKOFF_AT_ARCHIVED_PRICE")


def lock(history, data, run, p6, folder):
    if folder.exists():
        raise FileExistsError(folder)
    start = now()
    model = sources(p6, run)
    params, grid = walk(model, history, run)
    audit, nov = november(model, params[2026], data, grid)
    dec = list(december(model, params[2026], data, run, p6))
    rows = list(pending(model, params[2026], run, p6, now()))
    if (len(list(pair(rows))) != 102 or len({r["espn_id"] for r in rows}) != 34 or
            len({r["quote_id"] for r in rows}) != 204):
        raise ValueError("Incomplete or duplicate cohort")
    summary = {name: list(results(group)) for name, group in (("november", nov), ("bowls", dec))}
    for x in grid:
        x["phase"] = "post" if x["week"] == 16 else "regular"
    summary["years"] = list(compare(grid, ("year", "market")))
    summary["phase"] = list(compare(grid, ("phase", "market")))
    summary["pooled"] = list(compare(grid, ("market",)))
    folder.mkdir(parents=True, exist_ok=False)
    save(folder / "calibration.json", params)
    save(folder / "evaluation.json", summary)
    for name, records in (("forward", rows), ("season_tests", grid), ("november", nov),
                          ("bowls", dec), ("excluded_november", audit),
                          ("excluded_board", [r for r in read(p6/"research.csv") if r["status"] == "BLOCKED"])):
        write(folder / (name + ".csv"), records)
    sources(p6, run)
    sealed = now()
    if stamp(sealed) >= min(stamp(r["start_utc"]) for r in rows):
        raise ValueError("Late seal")
    info = dict(version=VERSION, production="NO", phase6_sha256=MODEL_SHA, phase6_receipt=P6_RECEIPT,
                started=start, sealed=sealed, sides=len(rows), events=34,
                positive={k: sum(r[k + "_ev"] > 0 for r in rows) for k in ("raw", "cal")},
                code={f.name: sha(f) for f in Path(__file__).parent.glob("ncaafb_p7*.py")},
                hashes={f.name: sha(f) for f in folder.iterdir()})
    save(folder / "lock.json", info)
    return info


def final_state(r, e, observed, sealed):
    """Only verified finals can contribute. Changed identity/time needs manual evidence."""
    if not e:
        return "MISSING_EVENT", None
    if (r["espn_id"] != e["id"] or fixture(e) != (r["away_id"], r["home_id"]) or
            stamp(e["date"]) != stamp(r["start_utc"])):
        return "IDENTITY_OR_START_CHANGED", None
    status = e["status"]["type"]
    if status["name"] != "STATUS_FINAL" or status["state"] != "post" or not status["completed"]:
        if status["name"] in ("STATUS_SCHEDULED", "STATUS_IN_PROGRESS", "STATUS_HALFTIME"):
            return "PENDING", None
        return "REVIEW_" + status["name"], None
    if not stamp(sealed) < stamp(e["date"]) < stamp(observed):
        return "CLOCK_CONFLICT", None
    scores = {t["homeAway"]: int(t["score"]) for t in e["competitions"][0]["competitors"]}
    a, h = scores["away"], scores["home"]
    if min(a, h) < 0 or a == h:
        return "INVALID_SCORE", None
    return "FINAL", (a - h, a + h)


def review(folder, lock_digest, runs, dest):
    """Pass all archived snapshots since lock. Never replace a grade or refit."""
    if dest.exists():
        raise FileExistsError(dest)
    if sha(folder / "lock.json") != lock_digest:
        raise ValueError("Unrecognized commitment")
    info = json.loads((folder / "lock.json").read_bytes())
    for name, digest in info["hashes"].items():
        if sha(folder / name) != digest:
            raise ValueError("Modified commitment")
    locked = read(folder / "forward.csv")
    if len(list(pair(locked))) != 102:
        raise ValueError("Incomplete commitment")
    first = {r["espn_id"]: r for r in locked}
    states = defaultdict(list)
    proofs = []
    for run in sorted(set(runs)):
        receipt = json.loads((run / "run_receipt.json").read_bytes())
        if receipt["mode"] != "RESEARCH_REFRESH":
            continue
        for name in ("sources.json", "espn_bowls.json"):
            if sha(run / name) != receipt["files"][name]:
                raise ValueError("Invalid scoreboard evidence")
        src = json.loads((run / "sources.json").read_bytes())["espn_bowls.json"]
        if src["sha256"] != receipt["files"]["espn_bowls.json"] or src["url"] != FEED:
            raise ValueError("Wrong scoreboard")
        observed = src["observed"]
        if stamp(observed) <= stamp(info["sealed"]):
            continue
        if not stamp(observed) <= stamp(receipt["score_utc"]) <= stamp(now()):
            raise ValueError("Invalid observation clock")
        events = json.loads((run / "espn_bowls.json").read_bytes())["events"]
        index = {e["id"]: e for e in events}
        if len(events) != len(index):
            raise ValueError("Duplicate event ID")
        proofs.append(dict(src, run=run.name, receipt=sha(run / "run_receipt.json")))
        for key, row in first.items():
            status, score = final_state(row, index.get(key), observed, info["sealed"])
            states[key].append((stamp(observed), status, score, run.name))
    graded, progress = [], []
    for key, row in first.items():
        seen = sorted(states[key])
        if not seen:
            progress.append(dict(espn_id=key, matchup=row["matchup"], state="AWAITING_NEW_SNAPSHOT"))
            continue
        _, state, result, source = seen[-1]
        finals = {score for _, flag, score, _ in seen if flag == "FINAL"}
        if len(finals) > 1 or (finals and state != "FINAL"):
            state = "FINAL_CONFLICT"
        if state == "FINAL":
            graded.extend(grade(dict(r, evidence=source), *result) for r in locked if r["espn_id"] == key)
        progress.append(dict(espn_id=key, matchup=row["matchup"], state=state, evidence=source))
    metrics = list(results(graded))
    dest.mkdir(parents=True, exist_ok=False)
    write(dest / "games.csv", progress)
    if graded:
        write(dest / "grades.csv", graded)
    report = dict(checked=now(), version=VERSION, lock=lock_digest, production="NO",
                  states=dict(Counter(x["state"] for x in progress)), observations=proofs,
                  settled_sides=len(graded), markets=metrics,
                  hashes={f.name: sha(f) for f in dest.iterdir()})
    save(dest / "review.json", report)
    return report
