"""Command line: frozen-evidence audit, Bovada odds capture, rolling SQLite history.

`fetch` only reads Bovada's public odds feed and writes capture files.
`ingest` loads those capture JSON files into the rolling database. Nothing here
authenticates to a sportsbook, submits stakes, or approximates a model.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path
from typing import Any

from .config import Paths, default_paths
from .history import frozen

EXIT_OK, EXIT_CHECK_FAILED, EXIT_FETCH_INCOMPLETE = 0, 1, 2


def _emit(result: Any) -> None:
    print(json.dumps(result, indent=2, default=str))


# -- frozen evidence ---------------------------------------------------------

def cmd_init(args, paths: Paths) -> int:
    print(f"Initialized local history: {frozen.extract_frozen(paths, force=args.force)}")
    return EXIT_OK


def cmd_audit(args, paths: Paths) -> int:
    with frozen.connect_frozen(paths) as con:
        result = frozen.audit(con)
    _emit(result)
    return EXIT_CHECK_FAILED if result["integrity"] != "ok" or result["foreign_key_errors"] else EXIT_OK


def cmd_scores(args, paths: Paths) -> int:
    with frozen.connect_frozen(paths) as con:
        _emit(frozen.frozen_scores(con, args.date, args.batch))
    return EXIT_OK


def cmd_parlays(args, paths: Paths) -> int:
    _emit(frozen.research_parlays(paths, args.date, args.limit))
    return EXIT_OK


# -- capture -----------------------------------------------------------------

def _publish_current(paths, sport: str, run_dir: Path) -> None:
    """Copy a new sheet to data/daily/<SPORT>/<SPORT>_..._current.* (owner setting 2026-12-22). Never raises."""
    try:
        from .pipeline.current_copy import publish_quietly
        publish_quietly(paths.data_dir / "daily", sport, run_dir)
    except Exception as exc:  # a convenience copy must never fail a run
        print(f"  {sport} _current copy not written: {type(exc).__name__}: {exc}", file=sys.stderr, flush=True)
    _refresh_health(paths, sport)


def _refresh_health(paths, sport: str) -> None:
    """Verify the published files and refresh the all-sport health summary (local + Drive). Never raises."""
    try:
        from .ops import health
        r = health.write(Path(paths.data_dir), verify_sport=sport)
        pub = r.get("publication") or {}
        print(f"  {sport} publication check: {pub.get('status')} {'; '.join(pub.get('failures') or [])}".rstrip(),
              file=sys.stderr, flush=True)
    except Exception as exc:  # noqa: BLE001
        print(f"  {sport} health summary not written: {type(exc).__name__}: {exc}", file=sys.stderr, flush=True)


def _seal_ncaafb_run(run: Path) -> None:
    """Write run_archive.json (path, bytes, SHA-256 of every file) once the run folder is complete. Never raises."""
    try:
        from .pipeline import run_archive
        digest = run_archive.seal(run)
        print(f"  NCAAFB run sealed: {run / run_archive.ARCHIVE_INDEX} sha256 {digest}", file=sys.stderr, flush=True)
    except Exception as exc:  # a seal problem is reported, never a failed sheet
        print(f"  NCAAFB run not sealed: {type(exc).__name__}: {exc}", file=sys.stderr, flush=True)


def cmd_ncaafb_refresh(args, paths: Paths) -> int:
    import subprocess
    from .betsheets.ncaafb.bowls import refresh
    try:
        phases = getattr(args, "include_phases", None)
        if phases is None:
            phases = not args.replay
        if phases and args.replay:
            raise ValueError("Phase comparisons require a fresh run, not a replay")
        result = refresh(paths, args.replay, combined=phases)
        if phases and result.get("status") != "RESULTS_ONLY":
            try:
                from .betsheets.ncaafb.morning_phases import publish_daily
                from .betsheets.ncaafb.morning_report import publish_primary
                run = Path(result["output"])
                daily = publish_daily(paths, run)
                primary = publish_primary(run, run)
                _seal_ncaafb_run(run)
                _publish_current(paths, "NCAAFB", run / "daily_betsheet")
                result = {**primary, "positive_rows": daily["positive_rows"],
                          "positive_contracts": daily["positive_contracts"], "model_rows": daily["model_rows"],
                          "capture": daily["capture"], "selection_utc": daily["selection_utc"],
                          "production": "NO", "daily_betsheet": daily, "original_reference": result}
            except Exception as exc:
                import traceback
                try:  # the scheduled log can lose stderr; keep the cause with the run
                    (Path(result["output"]) / "refresh_error.txt").write_text(
                        f"{type(exc).__name__}: {exc}\n\n{traceback.format_exc()}", encoding="utf-8")
                except OSError:
                    pass
                print(f"Original R13 reference preserved at {Path(result['output']) / 'original_r13'}", file=sys.stderr)
                raise ValueError(f"Combined betsheet blocked: {exc}") from exc
        _emit(result)
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as exc:
        print(f"NCAAFB refresh failed: {exc}", file=sys.stderr)
        return EXIT_CHECK_FAILED
    return EXIT_OK


def cmd_fetch(args, paths: Paths) -> int:
    from .bovada import FetchConfig, fetch_board, replay_run
    from .bovada.endpoints import LEAGUES

    if args.replay:
        run = replay_run(Path(args.replay))
    else:
        sports = [s.strip().upper() for s in args.sports.split(",")] if args.sports else list(LEAGUES)
        from .config import stale_fallback_enabled
        config = FetchConfig(max_age_seconds=args.max_age, all_variants=not args.first_ok,
                             recover_events=not args.no_recover,
                             stale_fallback=stale_fallback_enabled() and not args.no_stale_fallback)
        run = fetch_board(sports, Path(args.out) if args.out else paths.captures, config=config)
    manifest = run.manifest()
    manifest["run_dir"] = str(run.run_dir) if run.run_dir else None
    _emit(manifest)
    return EXIT_OK if run.ok else EXIT_FETCH_INCOMPLETE


# -- rolling database --------------------------------------------------------

def cmd_db(args, paths: Paths) -> int:
    from . import db
    from .db.export import export_snapshot
    from .db.queries import status

    if args.db_command == "init":
        _emit(db.init_database(paths))
        return EXIT_OK
    if args.db_command == "backup":
        from .db.backup import snapshot
        result = snapshot({"gambling": paths.database, "accounts": paths.data_dir / "accounts" / "accounts.sqlite"},
                          Path(args.dest), keep=args.keep)
        _emit(result)
        return EXIT_OK if result["status"] == "OK" else EXIT_CHECK_FAILED
    con = db.open_database(paths)
    try:
        if args.db_command == "status":
            result = status(con)
            _emit(result)
            return EXIT_CHECK_FAILED if result["integrity"] != "ok" or result["foreign_key_errors"] else EXIT_OK
        _emit({"archive": str(export_snapshot(con, paths.archives))})
        return EXIT_OK
    finally:
        con.close()


def cmd_ingest(args, paths: Paths) -> int:
    from . import db

    con = db.open_database(paths)
    try:
        run_dirs = [Path(p) for p in args.run_dirs]
        if args.all:
            run_dirs += db.pending_captures(con, paths.captures)
        if not run_dirs:
            _emit({"ingested": [], "note": "nothing to ingest"})
            return EXIT_OK
        results, failed = [], False
        for run_dir in run_dirs:
            try:
                results.append(db.ingest_capture(con, run_dir))
            except (db.IngestError, OSError, ValueError) as exc:
                failed = True
                results.append({"run_dir": str(run_dir), "status": "ERROR", "error": str(exc)})
        _emit({"ingested": results})
        return EXIT_CHECK_FAILED if failed else EXIT_OK
    finally:
        con.close()


def cmd_history(args, paths: Paths) -> int:
    from . import db
    from .db import queries
    from .timeutil import utcnow

    con = db.open_database(paths)
    try:
        if args.history_command == "latest":
            after = None if args.include_started else utcnow().isoformat()
            _emit(queries.latest_quotes(con, args.sport, upcoming_after=after,
                                        offered_only=not args.all_statuses, limit=args.limit))
        elif args.history_command == "lines":
            _emit(queries.line_history(con, args.game_key))
        elif args.history_command == "find":
            _emit(queries.find_games(con, args.text))
        else:
            _emit(queries.capture_health(con, args.since))
        return EXIT_OK
    finally:
        con.close()


def cmd_models(args, paths: Paths) -> int:
    from . import db
    from .db import models

    con = db.open_database(paths)
    try:
        if args.models_command == "list":
            _emit(models.current_releases(con, args.sport))
        elif args.models_command == "show":
            _emit(models.release_detail(con, args.release_id))
        elif args.models_command == "attribution":
            _emit(models.attribution_summary(con))
        else:
            result = models.verify_artifacts(con, release_id=args.release_id)
            _emit(result)
            return EXIT_OK if result["all_verified"] else EXIT_CHECK_FAILED
        return EXIT_OK
    finally:
        con.close()


def cmd_results(args, paths: Paths) -> int:
    """ESPN results: fetch (network, user machine), conflicts, NBA history feed."""
    from datetime import date, timedelta
    from . import db
    from .results import espn

    con = db.open_database(paths)
    try:
        if args.results_command == "fetch":
            start = date.fromisoformat(args.date)
            end = date.fromisoformat(args.through) if args.through else start
            days = [(start + timedelta(n)).isoformat() for n in range((end - start).days + 1)]
            out = []
            for sport in args.sport:
                try:
                    out += espn.collect(con, sport, days)
                except (OSError, espn.ResultsError, ValueError) as exc:
                    out.append({"sport": sport, "status": "ERROR", "error": str(exc)})
            _emit(out)
            return EXIT_FETCH_INCOMPLETE if any(r.get("status") == "ERROR" for r in out) else EXIT_OK
        if args.results_command == "conflicts":
            rows = con.execute("SELECT * FROM espn_result_conflicts ORDER BY conflict_id").fetchall()
            _emit([dict(r) for r in rows])
            return EXIT_CHECK_FAILED if rows else EXIT_OK
        feed = espn.nba_history_rows(con, Path(args.base), args.through)
        if feed["unknown_teams"] and not args.allow_new_names:
            _emit({**{k: v for k, v in feed.items() if k != "rows"}, "new_rows": len(feed["rows"]),
                   "status": "BLOCKED: team names not in the base history; review before scoring "
                             "(--allow-new-names to write anyway)"})
            return EXIT_CHECK_FAILED
        digest = espn.write_nba_history(Path(args.base), feed["rows"], Path(args.out))
        _emit({"out": args.out, "sha256": digest, "new_rows": len(feed["rows"]), "base_last_date": feed["base_last_date"],
               "unknown_teams": feed["unknown_teams"], "duplicates": feed["duplicates"]})
        return EXIT_OK
    finally:
        con.close()


def _print_text(text: str) -> None:
    """Print text, substituting characters the console cannot encode (e.g. '→' on a Windows cp1252 console).
    Report files are always written as UTF-8; this only affects what the terminal shows."""
    try:
        print(text)
    except UnicodeEncodeError:
        enc = getattr(sys.stdout, "encoding", None) or "ascii"
        print(text.encode(enc, errors="replace").decode(enc))


def cmd_accounts(args, paths: Paths) -> int:
    """Bovada account exports: read-only profile, or import into the SEPARATE accounts database."""
    from .accounts import exports
    from .config import PACKAGE_ROOT

    if args.accounts_command in ("link", "weekly-report"):
        db = Path(args.db) if args.db else paths.data_dir / "accounts" / "accounts.sqlite"
        if args.accounts_command == "link":
            from .accounts.sheet_links import link_tickets
            r = link_tickets(db, paths.database, paths.data_dir)
            _emit(r)
            return EXIT_OK
        from .accounts.weekly_report import weekly_report
        dest = Path(args.dest) if args.dest else Path(r"G:\My Drive\Analytics\Gambling\pnl_weekly")
        r = weekly_report(db, paths.data_dir, dest)
        _emit(r)
        return EXIT_OK if r["reconciliation"]["balanced"] else EXIT_CHECK_FAILED

    if args.accounts_command == "cleanse":  # works on the accounts DB only; takes no --export-dir
        from .accounts.cleanse import run_cleanse
        db = Path(args.db) if args.db else paths.data_dir / "accounts" / "accounts.sqlite"
        scores = Path(args.scoring_db) if args.scoring_db else None
        r = run_cleanse(db, scoring_db=scores)
        failed = [k for k, v in r["gates"].items() if not k.startswith("_") and not v["pass"]]
        print(f"DQ run {r['run_id']}: {r['status']}  fingerprint {r['fingerprint'][:16]}")
        print(f"  wagers {r['wagers']}  open {r['open_wagers']}  adjustments {r['adjustments']}  exclusions "
              f"{r['exclusions']}  non-sports {r['non_sports']}  links {r['links']}")
        print(f"  issues by rule: {r['issues_by_rule']}")
        print(f"  raw tickets {r['raw_tickets']}; not yet in the baseline (settled):")
        for k, v in sorted(r["after_baseline"].items()):
            print(f"    {k}: {v['tickets']} tickets, stake {v['stake_cents'] / 100:,.2f}, net {v['net_pnl_cents'] / 100:+,.2f}")
        ns = r["non_sports_raw"]
        print(f"  raw non-sports {r['raw_non_sports']} ({ns['matched_baseline_rows']} matched to baseline rows); "
              "after the baseline:")
        for k, v in ns["after_baseline"].items():
            rec = "not classified" if v["recognized_pnl_cents"] is None else f"{v['recognized_pnl_cents'] / 100:+,.2f}"
            print(f"    {k}: {v['rows']} rows, wallet {v['delta_cents'] / 100:+,.2f}, recognized P&L {rec}")
        for k, v in r["gates"].items():
            if not k.startswith("_"):
                print(f"  [{'PASS' if v['pass'] else 'FAIL'}] {k}: {v['actual']} (expected {v['expected']})")
        if failed:
            print("No canonical rows written; see dq_issues for this run.")
        return 0 if not failed else 1
    folder = Path(args.export_dir or PACKAGE_ROOT / "bovada_transactions" / "bovada_export")
    if not folder.is_dir():
        raise FileNotFoundError(f"{folder} not found")
    if args.accounts_command == "import":
        from .accounts.importer import ImportRefused, import_exports
        db = Path(args.db) if args.db else paths.data_dir / "accounts" / "accounts.sqlite"
        try:
            result = import_exports(db, folder, Path(args.baseline) if args.baseline else None,
                                    scoring_db=paths.database, since=args.since)
        except ImportRefused as exc:
            _emit({"status": "REFUSED", "reason": str(exc)})
            return EXIT_CHECK_FAILED
        _emit({"status": "IMPORTED", "database": str(db), **result})
        return EXIT_OK
    report = exports.profile_exports(folder, Path(args.baseline) if args.baseline else None, args.since)
    out = Path(args.out) if args.out else paths.data_dir / "accounts" / "reports"
    out.mkdir(parents=True, exist_ok=True)
    stamp = report["generated_utc"][:19].replace(":", "").replace("-", "")
    (out / f"export_profile_{stamp}.json").write_text(json.dumps(report, indent=2, default=str), encoding="utf-8")
    (out / f"export_profile_{stamp}.md").write_text(exports.markdown(report), encoding="utf-8")
    _print_text(exports.markdown(report))
    _print_text(f"Written: {out / f'export_profile_{stamp}.md'} (+ .json)")
    return EXIT_OK if report["import_ready"] else EXIT_CHECK_FAILED



def _nfl_nfelo(args, paths):
    """nfelo comparison baseline: --nfelo <dir or csv> (a ``fetch`` folder), or --fetch-nfelo to download at the
    current pinned commit. Never required: without it the sheet carries NOT_SUPPLIED."""
    from datetime import datetime, timezone
    from .models.nfl import nfelo
    if getattr(args, "nfelo", None):
        p = Path(args.nfelo)
        csv_path, meta = (p / "nfelo_games.csv", p / "nfelo_source.json") if p.is_dir() else (p, p.with_name("nfelo_source.json"))
        return nfelo.load(csv_path, meta if meta.is_file() else None)
    if getattr(args, "fetch_nfelo", False):
        dest = paths.data_dir / "nfl" / "nfelo" / datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        try:
            nfelo.fetch(dest)
            return nfelo.load(dest / "nfelo_games.csv", dest / "nfelo_source.json")
        except Exception as exc:   # noqa: BLE001 - the baseline is optional; the sheet is still produced
            print(f"WARNING: nfelo fetch failed ({exc}); baseline columns will read NOT_SUPPLIED")
            return None
    return None


def _nfl_accounts(args, paths):
    """Accounts database for the NFL cash and exposure blocks (same defaults as NBA); None when absent or disabled."""
    if args.no_accounts:
        return None
    accounts = Path(args.accounts_db) if args.accounts_db else paths.data_dir / "accounts" / "accounts.sqlite"
    if not accounts.is_file():
        if args.accounts_db:
            raise PipelineError(f"accounts database not found: {accounts}")
        return None
    return accounts


_NCAABB_MANUAL_ONLY = ("ncaabb_sources", "ncaabb_mode", "ncaabb_root", "ncaabb_out", "ncaabb_retrospective",
                       "ncaabb_payload_only", "ncaabb_previous")
_NCAABB_MANUAL_REQUIRED = ("date", "board", "ncaabb_sources", "ncaabb_mode", "as_of", "ncaabb_root",
                           "ncaabb_history", "ncaabb_out")
_NCAABB_COMPARISON_FLAGS = ("ncaabb_comparisons", "ncaabb_comparisons_sha256")
_NCAABB_FLAG = {"date": "--date", "board": "--board", "as_of": "--as-of", "ncaabb_sources": "--ncaabb-sources",
                "ncaabb_mode": "--ncaabb-mode", "ncaabb_root": "--ncaabb-root", "ncaabb_history": "--ncaabb-history",
                "ncaabb_out": "--ncaabb-out"}


def _ncaabb_route(args) -> bool:
    """True for the manual phase-4 route (``--board`` + ``--ncaabb-*``); False for the capture route.

    Fails closed (PipelineError) on another sport's use of NCAABB-only flags, on a mix of the
    two routes, and on an incomplete manual command line. ``--ncaabb-history`` alone is the
    capture route's optional verified-cash config.
    """
    from .pipeline.common import PipelineError
    given = [name for name in _NCAABB_MANUAL_ONLY + ("ncaabb_history",) + _NCAABB_COMPARISON_FLAGS
             if getattr(args, name, None)]
    if args.sport != "NCAABB":
        if given:
            raise PipelineError("--ncaabb-* options are for the NCAABB sport only")
        return False
    manual = bool(args.board) or any(getattr(args, n, None) for n in _NCAABB_MANUAL_ONLY)
    if not manual:
        return False
    comparison = [flag for flag, name in (("--ncaabb-comparisons", "ncaabb_comparisons"),
                                          ("--ncaabb-comparisons-sha256", "ncaabb_comparisons_sha256"))
                  if getattr(args, name, None)]
    if comparison:
        raise PipelineError(f"{', '.join(comparison)} are capture-route only; the manual board route cannot use them")
    mixed = [flag for flag, value in (("--capture", args.capture), ("--current-schedule", args.current_schedule),
                                      ("--prior-schedule", args.prior_schedule), ("--week", args.week),
                                      ("--received-at", args.received_at)) if value]
    if mixed:
        raise PipelineError(f"NCAABB manual board route cannot be mixed with {', '.join(mixed)} (capture/NFL options)")
    missing = [_NCAABB_FLAG[n] for n in _NCAABB_MANUAL_REQUIRED if not getattr(args, n, None)]
    if missing:
        raise PipelineError(f"NCAABB manual board route is incomplete; missing {', '.join(missing)}")
    return True


def _ncaabb_manual(args) -> int:
    """Run the one shared phase-4 daily_score.py in a subprocess. No capture, no database, no recording."""
    import subprocess
    from datetime import date as _date
    from .pipeline.common import PipelineError
    try:
        _date.fromisoformat(args.date)
    except ValueError as exc:
        raise PipelineError(f"--date must be YYYY-MM-DD: {exc}") from exc
    repo = Path(__file__).resolve().parents[1]
    script = repo / "gambling" / "betsheets" / "ncaabb_operational" / "daily_score.py"
    if not script.is_file():
        raise PipelineError(f"phase-4 scorer not found: {script}")
    board, history = Path(args.board).resolve(), Path(args.ncaabb_history).resolve()
    for label, path in (("--board", board), ("--ncaabb-history", history)):
        if not path.is_file():
            raise PipelineError(f"{label} file not found: {path}")
    for label, value in (("--ncaabb-sources", args.ncaabb_sources), ("--ncaabb-root", args.ncaabb_root)):
        if not Path(value).is_dir():
            raise PipelineError(f"{label} folder not found: {value}")
    cmd = [getattr(args, "python", None) or sys.executable, str(script),
           "--day", args.date, "--mode", args.ncaabb_mode, "--paste", str(board),
           "--sources", str(Path(args.ncaabb_sources).resolve()), "--cutoff", args.as_of,
           "--root", str(Path(args.ncaabb_root).resolve()), "--out", str(Path(args.ncaabb_out).resolve()),
           "--ncaabb-history", str(history)]
    for flag, value in (("--retrospective", args.ncaabb_retrospective), ("--previous", args.ncaabb_previous)):
        if value:
            cmd += [flag, str(Path(value).resolve())]
    if args.ncaabb_payload_only:
        cmd.append("--payload-only")
    env = dict(os.environ)
    env["PYTHONPATH"] = os.pathsep.join([str(repo)] + ([env["PYTHONPATH"]] if env.get("PYTHONPATH") else []))
    print(f"[daily] NCAABB manual phase-4 route ({args.ncaabb_mode}): not recorded in the database", file=sys.stderr)
    rc = subprocess.run(cmd, env=env).returncode
    if rc:
        print(f"BLOCKED: NCAABB phase-4 daily_score exited {rc}")
        return 1
    print(f"  written to {Path(args.ncaabb_out).resolve()}")
    return 0


def cmd_daily(args, paths: Paths) -> int:
    from .pipeline.common import PipelineError, latest_capture
    try:
        db = paths.database if paths.database.exists() else None
        board = None
        nfl_week_mode = args.sport == "NFL" and (getattr(args, "week", None) is not None or
                                                  (getattr(args, "board", None) and not args.date))
        if args.sport != "NFL" and getattr(args, "week", None) is not None:
            raise PipelineError("--week is for NFL only (NFL boards are a week, not a date)")
        if args.sport != "NBA" and not args.date and not nfl_week_mode:
            raise PipelineError("--date is required for NHL, NFL and NCAABB (NFL may use --week instead)")
        if args.sport == "NBA" and getattr(args, "board", None) and not args.date:
            raise PipelineError("a pasted board needs its game date (--date)")
        if getattr(args, "received_at", None) and not (args.sport == "NFL" and getattr(args, "board", None)
                                                        and not args.date):
            raise PipelineError("--received-at is for an NFL pasted board scored by week (--board with --week)")
        ncaabb_manual = _ncaabb_route(args)
        if ncaabb_manual:
            return _ncaabb_manual(args)
        if nfl_week_mode and args.week == "auto":
            from datetime import datetime as _dt
            from zoneinfo import ZoneInfo
            from .models.nfl import live as _live
            games_for_week = Path(args.schedule) if args.schedule else paths.data_dir / "nfl" / "nflverse_games.csv"
            try:
                args.week = _live.auto_week(_live.read_games(games_for_week), _dt.now(ZoneInfo("America/Chicago")).date())
            except (OSError, _live.NflInputError) as exc:
                raise PipelineError(f"--week auto: {exc}") from exc
            print(f"[daily] NFL --week auto -> week {args.week}", file=sys.stderr, flush=True)
        if nfl_week_mode:
            if args.date:
                raise PipelineError("give either --date (one Central date) or --week (the whole week), not both")
            if args.board and args.capture:
                raise PipelineError("give either --capture or --board, not both")
            from .pipeline.nfl import run_nfl_week
            if args.board:
                capture = Path(args.board)
            else:
                capture = Path(args.capture) if args.capture else latest_capture(paths.captures, "NFL")
                if capture.is_dir():
                    capture = capture / "quotes.csv"
            games = Path(args.schedule) if args.schedule else paths.data_dir / "nfl" / "nflverse_games.csv"
            m = run_nfl_week(args.week, capture, paths.data_dir, db, games, as_of_utc=args.as_of,
                             accounts_db=_nfl_accounts(args, paths), nfelo=_nfl_nfelo(args, paths),
                             received_at_utc=getattr(args, "received_at", None))
        elif getattr(args, "board", None):
            if args.sport != "NBA":
                raise PipelineError("--board is implemented for NBA, and for NFL with --week")
            if args.capture:
                raise PipelineError("give either --capture or --board, not both")
            from .pipeline.nba_board import load_board
            board = load_board(Path(args.board), as_of_utc=args.as_of, slate=args.date, scoring_db=db)
            capture = Path(args.board)
        else:
            capture = Path(args.capture) if args.capture else latest_capture(paths.captures, args.sport)
            if capture.is_dir():
                capture = capture / "quotes.csv"
        if nfl_week_mode:
            pass
        elif args.sport == "NBA":
            from .pipeline.nba import run_nba_daily
            from .models.nba.r3_legacy import BUNDLED_RELEASE_DIR
            r3_dir = None if args.no_r3 else Path(args.r3_release_dir) if args.r3_release_dir else BUNDLED_RELEASE_DIR
            accounts = None
            if not args.no_accounts:
                accounts = Path(args.accounts_db) if args.accounts_db else paths.data_dir / "accounts" / "accounts.sqlite"
                if not accounts.is_file():
                    if args.accounts_db:
                        raise PipelineError(f"accounts database not found: {accounts}")
                    accounts = None
            from .pipeline.nba_run import run_nba_board
            run = run_nba_board(capture, paths.data_dir, db, dates=[args.date] if args.date else None, board=board,
                                allow_new_names=args.allow_new_names, r3_release_dir=r3_dir,
                                full_market=not args.no_full_market, accounts_db=accounts,
                                dunks_probabilities=Path(args.dunks_probabilities) if args.dunks_probabilities
                                else None, dunks_page=Path(args.dunks_page) if args.dunks_page else None,
                                dunks_captured_utc=args.dunks_captured_at, dunks_url=args.dunks_url, dunks_fetch=args.fetch_dunks,
                                forecastcard_page=Path(args.forecastcard_page) if args.forecastcard_page else None,
                                forecastcard_captured_utc=args.forecastcard_captured_at, forecastcard_url=args.forecastcard_url,
                                forecastcard_fetch=args.fetch_forecastcard,
                                espn_bpi_dir=Path(args.espn_bpi) if args.espn_bpi else None,
                                espn_bpi_root=None if (args.no_espn_bpi or args.espn_bpi) else paths.captures,
                                bref_fallback=not args.no_bref_fallback)
            return _report_nba_run(args, paths, db, run, capture)
        elif args.sport == "NHL":
            from .pipeline.nhl import run_nhl_daily
            m = run_nhl_daily(args.date, capture, paths.data_dir, db)
        elif args.sport == "NCAABB":
            from .pipeline.ncaabb import run_ncaabb_daily
            m = run_ncaabb_daily(args.date, capture, paths.data_dir, db,
                                 current_schedule_path=getattr(args, "current_schedule", None),
                                 prior_schedule_path=getattr(args, "prior_schedule", None),
                                 python_executable=getattr(args, "python", None),
                                 history_config=Path(args.ncaabb_history) if getattr(args, "ncaabb_history", None)
                                 else None,
                                 comparisons_path=Path(args.ncaabb_comparisons)
                                 if getattr(args, "ncaabb_comparisons", None) else None,
                                 comparisons_sha256=getattr(args, "ncaabb_comparisons_sha256", None))
        else:
            from .pipeline.nfl import run_nfl_daily
            games = Path(args.schedule) if args.schedule else paths.data_dir / "nfl" / "nflverse_games.csv"
            m = run_nfl_daily(args.date, capture, paths.data_dir, db, games, accounts_db=_nfl_accounts(args, paths), nfelo=_nfl_nfelo(args, paths))
    except PipelineError as exc:
        print(f"BLOCKED: {exc}")
        return 1
    print(f"{args.sport} {m['slate_date']} run {m['run_id']} ({m['validation_status']})")
    print(f"  capture {capture} (quotes as of {m['inputs']['capture_quotes_csv']['quote_as_of_utc_max']})")
    h = m["inputs"].get("history")
    if h:
        print(f"  history through {h['last_date']} (+{h['espn_rows_added']} ESPN finals)")
    print(f"  {m['outputs']['rows']} rows: {m['outputs']['sheet_status']}")
    print(f"  written to {m['run_dir']}")
    if m["outputs"].get("rows"):
        _publish_current(paths, args.sport, Path(m["run_dir"]))
    nb_ = (m.get("inputs") or {}).get("board") or {}
    if args.sport == "NFL" and nb_.get("exclusion_counts"):
        print(f"  excluded games (UNSCORED, audit rows kept): {nb_['exclusion_counts']}")
    if args.sport == "NFL" and nb_.get("received_at_utc"):
        print(f"  board received {nb_['received_at_utc']} ({nb_['received_at_basis']})")
    v1 = m.get("outputs", {}).get("v1")
    if v1:
        b = (m.get("inputs") or {}).get("board") or {}
        print(f"  betsheet_v1: {v1['rows']} rows, {v1['positive_ev_rows']} positive-EV {v1['positive_by_basis']}; "
              f"source {b.get('source_kind')} / {b.get('quote_freshness')}")
        if b.get("unknown_start_games"):
            print(f"  start time UNKNOWN (not invented) for: {b['unknown_start_games']}")
        if b.get("blocked_identity_games"):
            print(f"  NOT SCORED (split Clippers identity in history): {b['blocked_identity_games']}")
    if args.no_record or db is None:
        print("  not recorded in the database" + (" (--no-record)" if args.no_record else " (no gambling.sqlite)"))
        return 0
    rc = _record_run(paths, Path(m["run_dir"]))
    if args.sport == "NFL" and rc == EXIT_OK:
        pin_rc = _pin_nfl_run(paths, Path(m["run_dir"]))
        rc = pin_rc or rc
        if pin_rc == EXIT_OK:  # companion only after a successful record and pin; never changes rc
            _publish_nfl_inline(paths, Path(m["run_dir"]))
    return rc


def _pin_nfl_run(paths: Paths, run_dir: Path) -> int:
    """Pin the run's exact inputs and outputs in the model-data store (F9). A failure is reported, not fatal."""
    try:
        from .modeldata.nfl_authority import pin_daily_run
        from .modeldata.store import open_store
        store = open_store(paths.database, migrate=False)
        try:
            r = pin_daily_run(store, run_dir)
        finally:
            store.con.close()
        print(f"  pinned {r['run_id']}: {r['new_pins']} new pins ({r['existing_pins']} existing)")
        return EXIT_OK
    except Exception as exc:  # the sheet and record already exist; the pin can be redone with the same run folder
        print(f"  PIN NOT WRITTEN: {type(exc).__name__}: {exc}", file=sys.stderr)
        return EXIT_CHECK_FAILED


def _publish_nfl_inline(paths: Paths, run_dir: Path) -> None:
    """Publish the compact HTML companion of one recorded, pinned NFL run (Claude/ChatGPT betsheet parity).

    Reads week and run ID from that run's own manifest.json (no latest-run guessing, no rescoring) and writes
    data/daily/NFL/inline/<week>/<run_id>.html, outside the sealed run folder. export_inline writes into a fresh
    exclusive temporary directory; the finished file is then linked into place, which refuses to replace an
    existing file, so a previous HTML is never clobbered and no partial file is ever visible. Never raises: like
    the _current copy, a companion failure is reported separately and never changes the run's exit code."""
    import re
    import shutil
    import tempfile
    tmp_dir = None
    try:
        run_dir = Path(run_dir).resolve()
        manifest = json.loads((run_dir / "manifest.json").read_text(encoding="utf-8"))
        run_id, week = manifest.get("run_id"), manifest.get("week")
        v1_rows = ((manifest.get("outputs") or {}).get("v1") or {}).get("rows")
        if (manifest.get("sport") != "NFL" or manifest.get("pipeline") != "gambling.pipeline.nfl/5"
                or not (manifest.get("outputs") or {}).get("rows") or not v1_rows):
            print(f"  NFL inline HTML skipped: {run_dir.name} is not a nonempty nfl/5 run with v1 rows",
                  file=sys.stderr, flush=True)
            return
        if not (isinstance(run_id, str) and re.fullmatch(r"\d{8}T\d{6}Z", run_id) and run_id == run_dir.name):
            raise ValueError(f"manifest run_id {run_id!r} does not match run folder {run_dir.name!r}")
        if isinstance(week, bool) or not isinstance(week, int) or week < 1:
            raise ValueError(f"manifest week {week!r} is not a week number")
        slate = manifest.get("slate_date")
        if (not isinstance(slate, str) or not re.fullmatch(r"\d{4}-W\d{2}", slate)
                or slate != run_dir.parent.name or int(slate[-2:]) != week):
            raise ValueError("manifest week does not match NFL run folder")
        out_dir = (paths.data_dir / "daily" / "NFL" / "inline" / slate).resolve()
        if out_dir == run_dir or run_dir in out_dir.parents:
            raise ValueError(f"inline folder {out_dir} is inside the sealed run folder")
        final = out_dir / f"{run_id}.html"
        if final.exists():
            raise FileExistsError(f"{final} already exists; previous HTML kept unchanged")
        out_dir.mkdir(parents=True, exist_ok=True)
        tmp_dir = Path(tempfile.mkdtemp(prefix=f".{run_id}.", suffix=".tmp", dir=out_dir))  # exclusive, mode 0700
        tmp = tmp_dir / f"{run_id}.html"
        from scripts.nfl_inline import export_inline
        export_inline(run_dir, paths.data_dir, tmp)
        if not tmp.is_file() or tmp.stat().st_size == 0:
            raise ValueError("export_inline produced no HTML")
        try:
            os.link(tmp, final)  # atomic; FileExistsError instead of overwriting
        except FileExistsError:
            raise
        except OSError:
            if os.name != "nt":
                raise
            os.rename(tmp, final)  # Windows rename is atomic on one volume and refuses an existing target
        print(f"  NFL inline HTML: {final}", flush=True)
    except Exception as exc:  # a convenience companion must never fail a run
        print(f"  NFL inline HTML not written: {type(exc).__name__}: {exc}", file=sys.stderr, flush=True)
    finally:
        if tmp_dir is not None:
            shutil.rmtree(tmp_dir, ignore_errors=True)


def _report_nba_run(args, paths: Paths, db, run: dict, capture: Path) -> int:
    """Print and record a one-sheet-per-run NBA run (every scored date is recorded as its own slate run)."""
    print(f"NBA run {run['run_id']}: dates {', '.join(run['dates'])} (capture {capture})")
    for d, e in run["dates_not_scored"].items():
        print(f"  NOT SCORED {d}: {e}")
    sheet = run.get("sheet") or {}
    print(f"  sheet: {sheet.get('rows', 0)} rows, {sheet.get('positive_ev_rows', 0)} positive-EV "
          f"{sheet.get('positive_by_basis', {})}")
    print(f"  written to {run['run_dir']} (open master_betsheet_pos_ev.html)")
    if run["dates"]:
        _publish_current(paths, "NBA", Path(run["run_dir"]))
    if args.no_record or db is None:
        print("  not recorded in the database" + (" (--no-record)" if args.no_record else " (no gambling.sqlite)"))
        return 0
    rc = 0
    for d in run["dates"]:
        rc = max(rc, _record_run(paths, Path(run["run_dir"]) / "slates" / d))
        rc = max(rc, _pin_nba_run(paths, Path(run["run_dir"]) / "slates" / d))
    _record_unrecorded_nba_slates(paths)
    return rc


def _record_unrecorded_nba_slates(paths: Paths) -> list[str]:
    """Record every sealed NBA slate folder the database does not have yet.

    A slate can be sealed on disk without a record when its run stopped on a later date (12/14: the 12/18 slate's
    scorer failed after 12/14 was sealed) or a run was made without recording. The account linker reads recorded
    runs only, so such a slate's bets could never be attributed. Only slates whose seal verifies INTACT are
    recorded; a failure is reported and never stops the run."""
    from . import db as dbm
    from .accounts.sheet_links import ADMISSIBLE_SEAL, evidence_status
    from .pipeline.record import RecordError, record_run
    done = []
    try:
        con = dbm.open_database(paths)
    except Exception as exc:  # noqa: BLE001
        print(f"  unrecorded-slate sweep skipped: {type(exc).__name__}: {exc}", file=sys.stderr)
        return done
    try:
        known = {k for (k,) in con.execute("SELECT run_key FROM pipeline_runs WHERE sport='NBA'")}
        for sdir in sorted((paths.data_dir / "daily" / "NBA" / "runs").glob("*/*/slates/*")):
            key = f"NBA:{sdir.name}:{sdir.parents[1].name}"
            if key in known or not (sdir / "run_archive.json").is_file() or evidence_status(sdir) != ADMISSIBLE_SEAL:
                continue
            try:
                r = record_run(con, sdir)
            except (RecordError, Exception) as exc:  # noqa: BLE001
                print(f"  NOT RECORDED (sweep) {key}: {type(exc).__name__}: {exc}", file=sys.stderr)
                continue
            if r.get("recorded"):
                done.append(r["run_key"])
                print(f"  recorded earlier sealed slate {r['run_key']}: {r['rows']} sheet rows")
    finally:
        con.close()
    return done


def _pin_nba_run(paths: Paths, run_dir: Path) -> int:
    """Pin the slate run's exact inputs and outputs in the model-data store (NBA data gate). A failure is reported,
    not fatal: the sheet, record and seal already exist, and the pin can be redone from the same folder."""
    try:
        from .modeldata.nba_runs import pin_daily_run
        from .modeldata.store import open_store
        store = open_store(paths.database, migrate=False)
        try:
            r = pin_daily_run(store, run_dir)
        finally:
            store.con.close()
        print(f"  pinned {r['run_id']}: {r['new_pins']} new pins ({r['existing_pins']} existing)")
        return EXIT_OK
    except Exception as exc:  # noqa: BLE001
        print(f"  PIN NOT WRITTEN: {type(exc).__name__}: {exc}", file=sys.stderr)
        return EXIT_CHECK_FAILED


def _record_run(paths: Paths, run_dir: Path) -> int:
    from . import db as dbm
    from .pipeline.record import RecordError, record_run
    con = dbm.open_database(paths)
    try:
        r = record_run(con, run_dir)
    except RecordError as exc:
        print(f"NOT RECORDED: {exc}")
        return 1
    finally:
        con.close()
    print(f"  recorded {r['run_key']}: {r['rows']} sheet rows" if r["recorded"] else f"  {r['run_key']} already recorded")
    return 0


def cmd_nfl_schedule(args, paths: Paths) -> int:
    """Download the nflverse games.csv (schedule + results) the NFL pipeline uses."""
    import hashlib
    import urllib.request
    from datetime import datetime, timezone
    from .models.nfl.live import NFLVERSE_GAMES_URL, read_games
    dest = paths.data_dir / "nfl" / "nflverse_games.csv"
    dest.parent.mkdir(parents=True, exist_ok=True)
    try:
        with urllib.request.urlopen(NFLVERSE_GAMES_URL, timeout=60) as resp:  # noqa: S310 - fixed https host
            body = resp.read()
    except (OSError, ValueError) as exc:   # URLError, SSL, timeouts: keep the current copy; `morning NFL` carries on
        kept = (datetime.fromtimestamp(dest.stat().st_mtime, timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
                if dest.exists() else "none")
        print(f"NOT REFRESHED: nflverse games.csv download failed ({type(exc).__name__}: {exc}); "
              f"keeping the current copy (written {kept})")
        return EXIT_CHECK_FAILED
    tmp = dest.with_suffix(".download")
    tmp.write_bytes(body)
    read_games(tmp)  # refuse anything that is not an nflverse games.csv
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    archive = dest.parent / "archive" / f"nflverse_games_{stamp}.csv"
    archive.parent.mkdir(exist_ok=True)
    archive.write_bytes(body)
    tmp.replace(dest)
    print(f"nflverse games.csv: {len(body):,} bytes, sha256 {hashlib.sha256(body).hexdigest()[:16]}; "
          f"current copy {dest}, archived {archive.name}")
    return 0


def _refresh_lookback(paths: Paths) -> int:
    """Write a new NBA look-back report (``gambling.performance.retro_nba``) from the accounts database.

    Without an accounts or scoring database there is nothing to refresh. Reports are append-only: each run gets
    its own ``accounts/reports/retro-nba-<UTC time>`` folder and the sheet reads the newest one.
    """
    from datetime import datetime, timezone

    accounts = paths.data_dir / "accounts" / "accounts.sqlite"
    if not accounts.exists() or not paths.database.exists():
        print("[morning] NBA lookback skipped: no accounts or scoring database", file=sys.stderr, flush=True)
        return EXIT_OK
    out = accounts.parent / "reports" / f"retro-nba-{datetime.now(timezone.utc):%Y%m%dT%H%M%SZ}"
    try:
        from .performance import retro_nba
        return retro_nba.main(["--accounts-db", str(accounts), "--scoring-db", str(paths.database), "--out", str(out)])
    except Exception as exc:  # the sheet still runs, on the previous report; the failure is visible
        print(f"[morning] NBA lookback failed: {type(exc).__name__}: {exc}", file=sys.stderr, flush=True)
        return EXIT_CHECK_FAILED


def _nba_runs_recorded_after_link(paths: Paths, accounts) -> int:
    """NBA slates recorded after the latest link run whose run time is inside the latest import's coverage.

    Such a slate can hold the pre-bet row of an imported ticket, so the link run no longer reflects the recorded
    evidence (12/23: eight slates were recorded at 23:00 UTC by the 5 PM run, three hours after link run 7).
    Slates run after the export's end cannot be attributed yet and do not count."""
    import sqlite3
    from contextlib import closing
    with closing(sqlite3.connect(Path(accounts).resolve().as_uri() + "?mode=ro", uri=True)) as a:
        link = a.execute("SELECT created_utc FROM link_runs ORDER BY link_run_id DESC LIMIT 1").fetchone()
        end = a.execute("SELECT max(to_utc) FROM coverage_windows WHERE covers=1 AND status='COMPLETE'").fetchone()
    if not link or not end or not end[0]:
        return 0
    with closing(sqlite3.connect(Path(paths.database).resolve().as_uri() + "?mode=ro", uri=True)) as g:
        rows = g.execute("SELECT run_key FROM pipeline_runs WHERE sport='NBA' AND recorded_utc > ?", (link[0],)).fetchall()
    from datetime import datetime, timezone

    def run_time(key):
        try:
            return datetime.strptime(key.rsplit(":", 1)[1], "%Y%m%dT%H%M%SZ").replace(tzinfo=timezone.utc)
        except (IndexError, ValueError):
            return None
    cutoff = datetime.fromisoformat(str(end[0]).replace("Z", "+00:00"))
    return sum(1 for (k,) in rows if run_time(k) and run_time(k) < cutoff)


def _refresh_links(paths: Paths) -> int:
    """NBA morning: record sealed slates the database lacks, then relink when the latest link run is stale or
    older than a recorded slate that the latest import covers (``_nba_runs_recorded_after_link``).

    The sheet's cash columns read the latest link run and refuse one made by an older linker or before the latest
    passed import (``RELINK_REQUIRED``). Without this step the first run after a linker change, or after Tuesday's
    import, showed no cash until ``accounts link`` was run by hand. Link runs are append-only and use the latest
    passed import only; a failure is reported and the sheet still runs."""
    accounts = paths.data_dir / "accounts" / "accounts.sqlite"
    if not accounts.exists() or not paths.database.exists():
        print("[morning] NBA links skipped: no accounts or scoring database", file=sys.stderr, flush=True)
        return EXIT_OK
    try:
        from .accounts.sheet_links import link_tickets, signal_links
        recorded = _record_unrecorded_nba_slates(paths)
        state = signal_links(accounts)
        if state is None:
            print("[morning] NBA links: no link run yet; run `accounts link` once by hand", file=sys.stderr, flush=True)
            return EXIT_OK
        from .accounts.freshness import BLOCKING
        if state.get("blocked") in BLOCKING:   # a relink cannot fix a stale database or an export mismatch
            print(f"[morning] NBA links: cash history {state['blocked']}; cash columns unavailable until the newest "
                  "export is imported (see cash_reconciliation_receipt.json)", file=sys.stderr, flush=True)
            return EXIT_OK
        late = _nba_runs_recorded_after_link(paths, accounts)
        if state.get("blocked") != "RELINK_REQUIRED" and not recorded and not late:
            print(f"[morning] NBA links current (link run {state['link_run_id']})", file=sys.stderr, flush=True)
            return EXIT_OK
        r = link_tickets(accounts, paths.database, paths.data_dir)
        after = signal_links(accounts) or {}
        print(f"[morning] NBA links: new link run {after.get('link_run_id')} "
              f"({'stale linker or newer import' if state.get('blocked') else f'{len(recorded) or late} slates recorded since the last link run'}); "
              f"{after.get('blocked') or 'current'}; {len(after.get('links') or [])} settled signal links",
              file=sys.stderr, flush=True)
        _ = r
        return EXIT_CHECK_FAILED if after.get("blocked") else EXIT_OK
    except Exception as exc:  # noqa: BLE001 - the sheet still runs; its cash columns then say why
        print(f"[morning] NBA links failed: {type(exc).__name__}: {exc}", file=sys.stderr, flush=True)
        return EXIT_CHECK_FAILED


def _capture_espn_bpi(paths: Paths, today) -> int:
    """NBA: capture ESPN BPI for today and tomorrow (Central) before the Bovada fetch. Never fatal."""
    from datetime import timedelta
    from .pipeline import nba_espn_bpi
    try:
        folder = nba_espn_bpi.capture([today.isoformat(), (today + timedelta(days=1)).isoformat()], paths.captures)
        cap = nba_espn_bpi.load_capture(folder)
        ok = sum(g["home_win_p"] is not None for g in cap["games"])
        print(f"[morning] NBA ESPN BPI: {ok}/{len(cap['games'])} games with a forecast -> {folder}"
              + (f"; {'; '.join(cap['errors'])}" if cap["errors"] else ""), file=sys.stderr, flush=True)
    except Exception as exc:  # noqa: BLE001 - an outside comparison never stops the sheet
        print(f"[morning] NBA ESPN BPI capture failed (sheet continues without it): {type(exc).__name__}: {exc}",
              file=sys.stderr, flush=True)
    return EXIT_OK


def _central_today():
    from datetime import datetime
    from zoneinfo import ZoneInfo
    return datetime.now(ZoneInfo("America/Chicago")).date()


def cmd_morning(args, paths: Paths) -> int:
    """Morning routine (user decision 2026-12-09): record recent finals -> refresh look-back cash -> get today's
    Bovada lines -> score -> write the bet sheet.

    1. ``results fetch`` for the last ``--lookback`` days (catches gaps; already-recorded finals are skipped).
       A results error is reported and the run continues: the daily pipeline itself refuses stale history
       (and falls back to Basketball-Reference for NBA).
    2. NBA only: rebuild the look-back cash report from the accounts database (a failure is reported and the
       run continues on the previous report); then record sealed slates the database lacks and relink when the
       latest link run is stale (``_refresh_links``; skipped with ``--no-record``; never fatal).
    3. Lines: ``fetch --sports <sport>`` captures the Bovada board, unless ``--board FILE --as-of UTC`` supplies a
       pasted board instead. If the capture fails the routine stops: no sheet from an old board. ``ingest --all``
       then loads every not-yet-ingested capture into the line-history tables (an error is reported, not fatal).
    4. ``daily <sport>`` on that capture (or the pasted board). Without ``--date``, every slate date in the capture
       from today onward is scored (lines are often posted only for tomorrow's games); with ``--date``, that date.
    """
    from datetime import date, timedelta
    from .pipeline.common import PipelineError

    if args.board and not args.as_of:
        raise PipelineError("--board needs --as-of (the UTC time the lines were read)")
    if args.board and args.sport != ["NBA"]:
        raise PipelineError("--board is an NBA board; run `morning NBA --board ...`")
    today = date.fromisoformat(args.date) if args.date else _central_today()
    first, last = today - timedelta(days=args.lookback), today - timedelta(days=1)
    worst = EXIT_OK
    for sport in args.sport:
        # NFL: a week, not a date. Refresh the nflverse schedule/results (the scorer refuses an incomplete prior
        # week itself), then `daily NFL --week auto` (the earliest week with a game today or later, Central).
        steps = [("results", ["nfl-schedule"] if sport == "NFL" else
                  ["results", "fetch", "--sport", sport, "--date", first.isoformat(), "--through", last.isoformat()])]
        if sport == "NBA":
            steps.append(("lookback", None))
            if not args.no_record:
                steps.append(("links", None))
        sheet = ["daily", sport, "--date", today.isoformat()] + (["--no-record"] if args.no_record else [])
        if args.board:
            steps.append(("sheet", sheet + ["--board", str(args.board), "--as-of", args.as_of]))
        else:
            if sport == "NBA":      # an outside forecast is only comparable if taken before the board
                steps.append(("espn_bpi", None))
            steps += [("capture", ["fetch", "--sports", sport]), ("ingest", ["ingest", "--all"]), ("sheets", None)]
        from datetime import datetime as _dt, timezone as _tz
        capture_started = _dt.now(_tz.utc).replace(microsecond=0).isoformat()
        capture_rc = None
        for name, argv in steps:
            if name == "sheets" and sport == "NBA":     # one sheet per run, every date in the capture
                argv = ["daily", "NBA"] + (["--date", today.isoformat()] if args.date else []) + \
                    (["--no-record"] if args.no_record else [])
                print(f"[morning] NBA sheet: python -m gambling {' '.join(argv)}", file=sys.stderr, flush=True)
                rc = main(argv, paths)
                if rc != EXIT_OK:
                    print(f"[morning] NBA sheet exited {rc}", file=sys.stderr, flush=True)
                    worst = rc
                continue
            if name == "sheets" and sport == "NFL":
                argv = ["daily", "NFL", "--week", "auto", "--fetch-nfelo"] + (["--no-record"] if args.no_record else [])
                print(f"[morning] NFL sheet: python -m gambling {' '.join(argv)}", file=sys.stderr, flush=True)
                rc = main(argv, paths)
                if rc != EXIT_OK:
                    print(f"[morning] NFL sheet exited {rc}", file=sys.stderr, flush=True)
                    worst = rc
                continue
            if name == "sheets":
                from .pipeline.common import capture_slates, latest_capture
                slates = [today.isoformat()] if args.date else \
                    capture_slates(latest_capture(paths.captures, sport), sport, today.isoformat())
                if not slates:
                    print(f"[morning] {sport}: the capture has no games from {today} onward; no sheet",
                          file=sys.stderr, flush=True)
                    worst = worst or EXIT_CHECK_FAILED
                for slate in slates:
                    argv = ["daily", sport, "--date", slate] + (["--no-record"] if args.no_record else [])
                    print(f"[morning] {sport} sheet {slate}: python -m gambling {' '.join(argv)}", file=sys.stderr,
                          flush=True)
                    rc = main(argv, paths)
                    if rc != EXIT_OK:
                        print(f"[morning] {sport} sheet {slate} exited {rc}", file=sys.stderr, flush=True)
                        worst = rc
                continue
            if name == "espn_bpi":
                _capture_espn_bpi(paths, today)
                continue
            if argv is None and name == "links":
                print(f"[morning] {sport} links: record sealed slates, relink if stale", file=sys.stderr, flush=True)
                rc = _refresh_links(paths)
            elif argv is None:
                print(f"[morning] {sport} {name}: refresh the look-back cash report", file=sys.stderr, flush=True)
                rc = _refresh_lookback(paths)
            else:
                print(f"[morning] {sport} {name}: python -m gambling {' '.join(argv)}", file=sys.stderr, flush=True)
                rc = main(argv, paths)
            if name == "capture":
                capture_rc = rc
            if rc != EXIT_OK:
                print(f"[morning] {sport} {name} exited {rc}", file=sys.stderr, flush=True)
                worst = rc
                if name not in ("results", "lookback", "links", "ingest"):
                    break
        if capture_rc is not None:
            _record_capture_status(paths, sport, capture_rc, capture_started)
    return worst


def _record_capture_status(paths: Paths, sport: str, capture_rc: int, since_utc: str) -> None:
    """Write data/daily/<SPORT>/capture_status.{json,html} (and an incident line on failure). Never fatal."""
    import os
    from .pipeline import capture_status
    try:
        mode = os.environ.get("GAMBLING_RUN_MODE") or os.environ.get(f"{sport}_MODE") or "unknown"
        capture = capture_status.newest_capture(paths.captures, sport, since_utc)
        status = capture_status.record(paths.data_dir / "daily", sport, ok=capture_rc == EXIT_OK,
                                       step="capture", exit_code=capture_rc, capture=capture, mode=mode)
        print(f"[morning] {sport} capture status {status['state']}: "
              f"{paths.data_dir / 'daily' / sport / 'capture_status.html'}", file=sys.stderr, flush=True)
    except Exception as exc:  # the status page must never stop a run
        print(f"[morning] {sport} capture status not written: {exc}", file=sys.stderr, flush=True)


def cmd_reproduce(args, paths: Paths) -> int:
    """Re-score a stored NBA, NFL or NCAAFB run folder from its own inputs and compare with what it recorded."""
    import json
    from .pipeline.ncaafb_archive import is_ncaafb_run
    if is_ncaafb_run(Path(args.run_dir)):
        from .pipeline.ncaafb_archive import reproduce_ncaafb_run
        report = reproduce_ncaafb_run(Path(args.run_dir), archive=Path(args.r13_archive) if args.r13_archive else None)
        _emit(report)
        return EXIT_OK if report.get("result") == "REPRODUCED" else EXIT_CHECK_FAILED
    manifest = json.loads((Path(args.run_dir) / "manifest.json").read_text(encoding="utf-8"))
    if manifest.get("sport") == "NFL":
        from .pipeline.nfl_archive import reproduce_nfl_run as reproduce
    else:
        from .pipeline.nba import reproduce_nba_run as reproduce
    report = reproduce(Path(args.run_dir))
    _emit(report)
    return EXIT_OK if report.get("result") == "REPRODUCED" else EXIT_CHECK_FAILED


def cmd_archive(args, paths: Paths) -> int:
    """Run archive: ``verify`` a sealed run folder, or ``backfill`` the runs made before the archive existed."""
    from .pipeline import run_archive
    if args.archive_command == "verify":
        report = run_archive.verify(Path(args.run_dir))
        _emit(report)
        return EXIT_OK if report["status"] == "INTACT" else EXIT_CHECK_FAILED
    results = run_archive.backfill_all(paths.data_dir, args.sport)
    _emit({"backfill": results})
    return EXIT_CHECK_FAILED if any(r["status"] == "ERROR" for r in results) else EXIT_OK


def cmd_daily_record(args, paths: Paths) -> int:
    return _record_run(paths, Path(args.run_dir))


def cmd_reconcile(args, paths: Paths) -> int:
    """Replay recorded batches through the frozen adapters (read-only)."""
    import sqlite3
    if not paths.database.exists():
        raise FileNotFoundError(f"{paths.database} does not exist")
    con = sqlite3.connect(f"file:{paths.database}?mode=ro", uri=True)
    try:
        if args.sport == "NHL":
            from .reconcile import nhl as rec
        else:
            from .reconcile import nba as rec
        reports = [r for b in args.batch for r in (lambda x: x if isinstance(x, list) else [x])(
            rec.reconcile_batch(con, b))] if args.batch else rec.reconcile_all(con)
        _emit(reports)
        bad = [r for r in reports if r.get("status", "COMPARED") != "COMPARED"
               or any(k in (r.get("outcomes") or {}) for k in ("DIFFERS", "PROBABILITY_DIFFERS", "EV_DIFFERS",
                                                                "NOT_REPLAYED", "SIDE_UNRESOLVED"))
               and not (r.get("decisions_only") or {}).get("outcomes", {}).get("MATCH")]
        return EXIT_CHECK_FAILED if bad else EXIT_OK
    finally:
        con.close()


# -- parser ------------------------------------------------------------------

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="python -m gambling",
                                     description="Five-sport Gambling history, Bovada capture and rolling SQLite ledger")
    commands = parser.add_subparsers(dest="command", required=True)

    init = commands.add_parser("init", help="Extract the read-only frozen snapshot from the bundled ZIP")
    init.add_argument("--force", action="store_true", help="Re-extract the frozen snapshot")
    init.set_defaults(handler=cmd_init)

    commands.add_parser("audit", help="Count frozen records and verify integrity").set_defaults(handler=cmd_audit)

    for name in ("scores", "replay"):  # `replay` kept as the original name
        score = commands.add_parser(name, help="Show frozen production/research score rows for a historical date")
        score.add_argument("--date", default="2026-11-11")
        score.add_argument("--batch", help="Explicit original capture batch ID")
        score.set_defaults(handler=cmd_scores)

    parlay = commands.add_parser("parlays", help="Inspect archived research-only theoretical parlays")
    parlay.add_argument("--date", default="2026-11-11")
    parlay.add_argument("--limit", type=int, default=8)
    parlay.set_defaults(handler=cmd_parlays)

    bowls = commands.add_parser("ncaafb-refresh", help="Refresh the combined NCAAFB postseason research sheet")
    bowls.add_argument("--replay", type=Path, metavar="RUN_DIR", help="Replay archived inputs offline")
    views = bowls.add_mutually_exclusive_group()
    views.add_argument("--include-phases", action="store_true", help="Combined sheet (default for fresh runs)")
    views.add_argument("--original-only", dest="include_phases", action="store_false",
                       help="Publish only the original R13 reference")
    bowls.set_defaults(handler=cmd_ncaafb_refresh, include_phases=None)

    grab = commands.add_parser("fetch", help="Capture Bovada main-market odds to files (read-only)")
    grab.add_argument("--sports", help="Comma list of NFL,NCAAFB,NBA,NCAABB,NHL (default: all)")
    grab.add_argument("--out", help="Capture root directory (default: <data>/captures)")
    grab.add_argument("--max-age", type=int, default=900, help="Reject CDN responses older than N seconds")
    grab.add_argument("--first-ok", action="store_true", help="Stop at the first usable URL variant per sport")
    grab.add_argument("--no-recover", action="store_true", help="Skip event-page recovery of incomplete games")
    grab.add_argument("--no-stale-fallback", action="store_true",
                      help="Skip the cache-key request when every board URL is stale (default: setting "
                           "GAMBLING_STALE_FALLBACK, auto)")
    grab.add_argument("--replay", metavar="RUN_DIR", help="Rebuild a captured run offline instead of fetching")
    grab.set_defaults(handler=cmd_fetch)

    from .betsheets.nfl.daily_cli import register_nfl_daily
    register_nfl_daily(commands)

    database = commands.add_parser("db", help="Rolling SQLite database")
    db_commands = database.add_subparsers(dest="db_command", required=True)
    db_commands.add_parser("init", help="Create/upgrade the database and import the frozen archive once")
    db_commands.add_parser("status", help="Migrations, imports, counts and integrity")
    db_commands.add_parser("export", help="Write a new point-in-time archive ZIP")
    bk = db_commands.add_parser("backup", help="Snapshot gambling.sqlite and accounts.sqlite (SQLite backup API, "
                                               "integrity-checked, xz) into DEST, keeping the newest KEEP")
    bk.add_argument("--dest", required=True, help="e.g. \"G:\\My Drive\\Analytics\\Gambling\\db_backups\"")
    bk.add_argument("--keep", type=int, default=14, help="snapshots to keep (default 14)")
    database.set_defaults(handler=cmd_db)

    ingest = commands.add_parser("ingest", help="Load capture JSON files into the rolling database")
    ingest.add_argument("run_dirs", nargs="*", help="Capture run directories")
    ingest.add_argument("--all", action="store_true", help="Also ingest every not-yet-ingested capture")
    ingest.set_defaults(handler=cmd_ingest)

    history = commands.add_parser("history", help="Query the rolling history")
    h_commands = history.add_subparsers(dest="history_command", required=True)
    latest = h_commands.add_parser("latest", help="Newest observed price per upcoming game/market/side")
    latest.add_argument("--sport")
    latest.add_argument("--limit", type=int, default=500)
    latest.add_argument("--include-started", action="store_true", help="Include games already started")
    latest.add_argument("--all-statuses", action="store_true", help="Include suspended/not offered sides")
    lines = h_commands.add_parser("lines", help="Line movement for one game")
    lines.add_argument("game_key", help="e.g. NBA:BOVADA:33233970 (see `history find`)")
    find = h_commands.add_parser("find", help="Find game keys by team or matchup text")
    find.add_argument("text")
    health = h_commands.add_parser("health", help="Bovada fetch reliability by day and sport")
    health.add_argument("--since", help="UTC date YYYY-MM-DD")
    history.set_defaults(handler=cmd_history)

    registry = commands.add_parser("models", help="Model release registry")
    m_commands = registry.add_subparsers(dest="models_command", required=True)
    listing = m_commands.add_parser("list", help="Every release with its current role and authorization")
    listing.add_argument("--sport")
    show = m_commands.add_parser("show", help="One release: status history, files, legacy labels, predictions")
    show.add_argument("release_id")
    verify = m_commands.add_parser("verify", help="Re-hash every registered model file")
    verify.add_argument("release_id", nargs="?")
    m_commands.add_parser("attribution", help="How recorded scores map to releases; duplicates collapsed")
    registry.set_defaults(handler=cmd_models)

    results = commands.add_parser("results", help="ESPN finals: capture, record, NBA history feed (read-only)")
    r_commands = results.add_subparsers(dest="results_command", required=True)
    rf = r_commands.add_parser("fetch", help="Capture ESPN scoreboards and record new finals")
    rf.add_argument("--sport", action="append", required=True, choices=["NBA", "NHL", "NFL", "NCAAFB", "NCAABB"])
    rf.add_argument("--date", required=True, help="Scoreboard date YYYY-MM-DD")
    rf.add_argument("--through", help="Last date (inclusive) for a range")
    r_commands.add_parser("conflicts", help="Observed finals that differ from recorded ones (exit 1 if any)")
    nh = r_commands.add_parser("nba-history", help="Write base NBA history + new ESPN finals to a NEW file")
    nh.add_argument("--base", required=True)
    nh.add_argument("--through", required=True, help="Last game date to include (the day before the slate)")
    nh.add_argument("--out", required=True)
    nh.add_argument("--allow-new-names", action="store_true")
    results.set_defaults(handler=cmd_results)

    daily = commands.add_parser("daily", help="Daily pipeline: capture -> frozen scorer -> bet sheet (NBA, NHL, NFL, NCAABB)")
    daily.add_argument("sport", choices=["NBA", "NHL", "NFL", "NCAABB"])
    daily.add_argument("--schedule", help="NFL: nflverse games.csv (default <data>/nfl/nflverse_games.csv)")
    daily.add_argument("--date", help="game date (Central), YYYY-MM-DD. NBA: optional, default every date in the "
                                      "capture from today on, in one sheet; NHL: required; NFL: or use --week")
    daily.add_argument("--week", type=lambda v: v if v == "auto" else int(v),
                       help="NFL: score the whole week of the capture/--board (Thursday to Monday) in one run; "
                       "'auto' picks the earliest week with a game today or later (Central); a pasted board "
                       "needs a number, a capture can omit it")
    daily.add_argument("--capture", help="capture quotes.csv or run folder (default: newest capture with NBA)")
    daily.add_argument("--allow-new-names", action="store_true", help="NBA: accept ESPN team names the history never used")
    daily.add_argument("--r3-release-dir", help="NBA: frozen R3 challenger release to use instead of the in-repo "
                       "legacy_models/nba_r3 (must match the pinned manifest; failure stops the run)")
    daily.add_argument("--no-r3", action="store_true", help="NBA: do not score the R3 challenger")
    daily.add_argument("--no-full-market", action="store_true",
                       help="NBA: skip the V3 full-market layer (original R4-only probability basis)")
    daily.add_argument("--board", help="NBA, or NFL with --week: pasted board (.json rows, .txt/.md pipe table, NFL: "
                       "ChatGPT long quotes .csv) or a capture quotes.csv, instead of --capture")
    daily.add_argument("--as-of", help="--board: UTC time the pasted lines were read, e.g. 2026-12-07T17:30:00Z "
                       "(a quote time; required for a pasted board unless the file carries observed times, or for "
                       "NFL --received-at is given). Must agree with any per-row/capture time in the file")
    daily.add_argument("--received-at", help="NFL --board with --week: UTC time the manual board was received/"
                       "processed. Recorded separately, never used as a quote time: sides without a quote time stay "
                       "null and their games are excluded as MISSING_PREGAME_RECEIPT (audit-only). Not for a capture")
    daily.add_argument("--accounts-db", help="NBA and NFL: accounts SQLite for cash P&L and open exposure "
                       "(default <data>/accounts/accounts.sqlite when present)")
    daily.add_argument("--nfelo", help="NFL: nfelo comparison baseline, a folder written by --fetch-nfelo (or its "
                       "nfelo_games.csv). Comparison only; never feeds a tier or sizing")
    daily.add_argument("--fetch-nfelo", action="store_true", help="NFL: download nfelo_games.csv at the current "
                       "pinned commit into <data>/nfl/nfelo/<utc>/ (URL, time and hash recorded)")
    daily.add_argument("--no-accounts", action="store_true", help="NBA and NFL: do not join the accounts database")
    daily.add_argument("--dunks-probabilities", help="NBA: JSON records of documented Dunks & Threes pregame probabilities")
    daily.add_argument("--dunks-page", help="NBA: Dunks & Threes games page (dunksandthrees.com/games?date=...) saved "
                       "from a browser BEFORE the board's quote time; fills D&T moneyline EV (comparison only)")
    daily.add_argument("--dunks-captured-at", help="--dunks-page: UTC time the page was saved, e.g. 2026-12-23T16:00:00Z")
    daily.add_argument("--dunks-url", help="--dunks-page: the URL the page was saved from (default the games page for "
                       "the slate date)")
    daily.add_argument("--fetch-dunks", action="store_true", help="NBA: try to fetch the D&T games page at run time "
                       "(best effort; a refusal or locked cells become row reasons)")
    daily.add_argument("--forecastcard-page", help="NBA: The Forecast Card NBA games page "
                       "(theforecastcard.com/nba/...) saved from a browser BEFORE the board's quote time; fills "
                       "Forecast Card moneyline EV (comparison only; Berg's live pregame baseline, 2026-12-25)")
    daily.add_argument("--forecastcard-captured-at", help="--forecastcard-page: UTC time the page was saved, e.g. "
                       "2026-12-26T16:00:00Z")
    daily.add_argument("--forecastcard-url", help="--forecastcard-page: the URL the page was saved from (default "
                       "the NBA page for the slate date)")
    daily.add_argument("--fetch-forecastcard", action="store_true", help="NBA: try to fetch the Forecast Card NBA "
                       "page at run time (best effort; a public page, no login needed; failures become row reasons)")
    daily.add_argument("--espn-bpi", help="NBA: an ESPN BPI capture folder (written by `morning NBA` / the intraday "
                       "refresh before the Bovada fetch). Default: the newest one covering the date that finished "
                       "before this run, from <data>/captures/espn_bpi/. Comparison only")
    daily.add_argument("--no-espn-bpi", action="store_true", help="NBA: leave the ESPN BPI columns out of this run")
    daily.add_argument("--no-bref-fallback", action="store_true",
                       help="NBA: do not fall back to Basketball-Reference when recorded ESPN finals are stale")
    daily.add_argument("--no-record", action="store_true", help="write the run folder only, not gambling.sqlite")
    daily.add_argument("--current-schedule", help="NCAABB: current-season sportsdataverse schedule CSV or URL "
                       "(default: fetched from the sportsdataverse GitHub release for the inferred season)")
    daily.add_argument("--prior-schedule", help="NCAABB: prior-season sportsdataverse schedule CSV or URL (default: "
                       "same source, inferred prior season)")
    daily.add_argument("--python", help="NCAABB: interpreter with the pinned scikit-learn==1.8.0 to run the frozen "
                       "scorer under (default: this interpreter -- only override if it isn't already pinned)")
    daily.add_argument("--ncaabb-sources", help="NCAABB manual route: folder of verified ESPN/T-Rank receipts")
    daily.add_argument("--ncaabb-mode", choices=["inferred", "archive", "official"],
                       help="NCAABB manual route: phase-4 research mode (all research only)")
    daily.add_argument("--ncaabb-root", help="NCAABB manual route: pinned model/release root")
    daily.add_argument("--ncaabb-history", help="NCAABB: cash history config. Manual route: required. Capture "
                       "route: optional, adds verified cash columns (absent = cash labelled unavailable)")
    daily.add_argument("--ncaabb-comparisons", help="NCAABB capture route: optional research-only comparison "
                       "evidence bundle (V5 shadow scores, T-Rank moneyline benchmark); needs "
                       "--ncaabb-comparisons-sha256")
    daily.add_argument("--ncaabb-comparisons-sha256", help="NCAABB capture route: operator-pinned SHA256 of the "
                       "--ncaabb-comparisons bundle")
    daily.add_argument("--ncaabb-out", help="NCAABB manual route: NEW output folder")
    daily.add_argument("--ncaabb-retrospective", help="NCAABB manual route: retrospective file")
    daily.add_argument("--ncaabb-payload-only", action="store_true", help="NCAABB manual route: no workbook")
    daily.add_argument("--ncaabb-previous", help="NCAABB manual route: previous board CSV for signal status")
    daily.set_defaults(handler=cmd_daily)
    mo = commands.add_parser("morning", help="Record recent finals, refresh look-back cash, capture Bovada lines and "
                                             "write today's bet sheet (NBA, NHL) or this week's (NFL)")
    mo.add_argument("sport", nargs="+", choices=["NBA", "NHL", "NFL"])
    mo.add_argument("--date", help="slate date (Central), YYYY-MM-DD (default: today in Central time)")
    mo.add_argument("--lookback", type=int, default=3, help="days of ESPN finals to (re)check before the slate")
    mo.add_argument("--no-record", action="store_true", help="write the run folder only, not gambling.sqlite")
    mo.add_argument("--board", help="NBA: score a pasted Bovada board instead of capturing (.txt/.md pipe table or .json)")
    mo.add_argument("--as-of", help="with --board: UTC time the lines were read, e.g. 2026-12-09T17:30:00Z")
    mo.set_defaults(handler=cmd_morning)
    ar = commands.add_parser("archive", help="Run archive: verify any sealed run folder, or backfill older "
                                              "NBA/NFL runs made before the archive existed")
    ar_c = ar.add_subparsers(dest="archive_command", required=True)
    av = ar_c.add_parser("verify", help="check every file of a run folder against its run_archive.json "
                                        "(any sealed sport: NBA, NFL, NCAAFB, NCAABB)")
    av.add_argument("run_dir")
    ab = ar_c.add_parser("backfill", help="add features, context and the seal to runs made before the archive "
                                          "(NBA, NFL only -- other sports were never run unsealed)")
    ab.add_argument("--sport", choices=["NBA", "NFL"], default="NBA")
    ar.set_defaults(handler=cmd_archive)
    rp = commands.add_parser("reproduce", help="NBA, NFL, NCAAFB: re-score a stored run folder from its inputs and "
                                               "compare forecasts and model inputs with what it recorded")
    rp.add_argument("run_dir", help="data/daily/NBA/<slate>/<run id>, data/daily/NFL/<season>-W<week>/<run id> or "
                                    "data/daily/NCAAFB/<date>/<run id>")
    rp.add_argument("--r13-archive", help="NCAAFB: the R13 model archive (default .local_archive/"
                                          "NCAAFB_R13_MODEL_ONLY_GITHUB_IMPORT.zip; checksum-verified)")
    rp.set_defaults(handler=cmd_reproduce)
    from .betsheets.nhl.commands import TOOLS as _NHL_TOOLS
    nhl = commands.add_parser("nhl", help="NHL V11 research tools (one entry point; no role or authority change)")
    nhl_tools = nhl.add_subparsers(dest="nhl_tool", required=True)
    for _name, (_mod, _help) in _NHL_TOOLS.items():
        # listed for help only: main() forwards `nhl <tool> ...` before argparse runs
        nhl_tools.add_parser(_name, help=_help)
    nhl.set_defaults(handler=cmd_nhl)
    from .betsheets.nfl.commands import TOOLS as _NFL_TOOLS
    nfl = commands.add_parser("nfl", help="NFL standalone tools (one entry point; no role or authority change)")
    nfl_tools = nfl.add_subparsers(dest="nfl_tool", required=True)
    for _name, (_mod, _help) in _NFL_TOOLS.items():
        # listed for help only: main() forwards `nfl <tool> ...` before argparse runs
        nfl_tools.add_parser(_name, help=_help)
    nfl.set_defaults(handler=cmd_nfl)
    ns = commands.add_parser("nfl-schedule", help="Download the nflverse games.csv used by `daily NFL`")
    ns.set_defaults(handler=cmd_nfl_schedule)
    dr = commands.add_parser("daily-record", help="Record an existing daily run folder in gambling.sqlite")
    dr.add_argument("run_dir")
    dr.set_defaults(handler=cmd_daily_record)

    reconcile = commands.add_parser("reconcile", help="Replay recorded score batches through frozen adapters (read-only)")
    reconcile.add_argument("--sport", required=True, choices=["NHL", "NBA"])
    reconcile.add_argument("--batch", action="append", help="batch_id (repeatable); default every recorded batch")
    reconcile.set_defaults(handler=cmd_reconcile)

    accounts = commands.add_parser("accounts", help="Bovada account exports (read-only profile; import comes after review)")
    a_commands = accounts.add_subparsers(dest="accounts_command", required=True)
    prof = a_commands.add_parser("profile", help="Coverage, counts, missing periods, duplicates, balance chain")
    prof.add_argument("--export-dir", help="default bovada_transactions/bovada_export")
    prof.add_argument("--baseline", help="P&L baseline gambling_pnl_*.sqlite to reconcile wagers against")
    prof.add_argument("--since", help="assess coverage from this date (e.g. 2026-09-02); earlier gaps reported")
    prof.add_argument("--out", help="report folder (default <data>/accounts/reports, outside Git)")
    imp = a_commands.add_parser("import", help="Import raw exports (+ P&L baseline) into data/accounts/accounts.sqlite")
    imp.add_argument("--export-dir", help="default bovada_transactions/bovada_export")
    imp.add_argument("--baseline", help="P&L baseline gambling_pnl_*.sqlite (copied verbatim)")
    imp.add_argument("--since", help="coverage assessment start, as for profile")
    imp.add_argument("--db", help="accounts database (default <data>/accounts/accounts.sqlite; never gambling.sqlite)")
    cl = a_commands.add_parser("cleanse", help="DQ-01..DQ-12 cleanse of the accounts DB raw layer (gated, append-only)")
    cl.add_argument("--db", help="accounts database (default <data>/accounts/accounts.sqlite)")
    cl.add_argument("--scoring-db", help="optional gambling.sqlite to reconcile score ids (DQ-10), opened read-only")
    lk = a_commands.add_parser("link", help="Link the latest import's tickets to the sealed bet-sheet rows they were "
                                            "bet from (attribution spec; append-only)")
    lk.add_argument("--db", help="accounts database (default <data>/accounts/accounts.sqlite)")
    wr = a_commands.add_parser("weekly-report", help="Weekly P&L package for ChatGPT (after import and link)")
    wr.add_argument("--db", help="accounts database (default <data>/accounts/accounts.sqlite)")
    wr.add_argument("--dest", help="default G:\\My Drive\\Analytics\\Gambling\\pnl_weekly")
    accounts.set_defaults(handler=cmd_accounts)

    sync = commands.add_parser("sync", help="Research<->application handoff controls (read-only; never changes authority)")
    s_commands = sync.add_subparsers(dest="sync_command", required=True)
    pf = s_commands.add_parser("preflight", help="Record Git base, migrations, release roles and data snapshot before work")
    pf.add_argument("--db", help="database to inspect read-only (default <data>/gambling.sqlite; absent = code registry)")
    pf.add_argument("--hash-db", action="store_true", help="also SHA-256 the database file")
    pf.add_argument("--out", help="write the JSON here as well (keep under data/, outside Git)")
    rc = s_commands.add_parser("receipt", help="Validate an implementation receipt JSON and store it append-only")
    rc.add_argument("receipt_json")
    rc.add_argument("--db", help="registry database (default <data>/gambling.sqlite; absent = code registry)")
    rc.add_argument("--check-only", action="store_true", help="validate without writing")
    rcn = s_commands.add_parser("reconcile", help="Registry vs receipts vs Git; exit 1 if any issue")
    rcn.add_argument("--db", help="registry database (default <data>/gambling.sqlite; absent = code registry)")
    rcn.add_argument("--format", choices=["json", "md"], default="md")
    ex_help = "exchange folder (default $GAMBLING_EXCHANGE), e.g. 'G:\\My Drive\\Analytics\\Gambling\\exchange'"
    for name, text in (("status", "Inbox packages, receipt states and the newest outbox snapshot"),
                       ("pull", "Check inbox packages; --apply imports ready ones as STAGED versions with receipts"),
                       ("push", "Consistent snapshot of gambling.sqlite + catalog into the outbox (never accounts)"),
                       ("verify", "Verify one package folder or outbox snapshot folder (checksums; no database write)")):
        sp = s_commands.add_parser(name, help=text)
        if name == "verify":
            sp.add_argument("path", help="inbox/<package_id> or outbox/<UTC> folder")
        else:
            sp.add_argument("--exchange", help=ex_help)
        if name in ("pull", "push"):
            sp.add_argument("--db", help="model database (default <data>/gambling.sqlite)")
        if name == "pull":
            sp.add_argument("--apply", action="store_true", help="write STAGED versions and receipts (default: check only)")
            sp.add_argument("--actor", default="exchange-pull")
    rp = s_commands.add_parser("replay", help="Reconstruct a pinned run from an outbox snapshot (private copy) and "
                                              "write hash evidence for independent verification")
    rp.add_argument("snapshot", help="outbox/<UTC> folder")
    rp.add_argument("--run", help="pinned run id, e.g. NBA_R4_20261112")
    rp.add_argument("--list", action="store_true", help="list pinned runs in the snapshot")
    rp.add_argument("--out", help="new work folder for the copy, materialized files and REPLAY_EVIDENCE.json")
    sync.set_defaults(handler=cmd_sync)
    return parser


def cmd_nhl(args, paths: Paths) -> int:
    from .betsheets.nhl.commands import run

    return run(args.nhl_tool, [])


def cmd_nfl(args, paths: Paths) -> int:
    from .betsheets.nfl.commands import run

    return run(args.nfl_tool, [])


def _cmd_exchange(args, paths: Paths) -> int:
    from .sync import exchange as ex

    try:
        if args.sync_command == "verify":
            target = Path(args.path)
            report = ex.verify_outbox(target) if (target / "OUTBOX_MANIFEST.json").is_file() else ex.verify_package(target)
            _emit(report)
            return EXIT_OK if report["ok"] else EXIT_CHECK_FAILED
        exchange = args.exchange or os.environ.get("GAMBLING_EXCHANGE")
        if not exchange:
            print("set --exchange or GAMBLING_EXCHANGE", file=sys.stderr)
            return EXIT_CHECK_FAILED
        if args.sync_command == "status":
            _emit(ex.status(Path(exchange)))
            return EXIT_OK
        db = Path(args.db) if args.db else paths.database
        if args.sync_command == "push":
            _emit(ex.push(Path(exchange), db))
            return EXIT_OK
        report = ex.pull(Path(exchange), db, apply=args.apply, actor=args.actor)
        _emit(report)
        return EXIT_CHECK_FAILED if report["summary"].get("QUARANTINED") else EXIT_OK
    except ex.ExchangeError as e:
        print(f"exchange: {e}", file=sys.stderr)
        return EXIT_CHECK_FAILED


def cmd_sync(args, paths: Paths) -> int:
    from . import sync as s

    repo = Path(__file__).resolve().parent.parent
    if args.sync_command in ("status", "pull", "push", "verify"):
        return _cmd_exchange(args, paths)
    if args.sync_command == "replay":
        from .sync import replay_evidence as rv
        if args.list or not args.run:
            _emit(rv.list_runs(Path(args.snapshot)))
            return EXIT_OK
        if not args.out:
            print("--out is required with --run", file=sys.stderr)
            return EXIT_CHECK_FAILED
        try:
            ev = rv.replay_from_snapshot(Path(args.snapshot), args.run, Path(args.out))
        except rv.ReplayError as e:
            print(f"replay: {e}", file=sys.stderr)
            return EXIT_CHECK_FAILED
        _emit({k: ev[k] for k in ("snapshot", "run")} | {"status": ev["replay"]["status"],
                                                        "evidence": str(Path(args.out) / "REPLAY_EVIDENCE.json")})
        return EXIT_OK if ev["replay"]["status"] == "PASSED" else EXIT_CHECK_FAILED
    db = Path(args.db) if args.db else paths.database
    if args.sync_command == "preflight":
        report = s.preflight(repo, db, hash_db=args.hash_db)
        if args.out:
            Path(args.out).parent.mkdir(parents=True, exist_ok=True)
            Path(args.out).write_text(json.dumps(report, indent=2, default=str) + "\n", encoding="utf-8")
        _emit(report)
        return EXIT_CHECK_FAILED if report["problems"] else EXIT_OK
    if args.sync_command == "receipt":
        con, _ = s._registry_connection(db)
        try:
            receipt = s.build_receipt(json.loads(Path(args.receipt_json).read_text(encoding="utf-8")), con, repo)
        except s.SyncError as e:
            print(f"receipt rejected: {e}", file=sys.stderr)
            return EXIT_CHECK_FAILED
        finally:
            con.close()
        if not args.check_only:
            receipt["stored_at"] = str(s.write_receipt(receipt, repo))
        _emit(receipt)
        return EXIT_OK
    report = s.reconcile(repo, db)
    print(s.reconcile_markdown(report) if args.format == "md" else json.dumps(report, indent=2, default=str))
    return EXIT_CHECK_FAILED if report["issues"] else EXIT_OK


# Scheduled commands that write runs, captures, pins or backups. At process start (not on the nested calls that
# `morning` makes) they first pass the disk preflight (gambling/ops/disk.py, 2026-12-28).
DISK_GUARDED = {"morning", "daily", "fetch", "ingest", "results", "ncaafb-refresh"}
DISK_GUARDED_SUB = {("nhl", "morning"), ("db", "backup")}


def _disk_guard(argv: list[str], paths: Paths | None) -> int:
    if not argv or not (argv[0] in DISK_GUARDED or tuple(argv[:2]) in DISK_GUARDED_SUB):
        return 0
    from .ops import disk
    return disk.preflight((paths or default_paths()).data_dir, " ".join(argv[:2]))


def main(argv: list[str] | None = None, paths: Paths | None = None) -> int:
    entry = argv is None
    argv = sys.argv[1:] if argv is None else list(argv)
    if entry:
        blocked = _disk_guard(argv, paths)
        if blocked:
            return blocked
    if len(argv) >= 2 and argv[0] == "nhl":
        from .betsheets.nhl.commands import TOOLS, run

        if argv[1] in TOOLS:  # forward everything after the tool name unchanged
            return run(argv[1], argv[2:])
    if len(argv) >= 2 and argv[0] == "nfl":
        from .betsheets.nfl.commands import TOOLS as _NFL, run as _run_nfl

        if argv[1] in _NFL:
            return _run_nfl(argv[1], argv[2:])
    args = build_parser().parse_args(argv)
    return args.handler(args, paths or default_paths())


if __name__ == "__main__":
    sys.exit(main())
