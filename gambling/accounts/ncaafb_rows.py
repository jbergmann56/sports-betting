"""Sealed NCAAFB daily-run rows in the shape the ticket linker reads (docs/betsheets/attribution-spec.md).

NCAAFB runs are not recorded in ``pipeline_runs``. Each run folder under ``data/daily/NCAAFB/<CT date>/<run id>/``
holds its scored ledger and a receipt that lists the SHA-256 of every file:

* combined morning sheet: ``daily_betsheet/all.csv`` sealed by ``daily_betsheet/receipt.json``;
* earlier or original-only runs: ``all.csv`` sealed by ``run_receipt.json``.

A run is ``INTACT`` only when its receipt parses, lists ``all.csv`` and every listed file that sits beside the ledger
still has the recorded hash. ``MODIFIED`` (hash mismatch or a listed file missing) and ``UNSEALED`` (no usable receipt)
runs are still returned, so the linker can report ``SEAL_BROKEN``; they never give a strict pre-bet link.

Nothing here edits a run folder. Private account data is not read here.
"""
from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path
from typing import Optional

SPORT = "NCAAFB"
LEDGER = "all.csv"
LAYOUTS = (("daily_betsheet", "receipt.json"), (".", "run_receipt.json"))
INTACT, MODIFIED, UNSEALED = "INTACT", "MODIFIED", "UNSEALED"


def _sha(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def seal_status(folder: Path, receipt_name: str) -> str:
    """INTACT when the receipt lists the ledger and every listed file present in ``folder`` matches its hash."""
    receipt = folder / receipt_name
    try:
        files = json.loads(receipt.read_text(encoding="utf-8")).get("files")
    except (OSError, ValueError):
        return UNSEALED
    if not isinstance(files, dict) or LEDGER not in files:
        return UNSEALED
    for name, digest in files.items():
        path = folder / name
        if not path.is_file() or _sha(path) != digest:
            return MODIFIED
    return INTACT


def segment_of(row: dict) -> str:
    """The cohort segment of a ledger row: its segment label, else its tier."""
    return (row.get("segment") or row.get("tier") or "NONE").strip() or "NONE"


def _blank(value) -> Optional[str]:
    return None if value is None or str(value).strip() in ("", "nan", "NaN") else str(value).strip()


def linker_row(r: dict, run_key: str, run_dir: Path, seal: str, started: Optional[str], row_no: int) -> dict:
    """One ledger row under the linker's column names. An EV is read only from a numerically scored row."""
    away, _, home = (r.get("matchup") or "").partition(" @ ")
    scored = r.get("numeric_score_status") == "SCORED_EV"
    return dict(
        sport=SPORT, event_id=_blank(r.get("event_id")), away=away.strip(), home=home.strip(),
        start_time_utc=_blank(r.get("start_utc")), market=r.get("market"), side=r.get("side"),
        line=_blank(r.get("line")), american_odds=_blank(r.get("odds")), quote_id=_blank(r.get("quote_id")),
        quote_status=_blank(r.get("quote_status")), quote_as_of_utc=_blank(r.get("quote_as_of_utc")),
        score_as_of_utc=_blank(r.get("score_utc")),
        model_release_id=r.get("model_version"), original_tier=segment_of(r), release_role="RESEARCH",
        ev=_blank(r.get("ev")) if scored else None,
        p_win=_blank(r.get("p_win")) if scored else None,
        p_push=_blank(r.get("p_push")) if scored else None,
        p_win_given_decisive=_blank(r.get("conditional_probability")),
        _run_key=run_key, _run_dir=str(run_dir), _seal=seal, _source="SEALED_FILE",
        _started=started, _row_no=row_no)


def run_folders(data_dir: Path):
    root = Path(data_dir) / "daily" / SPORT
    if not root.is_dir():
        return
    for day in sorted(p for p in root.iterdir() if p.is_dir()):
        for run in sorted(p for p in day.iterdir() if p.is_dir()):
            yield day.name, run


def load_rows(data_dir: Path) -> tuple[list[dict], dict]:
    """Every ledger row of every NCAAFB run folder with its seal status, plus ``{run_key: seal}``."""
    rows, seals = [], {}
    for day, run in run_folders(data_dir):
        for sub, receipt_name in LAYOUTS:
            folder = run / sub if sub != "." else run
            if not (folder / LEDGER).is_file():
                continue
            key = f"NCAAFB:{day}:{run.name}" + ("" if sub == "." else f":{sub}")
            seal = seal_status(folder, receipt_name)
            seals[key] = seal
            try:
                started = json.loads((folder / receipt_name).read_text(encoding="utf-8")).get("selection_utc")
            except (OSError, ValueError):
                started = None
            with open(folder / LEDGER, newline="", encoding="utf-8") as f:
                for n, r in enumerate(csv.DictReader(f), 1):
                    rows.append(linker_row(r, key, folder, seal, started, n))
    return rows, seals
