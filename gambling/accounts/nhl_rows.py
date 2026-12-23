"""Sealed NHL V11 run rows in the shape the ticket linker reads (build item D, docs/sports/nhl.md).

NHL runs are not recorded in ``pipeline_runs``. ``python -m gambling nhl morning`` writes each run to
``data/daily/NHL/runs/<CT date>/<run id>/capture/scored/``. That folder holds ``betsheet_v1.csv`` (every V11 contract,
exactly as scored) and ``link_receipt.json``. The receipt holds the ledger's SHA-256, the Bovada capture time
(``quote_as_of_utc``) and the scoring time (``score_as_of_utc``).

* ``INTACT``: the receipt parses and the ledger still has the recorded hash.
* ``MODIFIED``: the hash differs or the ledger is missing.
* ``UNSEALED``: there is no usable receipt (runs scored before item D, or pasted boards). These are still
  returned, so the linker can report ``SEAL_BROKEN``, but they never give a strict pre-bet link.

The V11 ledger carries team abbreviations and no Bovada event id. Each row is mapped to Bovada's full team names,
the linker's market names and the side (Away / Home / Over / Under), and is matched to a ticket by teams and UTC
game date. Grand Salami rows are not model contracts for single tickets and are skipped.

Each V11 model is its own cohort release (``NHL_V11:<model>``). Release 0015 is a CHALLENGER with $0 authorized,
so a link here is research attribution only.

Nothing here edits a run folder or reads private account data.
"""
from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path
from typing import Optional

from gambling.betsheets.nhl.pasted_board import TEAMS

SPORT = "NHL"
LEDGER = "betsheet_v1.csv"
RECEIPT = "link_receipt.json"
RELEASE_PREFIX = "NHL_V11"
MARKETS = {"ML": "Moneyline", "PL": "Spread", "OU": "Total"}
NAMES = {abbr: name for name, abbr in TEAMS.items()}
INTACT, MODIFIED, UNSEALED = "INTACT", "MODIFIED", "UNSEALED"


def _num(v) -> Optional[float]:
    try:
        return None if v in (None, "") else float(v)
    except (TypeError, ValueError):
        return None


def _blank(v) -> Optional[str]:
    return None if v is None or str(v).strip() in ("", "nan", "NaN") else str(v).strip()


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def release_of(model: str) -> str:
    return f"{RELEASE_PREFIX}:{model}"


def contract(r: dict) -> Optional[dict]:
    """Bovada names, linker market and side for one V11 row; None for Grand Salami or an unmapped row."""
    market = MARKETS.get((r.get("market") or "").strip())
    if market is None:
        return None
    a, _, h = (r.get("game") or "").partition(" @ ")
    a, h = a.strip(), h.strip()
    away, home = NAMES.get(a), NAMES.get(h)
    tok = (r.get("selection") or "").split()
    if not away or not home or not tok:
        return None
    if market == "Total":
        side = tok[0] if tok[0] in ("Over", "Under") else None
        line = _num(r.get("line"))
    else:
        side = "Away" if tok[0] == a else "Home" if tok[0] == h else None
        line = None
        if market == "Spread":
            line = _num(tok[-1]) if len(tok) > 1 else _num(r.get("line"))
    if side is None or (market != "Moneyline" and line is None):
        return None
    return dict(away=away, home=home, market=market, side=side, line=line)


def seal_status(folder: Path) -> tuple[str, dict]:
    try:
        receipt = json.loads((folder / RECEIPT).read_text(encoding="utf-8"))
        digest = receipt["files"][LEDGER]
    except (OSError, ValueError, KeyError, TypeError):
        return UNSEALED, {}
    ledger = folder / LEDGER
    if not ledger.is_file() or sha256(ledger) != digest:
        return MODIFIED, receipt
    return INTACT, receipt


def write_receipt(folder: Path, *, quote_as_of_utc: str, score_as_of_utc: str, run_id: str) -> Optional[dict]:
    """Seal a scored folder's ledger for the linker. Returns None when there is no ledger. Never overwrites."""
    folder = Path(folder)
    ledger, target = folder / LEDGER, folder / RECEIPT
    if not ledger.is_file() or target.exists():
        return None
    receipt = {"format": "nhl-link-receipt/1", "run_id": run_id, "files": {LEDGER: sha256(ledger)},
               "quote_as_of_utc": quote_as_of_utc, "score_as_of_utc": score_as_of_utc,
               "release": "NHL_V11_BETSHEET_AUTHORITY_20261128 (CHALLENGER, $0)"}
    target.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    return receipt


def linker_row(r: dict, k: dict, run_key: str, folder: Path, seal: str, receipt: dict, row_no: int) -> dict:
    scored = _num(r.get("internal_ev")) is not None
    return dict(
        sport=SPORT, event_id=None, away=k["away"], home=k["home"], start_time_utc=_blank(r.get("start_utc")),
        market=k["market"], side=k["side"], line=k["line"], american_odds=_blank(r.get("american_odds")),
        quote_id=None, quote_status=_blank(r.get("quote_status")),
        quote_as_of_utc=_blank(receipt.get("quote_as_of_utc")), score_as_of_utc=_blank(receipt.get("score_as_of_utc")),
        model_release_id=release_of(r.get("model") or ""), original_tier=_blank(r.get("tier")) or "NONE",
        release_role=_blank(r.get("role")) or "RESEARCH",
        ev=_blank(r.get("internal_ev")) if scored else None,
        p_win=_blank(r.get("p_win")) if scored else None,
        p_push=_blank(r.get("p_push")) if scored else None,
        _run_key=run_key, _run_dir=str(folder), _seal=seal, _source="SEALED_FILE",
        _started=_blank(receipt.get("score_as_of_utc")), _row_no=row_no)


def run_folders(data_dir: Path):
    root = Path(data_dir) / "daily" / SPORT / "runs"
    if not root.is_dir():
        return
    for day in sorted(p for p in root.iterdir() if p.is_dir()):
        for run in sorted(p for p in day.iterdir() if p.is_dir()):
            folder = run / "capture" / "scored"
            if (folder / LEDGER).is_file():
                yield day.name, run.name, folder


def load_rows(data_dir: Path) -> tuple[list[dict], dict]:
    """Every single-game contract of every NHL run folder with its seal status, plus ``{run_key: seal}``."""
    rows, seals = [], {}
    for day, run_id, folder in run_folders(data_dir):
        key = f"NHL:{day}:{run_id}"
        seal, receipt = seal_status(folder)
        seals[key] = seal
        with open(folder / LEDGER, newline="", encoding="utf-8-sig") as f:
            for n, r in enumerate(csv.DictReader(f), 1):
                k = contract(r)
                if k is not None:
                    rows.append(linker_row(r, k, key, folder, seal, receipt, n))
    return rows, seals
