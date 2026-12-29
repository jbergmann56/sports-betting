"""Private, read-only NFL operations audit (v4 and v5 runs) and isolated board recovery."""
import argparse
from contextlib import closing
from datetime import date, datetime, timedelta, timezone
import hashlib
import json
from pathlib import Path
import re
import shutil
import sqlite3

from gambling.pipeline.run_archive import verify
from zoneinfo import ZoneInfo

from gambling.models.nfl.live import auto_week
from gambling.pipeline.nfl_board import schedule_games, schedule_start_utc, team_code
from scripts.verify_nfl_schedule import inspect_log, slots
from scripts.research.nfl_phase10 import RUNTIME_RULE
from scripts.verify_nfl_run import SIDES, digest, read, require

CENTRAL = ZoneInfo("America/Chicago")
DEPLOYED = "f9bbae63f316dcbd18da350eb43ac4fdc8c466e9"
FIRST = date(2026, 12, 19)
LAST = date(2027, 1, 11)
ARTIFACTS = "d05ed9907ba57fce19b580fc9b2912d5393e3e46646c6a51ae4e3359e7eca0c5"
ROLES = {
    "NFL_REV2_CAL_SLATE_20261208": ("CHAMPION", 1, 1),
    "NFL_W8_FULL_SLOPE_SLATE_20261208": ("CHALLENGER", 0, 0),
    "NFL_REV2_CAL_20261024": ("SHADOW", 0, 0),
    "NFL_W8_FULL_SLOPE_20261026": ("SHADOW", 0, 0),
}


def registry(data, now):
    uri = (data / "gambling.sqlite").resolve().as_uri() + "?mode=ro"
    with closing(sqlite3.connect(uri, uri=True)) as db:
        db.execute("BEGIN")
        for release, role in ROLES.items():
            row = db.execute("SELECT role,scoring_authority,wagering_authorized FROM model_release_status "
                             "WHERE release_id=? AND julianday(effective_from_utc)<=julianday(?) "
                             "ORDER BY julianday(effective_from_utc) DESC, status_id DESC LIMIT 1", (release, now)).fetchone()
            require(row == role, f"release drift {release}")
        rows = db.execute("SELECT release_id,artifact_role,sha256 FROM model_release_artifacts "
                          "WHERE release_id IN (?,?,?,?) ORDER BY 1,2,3", tuple(ROLES)).fetchall()
        require(hashlib.sha256(json.dumps(rows).encode()).hexdigest() == ARTIFACTS, "artifact drift")
    return ARTIFACTS


def launches(log, day):
    blocks, issues, valid = [], [], []
    launches_by_slot = {slot: [] for slot in slots(day)}
    for block in re.split(r"(?m)^==== ", log)[1:]:
        header = block.partition("\n")[0].strip()
        if day.strftime("%m/%d/%Y") not in header:
            continue
        match = re.fullmatch(r"\w+ (\d+/\d+/\d+)\s+(\d{1,2}:\d{2}:\d{2})(?:\.\d+)? NFL scheduled ====", header)
        try:
            if not match:
                raise ValueError
            stamp = datetime.strptime(" ".join(match.groups()), "%m/%d/%Y %H:%M:%S")
        except ValueError:
            issues.append(f"{day} malformed or unmarked launch {header}")
            continue
        blocks.append(block)
        slot = stamp.replace(second=0)
        if slot in launches_by_slot:
            launches_by_slot[slot].append(block)
    for slot, matches in launches_by_slot.items():
        if len(matches) != 1:
            issues.append(f"{slot} expected one launch, found {len(matches)}")
            continue
        runs, errors = inspect_log("==== " + matches[0], day)
        errors = [e for e in errors if "expected one completed run" not in e]
        issues.extend(errors)
        if not errors and len(runs) == 1:
            valid.append(runs[0])
        else:
            issues.append(f"{slot} invalid completion")
    _, errors = inspect_log("".join("==== " + b for b in blocks), day)
    issues.extend(e for e in errors if "expected one completed run" not in e)
    return valid, sorted(set(issues))


def coverage(games, quotes, day, start):
    week = auto_week(games, day)
    schedule = schedule_games(games, week)
    rows = [g for g in games if g["season"] == "2026" and g["game_type"] == "REG" and int(g["week"]) == week]
    require(15 <= week <= 18 and len(rows) == len(schedule) == 16 and
            len({team for pair in schedule for team in pair if team}) == 32, "incomplete weekly schedule")
    offered = {(tuple(map(team_code, q["description"].split(" @ "))), q["market"], q["side"])
               for q in quotes if q["quote_status"] == "OFFERED_PREGAME"}
    return [f"{pair} missing {market}/{side}" for pair, game in schedule.items()
            if datetime.fromisoformat(schedule_start_utc(game)) > start
            for market, sides in SIDES.items() for side in sides if (pair, market, side) not in offered]


def transition(games, day):
    if not FIRST <= day <= LAST:
        return "HOLD_REAUTHORIZE"
    if not any(g["season"] == "2026" and g["game_type"] == "REG" and
               date.fromisoformat(g["gameday"]) >= day for g in games):
        return "HOLD_NO_REGULAR_GAME"
    return f"2026-W{auto_week(games, day):02d}"


def inventory(root):
    require(root.is_dir() and not root.is_symlink() and not getattr(root, "is_junction", lambda: False)(),
            "invalid archive root")
    files = {}
    for path in root.rglob("*"):
        require(not path.is_symlink() and not getattr(path, "is_junction", lambda: False)()
                and path.resolve().is_relative_to(root.resolve()), "external archive member")
        if path.is_file():
            files[path.relative_to(root).as_posix()] = digest(path)
    return files


def clone(source, target, expected):
    require(not target.resolve().is_relative_to(source.resolve()), "nested destination")
    require(inventory(source) == expected and expected, "source digest mismatch")
    target.mkdir()
    for name in expected:
        dst = target / name
        dst.parent.mkdir(parents=True, exist_ok=True)
        with (source / name).open("rb") as src, dst.open("xb") as out:
            shutil.copyfileobj(src, out)
    require(inventory(target) == expected, "copy digest mismatch")


def save(root, report):
    path = root / "report.json"
    with path.open("x", encoding="utf8") as stream:
        json.dump(report, stream, indent=2, sort_keys=True)
    print(path, digest(path), report["status"], report["issues"])
    return int(bool(report["issues"]))


def audit(data, day, output):
    require(not output.resolve().is_relative_to(data.resolve()), "private destination required")
    output.mkdir()
    now = datetime.now(timezone.utc)
    issues, boards = [], {}
    report = dict(day=str(day), checked=now.isoformat(), runtime=RUNTIME_RULE, issues=issues, boards=boards,
                  recertification="OWNER_REQUIRED", releases=ROLES)
    runs = []
    try:
        require(FIRST <= day <= LAST, "HOLD_REAUTHORIZE")
        require(now.astimezone(CENTRAL).replace(tzinfo=None) > slots(day)[-1], "unfinished day")
        report["registry"] = registry(data, report["checked"])
        log = (data / "logs/morning_nfl.log").read_bytes()
        report["log_sha256"] = hashlib.sha256(log).hexdigest()
        runs, alerts = launches(log.decode("utf8", errors="replace"), day)
        issues.extend(alerts)
    except Exception as error:
        issues.append(str(error))
    for week, run in runs:
        folder = data / "daily/NFL" / week / run
        try:
            from scripts.research.nfl_phase10 import instant, verify_board
            files = inventory(folder)
            games = read(folder / "inputs/games_snapshot.csv")
            manifest = json.loads((folder / "manifest.json").read_bytes())
            require(transition(games, day) == week, "schedule hold or wrong week")
            gaps = coverage(games, read(folder / "inputs/board_capture.csv"), day, instant(manifest["started_utc"]))
            require(not gaps, gaps)
            capture = Path(manifest["inputs"]["capture_quotes_csv"]["path"]).resolve().parent
            require(capture.parent == (data / "captures").resolve(), "unexpected capture location")
            responses = inventory(capture)
            result, _ = verify_board(folder, data, day)
            dest = output / run
            dest.mkdir()
            clone(folder, dest / "board", files)
            clone(capture, dest / "capture", responses)
            require(verify(dest / "board")["status"] == "INTACT", "invalid run seal")
            tomorrow = transition(games, day + timedelta(days=1))
            boards[run] = dict(result=result, tomorrow=tomorrow, files=inventory(dest))
            if tomorrow.startswith("HOLD"):
                issues.append(f"{run} next day {tomorrow}")
        except Exception as error:
            issues.append(f"{run} {type(error).__name__} {error}")
    report["status"] = "REVIEW_REQUIRED" if issues else "VERIFIED_DAY"
    return save(output, report)


def pinned(path, sha):
    content = path.read_bytes()
    require(hashlib.sha256(content).hexdigest() == sha, "report digest mismatch")
    return json.loads(content)


def recover(report, sha, day, run, output):
    record = pinned(report, sha)
    require(record["day"] == str(day) and re.fullmatch(r"\d{8}T\d{6}Z", run), "date or run mismatch")
    board = record["boards"][run]
    require(board["result"]["run"].endswith(":" + run), "run mismatch")
    clone(report.parent / run, output, board["files"])
    require(verify(output / "board")["status"] == "INTACT", "invalid recovered seal")
    print(output / "board/betsheet_interactive.html")
    return 0


def closeout(index, through, output):
    """Preserve pinned daily reports and their evidence, including gaps."""
    require(FIRST <= through <= LAST, "outside registration")
    days = json.loads(index.read_bytes())
    output.mkdir()
    issues, history = [], {}
    for offset in range((through - FIRST).days + 1):
        day = str(FIRST + timedelta(days=offset))
        try:
            path, sha = days[day]
            path = Path(path)
            record = pinned(path, sha)
            # Reports from the v4 runtime carry its SHA; from 2026-12-28 they carry the per-run rule (#192).
            require(record["day"] == day and record["runtime"] in (DEPLOYED, RUNTIME_RULE), "wrong report")
            dest = output / day
            dest.mkdir()
            with (dest / "report.json").open("xb") as out:
                out.write(path.read_bytes())
            pinned(dest / "report.json", sha)
            for run, board in record["boards"].items():
                require(re.fullmatch(r"\d{8}T\d{6}Z", run), "invalid run")
                clone(path.parent / run, dest / run, board["files"])
            history[day] = dict(sha256=sha, runs=sorted(record["boards"]), status=record["status"])
            if record["status"] != "VERIFIED_DAY" or record["issues"] or len(record["boards"]) != len(slots(date.fromisoformat(day))):
                issues.append(f"{day} review required")
        except Exception as error:
            issues.append(f"{day} missing or invalid report {error}")
    return save(output, dict(through=str(through), days=history, issues=issues,
                             status="OWNER_REVIEW" if through == LAST else "INTERIM",
                             postseason="HOLD", new_season="HOLD"))


MIN_FREE_BYTES = 2_000_000_000


def daily(data, root, today=None):
    """Audit every finished day from FIRST through yesterday (Central) that has no report yet, into root/<day>, and
    keep root/index.json (the closeout index: day -> [report path, SHA-256]). Existing days are never re-audited or
    overwritten; a folder without an index entry is reported for review, not replaced. Returns 1 if any day needs
    review. morning_nfl.bat runs this after each scheduled run (2026-12-28)."""
    root.mkdir(parents=True, exist_ok=True)
    free = shutil.disk_usage(root).free
    if free < MIN_FREE_BYTES:            # each day copies ~20 MB of boards and captures (2026-12-28 disk-full incident)
        print(f"skipped: {free / 1e9:.1f} GB free on the archive drive, below {MIN_FREE_BYTES / 1e9:.0f} GB")
        return 1
    index_path = root / "index.json"
    index = json.loads(index_path.read_bytes()) if index_path.exists() else {}
    today = today or datetime.now(CENTRAL).date()
    worst = 0
    for offset in range((min(today - timedelta(days=1), LAST) - FIRST).days + 1):
        day = FIRST + timedelta(days=offset)
        key, folder = str(day), root / str(day)
        if key in index:
            continue
        if folder.exists():
            print(f"{key} folder exists without an index entry; left for review")
            worst = 1
            continue
        worst = max(worst, audit(data, day, folder))
        report = folder / "report.json"
        if report.is_file():
            index[key] = [str(report.resolve()), digest(report)]
            tmp = index_path.with_suffix(".tmp")
            tmp.write_text(json.dumps(index, indent=2, sort_keys=True), encoding="utf8")
            tmp.replace(index_path)
    return worst


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    one_day = sub.add_parser("audit")
    one_day.add_argument("data", type=Path)
    restore = sub.add_parser("recover")
    restore.add_argument("report", type=Path)
    restore.add_argument("sha")
    restore.add_argument("run")
    season = sub.add_parser("closeout")
    season.add_argument("index", type=Path)
    every = sub.add_parser("daily", help="audit each finished day that has no report yet; keep index.json")
    every.add_argument("data", type=Path)
    every.add_argument("root", type=Path)
    for p in (one_day, restore, season):
        p.add_argument("day", type=date.fromisoformat)
        p.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.command == "daily":
        return daily(args.data, args.root)
    if args.command == "audit":
        return audit(args.data, args.day, args.output)
    if args.command == "recover":
        return recover(args.report, args.sha, args.day, args.run, args.output)
    return closeout(args.index, args.day, args.output)


if __name__ == "__main__":
    raise SystemExit(main())
