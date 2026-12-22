"""Private, read-only NFL settlement dashboard. Keep ticket identities in memory."""
from argparse import ArgumentParser
from collections import defaultdict
from contextlib import closing
import csv
from datetime import date, datetime, time, timedelta, timezone
import json
from pathlib import Path
import sqlite3

from gambling.accounts import sheet_links as sl
from scripts.research.nfl_phase8 import CT, REF, check, digest, reconcile, stats, summarize

DAYS = (7, 30, 60, 90, 180, 365)


def season_start(data, cutoff):
    """Select the latest season already underway in the pinned NFL schedule."""
    with closing(sqlite3.connect((data/"gambling.sqlite").resolve().as_uri()+"?mode=ro", uri=True)) as db:
        pin = db.execute("""SELECT p.slate_date, p.run_id, m.source_sha256
            FROM pipeline_runs p JOIN md_run_inputs m
            ON m.run_id='NFL_LIVE_'||p.run_id||'_'||p.slate_date
            WHERE p.sport='NFL' AND m.stage_path='inputs/games_snapshot.csv'
            ORDER BY p.started_utc DESC LIMIT 1""").fetchone()
    check(pin, "missing NFL schedule pin")
    week, run, sha = pin
    schedule = data/"daily"/"NFL"/week/run/"inputs/games_snapshot.csv"
    check(digest(schedule) == sha, "schedule digest mismatch")
    starts = defaultdict(list)
    with schedule.open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            if row["game_type"] == "REG" and row["week"] == "1":
                starts[int(row["season"])].append(date.fromisoformat(row["gameday"]))
    day = cutoff.astimezone(CT).date()
    opening = max((min(v) for v in starts.values() if min(v) <= day), default=None)
    check(opening and (day-opening).days < 366, "no corresponding season")
    return opening, dict(week=week, run=run, sha256=sha, opening=opening.isoformat())


def grouped(rows, field):
    groups = defaultdict(list)
    for row in rows:
        groups[row[field] or "Unknown"].append(row)
    return [dict(label=k, **stats(v)) for k, v in sorted(groups.items())]


def snapshot(rows):
    # Primary assignments partition cash. Secondary links belong only in separate views.
    base = summarize(rows, include_authorization=True)
    primary = [r for r in rows if r["is_primary"]]
    against = [r for r in primary if r["reason_code"] in sl.AGAINST_MODEL_CODES]
    unmatched = [r for r in primary if r["attribution_class"] not in sl.SIGNAL_CLASSES
                 and r["reason_code"] not in sl.AGAINST_MODEL_CODES]
    signals = base["primary_signals"]
    check(signals["bets"] + len(against) + len(unmatched) == len(primary), "partition mismatch")
    daily = defaultdict(int)
    for r in primary:
        day = datetime.fromisoformat(r["settled_utc"]).astimezone(CT).date()
        daily[day.isoformat()] += r["net_pnl_cents"]
    return dict(all=base["all_settled"], signals=signals, against=stats(against),
                unmatched=stats(unmatched), reasons=grouped(unmatched,"reason_code"),
                markets=grouped(primary,"market"), cohorts=base["nonadditive_views"],
                daily_cents=dict(sorted(daily.items())))


def periods(rows, start, end, opening):
    check(start.tzinfo and end.tzinfo and start < end, "invalid coverage")
    first, stop = start.astimezone(CT), end.astimezone(CT)
    primary = {r[REF]:r for r in rows if r["is_primary"]}
    check(len(primary) == sum(bool(r["is_primary"]) for r in rows), "duplicate primary")
    settled = []
    for r in rows:
        check(r[REF] in primary and all(r[k] == primary[r[REF]][k] for k in (
            "ticket_status","settled_utc","result","risk_cents","net_pnl_cents")), "cash identity")
        if r["ticket_status"] == "SETTLED":
            stamp = datetime.fromisoformat(r["settled_utc"])
            check(stamp.tzinfo and start <= stamp <= end, "settlement outside coverage")
            settled.append((stamp,r))

    bounds = {f"{n} days":stop.date()-timedelta(days=n-1) for n in DAYS}
    bounds.update({"Season to date":opening, "Lifetime":None})
    result = {}
    for label, day in bounds.items():
        requested = datetime.combine(day,time.min,CT) if day else None
        since = max(first, requested) if requested else first
        check(since <= stop, "invalid window")
        data = snapshot([r for stamp,r in settled if stamp >= since])
        result[label] = dict(start=since.isoformat(), end=stop.isoformat(),
                             requested_start=requested.isoformat() if requested else None,
                             coverage="Covered" if requested and requested >= first else "Partial", **data)
    return result


def evaluate(data, package):
    evidence, rows, start, end = reconcile(data, package)
    opening, schedule = season_start(data, end)
    views = periods(rows, start, end, opening)
    return dict(evidence=evidence, schedule=schedule, periods=views)


def render(report):
    payload = json.dumps(report, allow_nan=False, separators=(",",":")).replace("<", "\\u003c")
    return Path(__file__).with_suffix(".html").read_text(encoding="utf8").replace("__DATA__", payload)


def main():
    parser = ArgumentParser(description=__doc__)
    for key in ("data","package","output"):
        parser.add_argument(key,type=Path)
    args = parser.parse_args()
    target = args.output.resolve()
    check(not any((p/".git").exists() for p in (target,*target.parents)), "private destination required")
    check(not target.is_relative_to(args.data.resolve()) and not target.is_relative_to(args.package.resolve()),
          "keep reports outside evidence folders")
    check(not target.exists(), "output must be a new directory")
    report = evaluate(args.data.resolve(), args.package.resolve())
    report["generated_utc"] = datetime.now(timezone.utc).isoformat()
    page = render(report)
    target.mkdir(parents=True, exist_ok=False)
    (target/"NFL-Performance.json").write_text(json.dumps(report, allow_nan=False, indent=2), encoding="utf8")
    (target/"NFL-Performance.html").write_text(page, encoding="utf8")
    print("Verified", report["periods"]["Lifetime"]["all"]["bets"], "settled NFL tickets")


if __name__ == "__main__":
    main()
