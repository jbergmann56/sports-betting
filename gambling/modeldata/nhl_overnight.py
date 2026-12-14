"""NHL data gate overnight rehearsal: everything on a private copy, nothing written to the live database.

Run by ``scripts\\nhl_overnight.bat`` (Windows Task Scheduler, registered by ``scripts\\register_nhl_overnight_task.ps1``)
or by hand::

    python -m gambling.modeldata.nhl_overnight --db data\\gambling.sqlite --runs-root "<ChatGPT outputs folder>"

Steps, all on ``data\\logs\\nhl_overnight\\<utc>\\rehearsal.sqlite`` (a SQLite backup-API copy of the live file):

1. find archived NHL V11 run folders under ``--runs-root`` (a folder holding ``native/daily_receipt.json``; the slate
   date comes from that receipt), dry-run each with the account guard, pin it, then ``verify`` it from the copy alone;
2. run the read-only NHL data gate on the copy;
3. run ``sync reconcile`` against the copy;
4. write ``report.json`` and ``report.md`` with the exact morning commands to apply the same pins to the live file.

The live database is opened only by the SQLite backup API to make the copy. It never pins to live, never changes a
role, tier or authority, and never reads account content (the run-pin guard leaves account files out by name, CSV
header, SQLite tables, workbook type and JSON keys). Exit code 0 means every step passed; 1 means look at the report.
"""
from __future__ import annotations

import argparse
import json
import sqlite3
import sys
import traceback
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from . import nhl_runs
from .store import open_store


def utc_stamp() -> str:
    return datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")


def copy_database(live: Path, dest: Path) -> None:
    """Consistent copy through the SQLite backup API. The live file is opened read-only."""
    if not live.is_file():
        raise FileNotFoundError(live)
    dest.parent.mkdir(parents=True, exist_ok=True)
    src = sqlite3.connect(f"file:{live}?mode=ro", uri=True)
    dst = sqlite3.connect(dest)
    try:
        src.backup(dst)
    finally:
        dst.close()
        src.close()


def discover_runs(root: Path) -> list[tuple[Path, str]]:
    """``[(run folder, slate date)]`` for every folder that holds ``native/daily_receipt.json``."""
    found = []
    for receipt in sorted(Path(root).rglob("native/daily_receipt.json")):
        try:
            date = json.loads(receipt.read_text(encoding="utf-8")).get("date")
        except (OSError, ValueError):
            date = None
        if date:
            found.append((receipt.parent.parent, str(date)[:10]))
    return found


def rehearse(live: Path, repo: Path, runs_root: Optional[Path], out_dir: Path) -> dict:
    out_dir.mkdir(parents=True, exist_ok=True)
    copy = out_dir / "rehearsal.sqlite"
    report: dict = {"kind": "nhl_overnight_rehearsal_v1", "started_utc": datetime.now(timezone.utc).isoformat(),
                    "live_db": str(live), "copy": str(copy), "live_written": False, "steps": {}}
    copy_database(live, copy)
    report["steps"]["copy"] = {"status": "PASS", "bytes": copy.stat().st_size}

    runs = []
    if runs_root:
        store = open_store(copy, migrate=False)
        try:
            for folder, date in discover_runs(runs_root):
                entry = {"folder": str(folder), "date": date}
                try:
                    dry = nhl_runs.dry_run(folder, date)
                    entry["excluded"] = dry["excluded"]
                    entry["pinned_files"] = len(dry["pinned"])
                    res = nhl_runs.pin_run(store, folder, date, label="overnight rehearsal")
                    ver = nhl_runs.verify_run(store, res["run_id"])
                    entry.update(run_id=res["run_id"], new_pins=res["new_pins"], existing_pins=res["existing_pins"],
                                 verify=ver["result"], status="PASS" if ver["result"] == "MATCH" else "FAIL")
                except Exception as exc:  # report and continue with the next folder
                    entry.update(status="FAIL", error=f"{type(exc).__name__}: {exc}")
                runs.append(entry)
        finally:
            store.con.close()
        report["steps"]["pin_runs"] = {"status": "PASS" if runs and all(r["status"] == "PASS" for r in runs)
                                       else ("NONE_FOUND" if not runs else "FAIL"), "runs": runs}
    else:
        report["steps"]["pin_runs"] = {"status": "SKIPPED", "reason": "no --runs-root"}

    try:
        from .gate import run_gate
        gate = run_gate(copy, "NHL", None)
        report["steps"]["gate"] = {"status": gate["status"], "report": gate}
        if gate["status"] == "NOT_STARTED":
            report["steps"]["gate"]["reason"] = ("no NHL datasets registered yet (NHL results are a separate open step); "
                                                 "run pins and authority checks are in the report")
    except Exception as exc:
        report["steps"]["gate"] = {"status": "FAIL", "error": f"{type(exc).__name__}: {exc}"}

    try:
        from gambling.sync import reconcile
        rec = reconcile(repo, copy)
        report["steps"]["reconcile"] = {"status": "PASS" if not rec["issues"] else "ISSUES", "issues": rec["issues"]}
    except Exception as exc:
        report["steps"]["reconcile"] = {"status": "FAIL", "error": f"{type(exc).__name__}: {exc}"}

    ok_states = {"PASS", "PASS_WITHOUT_RUN_PINS", "SKIPPED", "NOT_STARTED"}
    report["ok"] = all(s["status"] in ok_states for s in report["steps"].values())
    report["morning_apply"] = [
        "python -m gambling db backup --dest <backup folder>   (or copy data\\gambling.sqlite to data\\backups\\<utc>_pre_nhl_run_pins)",
        *[f'python -m gambling.modeldata.nhl_runs --db data\\gambling.sqlite pin "{r["folder"]}" --date {r["date"]} '
          f'--label "approved morning apply"' for r in runs if r["status"] == "PASS"],
        "python -m gambling.modeldata.nhl_runs --db data\\gambling.sqlite verify",
        "python -m gambling.modeldata --db data\\gambling.sqlite gate --sport NHL --out data\\reports",
        "python -m gambling sync reconcile",
    ]
    report["finished_utc"] = datetime.now(timezone.utc).isoformat()
    return report


def to_markdown(r: dict) -> str:
    lines = [f"# NHL overnight rehearsal ({r['started_utc'][:19]}Z)", "",
             f"Overall: **{'PASS' if r['ok'] else 'NEEDS REVIEW'}**. Live database written: **no**. Copy: `{r['copy']}`.", ""]
    for name, s in r["steps"].items():
        lines.append(f"- **{name}**: {s['status']}" + (f" ({s.get('error') or s.get('reason')})"
                                                      if s.get("error") or s.get("reason") else ""))
    for run in r["steps"].get("pin_runs", {}).get("runs", []):
        lines.append(f"  - {run['date']} `{run['folder']}`: {run['status']}"
                     + (f", {run.get('pinned_files')} files, {len(run.get('excluded', []))} account files left out, "
                        f"verify {run.get('verify')}" if run["status"] == "PASS" else f" ({run.get('error')})"))
    for issue in r["steps"].get("reconcile", {}).get("issues", []):
        lines.append(f"  - reconcile issue: {issue}")
    lines += ["", "## To apply to the live database (only after review, morning, before or after the 7 AM run)", ""]
    lines += [f"    {c}" for c in r["morning_apply"]]
    return "\n".join(lines) + "\n"


def main(argv: Optional[list[str]] = None) -> int:
    ap = argparse.ArgumentParser(prog="python -m gambling.modeldata.nhl_overnight", description=__doc__.split("\n")[0])
    ap.add_argument("--db", default="data/gambling.sqlite", help="live database (read only, copied)")
    ap.add_argument("--repo", default=".")
    ap.add_argument("--runs-root", help="folder to search for archived NHL V11 run folders")
    ap.add_argument("--out", default="data/logs/nhl_overnight", help="parent folder for <utc>/report.* and the copy")
    a = ap.parse_args(argv)
    out_dir = Path(a.out) / utc_stamp()
    try:
        report = rehearse(Path(a.db), Path(a.repo), Path(a.runs_root) if a.runs_root else None, out_dir)
    except Exception as exc:
        out_dir.mkdir(parents=True, exist_ok=True)
        (out_dir / "report.md").write_text(f"# NHL overnight rehearsal FAILED\n\n```\n{traceback.format_exc()}```\n",
                                           encoding="utf-8")
        print(f"FAILED: {exc}")
        return 1
    (out_dir / "report.json").write_text(json.dumps(report, indent=2, default=str) + "\n", encoding="utf-8")
    md = to_markdown(report)
    (out_dir / "report.md").write_text(md, encoding="utf-8")
    print(md)
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
