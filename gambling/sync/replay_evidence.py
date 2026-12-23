"""Reconstruct a pinned run from an outbox snapshot and replay it: hash evidence for independent verification.

Exchange acceptance test 5 (docs/model-data/exchange.md): ChatGPT/Codex and Claude, starting from the same outbox
snapshot, must produce the same output hashes. This module is the procedure both sides run. It never writes the
snapshot: the database is copied into a private work folder first, and every step reads that copy.

Steps
1. ``verify_outbox`` on the snapshot folder must pass (file hashes, integrity, every source re-reads, catalog).
2. The run's pins (``md_run_inputs``: stage path, role, SHA-256, dataset version) are listed from the copy and each
   materialized file is re-hashed against its pin.
3. GOLDEN_FIXTURE runs: the golden fixture is rebuilt from the materialized files and the unchanged archived scorer
   runs on it (``tests.golden.replay`` runners), compared with the materialized expected output under the fixture's
   own rule. Every produced file is hashed; CSVs also get a *normalized* hash with the fixture's run-time columns
   removed (for NBA_R4_20261112: ``Frozen_UTC``), because those columns hold the replay's own wall-clock time.
   Pinned LIVE runs (``NBA_LIVE_*``, ``NFL_LIVE_MO_*``) are reproduced with their existing provers.

Nothing here refits, re-tiers, promotes or changes authorization. Matching hashes between assistants are evidence for
the cross-assistant acceptance test; this module never declares that parity itself.

    python -m gambling sync replay <outbox snapshot folder> --list
    python -m gambling sync replay <outbox snapshot folder> --run NBA_R4_20261112 --out <work folder>
"""
from __future__ import annotations

import csv
import hashlib
import io
import json
import platform
import shutil
import sqlite3
import sys
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

TOOL = "gambling.sync.replay_evidence/1"
# run-time timestamp columns excluded from the normalized hash, per golden fixture (same as tests.golden.replay)
RUNTIME_COLUMNS = {"NBA_R4_20261112": ("Frozen_UTC",)}
NORMALIZATION = ("CSV parsed with the csv module; listed run-time columns removed; rows written back unchanged in "
                 "order with csv.writer(lineterminator='\\n'); SHA-256 of the UTF-8 bytes")


class ReplayError(RuntimeError):
    pass


def _sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def normalized_csv_sha256(data: bytes, drop: tuple[str, ...]) -> str:
    rows = list(csv.reader(io.StringIO(data.decode("utf-8"), newline="")))
    if not rows:
        return _sha(b"")
    keep = [i for i, c in enumerate(rows[0]) if c not in drop]
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    for r in rows:
        w.writerow([r[i] for i in keep])
    return _sha(buf.getvalue().encode("utf-8"))


def _copy(snapshot_dir: Path, work: Path) -> Path:
    db = work / "db" / "gambling.sqlite"
    db.parent.mkdir(parents=True, exist_ok=False)
    shutil.copyfile(snapshot_dir / "gambling.sqlite", db)
    return db


def list_runs(snapshot_dir: Path) -> list[dict]:
    """Pinned runs in a snapshot (read-only)."""
    path = Path(snapshot_dir) / "gambling.sqlite"
    with closing(sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)) as con:
        rows = con.execute("SELECT r.run_id, r.run_kind, r.sport, COUNT(i.stage_path) FROM md_model_runs r "
                           "LEFT JOIN md_run_inputs i ON i.run_id = r.run_id GROUP BY r.run_id ORDER BY r.run_id"
                           ).fetchall()
    return [{"run_id": a, "run_kind": b, "sport": c, "pins": n} for a, b, c, n in rows]


def _files(root: Path) -> dict[str, str]:
    return {p.relative_to(root).as_posix(): _sha(p.read_bytes()) for p in sorted(root.rglob("*")) if p.is_file()}


def _git_sha(repo: Path) -> Optional[str]:
    import subprocess
    done = subprocess.run(["git", "rev-parse", "HEAD"], cwd=repo, capture_output=True, text=True)
    return done.stdout.strip() if done.returncode == 0 else None


def _environment() -> dict:
    env = {"python": platform.python_version(), "platform": platform.platform()}
    for mod in ("numpy", "pandas", "scipy", "sklearn", "joblib"):
        try:
            env[mod] = __import__(mod).__version__
        except ImportError:
            env[mod] = None
    return env


def _golden(store, run_id: str, work: Path) -> dict:
    from gambling.config import PACKAGE_ROOT
    sys.path.insert(0, str(PACKAGE_ROOT))
    from tests.golden.replay import RUNNERS, Ctx, Skip, load_manifest, verify_hashes

    if run_id not in RUNNERS:
        raise ReplayError(f"{run_id}: no golden runner")
    mat = work / "materialized"
    store.materialize_run(run_id, mat)
    ctx = Ctx(fixtures_dir=mat / "fixtures", frozen_zip=mat / "archive" / "GAMBLING_ROLLING_AUTHORITATIVE_QUOTES_AND_SCORES.zip")
    manifest = load_manifest(run_id, ctx.fixtures_dir)
    problems = verify_hashes(manifest, None, ctx)
    if problems:
        return {"status": "FAILED", "reason": "; ".join(problems)}
    run_dir = work / "run"
    run_dir.mkdir()
    try:
        outputs = RUNNERS[run_id](manifest, run_dir, None, ctx)
    except Skip as why:
        return {"status": "SKIPPED", "reason": str(why)}
    drop = RUNTIME_COLUMNS.get(run_id, ())
    produced = {}
    for rel, digest in _files(run_dir).items():
        entry = {"sha256": digest}
        if rel.endswith(".csv"):
            entry["normalized_sha256"] = normalized_csv_sha256((run_dir / rel).read_bytes(), drop)
        produced[rel] = entry
    expected = {}
    for e in manifest.get("expected", []):
        data = (ctx.fixtures_dir / run_id / e["path"]).read_bytes()
        expected[e["path"]] = {"sha256": _sha(data)} | (
            {"normalized_sha256": normalized_csv_sha256(data, drop)} if e["path"].endswith(".csv") else {})
    status = "PASSED" if all(o["status"] == "IDENTICAL" for o in outputs) else "FAILED"
    return {"status": status, "comparisons": outputs, "comparison_rule": manifest.get("comparison_rule"),
            "runtime_columns_excluded": list(drop), "normalization": NORMALIZATION,
            "scorer_files": manifest.get("scorer_files", []), "expected_outputs": expected,
            "produced_files": produced}


def replay_from_snapshot(snapshot_dir: Path, run_id: str, work: Path) -> dict:
    """Evidence JSON for one pinned run, replayed from a private copy of an outbox snapshot."""
    from gambling.config import PACKAGE_ROOT
    from gambling.modeldata.store import open_store
    from gambling.sync.exchange import verify_outbox

    snapshot_dir, work = Path(snapshot_dir), Path(work)
    check = verify_outbox(snapshot_dir)
    if not check["ok"]:
        raise ReplayError(f"outbox snapshot does not verify: {check['problems']}")
    om = json.loads((snapshot_dir / "OUTBOX_MANIFEST.json").read_text(encoding="utf-8"))
    work.mkdir(parents=True, exist_ok=True)
    db = _copy(snapshot_dir, work)
    store = open_store(db, migrate=False)
    try:
        run = store.fetchone("SELECT run_id, run_kind, sport, environment_json, scorer_json FROM md_model_runs "
                             "WHERE run_id = ?", (run_id,))
        if not run:
            raise ReplayError(f"{run_id} is not a pinned run in this snapshot")
        try:
            releases = [r[0] for r in store.fetchall("SELECT release_id FROM md_run_releases WHERE run_id = ? "
                                                     "ORDER BY release_id", (run_id,))]
        except sqlite3.Error:
            releases = []
        pins = []
        for stage_path, role, digest, version_id in store.run_inputs(run_id):
            data = store.read_source(digest)
            if _sha(data) != digest:
                raise ReplayError(f"{stage_path}: stored bytes do not match pin {digest}")
            pins.append({"stage_path": stage_path, "role": role, "sha256": digest, "version_id": version_id,
                         "bytes": len(data)})
        if run[1] == "GOLDEN_FIXTURE":
            result = _golden(store, run_id, work)
        elif run_id.startswith("NBA_LIVE_"):
            from gambling.modeldata.nba_runs import prove_run
            result = prove_run(store, run_id, record=False)
            result["status"] = "PASSED" if result.get("result") == "REPRODUCED" else "FAILED"
        elif run_id.startswith("NFL_LIVE_MO_"):
            from gambling.modeldata.nfl_exchange import prove_model_only_run
            result = prove_model_only_run(store, run_id)
            result["status"] = "PASSED" if result.get("result") == "REPRODUCED_FROM_STORE" else "FAILED"
        else:
            raise ReplayError(f"{run_id}: no replay procedure for run kind {run[1]}")
    finally:
        store.con.close()
    evidence = {
        "tool": TOOL, "executed_utc": datetime.now(timezone.utc).isoformat(), "code_git_sha": _git_sha(PACKAGE_ROOT),
        "environment": _environment(),
        "snapshot": {"folder": snapshot_dir.name, "sha256": om["snapshot"]["sha256"],
                     "catalog_sha256": om["catalog"]["sha256"], "migrations": om["snapshot"].get("migrations"),
                     "verify_outbox_ok": True, "privacy_warnings": check["privacy_warnings"]},
        "run": {"run_id": run[0], "run_kind": run[1], "sport": run[2], "release_ids": releases,
                "environment_recorded": json.loads(run[3]) if run[3] else None},
        "pinned_inputs": pins, "replay": result,
        "authority_changes": "none", "model_promotion": False,
        "parity_claim": "none: cross-assistant parity is declared only after the other assistant's independent run",
    }
    (work / "REPLAY_EVIDENCE.json").write_text(json.dumps(evidence, indent=2, default=str) + "\n", encoding="utf-8")
    return evidence
