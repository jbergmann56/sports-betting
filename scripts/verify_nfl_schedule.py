"""Check seven complete Central calendar days of the 2026 regular-season Gambling NFL schedule."""
import argparse
from datetime import date, datetime, timedelta
import json
from pathlib import Path
import re

from scripts.verify_nfl_run import verify_saved


def slots(day):
    times = ["07:30"]
    if day.weekday() in (0, 3):
        times.append("18:15")
    if day.weekday() == 6:
        times.extend(["11:00", "14:15", "18:15"])
    times.extend({"2026-12-19": ["15:00", "18:15"],
                  "2026-12-25": ["11:00", "14:30", "18:15"]}.get(day.isoformat(), []))
    return [datetime.fromisoformat(f"{day}T{t}") for t in times]


def inspect_log(log, end):
    """Do not substitute a rerun for a failed attempt. The stamps precede the NBA wait."""
    start = end - timedelta(days=6)
    expected = {slot: [] for i in range(7) for slot in slots(start + timedelta(days=i))}
    boundaries = list(expected) + slots(end + timedelta(days=1))[:1]
    next_slot = dict(zip(boundaries, boundaries[1:]))
    issues = []
    for block in re.split(r"(?m)^==== ", log)[1:]:
        head = re.match(r"\w+ (\d+/\d+/\d+)\s+(\d+:\d+:\d+)", block)
        if not head:
            continue
        stamp = datetime.strptime(" ".join(head.groups()), "%m/%d/%Y %H:%M:%S")
        if not start <= stamp.date() <= end:
            continue
        if not block.splitlines()[0].rstrip().endswith(" NFL scheduled ===="):
            issues.append(f"{stamp} manual or unmarked launch")
        slot = stamp.replace(second=0)
        status = re.findall(r"(?m)^exit (\d+)", block)
        runs = re.findall(r"(?m)^NFL (\d{4}-W\d+) run (\d{8}T\d{6}Z)", block)
        if status != ["0"] or len(runs) != 1:
            issues.append(f"{stamp} missing or failed run, exit {status}")
            continue
        if slot not in expected:
            issues.append(f"{stamp} off schedule, check Task Scheduler history")
            continue
        week, run = runs[0]
        # All triggers in this December-January registration fall in Central standard time.
        run_ct = datetime.strptime(run, "%Y%m%dT%H%M%SZ") - timedelta(hours=6)
        if not stamp <= run_ct < next_slot[slot]:
            issues.append(f"{stamp} run {run} outside scheduled interval")
            continue
        if f"recorded NFL:{week}:{run}:" not in block or f"pinned NFL_LIVE_{run}_{week}:" not in block:
            issues.append(f"{stamp} missing ledger or pin confirmation")
        expected[slot].append((week, run))
    for slot, matches in expected.items():
        if len(matches) != 1:
            issues.append(f"{slot} expected one completed run, found {len(matches)}")
    completed = [pair for matches in expected.values() for pair in matches]
    if len(set(completed)) != len(completed):
        issues.append("duplicate run ID")
    return completed, issues


def check(data, end, commit=None):
    log = (data / "logs/morning_nfl.log").read_text(encoding="utf-8", errors="replace")
    runs, issues = inspect_log(log, end)
    verified = []
    if not issues:
        for week, run in runs:
            folder = data / "daily/NFL" / week / run
            result = verify_saved(folder, data)
            verified.append(result)
            if result["run"] != f"NFL:{week}:{run}":
                issues.append(f"{run} archive identity differs from scheduled log")
            if (not commit or not re.fullmatch("[0-9a-f]{40}", commit)
                    or result.get("commit") != commit or result.get("dirty") != []):
                issues.append(f"{run} missing, different or dirty reviewed revision")
            if result["source"] != "PUBLIC_FEED_CAPTURE":
                issues.append(f"{run} source was not a captured feed")
            if result["pipeline"] not in ("gambling.pipeline.nfl/4", "gambling.pipeline.nfl/5") or not (folder / "betsheet_interactive.html").is_file():
                issues.append(f"{run} does not demonstrate the v4 interactive candidate")
    return dict(through_ct=str(end), scheduled_completions=len(runs), issues=issues,
                verified=verified, status="REVIEW_REQUIRED" if issues else "READY_FOR_OWNER_REVIEW")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, required=True)
    parser.add_argument("--through", type=date.fromisoformat, required=True)
    parser.add_argument("--commit", help="Full deployed Git SHA, required for readiness")
    args = parser.parse_args()
    report = check(args.data, args.through, args.commit)
    print(json.dumps(report, indent=2))
    raise SystemExit(int(bool(report["issues"])))
