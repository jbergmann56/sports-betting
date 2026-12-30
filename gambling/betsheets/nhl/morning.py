"""`python -m gambling nhl morning`: one scheduled NHL V11 bet-sheet run (build item A, 2026-12-23).

Research only: release 0015 is a CHALLENGER with $0 authorized; nothing is refit, re-tiered or promoted. Every
scoring step is an existing tool; this module only chains them and records the result.

1. State: the newest V11 checkpoint in ``gambling.sqlite`` (the one no other checkpoint names as parent) is
   materialized. Finals from the day after its last game (or the earliest Grand Salami snapshot still ungraded)
   through yesterday are imported with V11's own HTTP fetch (``results_update``, evidence NATIVE_HTTP). If that
   fetch fails, each day's official score JSON is saved with browser request headers and imported natively from
   the saved bytes instead (V11 labels that evidence user-supplied; Grand Salami then stays ungraded).
   Paper and Grand Salami snapshots are settled.
2. Schedule: the official NHL schedule for today (started games kept as excluded evidence, so the 4:30 PM run
   scores the remaining games: owner decision 2026-12-28; the receipt says ``slate_mode`` FULL or PARTIAL, and a day
   whose games have all started ends NO_ELIGIBLE_PREGAME_GAMES, exit 0).
3. External baselines: PuckCast through PuckAPI when ``PUCKAPI_KEY`` is set; MomentumNHL from the saved page in
   ``--momentum-html`` when given, otherwise captured automatically (owner decision 2026-12-28: one GET of the
   server-rendered games page, raw bytes and receipt kept under ``momentum/``). A failed baseline is a dash with a
   reason, never a stop.
4. Lines and scoring: ``capture_intake --live`` (shared Bovada capture, stop on a failed capture; then the V11
   paste runner, which writes the 18-tab workbook and the standard ``master_betsheet_pos_ev``). Signal Status is
   compared with the newest earlier NHL run.
5. Record: the pregame paper snapshot is archived (only when the capture precedes every included puck drop; V11
   checks this), the new state checkpoint is registered, the scored run is pinned as a RESEARCH run, the
   ``_current`` copies are published and ``capture_status`` is written.

    python -m gambling nhl morning --db data/gambling.sqlite [--date YYYY-MM-DD] [--no-record]
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Optional
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo

CT = ZoneInfo("America/Chicago")
ACTOR = "nhl-morning"
STATE_NAME = "nhl-v11-state.json"
DEFAULT_ARCHIVE = Path("data/nhl_inline/v11/NHL_BETSHEET_AUTHORITY_V11.zip")  # git-ignored folder
DRIVE_ARCHIVE = Path(r"G:\My Drive\Analytics\Gambling\backup_files\NHL_BETSHEET_AUTHORITY_V11.zip")
DEFAULT_ACTUAL = Path("data/nhl_inline/state/actual_dedup.sqlite")


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def today_ct() -> str:
    return dt.datetime.now(CT).date().isoformat()


def head_checkpoint(store) -> str:
    """The newest checkpoint: registered under ``nhl-v11-state.json`` and the parent of no other checkpoint."""
    shas = [r[0] for r in store.fetchall("SELECT sha256 FROM md_source_files WHERE original_name = ?", (STATE_NAME,))]
    if not shas:
        raise ValueError("no NHL V11 state checkpoint registered")
    parents = {json.loads(store.read_source(s)).get("parent_sha256") for s in shas}
    heads = [s for s in shas if s not in parents]
    if len(heads) != 1:
        raise ValueError(f"expected one newest checkpoint, found {len(heads)}: {heads}")
    return heads[0]


def update_window(state_db: Path, cutoff: str) -> Optional[str]:
    """First date to import: the day after the last game, or the earliest ungraded Grand Salami snapshot date."""
    import sqlite3
    con = sqlite3.connect(f"file:{state_db}?mode=ro", uri=True)
    try:
        last = con.execute("SELECT MAX(date) FROM games").fetchone()[0]
        start = (dt.date.fromisoformat(last) + dt.timedelta(days=1)).isoformat()
        tables = {r[0] for r in con.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        if "gs_snapshots" in tables:
            pending = con.execute("SELECT MIN(s.date) FROM gs_snapshots s WHERE NOT EXISTS "
                                  "(SELECT 1 FROM gs_grades g WHERE g.date = s.date)").fetchone()[0]
            if pending and pending < start:
                start = pending
    finally:
        con.close()
    return start if start < cutoff else None


def previous_run(runs_root: Path, before: str) -> Optional[Path]:
    """Newest earlier completed run folder's scored output (``capture/scored``), by run id."""
    best = None
    for receipt in Path(runs_root).glob("*/*/capture/scored/paste_run_receipt.json"):
        run_id = receipt.parents[2].name
        try:
            ok = json.loads(receipt.read_text(encoding="utf-8")).get("status", "").startswith("COMPLETE")
        except (OSError, ValueError):
            ok = False
        if ok and run_id < before and (best is None or run_id > best[0]):
            best = (run_id, receipt.parent)
    return best[1] if best else None


def fetch_score(day: str) -> bytes:
    from .official_schedule import REQUEST_HEADERS
    with urlopen(Request(f"https://api-web.nhle.com/v1/score/{day}", headers=REQUEST_HEADERS), timeout=20) as r:
        return r.read()


def games_on(day: str):
    """Number of games on the official NHL schedule for ``day``; None when the schedule cannot be read (the run then
    proceeds and the schedule step decides)."""
    try:
        return len(json.loads(fetch_score(day)).get("games") or [])
    except Exception:
        return None


def puckcast_spec(rows: list, date: str, endpoint: str) -> dict:
    """PuckAPI rows -> V11 external spec. ``source_url`` is V11's PuckCast provider URL (V11 checks it names the
    provider); the PuckAPI endpoint actually used is recorded in ``source_kind``."""
    mine = [r for r in rows if r["game_date"] == date]
    published = max((r["generated_at_utc"] for r in mine), default=None)
    return {"provider": "PuckCast", "slate_date": date, "published_utc": published,
            "source_url": "https://puckcast.ai/predictions",
            "source_kind": f"PUCKAPI_JSON ({endpoint}); model {mine[0]['model_version'] if mine else '?'}",
            "forecasts": [{"away": r["away_team"], "home": r["home_team"], "market": "ML",
                           "home_p": r["home_win_prob"]} for r in mine]}


def ensure_archive(path: Path) -> Path:
    from .v11_bridge import ZIP_SHA
    if not path.is_file() and DRIVE_ARCHIVE.is_file():
        path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(DRIVE_ARCHIVE, path)
    if not path.is_file() or sha(path.read_bytes()) != ZIP_SHA:
        raise ValueError(f"V11 archive missing or not the pinned {ZIP_SHA[:12]}: {path}")
    return path


def data_root(data_dir) -> Path:
    """The data folder as an absolute path. V11 steps run with the staged engine as their working directory, so a
    relative ``data`` (as the scheduled task passes) made their path arguments point inside the engine: the 12/29
    paper archive failed with FileNotFoundError and the settle steps saw no state."""
    return Path(data_dir).resolve()


def v11(engine: Path, *args) -> dict:
    p = subprocess.run([sys.executable, *args], cwd=engine, capture_output=True, text=True, timeout=300)
    if p.returncode:
        raise RuntimeError(f"V11 {' '.join(args[:4])}: {p.stderr.strip()[-400:]}")
    return json.loads(p.stdout)


def run(a) -> dict:
    from gambling.modeldata.store import open_store
    from gambling.modeldata import nhl_runs
    from gambling.pipeline import capture_status, current_copy
    from . import capture_intake, official_schedule, results_update, v11_state
    from .run_paste import stage

    date = a.date or today_ct()
    started = dt.datetime.now(dt.timezone.utc)
    run_id = started.strftime("%Y%m%dT%H%M%SZ")
    data = data_root(a.data_dir)
    runs_root = data / "daily" / "NHL" / "runs"
    out = runs_root / date / run_id
    out.mkdir(parents=True, exist_ok=False)
    receipt = {"format": "nhl-morning/1", "run_id": run_id, "date": date, "started_utc": started.isoformat(),
               "release": "NHL_V11_BETSHEET_AUTHORITY_20261128 (CHALLENGER, $0)", "steps": {}, "status": "STARTED"}

    def save():
        (out / "morning_receipt.json").write_text(json.dumps(receipt, indent=2, default=str) + "\n", encoding="utf-8")

    slate = games_on(date)
    if slate == 0:      # holiday break or off day: nothing to price or score; not a failure
        receipt.update(status="NO_GAMES", detail=f"official NHL schedule has no games on {date}")
        save()
        return receipt
    store = open_store(Path(a.db), migrate=False)
    capture_ok = None
    try:
        archive = ensure_archive(Path(a.archive))
        engine = out / "engine"
        stage(archive, engine)
        # 1. State and finals
        parent = head_checkpoint(store)
        parent_db = out / "state_parent.sqlite"
        v11_state.materialize(store, parent, parent_db)
        state_db = parent_db
        start = update_window(parent_db, date)
        step = {"parent_checkpoint": parent, "window": [start, date] if start else None}
        if start:
            try:
                r = results_update.update(archive, parent_db, out / "history", start=start, cutoff=date)
                step.update(mode="NATIVE_HTTP", status=r["status"])
                state_db = out / "history" / "nhl.sqlite"
            except Exception as exc:
                step["native_http_error"] = str(exc)[-300:]
                try:
                    saved = out / "history_saved"
                    saved.mkdir()
                    for day in results_update.dates(start, date):
                        (saved / f"{day}.json").write_bytes(fetch_score(day))
                    r = results_update.update(archive, parent_db, out / "history_fallback", start=start, cutoff=date,
                                              saved_dir=saved)
                    step.update(mode="SAVED_OFFICIAL_JSON_FALLBACK", status=r["status"])
                    state_db = out / "history_fallback" / "nhl.sqlite"
                except Exception as exc2:
                    # Tolerated (bet-sheet standard): score on the existing state; V11's own staleness guard decides.
                    step.update(mode="FAILED_TOLERATED", fallback_error=str(exc2)[-300:])
            if step.get("mode") != "FAILED_TOLERATED" and (r["status"] != "COMPLETE_STAGED" or not state_db.is_file()):
                raise ValueError("results update not accepted")
        work_db = out / "state.sqlite"
        shutil.copyfile(state_db, work_db)
        step["settle"] = v11(engine, "sync_state.py", "--db", str(work_db), "settle", "--cutoff", date)
        step["gs_settle"] = v11(engine, "sync_gs.py", "--db", str(work_db), "settle", "--cutoff", date)
        receipt["steps"]["state"] = step
        save()
        # 2. Schedule
        sched_dir = out / "schedule"
        official_schedule.main(["--date", date, "--output", str(sched_dir), "--allow-partial"])
        receipt["steps"]["schedule"] = {"sha256": sha((sched_dir / "official_raw.json").read_bytes())}
        # 3. Baselines
        specs, base = [], {}
        if os.environ.get("PUCKAPI_KEY"):
            try:
                from . import puckcast
                pr = puckcast.capture(out / "puckcast")
                rows = json.loads((out / "puckcast" / "puckcast_predictions.json").read_text(encoding="utf-8"))
                spec = puckcast_spec(rows, date, pr.get("endpoint", "PuckAPI"))
                if spec["forecasts"]:
                    (out / "puckcast_spec.json").write_text(json.dumps(spec, indent=2), encoding="utf-8")
                    specs.append(out / "puckcast_spec.json")
                base["PuckCast"] = f"{pr.get('status')}: {len(spec['forecasts'])} games for {date}"
            except Exception as exc:
                base["PuckCast"] = f"UNAVAILABLE: {exc}"[:300]
        else:
            base["PuckCast"] = "UNAVAILABLE: PUCKAPI_KEY not set"
        if a.momentum_html:
            try:
                from . import momentum
                spec = out / "momentum_spec.json"
                momentum.main(["--html", str(a.momentum_html), "--date", date, "--output", str(spec)])
                specs.append(spec)
                base["MomentumNHL"] = "PARSED"
            except Exception as exc:
                base["MomentumNHL"] = f"UNAVAILABLE: {exc}"[:300]
        else:   # owner decision 2026-12-28: automated pregame capture; a saved page (--momentum-html) stays the fallback
            try:
                from . import momentum
                cap = momentum.fetch(out / "momentum")
                spec = out / "momentum_spec.json"
                momentum.main(["--html", str(out / "momentum" / "games.html"), "--date", date, "--output", str(spec)])
                specs.append(spec)
                base["MomentumNHL"] = f"PARSED (automated capture {cap['retrieved_utc']}, sha256 {cap['sha256'][:16]})"
            except Exception as exc:
                base["MomentumNHL"] = (f"UNAVAILABLE: automated capture {type(exc).__name__}: {exc}; "
                                       "a saved page can be given with --momentum-html")[:300]
        receipt["steps"]["baselines"] = base
        save()
        # 4. Capture and score
        prev = previous_run(runs_root, run_id)
        if prev:
            os.environ["NHL_PREVIOUS_RUN"] = str(prev)
        accounts = Path(a.accounts_db) if a.accounts_db else data / "accounts" / "accounts.sqlite"
        if accounts.is_file():          # read-only: actual cash columns and Bet Status (build item D)
            os.environ["NHL_ACCOUNTS_DB"] = str(accounts)
        receipt["steps"]["accounts_db"] = str(accounts) if accounts.is_file() else "NOT_FOUND (cash columns show a dash)"
        args = ["--live", "--archive", str(archive), "--schedule", str(sched_dir / "schedule.json"), "--nhl-db",
                str(work_db), "--accounts-db", str(a.actual_db), "--output", str(out / "capture"), "--date", date]
        for s in specs:
            args += ["--external-spec", str(s)]
        status = capture_intake.main(args)
        capture_ok = True
        if status == capture_intake.EXIT_NO_ELIGIBLE:   # every game has started: an explicit, clean receipt
            receipt["steps"]["score"] = {"status": capture_intake.NO_ELIGIBLE, "slate_mode": "PARTIAL"}
            receipt.update(status=capture_intake.NO_ELIGIBLE,
                           detail="every scheduled game has started; earlier runs of this date are unchanged")
            return receipt
        scored = out / "capture" / "scored"
        slate_mode = json.loads((out / "capture" / "capture_receipt.json").read_text(encoding="utf-8")).get("slate_mode")
        receipt["slate_mode"] = slate_mode
        receipt["steps"]["score"] = {"status": status, "slate_mode": slate_mode, "previous_run": str(prev) if prev else None,
                                     "paste_receipt": json.loads((scored / "paste_run_receipt.json").read_text())["status"]}
        save()
        # 5. Record
        evidence = json.loads((out / "capture" / "capture_evidence.json").read_text(encoding="utf-8"))
        native = scored / "native" / "run" / "scored"
        forecasts = native / ("individual_scored.csv" if (native / "individual_scored.csv").is_file() else "all_scored.csv")
        src = f"Claude morning NHL {run_id}; Bovada capture {evidence.get('run_id')}; as of {evidence['as_of_utc']}"
        try:
            receipt["steps"]["paper_archive"] = v11(engine, "sync_state.py", "--db", str(work_db), "archive", "--date",
                                                    date, "--forecasts", str(forecasts), "--source", src, "--evidence",
                                                    "PREGAME_RESEARCH", "--observed-utc", evidence["as_of_utc"],
                                                    "--receipts", str(out / "paper_receipts"))
        except RuntimeError as exc:  # e.g. a refresh of a date already enrolled: kept as the first snapshot
            receipt["steps"]["paper_archive"] = f"NOT_ARCHIVED: {exc}"[:400]
        try:   # seal the scored ledger for the ticket linker (gambling.accounts.nhl_rows)
            from gambling.accounts import nhl_rows
            daily_receipt = json.loads((scored / "native" / "daily_receipt.json").read_text(encoding="utf-8"))
            seal = nhl_rows.write_receipt(scored, quote_as_of_utc=evidence["as_of_utc"],
                                          score_as_of_utc=daily_receipt.get("started_utc"), run_id=run_id)
            receipt["steps"]["link_receipt"] = "WRITTEN" if seal else "NOT_WRITTEN (no betsheet_v1.csv or already sealed)"
        except Exception as exc:
            receipt["steps"]["link_receipt"] = f"FAILED: {exc}"[:300]
        if not a.no_record:
            receipt["steps"]["checkpoint"] = v11_state.register(store, work_db, ACTOR, parent)["sha256"]
            pin = nhl_runs.pin_run(store, scored, date, f"Claude morning NHL {run_id}")
            receipt["steps"]["pin"] = {k: pin[k] for k in ("run_id", "new_pins", "excluded")}
        receipt["steps"]["current_copy"] = (current_copy.publish_quietly(data / "daily", "NHL", scored) or {}).get("files")
        from gambling.accounts.freshness import record_run   # receipt outside the sealed run; never fatal
        receipt["steps"]["cash_receipt"] = record_run(
            "NHL", slate_date=date, run_id=run_id, accounts_db=accounts if accounts.is_file() else None,
            data_dir=data, run_dir=scored).get("freshness_status")
        from gambling.ops import health   # verify the published files; refresh the health summary; never raises
        receipt["steps"]["publication_check"] = (health.write(data, verify_sport="NHL").get("publication") or {}).get("status")
        receipt["status"] = "COMPLETE" if status == 0 else "COMPLETE_DELIVERY_RETRYABLE"
        return receipt
    except Exception as exc:
        receipt.update(status="FAILED", error=f"{type(exc).__name__}: {exc}"[:600])
        if capture_ok is None and (out / "capture" / "capture_receipt.json").is_file():
            capture_ok = False
        return receipt
    finally:
        save()
        store.con.close()
        if capture_ok is not None:
            try:
                capture_status.record(data / "daily", "NHL", ok=capture_ok, step="capture",
                                      exit_code=0 if capture_ok else 2, mode=os.environ.get("GAMBLING_RUN_MODE", "unknown"))
            except Exception:
                pass
        shutil.rmtree(out / "engine", ignore_errors=True)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="python -m gambling nhl morning", description=__doc__.split("\n")[0])
    ap.add_argument("--db", default="data/gambling.sqlite")
    ap.add_argument("--data-dir", default="data")
    ap.add_argument("--archive", type=Path, default=DEFAULT_ARCHIVE)
    ap.add_argument("--actual-db", type=Path, default=DEFAULT_ACTUAL, help="V11 archived actual ledger (research)")
    ap.add_argument("--accounts-db", help="accounts SQLite for actual cash and Bet Status (read-only; default "
                    "data/accounts/accounts.sqlite when present)")
    ap.add_argument("--date", help="Central date to score (default today)")
    ap.add_argument("--momentum-html", type=Path, help="saved rendered MomentumNHL page for today")
    ap.add_argument("--no-record", action="store_true", help="write the run folder only; no checkpoint or pins")
    a = ap.parse_args(argv)
    r = run(a)
    print(json.dumps({k: r[k] for k in ("run_id", "date", "status")} | ({"error": r["error"]} if "error" in r else {})))
    return 0 if r["status"].startswith("COMPLETE") or r["status"] in ("NO_GAMES", "NO_ELIGIBLE_PREGAME_GAMES") else 1


if __name__ == "__main__":
    sys.exit(main())
