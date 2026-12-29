"""Read-only NFL scheduled monitoring. All outputs are private and advisory."""
import argparse
from collections import Counter
from datetime import date, datetime, timedelta, timezone
import json
from pathlib import Path
import re
from zoneinfo import ZoneInfo

from gambling.models.nfl.live import auto_week
from gambling.pipeline.nfl_board import schedule_games, schedule_start_utc, team_code
from scripts.research.nfl_phase6 import instant
from scripts.research.nfl_phase6_grades import evaluate
from scripts.verify_nfl_run import digest, read, require, verify_saved
from scripts.verify_nfl_schedule import inspect_log, slots

DEPLOYED = "f9bbae63f316dcbd18da350eb43ac4fdc8c466e9"
CENTRAL = ZoneInfo("America/Chicago")


def launches(log, day):
    """Reuse the seven-day log parser on one completed day, retaining all local errors."""
    stamp = day.strftime("%m/%d/%Y")
    blocks = [b for b in re.split(r"(?m)^==== ", log)[1:] if stamp in b.splitlines()[0]]
    runs, issues = inspect_log("".join("==== " + b for b in blocks), day)
    issues = [e for e in issues if "expected one completed run" not in e or e.startswith(str(day))]
    require(not issues and len(runs) == len(blocks) == len(slots(day)), issues or "launch count")
    return runs


def inventory(rows):
    values, excluded = {}, Counter()
    for r in rows:
        if r["model_status"] in ("UNSCORED", "BLOCKED"):
            excluded[r["status_reason"].split(":")[0]] += 1
            continue
        p = r["p_win_given_decisive"] or r["p_win"]
        if not p:
            require(r["model_status"] not in ("SCORED", "CONDITIONAL_SCORED"), "missing scored probability")
            continue
        require(0 <= float(p) <= 1, "invalid model probability")
        key = tuple(r[k] for k in ("event_id", "market", "side", "line", "american_odds",
                                   "model_release_id", "probability_basis"))
        require(key not in values, "duplicate forecast")
        values[key] = float(p)
    return values, dict(excluded)


def drift(before, after):
    common = before.keys() & after.keys()
    differences = [abs(before[k] - after[k]) for k in common]
    return dict(matched=len(common), added=len(after.keys() - before.keys()),
                removed=len(before.keys() - after.keys()), max_abs_change=max(differences, default=None),
                changed=sum(d > 1e-9 for d in differences))


def receipt(q, meta, start, schedule_start):
    require(meta["outcome"] == "OK" and meta["url"] and meta["attempt_id"] == q["source_attempt_id"],
            "source identity")
    captured, received = instant(q["snapshot_as_of_utc"]), instant(meta["received_utc"])
    require(captured == instant(meta["snapshot_as_of_utc"]) and captured <= received <= start,
            "observation chronology")
    require(0 <= int(q["cdn_age_seconds"]) == int(meta["cdn_age_seconds"]) <= 900
            and (start - captured).total_seconds() <= 900, "stale quote")
    if q["quote_status"] == "OFFERED_PREGAME":
        require(q["market_id"] and q["price_id"] and q["outcome_id"] and
                start < min(instant(q["start_utc"]), schedule_start),
                "unverified offer")
    return (start - captured).total_seconds()


def scheduled_scope(games, quotes, day, week, started):
    expected_week = auto_week(games, day)
    require(week == f"2026-W{expected_week:02d}", "week differs from archived schedule")
    schedule = schedule_games(games, expected_week)
    starts = {pair: instant(schedule_start_utc(game)) for pair, game in schedule.items()}
    events, pairs = {}, {}
    for q in quotes:
        pair = tuple(team_code(team) for team in q["description"].split(" @ "))
        eid = q["event_id"]
        require(pair in starts and pairs.setdefault(pair, eid) == eid and events.setdefault(eid, pair) == pair,
                "scheduled event identity")
        if starts[pair] > started:
            require(q["quote_status"] == "OFFERED_PREGAME", "scheduled pregame offer unavailable")
    missing = {pair for pair, kickoff in starts.items() if kickoff > started} - pairs.keys()
    require(not missing, f"missing scheduled games {sorted(missing)}")
    return {eid: starts[pair] for eid, pair in events.items()}


# Decision 2026-12-26 (#192): the shared runtime is redeployed by several sessions, so a run may come from any clean,
# reviewed commit on main; the original v4 runtime stays accepted. Reports carry each run's own commit.
RUNTIME_RULE = "DEPLOYED_OR_REVIEWED_MAIN_PER_RUN"


def reviewed_runtime(run):
    from scripts.verify_nfl_schedule import MAIN, reviewed_revision
    if run.get("dirty") != []:
        return False
    return run.get("commit") == DEPLOYED or reviewed_revision(run, MAIN, None)


def verify_board(folder, data, day):
    manifest = json.loads((folder/"manifest.json").read_bytes())
    started = instant(manifest["started_utc"])
    require(started.astimezone(CENTRAL).date() == day, "wrong scheduled date")
    quotes = read(folder/"inputs/board_capture.csv")
    starts = scheduled_scope(read(folder/"inputs/games_snapshot.csv"), quotes, day, folder.parent.name, started)
    run = verify_saved(folder, data, len(starts), strict_scheduled=True)
    require(reviewed_runtime(run) and run["pipeline"] in ("gambling.pipeline.nfl/4", "gambling.pipeline.nfl/5")
            and run["source"] == "PUBLIC_FEED_CAPTURE" and run["run"] == f"NFL:{folder.parent.name}:{folder.name}",
            "unexpected scheduled identity")
    board = manifest["inputs"]["board"]
    require(not board["start_time_conflicts"] and not board["capture_layout_provenance_gaps"],
            "board provenance or kickoff conflict")
    src = manifest["inputs"]["capture_quotes_csv"]
    raw = Path(src["path"])
    require(digest(raw) == src["sha256"] == digest(folder/"inputs/board_raw.csv"), "quote hash")
    require(digest(folder/"inputs/games_snapshot.csv") == manifest["inputs"]["schedule"]["sha256"], "schedule hash")
    metadata = {m["attempt_id"]: m for m in (json.loads(p.read_bytes()) for p in raw.parent.glob("*.meta.json"))}
    used, ages = {}, []
    for q in quotes:
        m = metadata[q["source_attempt_id"]]
        if m["attempt_id"] not in used:
            require(digest(raw.parent/m["body_file"]) == m["body_sha256"], "raw response hash")
            used[m["attempt_id"]] = m["body_sha256"]
        ages.append(receipt(q, m, started, starts[q["event_id"]]))
    html = folder/"betsheet_interactive.html"
    view = json.JSONDecoder().raw_decode(html.read_text(encoding="utf8").split("const data=", 1)[1])[0]
    ledger = read(folder/"betsheet_v1.csv")
    require({(r["model_release_id"], r["release_role"]) for r in ledger} == {
        ("NFL_REV2_CAL_SLATE_20261208", "CHAMPION"),
        ("NFL_W8_FULL_SLOPE_SLATE_20261208", "CHALLENGER"),
        ("NFL_REV2_CAL_20261024", "SHADOW"),
        ("NFL_W8_FULL_SLOPE_20261026", "SHADOW")}, "deployment role drift")
    require(view["run"] == folder.name and len(view["rows"]) == len(ledger) == run["rows"], "view count")
    require(Counter((r["Contract"], r["Model"]) for r in view["rows"]) ==
            Counter((r["contract_id"], r["model_release_id"]) for r in ledger), "view identities")
    forecasts, excluded = inventory(ledger)
    run.update(max_age_seconds=max(ages), responses=used, capture=src["sha256"], view=digest(html),
               semantic_replay="CERTIFIED", duration_seconds=(instant(manifest["finished_utc"])-started).total_seconds(),
               schedule=manifest["inputs"]["schedule"]["sha256"], manifest=digest(folder/"manifest.json"),
               forecast_counts=dict(Counter(k[5]+"/"+k[1] for k in forecasts)), exclusions=excluded)
    return run, forecasts


def result_gaps(phase6, trial, now):
    """Flag unresolved next-day games. Never infer a final from elapsed time."""
    events = json.loads((phase6/"pregame-event-lock/week15-events.json").read_bytes())["events"]
    require(events.keys() == trial["audit"].keys(), "result population drift")
    return [game for game, row in trial["audit"].items()
            if row["status"] == "PENDING" and now - instant(events[game]["start"]) > timedelta(hours=12)]


def monitor(data, day, phase6):
    now = datetime.now(CENTRAL)
    require(date(2026, 12, 19) <= day <= date(2027, 1, 11) and
            slots(day)[-1] <= now.replace(tzinfo=None), "outside completed registration")
    result = dict(day=str(day), expected=len(slots(day)), runtime=RUNTIME_RULE, runs=[], issues=[],
                  started=now.isoformat(), acceptance=False, authority_change=False)
    try:
        path = data/"logs/morning_nfl.log"
        result["log"] = digest(path)
        log = path.read_text(encoding="utf8", errors="replace")
        runs = launches(log, day)
    except Exception as exc:
        result["issues"].append("schedule "+str(exc))
        runs = []
    previous = None
    if runs and day > date(2026, 12, 19):
        try:
            week, run = launches(log, day - timedelta(days=1))[-1]
            prior, previous = verify_board(data/"daily/NFL"/week/run, data, day - timedelta(days=1))
            result["baseline"] = dict(run=prior["run"], sha256=prior["sha256"])
        except Exception as exc:
            result["issues"].append("missing previous scheduled baseline "+repr(exc))
    for week, run in runs:
        try:
            report, values = verify_board(data/"daily/NFL"/week/run, data, day)
            if previous is not None:
                report["drift"] = drift(previous, values)
                if report["drift"]["changed"]:
                    result["issues"].append(run+" matched probability change")
            if set(report["exclusions"]) - {"STARTED_AT_QUOTE_TIME"}:
                result["issues"].append(run+" unexpected exclusions")
            if not values:
                result["issues"].append(run+" empty forecast population")
            result["runs"].append(report)
            previous = values
        except Exception as exc:
            result["issues"].append(run+" "+repr(exc))
            previous = None
    try:
        trial = evaluate(phase6)
        result["performance_scope"] = "LOCKED_WEEK15_REMAINING_ONLY"
        result["performance"] = {k:trial[k] for k in ("event_lock","joint","calibration","unresolved_forecasts")}
        result["results"] = {k:dict(status=v["status"], receipts=v["receipts"]) for k,v in trial["audit"].items()}
        for game in result_gaps(phase6, trial, now):
            result["issues"].append("unresolved after 12 hours "+game)
        if any(v["status"].startswith("BLOCKED") for v in trial["audit"].values()):
            result["issues"].append("disputed result")
        if any(trial["joint"][k]["unsupported"] for k in ("paired","mixed")):
            result["issues"].append("unsupported joint outcome")
    except Exception as exc:
        result["issues"].append("calibration "+repr(exc))
    result["finished"] = datetime.now(timezone.utc).isoformat()
    result["status"] = "REVIEW_REQUIRED" if result["issues"] else "CHECKS_PASSED"
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, required=True)
    parser.add_argument("--phase6", type=Path, required=True)
    parser.add_argument("--day", type=date.fromisoformat, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    target = args.out.resolve()
    require(not target.is_relative_to(args.data.resolve()) and
            not any((p/".git").exists() for p in target.parents), "private output outside data and Git required")
    report = monitor(args.data, args.day, args.phase6)
    with target.open("x", encoding="utf8") as stream:
        json.dump(report, stream, indent=2, allow_nan=False)
    print(report["status"], len(report["runs"]), report["issues"])
    raise SystemExit(int(bool(report["issues"])))
