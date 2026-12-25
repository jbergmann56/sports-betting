"""Reproduce a stored NCAAFB research run (R13 bowl refresh) from its own inputs. Writes nothing to the run.

An NCAAFB run folder (``data/daily/NCAAFB/<date>/<run id>``) keeps the inputs the frozen R13 worker read
(``model_input.csv``, ``board_input.json``, ``playoff_input.csv`` when the bracket was extended) and what it wrote
(``features.csv``, ``playoff_features.csv``, ``frozen_output.json``), plus ``run_receipt.json`` with the SHA-256 of
every file, the feature cutoff and the scoreboard observation time.

``reproduce_ncaafb_run`` checks those hashes, re-runs the same worker on the stored inputs in a temporary folder
(the R13 archive is verified by checksum first) and compares features, frozen rows and the model values on
``all.csv``. Numbers may differ in the last digits on another numpy/pandas build, so the comparison is
``run_archive.compare_rows``: IDENTICAL, WITHIN_1E-9 or DIFFERENT. Nothing is rescored into the run, and no tier,
release, authorization or sizing value is changed.
"""
from __future__ import annotations

import csv
import hashlib
import json
import shutil
import tempfile
from pathlib import Path
from typing import Callable, Optional

from . import run_archive

RECEIPT = "run_receipt.json"
INPUTS = ("model_input.csv", "board_input.json", "playoff_input.csv")
OUTPUTS = ("features.csv", "playoff_features.csv", "frozen_output.json")
SHEET_KEY = ("tip", "matchup", "market", "side", "model_version")
SHEET_VALUES = ("p_win", "p_push", "conditional_probability", "conditional_ev", "ev", "full_kelly",
                "adjusted_kelly")
PASSING = ("IDENTICAL", "WITHIN_1E-9")


def is_ncaafb_run(run_dir: Path) -> bool:
    receipt = Path(run_dir) / RECEIPT
    if not receipt.is_file() or (Path(run_dir) / "manifest.json").is_file():
        return False
    try:
        from gambling.betsheets.ncaafb.bowls import SCOPE
        return json.loads(receipt.read_text(encoding="utf-8")).get("scope") == SCOPE
    except (ValueError, OSError):
        return False


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _csv(path: Path) -> list[dict]:
    with open(path, newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def _cell(value) -> str:
    return "" if value is None else str(value)


def _keyed(rows, fields) -> list[dict]:
    out = [{k: _cell(r.get(k)) for k in SHEET_KEY + fields} for r in rows]
    return sorted(out, key=lambda r: tuple(r[k] for k in SHEET_KEY))


def _default_runner(members: dict, out: Path, observed: str, freeze: str) -> list[dict]:
    from gambling.betsheets.ncaafb.bowls import run_frozen
    return run_frozen(members, out, observed, freeze=freeze)


def reproduce_ncaafb_run(run_dir: Path, archive: Optional[Path] = None,
                         runner: Optional[Callable] = None) -> dict:
    """Re-run the frozen R13 worker on a stored NCAAFB run and compare. REPRODUCED or NOT_REPRODUCED."""
    from gambling.betsheets.ncaafb.bowls import ARCHIVE
    from gambling.betsheets.ncaafb.r13_bridge import ARCHIVE_SHA, verified_members

    run_dir = Path(run_dir)
    receipt = json.loads((run_dir / RECEIPT).read_text(encoding="utf-8"))
    files = receipt.get("files", {})
    report: dict = {"run_dir": str(run_dir), "sport": "NCAAFB", "scope": receipt.get("scope"),
                    "mode": receipt.get("mode"), "capture": receipt.get("capture"),
                    "score_utc": receipt.get("score_utc"), "production": receipt.get("production")}
    report["archive"] = run_archive.verify(run_dir)["status"]
    if "frozen_output.json" not in files:
        report["result"] = "NOT_SCORED"
        report["reason"] = f"no frozen output in this run (status {receipt.get('status', 'unknown')})"
        return report

    bad = [n for n in INPUTS + OUTPUTS + ("all.csv",)
           if (n in files) != (run_dir / n).is_file()
           or (n in files and _sha(run_dir / n) != files[n])]
    report["inputs"] = {"status": "INPUT_HASH_MISMATCH" if bad else "HASHES_MATCH", "mismatched": bad}
    model = {"receipt": receipt.get("archive_sha256"), "expected": ARCHIVE_SHA}
    report["model_archive"] = "IDENTICAL" if model["receipt"] == model["expected"] else \
        f"DIFFERENT (run used {model['receipt']})"
    if bad or report["model_archive"] != "IDENTICAL" or report["archive"] == "MODIFIED":
        report["result"] = "NOT_REPRODUCED"
        return report

    from gambling.betsheets.ncaafb import bowls
    worker = Path(bowls.__file__).with_name("bowl_worker.py")
    recorded = (receipt.get("implementation") or {}).get("bowl_worker.py")
    text = worker.read_bytes().replace(b"\r\n", b"\n")
    # the same text hashes differently in a Windows checkout (CRLF line endings), so both forms count
    same = {hashlib.sha256(text).hexdigest(), hashlib.sha256(text.replace(b"\n", b"\r\n")).hexdigest()}
    if recorded is None:
        report["worker"] = "NOT_RECORDED"
    elif recorded in same:
        report["worker"] = "IDENTICAL"
    else:
        report["worker"] = "DIFFERENT (worker text)"

    checks: dict = {}
    members = verified_members(archive or ARCHIVE)
    with tempfile.TemporaryDirectory(prefix="ncaafb-reproduce-") as tmp:
        out = Path(tmp) / "run"
        out.mkdir()
        for name in INPUTS:
            if (run_dir / name).is_file():
                shutil.copyfile(run_dir / name, out / name)
        rows = (runner or _default_runner)(members, out, receipt["observed"], receipt["feature_cutoff"])
        for name in ("features.csv", "playoff_features.csv"):
            if (run_dir / name).is_file() or (out / name).is_file():
                checks[name] = run_archive.compare_rows(
                    _csv(run_dir / name) if (run_dir / name).is_file() else [],
                    _csv(out / name) if (out / name).is_file() else [])
        stored = json.loads((run_dir / "frozen_output.json").read_text(encoding="utf-8"))
        fresh = json.loads((out / "frozen_output.json").read_text(encoding="utf-8"))
        checks["frozen_rows"] = run_archive.compare_rows(
            [{k: _cell(v) for k, v in r.items()} for r in stored["rows"]],
            [{k: _cell(v) for k, v in r.items()} for r in rows])
        checks["feature_receipt"] = "IDENTICAL" if stored.get("receipt") == fresh.get("receipt") else \
            "DIFFERENT (feature receipt)"
    if (run_dir / "all.csv").is_file():
        checks["sheet_model_values"] = run_archive.compare_rows(
            _keyed(_csv(run_dir / "all.csv"), SHEET_VALUES), _keyed(rows, SHEET_VALUES))
    report["checks"] = checks
    report["rows"] = len(rows)
    passed = all(v in PASSING for v in checks.values()) and not report["worker"].startswith("DIFFERENT")
    report["result"] = "REPRODUCED" if passed else "NOT_REPRODUCED"
    return report
