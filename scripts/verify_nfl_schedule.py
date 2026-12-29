"""Check seven complete Central calendar days of the 2026 regular-season Gambling NFL schedule."""
import argparse
from datetime import date, datetime, timedelta
import json
from pathlib import Path
import re
import subprocess

from scripts.verify_nfl_run import verify_saved


# Owner setting 2026-12-22 (scripts/betsheet_schedule.json): from the day the setting was deployed, the Gambling NFL
# task runs once a day at 7:30 AM CT, regular season only. Earlier days keep the triggers registered at the time.
SETTING_FROM = date(2026, 12, 23)
SETTING_FILE = Path(__file__).with_name("betsheet_schedule.json")


def _setting_slots(day):
    nfl = json.loads(SETTING_FILE.read_text(encoding="utf-8"))["sports"]["NFL"]
    if not date.fromisoformat(nfl["season"]["start"]) <= day <= date.fromisoformat(nfl["season"]["end"]):
        return []
    return [datetime.strptime(f"{day} {t}", "%Y-%m-%d %I:%M %p") for t in nfl["tasks"]["Gambling NFL"]]


def slots(day):
    if day >= SETTING_FROM:
        return _setting_slots(day)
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
        pinned = (f"pinned NFL_LIVE_{run}_{week}:" in block or f"pinned NFL_LIVE_MO_{run}_{week}:" in block)
        if f"recorded NFL:{week}:{run}:" not in block or not pinned:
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
            if not reviewed_revision(result, commit, data):
                issues.append(f"{run} missing, different or dirty reviewed revision")
            if result["source"] != "PUBLIC_FEED_CAPTURE":
                issues.append(f"{run} source was not a captured feed")
            if result["pipeline"] not in ("gambling.pipeline.nfl/4", "gambling.pipeline.nfl/5") or not (folder / "betsheet_interactive.html").is_file():
                issues.append(f"{run} does not demonstrate the v4 interactive candidate")
    return dict(through_ct=str(end), scheduled_completions=len(runs), issues=issues,
                commits=sorted({v.get("commit") for v in verified if v.get("commit")}),
                verified=verified, status="REVIEW_REQUIRED" if issues else "READY_FOR_OWNER_REVIEW")


MAIN = "MAIN"


# Phase 10/15 runtime rule (decisions 2026-12-26, #192 and #204): a scheduled run may come from the original v4
# runtime or from any clean, reviewed commit on main. Reports carry each run's own commit.
V4_RUNTIME = "f9bbae63f316dcbd18da350eb43ac4fdc8c466e9"
RUNTIME_RULE = "DEPLOYED_OR_REVIEWED_MAIN_PER_RUN"


def reviewed_runtime(run):
    if run.get("dirty") != []:
        return False
    return run.get("commit") == V4_RUNTIME or reviewed_revision(run, MAIN, None)


def reviewed_revision(result, commit, data):
    """A run's code must be clean and reviewed.

    commit = a full SHA: every run must come from that one deployed revision (the original rule).
    commit = MAIN (decision 2026-12-26): each run may come from a different revision, provided every one is a full SHA,
    clean, and on origin/main. Several sessions now redeploy the shared runtime, and every run is reproduced from its
    own sealed inputs anyway, so a redeploy no longer restarts the seven-day window. The report lists the commits.
    """
    got = result.get("commit")
    if result.get("dirty") != [] or not got or not re.fullmatch("[0-9a-f]{40}", got):
        return False
    if commit == MAIN:
        # This checkout (the runtime) runs reviewed main code; a run's commit must be in its history or on origin/main.
        repo = str(Path(__file__).resolve().parents[1])
        return any(subprocess.run(["git", "-C", repo, "merge-base", "--is-ancestor", got, ref],
                                  capture_output=True).returncode == 0 for ref in ("HEAD", "origin/main"))
    return bool(commit) and re.fullmatch("[0-9a-f]{40}", commit) is not None and got == commit


def _day(text):
    if text == "yesterday":
        from zoneinfo import ZoneInfo
        return datetime.now(ZoneInfo("America/Chicago")).date() - timedelta(days=1)
    return date.fromisoformat(text)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, required=True)
    parser.add_argument("--through", type=_day, required=True, help="YYYY-MM-DD, or 'yesterday' (Central)")
    parser.add_argument("--commit", help="Full deployed Git SHA, required for readiness; 'HEAD' = this checkout; "
                                         "'MAIN' = each run's own clean commit must be on origin/main")
    args = parser.parse_args()
    commit = args.commit
    if commit == "HEAD":
        commit = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    report = check(args.data, args.through, commit)
    print(json.dumps(report, indent=2))
    raise SystemExit(int(bool(report["issues"])))
