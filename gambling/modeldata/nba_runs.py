"""NBA data gate: pin each sealed daily run's exact inputs and outputs, and prove a run from the pins alone.

Counterpart of the NFL F9 daily-run pin (``nfl_authority.pin_daily_run``). A sealed NBA run folder
(``run_archive.json`` lists every file with its SHA-256) is registered as one LIVE run in ``md_model_runs`` against the
releases it used, and every file is pinned in ``md_run_inputs``: the history, scorer quotes, pasted board, per-game
feature snapshots and sheet context as ``INPUT``, the forecasts and sheets as ``EXPECTED_OUTPUT``, the manifest and the
seal as ``MANIFEST``.

``prove_run`` materializes a run from the store alone into a scratch folder and reproduces it with the frozen scorers
(``reproduce_nba_run``): forecasts and model inputs must match what the run recorded. The store is only read; the
result is appended to ``md_run_results``.

Never changes a release role, tier or authority. A run that is not sealed INTACT is refused (backfill and verify it
first); an already pinned run is left untouched (idempotent); conflicting bytes for a pinned path are an error.
Always run against a copy of ``gambling.sqlite`` first (see the single-writer steps in the migration plan).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import tempfile
from pathlib import Path
from typing import Optional

from .store import ModelDataError, open_store

ACTOR = "nba-data-gate"
SEAL = "run_archive.json"


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def run_key(manifest: dict) -> str:
    return f"NBA_LIVE_{manifest['run_id']}_{manifest['slate_date']}"


def role_for(path: str) -> str:
    if path in ("manifest.json", SEAL):
        return "MANIFEST"
    if path.startswith("inputs/") or path.startswith(("features_", "model_inputs_")):
        return "INPUT"
    return "EXPECTED_OUTPUT"


def releases_for(run_dir: Path, manifest: dict) -> list[str]:
    rel = manifest.get("releases") or {}
    out = [r for r in (rel.get("champion"), rel.get("challenger")) if r]
    if not out:
        raise ModelDataError(f"{run_dir}: the manifest records no champion/challenger release")
    if (run_dir / "fullmarket.csv").is_file():
        from gambling.models.nba import fullmarket as fm
        out.append(fm.V3_RELEASE_ID)
    return list(dict.fromkeys(out))


def pin_daily_run(store, run_dir: Path) -> dict:
    """Pin one sealed NBA run folder. Returns ``{run_id, new_pins, existing_pins, files}``."""
    from gambling.pipeline import run_archive
    run_dir = Path(run_dir)
    manifest = json.loads((run_dir / "manifest.json").read_text(encoding="utf-8"))
    if not str(manifest.get("pipeline", "")).startswith("gambling.pipeline.nba/"):
        raise ModelDataError(f"{run_dir} is not a daily NBA run")
    seal = run_archive.verify(run_dir)
    if seal["status"] != "INTACT":
        raise ModelDataError(f"{run_dir}: archive seal is {seal['status']}; backfill or investigate before pinning")
    index = json.loads((run_dir / SEAL).read_text(encoding="utf-8"))
    paths = [f["path"] for f in index["files"]] + [SEAL]
    rid = run_key(manifest)
    new = existing = 0
    with store.tx():
        for p in paths:
            data = (run_dir / p).read_bytes()
            if not store.fetchone("SELECT sha256 FROM md_source_files WHERE sha256=?", (digest(data),)):
                store.register_source(data, p, "MODEL_INTERNAL", f"NBA live run {rid}: {p}", ACTOR)
        scorer = {"pipeline": manifest["pipeline"], "code_commit": manifest.get("code_commit"),
                  "source_kind": (manifest.get("inputs") or {}).get("board", {}).get("source_kind"),
                  "production_authority": False}
        cutoff = ((manifest.get("inputs") or {}).get("capture_quotes_csv") or {}).get("quote_as_of_utc_max")
        store.register_run(rid, "LIVE", releases_for(run_dir, manifest), manifest.get("environment") or {}, scorer,
                           sport="NBA", input_cutoff_utc=cutoff, notes="Live NBA run pinned from its sealed folder")
        previous = {p: (role, sha) for p, role, sha, _ in store.run_inputs(rid)}
        for p in paths:
            sha, role = digest((run_dir / p).read_bytes()), role_for(p)
            if p in previous:
                if previous[p] != (role, sha):
                    raise ModelDataError(f"Conflicting pin: {rid}/{p}")
                existing += 1
            else:
                store.pin_input(rid, p, role, sha)
                new += 1
    return {"run_id": rid, "new_pins": new, "existing_pins": existing, "files": len(paths)}


def _is_slate_run(manifest_path: Path) -> bool:
    try:
        return str(json.loads(manifest_path.read_text(encoding="utf-8")).get("pipeline", "")).startswith("gambling.pipeline.nba/")
    except (OSError, ValueError):
        return False


def pin_all(store, daily_nba: Path) -> list[dict]:
    """Pin every sealed per-slate NBA run folder under ``data/daily/NBA`` (``<slate>/<run id>`` and
    ``runs/<date>/<run id>/slates/<date>``). The combined multi-date folder is not itself a scoring run. One bad folder
    is reported and does not stop the others."""
    out = []
    for manifest in sorted(Path(daily_nba).rglob("manifest.json")):
        if not _is_slate_run(manifest):
            continue
        run_dir = manifest.parent
        try:
            out.append({"run_dir": str(run_dir), "status": "PINNED", **pin_daily_run(store, run_dir)})
        except Exception as exc:  # noqa: BLE001 - reported per folder
            out.append({"run_dir": str(run_dir), "status": "SKIPPED", "reason": f"{type(exc).__name__}: {exc}"[:300]})
    return out


def prove_run(store, run_id: str, *, record: bool = True) -> dict:
    """Reproduce a pinned run from the store alone. ``result`` is REPRODUCED only when forecasts and model inputs
    match what the run recorded; the reproduction report is appended to ``md_run_results``."""
    from gambling.pipeline.nba import reproduce_nba_run
    if not store.run_inputs(run_id):
        raise ModelDataError(f"{run_id} has no pinned inputs")
    with tempfile.TemporaryDirectory() as d:
        work = Path(d) / "run"
        store.materialize_run(run_id, work)
        report = reproduce_nba_run(work)
    report["source"] = "database pins (md_run_inputs)"
    report["run_id"] = run_id
    report.pop("run_dir", None)
    if record:
        store.record_result(run_id, "DATABASE_PINS", str(report.get("result", "UNKNOWN")), report)
    return report


def pinned_runs(store) -> list[str]:
    return [r[0] for r in store.fetchall("SELECT run_id FROM md_model_runs WHERE run_id LIKE 'NBA_LIVE_%' ORDER BY run_id")]


def main(argv: Optional[list[str]] = None) -> int:
    ap = argparse.ArgumentParser(prog="python -m gambling.modeldata.nba_runs", description=__doc__.split("\n")[0])
    ap.add_argument("--db", required=True, help="SQLite file (use a copy until the single-writer steps are done)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    pn = sub.add_parser("pin", help="pin sealed NBA run folders (a run folder, or data/daily/NBA for all)")
    pn.add_argument("path")
    pv = sub.add_parser("prove", help="reproduce pinned runs from the database alone")
    pv.add_argument("run_ids", nargs="*", help="default: every pinned NBA live run")
    a = ap.parse_args(argv)
    store = open_store(Path(a.db), migrate=False)
    try:
        if a.cmd == "pin":
            p = Path(a.path)
            res = [pin_daily_run(store, p)] if _is_slate_run(p / "manifest.json") else pin_all(store, p)
            print(json.dumps(res, indent=2))
            return 1 if any(r.get("status") == "SKIPPED" for r in res) else 0
        ids = a.run_ids or pinned_runs(store)
        reports = {i: prove_run(store, i) for i in ids}
        print(json.dumps({i: {"result": r.get("result"), "archive": r.get("archive")} for i, r in reports.items()}, indent=2))
        return 0 if ids and all(r.get("result") == "REPRODUCED" for r in reports.values()) else 1
    finally:
        store.con.close()


if __name__ == "__main__":
    sys.exit(main())
