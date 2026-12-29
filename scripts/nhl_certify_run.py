"""Certification check for one NHL morning run (build item F, docs/sports/nhl.md).

    python -m scripts.nhl_certify_run data/daily/NHL/runs/<date>/<run_id> [--rescore] [--tolerance 1e-12]

Read-only on the run folder. The report goes to ``data/daily/NHL/certification/<run_id>.json``, or to ``--report``.

Checks:
  receipt   ``morning_receipt.json`` status is COMPLETE*, NO_GAMES or NO_ELIGIBLE_PREGAME_GAMES; the report
            carries ``slate_mode`` (FULL, PARTIAL or NONE) so full- and partial-slate runs are counted apart
  native    every V11 output listed in ``native/daily_receipt.json`` still has its recorded SHA-256
  seal      ``link_receipt.json`` is INTACT (``gambling.accounts.nhl_rows``), so the run can link tickets
  master    the standard sheet exists and there is no ``master_sheet_failure.json``
  board     the newest shared board revision (``board/<revision>/``) verifies against its receipt and the run files
  current   when ``NHL_current.json`` points at this run, every ``_current`` file equals its source
  rescore   (``--rescore``) re-runs V11 ``run_daily.py`` on the run's own saved inputs (board, state copy, Grand
            Salami spec, baseline specs) with this interpreter, and compares every native CSV cell by cell.
            Numbers must agree within ``--tolerance``; text must be equal. Run it under the pinned stack (Python
            3.13, numpy 2.3.5, pandas 2.2.3, scipy 1.17.0, scikit-learn 1.8.0, joblib 1.5.3) to certify a Windows
            run made on a different stack.

Exit codes: 0 when every check that ran is PASS, 1 otherwise. Nothing here scores a new slate, writes the database,
or changes a model, release or run folder.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import math
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

PINNED = {"python": "3.13", "numpy": "2.3.5", "pandas": "2.2.3", "scipy": "1.17.0", "scikit-learn": "1.8.0",
          "joblib": "1.5.3"}


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def stack() -> dict:
    out = {"python": ".".join(map(str, sys.version_info[:2]))}
    for name, mod in (("numpy", "numpy"), ("pandas", "pandas"), ("scipy", "scipy"), ("scikit-learn", "sklearn"),
                      ("joblib", "joblib")):
        try:
            out[name] = __import__(mod).__version__
        except Exception:
            out[name] = None
    out["matches_pins"] = all(out.get(k) == v for k, v in PINNED.items())
    return out


def _f(v):
    try:
        x = float(v)
    except (TypeError, ValueError):
        return None
    return x if math.isfinite(x) else None


def read_csv(path: Path) -> tuple[list, str]:
    """Rows and encoding. V11 on Windows writes the platform code page (cp1252), elsewhere UTF-8; text is
    compared after decoding, so an encoding-only difference is not a mismatch (it is reported)."""
    raw = Path(path).read_bytes()
    for enc in ("utf-8-sig", "cp1252"):
        try:
            return list(csv.reader(io.StringIO(raw.decode(enc), newline=""))), enc
        except UnicodeDecodeError:
            continue
    raise ValueError(f"{path}: neither UTF-8 nor cp1252")


def compare_csv(a: Path, b: Path, tol: float) -> dict:
    (ra, ea), (rb, eb) = read_csv(a), read_csv(b)
    res = {"rows": [len(ra) - 1, len(rb) - 1], "encodings": [ea, eb], "max_abs_diff": 0.0, "text_mismatches": 0,
           "examples": []}
    if not ra or not rb or ra[0] != rb[0] or len(ra) != len(rb):
        res["status"] = "FAIL"
        res["examples"].append("header or row count differs")
        return res
    head = ra[0]
    for i, (x, y) in enumerate(zip(ra[1:], rb[1:]), 2):
        for col, u, v in zip(head, x, y):
            if u == v:
                continue
            fu, fv = _f(u), _f(v)
            if fu is not None and fv is not None:
                d = abs(fu - fv)
                res["max_abs_diff"] = max(res["max_abs_diff"], d)
                if d > tol and len(res["examples"]) < 5:
                    res["examples"].append(f"line {i} {col}: {u} vs {v}")
            else:
                res["text_mismatches"] += 1
                if len(res["examples"]) < 5:
                    res["examples"].append(f"line {i} {col}: {u!r} vs {v!r}")
    res["status"] = "PASS" if res["max_abs_diff"] <= tol and not res["text_mismatches"] else "FAIL"
    return res


def check(run_dir: Path, *, rescore=False, tol=1e-12, archive=None, actual_db=None, python=None) -> dict:
    from gambling.accounts import nhl_rows
    run_dir = Path(run_dir)
    rep = {"format": "nhl-certify/1", "run_dir": str(run_dir), "run_id": run_dir.name, "checks": {}}
    c = rep["checks"]
    try:
        morning = json.loads((run_dir / "morning_receipt.json").read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        c["receipt"] = {"status": "FAIL", "detail": f"unreadable: {exc}"}
        rep["status"] = "FAIL"
        return rep
    st = morning.get("status", "")
    quiet = ("NO_GAMES", "NO_ELIGIBLE_PREGAME_GAMES")   # nothing to score: no files to check
    c["receipt"] = {"status": "PASS" if st.startswith("COMPLETE") or st in quiet else "FAIL", "run_status": st,
                    "error": morning.get("error")}
    # Full-slate and partial-slate runs are certified separately (owner decision 2026-12-28).
    rep["slate_mode"] = morning.get("slate_mode") or ("NONE" if st in quiet else "FULL")
    if st in quiet:
        rep["status"] = "PASS"
        return rep
    scored = run_dir / "capture" / "scored"
    native = scored / "native" / "run" / "scored"
    try:
        daily = json.loads((scored / "native" / "daily_receipt.json").read_text(encoding="utf-8"))
        bad = [f for f, d in daily["outputs"].items() if not (native / f).is_file() or sha(native / f) != d]
        c["native"] = {"status": "PASS" if not bad else "FAIL", "files": len(daily["outputs"]), "changed": bad}
    except (OSError, ValueError, KeyError) as exc:
        daily = None
        c["native"] = {"status": "FAIL", "detail": str(exc)[:300]}
    seal, _ = nhl_rows.seal_status(scored)
    c["seal"] = {"status": "PASS" if seal == nhl_rows.INTACT else "FAIL", "seal": seal}
    has_master = (scored / "master_betsheet_pos_ev.csv").is_file() and (scored / "master_betsheet_pos_ev.xlsx").is_file()
    failed = (scored / "master_sheet_failure.json").is_file()
    c["master"] = {"status": "PASS" if has_master and not failed else "FAIL", "files": has_master,
                   "failure_file": failed}
    from gambling.betsheets.nhl import board
    if (scored / board.BOARD_DIR).is_dir():
        try:
            got = board.load_verified(scored)
            c["board"] = {"status": "PASS", "revision": got["receipt"]["revision"],
                          "rows": got["receipt"]["counts"]["board_rows"],
                          "renderer": got["receipt"]["renderer"].get("commit")}
        except ValueError as exc:
            c["board"] = {"status": "FAIL", "detail": str(exc)[:400]}
    else:
        c["board"] = {"status": "SKIPPED", "detail": "run predates the shared board"}
    manifest = run_dir.resolve().parents[2] / "NHL_current.json"      # data/daily/NHL/runs/<date>/<run_id>
    if manifest.is_file():
        cur = json.loads(manifest.read_text(encoding="utf-8"))
        if Path(cur.get("run_dir", "")).resolve() == scored.resolve():
            diff = [n for n, f in cur["files"].items()
                    if not (manifest.parent / n).is_file() or sha(manifest.parent / n) != f["sha256"]]
            c["current"] = {"status": "PASS" if not diff else "FAIL", "files": len(cur["files"]), "differ": diff}
        else:
            c["current"] = {"status": "SKIPPED", "detail": "a newer run is the current copy"}
    else:
        c["current"] = {"status": "SKIPPED", "detail": "no NHL_current.json"}
    if rescore:
        c["rescore"] = rescore_run(run_dir, morning, daily, tol=tol, archive=archive, actual_db=actual_db,
                                   python=python)
    rep["status"] = "PASS" if all(v["status"] in ("PASS", "SKIPPED") for v in c.values()) else "FAIL"
    return rep


def rescore_run(run_dir: Path, morning: dict, daily, *, tol, archive, actual_db, python) -> dict:
    from gambling.betsheets.nhl.run_paste import stage
    scored = run_dir / "capture" / "scored"
    intake = scored / "paste_intake"
    native = scored / "native" / "run" / "scored"
    archive = Path(archive or ROOT / "data" / "nhl_inline" / "v11" / "NHL_BETSHEET_AUTHORITY_V11.zip")
    actual_db = Path(actual_db or ROOT / "data" / "nhl_inline" / "state" / "actual_dedup.sqlite")
    snap = scored / "native" / "state_snapshot"            # the exact state V11 read, when it kept a snapshot
    state = snap / "nhl.sqlite" if (snap / "nhl.sqlite").is_file() else run_dir / "state.sqlite"
    if (snap / "actual.sqlite").is_file():
        actual_db = snap / "actual.sqlite"
    out = {"stack": stack(), "inputs": {"state": str(state), "actual": str(actual_db)}}
    if daily is None or not all(p.is_file() for p in (archive, actual_db, state, intake / "board.json")):
        out.update(status="FAIL", detail="missing input (archive, actual ledger, state.sqlite or board.json)")
        return out
    board = json.loads((intake / "board.json").read_text(encoding="utf-8"))
    source = daily.get("source") or (board[0].get("source") if board else None) or "UNKNOWN"
    with tempfile.TemporaryDirectory(prefix="nhl-certify-") as d:
        d = Path(d)
        eng, res = d / "engine", d / "out"
        stage(archive, eng)
        db, act = d / "state.sqlite", d / "actual.sqlite"
        shutil.copyfile(state, db)
        shutil.copyfile(actual_db, act)
        cmd = [python or sys.executable, str(eng / "run_daily.py"), "--date", morning["date"], "--board",
               str(intake / "board.json"), "--source", source, "--db", str(db), "--actual-db", str(act),
               "--output", str(res), "--csv-only"]
        if (intake / "gs.json").is_file():
            cmd += ["--gs-spec", str(intake / "gs.json")]
        for name in ("puckcast_spec.json", "momentum_spec.json"):
            if (run_dir / name).is_file():
                cmd += ["--external-spec", str(run_dir / name)]
        env = {k: v for k, v in os.environ.items() if not k.startswith("NHL_")}
        env.update(OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1")
        p = subprocess.run(cmd, cwd=eng, env=env, capture_output=True, text=True, timeout=900)
        if p.returncode:
            out.update(status="FAIL", detail=(p.stderr or p.stdout)[-600:])
            return out
        files = {}
        for name in sorted(daily["outputs"]):
            if not name.endswith(".csv"):
                continue
            new = res / "run" / "scored" / name
            files[name] = compare_csv(native / name, new, tol) if new.is_file() else {"status": "FAIL",
                                                                                     "detail": "not produced"}
        out["files"] = files
        out["max_abs_diff"] = max((f.get("max_abs_diff", 0.0) for f in files.values()), default=0.0)
        out["status"] = "PASS" if files and all(f["status"] == "PASS" for f in files.values()) else "FAIL"
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Certify one NHL morning run (read-only).")
    ap.add_argument("run_dir", type=Path)
    ap.add_argument("--rescore", action="store_true", help="re-run V11 on the run's saved inputs and compare")
    ap.add_argument("--tolerance", type=float, default=1e-12)
    ap.add_argument("--archive", type=Path)
    ap.add_argument("--actual-db", type=Path)
    ap.add_argument("--python", help="interpreter for the rescore (default: this one)")
    ap.add_argument("--report", type=Path, help="report path (default data/daily/NHL/certification/<run_id>.json)")
    a = ap.parse_args(argv)
    rep = check(a.run_dir, rescore=a.rescore, tol=a.tolerance, archive=a.archive, actual_db=a.actual_db,
                python=a.python)
    target = a.report or (a.run_dir.resolve().parents[2] / "certification" / f"{a.run_dir.name}.json")
    target.parent.mkdir(parents=True, exist_ok=True)
    if target.exists():
        target = target.with_name(f"{target.stem}.{len(list(target.parent.glob(target.stem + '*')))}.json")
    target.write_text(json.dumps(rep, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": rep["status"], "report": str(target),
                      "checks": {k: v["status"] for k, v in rep["checks"].items()}}, indent=2))
    return 0 if rep["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
