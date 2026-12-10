"""Rolling archive of everything a bet-sheet run used (user decision 2026-12-09).

Each NBA run folder (``data/daily/NBA/<slate>/<run id>/``) is a self-contained, sealed record (NFL week runs use the
same seal and context; their model files are in :mod:`gambling.pipeline.nfl_archive`):

* model inputs: ``inputs/`` (history, scorer quotes, capture copy, pasted board) and ``features_r4.csv`` /
  ``features_r3.csv`` (the frozen cores' per-game inputs);
* everything outside the model/tier calculation, in ``inputs/context/``:
  - ``accounts.json`` + ``accounts_tickets.csv``: the accounts import (run id, coverage, exposure, attributable cash
    by market/segment) and the NBA tickets behind Actual Cash P&L, Bet Status and exposure;
  - ``lookback.json`` + ``lookback_tickets.csv``: the look-back (retrospective) cash report the run read;
  - ``registry_roles.json``: each release's role and authority as applied at quote time;
  - ``previous_positive_ev.csv``: the previous run's signals that Signal Status compared against;
* ``run_archive.json``: path, size and SHA-256 of every file (written last), so later changes are detectable.

``backfill_run`` adds what can be recovered for runs made before this existed, from sources still on disk, and says
so in ``backfill.json``; it never rewrites a file the run wrote.
"""
from __future__ import annotations

import csv
import hashlib
import json
import shutil
import sqlite3
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

ARCHIVE_INDEX = "run_archive.json"
CONTEXT = Path("inputs") / "context"


def _sha(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def _jsonable(obj):
    if isinstance(obj, dict):
        return {(k if isinstance(k, str) else "|".join(map(str, k)) if isinstance(k, tuple) else str(k)): _jsonable(v)
                for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_jsonable(v) for v in obj]
    return obj if isinstance(obj, (str, int, float, bool)) or obj is None else str(obj)


def _write_json(path: Path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(json.dumps(_jsonable(obj), indent=2, sort_keys=True).encode("utf-8"))


def _write_rows(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fields: list[str] = []
    for r in rows:
        fields += [k for k in r if k not in fields]
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields or ["empty"], lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def _read_rows(path: Path) -> list[dict]:
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def compare_rows(stored, fresh: list[dict], ignore: tuple = ()) -> str:
    """Stored rows (a CSV path or rows) against fresh ones: IDENTICAL, WITHIN_1E-9, NOT_STORED or DIFFERENT (why)."""
    if isinstance(stored, Path):
        if not stored.is_file():
            return "NOT_STORED"
        stored = _read_rows(stored)
    old, new = ([{k: str(v) for k, v in r.items() if k not in ignore} for r in rows] for rows in (stored, fresh))
    if old == new:
        return "IDENTICAL"
    if len(old) != len(new) or any(a.keys() != b.keys() for a, b in zip(old, new)):
        return "DIFFERENT (rows or columns)"
    bad = []
    for a, b in zip(old, new):
        for k in a:
            if a[k] == b[k]:
                continue
            try:      # numpy/scipy builds other than the run's differ in the last digits (~1e-17)
                if abs(float(a[k]) - float(b[k])) <= 1e-9:
                    continue
            except ValueError:
                pass
            bad.append(k)
    return "WITHIN_1E-9" if not bad else f"DIFFERENT ({len(bad)} values, e.g. {bad[0]})"


def registry_roles(rows: list[dict]) -> dict:
    """Release -> role/authority as stamped on the sheet rows (the registry state at quote time)."""
    out: dict = {}
    for r in rows:
        rel = r.get("model_release_id") or r.get("release_id")
        if not rel:
            continue
        key = (r.get("release_role"), str(r.get("release_scoring_authority")), str(r.get("release_wager_authorized")))
        seen = out.setdefault(rel, {"applied": []})
        entry = dict(role=key[0], scoring_authority=key[1], wager_authorized=key[2])
        if entry not in seen["applied"]:
            seen["applied"].append(entry)
    return out


def write_context(run_dir: Path, *, rows: list[dict], actual: Optional[dict], retro: Optional[dict],
                  previous_run_dir: Optional[Path]) -> dict:
    """Write ``inputs/context/``; return {file: sha256}."""
    ctx = Path(run_dir) / CONTEXT
    ctx.mkdir(parents=True, exist_ok=True)
    written = {}
    if actual is not None:
        _write_json(ctx / "accounts.json", {k: v for k, v in actual.items() if k != "tickets"})
        _write_rows(ctx / "accounts_tickets.csv", list(actual.get("tickets") or []))
    else:
        _write_json(ctx / "accounts.json", {"status": "ACCOUNTS_DB_NOT_SUPPLIED"})
    if retro is not None:
        _write_json(ctx / "lookback.json", {k: v for k, v in retro.items() if k != "tickets"})
        _write_rows(ctx / "lookback_tickets.csv", list(retro.get("tickets") or []))
    else:
        _write_json(ctx / "lookback.json", {"status": "NO_LOOKBACK_REPORT"})
    _write_json(ctx / "registry_roles.json", registry_roles(rows))
    prev = Path(previous_run_dir) / "betsheet_v1_positive_ev.csv" if previous_run_dir else None
    if prev is not None and prev.is_file():
        shutil.copyfile(prev, ctx / "previous_positive_ev.csv")
        _write_json(ctx / "previous_run.json", {"run_dir": str(previous_run_dir),
                                                 "positive_ev_sha256": _sha(prev)})
    else:
        _write_json(ctx / "previous_run.json", {"status": "NO_PREVIOUS_V1_SHEET",
                                                 "run_dir": str(previous_run_dir) if previous_run_dir else None})
    for p in sorted(ctx.iterdir()):
        written[str(p.relative_to(run_dir)).replace("\\", "/")] = _sha(p)
    return written


def seal(run_dir: Path, now: Optional[datetime] = None) -> str:
    """Write ``run_archive.json`` (every file's path, bytes, SHA-256); return its SHA-256."""
    run_dir = Path(run_dir)
    files = []
    for p in sorted(run_dir.rglob("*")):
        if p.is_file() and p.name != ARCHIVE_INDEX:
            files.append(dict(path=str(p.relative_to(run_dir)).replace("\\", "/"), bytes=p.stat().st_size,
                              sha256=_sha(p)))
    index = dict(sealed_utc=(now or datetime.now(timezone.utc)).isoformat(), files=files)
    (run_dir / ARCHIVE_INDEX).write_bytes(json.dumps(index, indent=2).encode("utf-8"))
    return _sha(run_dir / ARCHIVE_INDEX)


def verify(run_dir: Path) -> dict:
    """INTACT / MODIFIED / UNSEALED, with the files that changed, went missing or were added."""
    run_dir = Path(run_dir)
    idx = run_dir / ARCHIVE_INDEX
    if not idx.is_file():
        return {"status": "UNSEALED"}
    index = json.loads(idx.read_text(encoding="utf-8"))
    known = {f["path"]: f for f in index["files"]}
    changed = [p for p, f in known.items() if not (run_dir / p).is_file() or _sha(run_dir / p) != f["sha256"]]
    added = sorted(str(p.relative_to(run_dir)).replace("\\", "/") for p in run_dir.rglob("*")
                   if p.is_file() and p.name != ARCHIVE_INDEX
                   and str(p.relative_to(run_dir)).replace("\\", "/") not in known)
    return {"status": "INTACT" if not changed and not added else "MODIFIED", "files": len(known),
            "changed_or_missing": changed, "added": added, "sealed_utc": index.get("sealed_utc")}


# ---------------------------------------------------------------- backfill of runs made before the archive existed
def _accounts_tickets(accounts_db: Path, run_id) -> list[dict]:
    from gambling.pipeline.nba_v1 import load_wager_tickets
    with closing(sqlite3.connect(Path(accounts_db).resolve().as_uri() + "?mode=ro", uri=True)) as con:
        present = con.execute("SELECT count(*) FROM c_raw_tickets WHERE run_id=?", (run_id,)).fetchone()[0]
    if not present:
        return []
    return load_wager_tickets(accounts_db, run_id=run_id)


def backfill_run(run_dir: Path, data_dir: Path, now: Optional[datetime] = None) -> dict:
    """Add the archive files a pre-archive NBA run lacks, from sources still on disk. Never overwrites a file."""
    from gambling.pipeline.nba import FEATURE_FILES, write_feature_snapshots
    run_dir, data_dir = Path(run_dir), Path(data_dir)
    if (run_dir / ARCHIVE_INDEX).is_file():
        return {"run_dir": str(run_dir), "status": "ALREADY_SEALED"}
    m = json.loads((run_dir / "manifest.json").read_text(encoding="utf-8"))
    if not m.get("pipeline", "").startswith("gambling.pipeline.nba/"):
        return {"run_dir": str(run_dir), "status": "SKIPPED_NOT_A_DAILY_NBA_RUN"}
    note: dict = {"backfilled_utc": (now or datetime.now(timezone.utc)).isoformat(), "added": {}, "not_recoverable": []}
    hist = sorted((run_dir / "inputs").glob("nba_history_through_*.csv"))
    if not hist:
        note["not_recoverable"].append("model inputs: the run stored no history (it stopped before scoring)")
    elif not all((run_dir / f).is_file() for f in FEATURE_FILES.values()):
        history = run_dir / (m["inputs"]["history"].get("file") or f"inputs/{hist[-1].name}")
        fcs = {}
        for model, name in (("R4", "forecasts.csv"), ("R3", "forecasts_r3.csv")):
            p = run_dir / name
            fcs[model] = _read_rows(p) if p.is_file() else None
        r3_dir = None
        if fcs["R3"]:
            from gambling.models.nba import r3_legacy as r3
            r3_dir = r3.BUNDLED_RELEASE_DIR
        note["added"]["features"] = write_feature_snapshots(run_dir, history, fcs["R4"], fcs["R3"], r3_dir)
    ctx = run_dir / CONTEXT
    if not ctx.exists():
        rows = []
        v1 = run_dir / "betsheet_v1.csv"
        src = v1 if v1.is_file() else run_dir / "betsheet.csv"
        if src.is_file():
            rows = _read_rows(src)
        acc = m.get("accounts")
        actual = None
        if acc and acc.get("run_id") is not None:
            accounts_db = data_dir / "accounts" / "accounts.sqlite"
            tickets = _accounts_tickets(accounts_db, acc["run_id"]) if accounts_db.is_file() else []
            actual = {**acc, "source": "BACKFILL: manifest accounts block + tickets of that accounts run",
                      "tickets": tickets}
        else:
            note["not_recoverable"].append("accounts context: the run did not join the accounts database")
        retro = None
        report = m.get("retro_attribution_report")
        rdir = data_dir / "accounts" / "reports" / report if report else None
        if rdir is not None and (rdir / "segments.json").is_file():
            retro = json.loads((rdir / "segments.json").read_text(encoding="utf-8"))
            retro["report"] = report
            retro["tickets"] = _read_rows(rdir / "tickets.csv")
        elif report:
            note["not_recoverable"].append(f"look-back report {report} no longer on disk")
        prev = None
        if m.get("previous_run"):
            name = Path(str(m["previous_run"]).replace("\\", "/")).name
            cand = run_dir.parent / name
            prev = cand if cand.is_dir() else None
        note["added"]["context"] = write_context(run_dir, rows=rows, actual=actual, retro=retro,
                                                 previous_run_dir=prev)
    _write_json(run_dir / "backfill.json", note)
    return {"run_dir": str(run_dir), "status": "BACKFILLED", "archive_sha256": seal(run_dir, now),
            "not_recoverable": note["not_recoverable"]}


def backfill_all(data_dir: Path, sport: str = "NBA") -> list[dict]:
    if sport == "NFL":
        from gambling.pipeline.nfl_archive import backfill_nfl_run as one
    else:
        one = backfill_run
    out = []
    for run_dir in sorted(Path(data_dir).glob(f"daily/{sport}/*/*")):
        if (run_dir / "manifest.json").is_file():
            try:
                out.append(one(run_dir, data_dir))
            except Exception as exc:     # one bad folder must not stop the others; the failure is reported
                out.append({"run_dir": str(run_dir), "status": "ERROR", "error": f"{type(exc).__name__}: {exc}"[:300]})
    return out


__all__ = ["ARCHIVE_INDEX", "backfill_all", "backfill_run", "compare_rows", "registry_roles", "seal", "verify", "write_context"]
