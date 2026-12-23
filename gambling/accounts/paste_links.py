"""User-paste pre-bet links: attribution basis ``user_paste_prebet`` (approved 2026-12-23, docs/betsheets/attribution-spec.md).

Some NHL and NCAAFB betsheets were scored from boards the user pasted from Bovada, before sealed runs existed. Their
rows have no Bovada quote time, event id or quote id, so they can never give an ``original_prebet`` link. This module
links a ticket to such a run under its own, clearly labeled basis:

* the quote time is unknown; the paste was ingested no later than the run's recorded time, which bounds it
  (chronology ``INGEST_BOUNDED``, ``quote_as_of_utc`` left NULL);
* the run time must be at or before placement and before kickoff, and placement before kickoff;
* only when the strict linker found no credited link (the strict result stays the primary link);
* only when the paste run is the latest evidence for that contract before placement (D1): a strict-path run of the
  same contract scored later, or with no usable score time, supersedes it;
* classes and reason codes ``PASTE_*`` are disjoint from the strict ones, and the links are stored in their own
  table ``ticket_paste_links`` (accounts migration 0007), never in ``ticket_sheet_links``. They never enter
  ``signal_links`` (sheet Actual Cash / 4W / YTD), primary links, strict counts or ``segment_pnl.csv``. Research
  attribution only; it authorizes nothing.

Sources (read only):

* NHL: research runs pinned in the modeldata store of ``gambling.sqlite`` (``md_model_runs`` with ``run_kind``
  RESEARCH). Each ledger (``.../run/scored/all_scored.csv`` or ``all_scored.model_only.csv``) is rebuilt from its
  chunks and must match its recorded SHA-256. The run time is the later of the variant's ``daily_receipt.json``
  ``started_utc`` and ``intake/receipt.json`` ``ingested_utc``; for recovered runs it is ``input_cutoff_utc``. Runs
  without a time give no link.
* NCAAFB: pasted-board folders under ``data/daily/NCAAFB/<date>/<run>/`` whose ``manifest.json`` kind starts with
  ``NCAAFB_PASTED_BOARD``. The paste states no time zone, so a row is matched by Bovada team names only, and only when
  that pair appears once on the board. Rows without a model probability stay ``PASTE_MISSING_PROBABILITY``.
"""
from __future__ import annotations

import csv
import hashlib
import io
import json
import sqlite3
from contextlib import closing
from datetime import datetime
from pathlib import Path
from typing import Optional

from . import nhl_rows

BASIS = "user_paste_prebet"
ARCHIVE_STATUS = "USER_PASTE_UNAUTHENTICATED"
CHRONOLOGY = "INGEST_BOUNDED"
SPORTS = ("NHL", "NCAAFB")
CLASSES = ("PASTE_SIGNAL_EXACT", "PASTE_SIGNAL_PRICE_DIFF", "PASTE_SCORED_NOT_SIGNAL")
SIGNAL_CLASSES = CLASSES[:2]
AGAINST_MODEL_CODES = ("PASTE_AGAINST_MODEL_EV", "PASTE_AGAINST_MODEL_PASS", "PASTE_AGAINST_MODEL_RESEARCH_EV")
REASON_CODES = ("PASTE_SIGNAL_EXACT", "PASTE_SIGNAL_PRICE_DIFF", *AGAINST_MODEL_CODES, "PASTE_MISSING_PROBABILITY")
# strict primary results that leave room for a paste link (everything else is credited, or out of scope)
ELIGIBLE = ("PRE_ARCHIVE", "MISSING_EVENT", "SEAL_BROKEN", "CHRONOLOGY_UNVERIFIED", "SCORED_AFTER_PLACEMENT",
            "MISMATCHED_LINE_OR_SIDE")
NHL_LEDGERS = ("run/scored/all_scored.csv", "run/scored/all_scored.model_only.csv")
NCAAFB_KIND = "NCAAFB_PASTED_BOARD"


def _t(v) -> Optional[datetime]:
    from .sheet_links import _t as parse
    return parse(v)


# ------------------------------------------------------------------------------------------------ NHL (modeldata)
def _blob(con, sha: str) -> Optional[bytes]:
    data = b"".join(bytes(r[0]) for r in con.execute(
        "SELECT data FROM md_source_file_chunks WHERE sha256=? ORDER BY chunk_no", (sha,)))
    return data if data and hashlib.sha256(data).hexdigest() == sha else None


def _json(con, files: dict, path: str) -> dict:
    sha = files.get(path)
    data = _blob(con, sha) if sha else None
    try:
        return json.loads(data.decode("utf-8-sig")) if data else {}
    except ValueError:
        return {}


def _variant_time(con, files: dict, prefix: str, cutoff: Optional[str]) -> Optional[str]:
    """The later of the variant's scoring start and paste ingest, else the run's recorded cutoff."""
    stamps = [_json(con, files, prefix + "daily_receipt.json").get("started_utc"),
              _json(con, files, prefix + "intake/receipt.json").get("ingested_utc")]
    parsed = [s for s in (_t(x) for x in stamps) if s]
    if parsed:
        return max(parsed).isoformat()
    return _t(cutoff).isoformat() if _t(cutoff) else None


def nhl_rows_from_modeldata(scoring_db: Path) -> tuple[list[dict], dict]:
    """Every single-game contract of every pinned NHL research run, plus ``{run_key: status}``."""
    rows, runs = [], {}
    with closing(sqlite3.connect(Path(scoring_db).resolve().as_uri() + "?mode=ro", uri=True)) as con:
        tables = {r[0] for r in con.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        if not {"md_model_runs", "md_run_inputs", "md_source_file_chunks"} <= tables:
            return rows, runs
        for run_id, cutoff in con.execute("SELECT run_id, input_cutoff_utc FROM md_model_runs "
                                          "WHERE sport='NHL' AND run_kind='RESEARCH' ORDER BY run_id").fetchall():
            files = dict(con.execute("SELECT stage_path, source_sha256 FROM md_run_inputs WHERE run_id=?", (run_id,)))
            for path in sorted(p for p in files if p.endswith(NHL_LEDGERS)):
                prefix = path[:path.rindex("run/scored/")]
                key = f"NHL:paste:{run_id}:{prefix or '.'}"
                data = _blob(con, files[path])
                when = _variant_time(con, files, prefix, cutoff)
                if data is None:
                    runs[key] = "LEDGER_HASH_MISMATCH"
                    continue
                runs[key] = "TIMED" if when else "NO_RUN_TIME"
                if not when:
                    continue
                for n, r in enumerate(csv.DictReader(io.StringIO(data.decode("utf-8-sig"))), 1):
                    k = nhl_rows.contract(r)
                    if k is None:
                        continue
                    row = nhl_rows.linker_row(r, k, key, Path(f"modeldata/{run_id}/{path}"), ARCHIVE_STATUS,
                                              {"score_as_of_utc": when}, n)
                    rows.append({**row, "_run_dir": f"modeldata:{run_id}/{path}", "_source": "MODELDATA_PIN",
                                 "_ledger_sha": files[path], "quote_as_of_utc": None})
    return rows, runs


# ------------------------------------------------------------------------------------------------ NCAAFB (folders)
def ncaafb_rows_from_folders(data_dir: Path) -> tuple[list[dict], dict]:
    """Every quoted side of every NCAAFB pasted-board folder, plus ``{run_key: status}``."""
    rows, runs = [], {}
    root = Path(data_dir) / "daily" / "NCAAFB"
    if not root.is_dir():
        return rows, runs
    for manifest in sorted(root.glob("*/*/manifest.json")):
        folder = manifest.parent
        try:
            meta = json.loads(manifest.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if not str(meta.get("kind", "")).startswith(NCAAFB_KIND):
            continue
        key = f"NCAAFB:paste:{folder.parent.name}:{folder.name}"
        ledger = folder / "all_records.csv"
        when = _t(meta.get("generated_at_utc"))
        if not ledger.is_file() or when is None:
            runs[key] = "NO_RUN_TIME" if ledger.is_file() else "LEDGER_MISSING"
            continue
        runs[key] = "TIMED"
        sha = nhl_rows.sha256(ledger)
        with open(ledger, newline="", encoding="utf-8-sig") as f:
            records = list(csv.DictReader(f))
        sides: dict = {}                  # a team pair is one game only when no market side repeats
        for r in records:
            sides.setdefault((r.get("away"), r.get("home")), []).append((r.get("market"), r.get("side")))
        for n, r in enumerate(records, 1):
            odds = (r.get("american_odds") or "").strip()
            scored = (r.get("ev") or "").strip() != ""
            rows.append(dict(
                sport="NCAAFB", event_id=None, away=(r.get("away") or "").strip(), home=(r.get("home") or "").strip(),
                start_time_utc=None, market=r.get("market"), side=r.get("side"), line=(r.get("line") or None),
                american_odds="100" if odds.upper() == "EVEN" else odds or None, quote_id=None,
                quote_status=r.get("source") or "USER_PASTED_BOVADA_TEXT", quote_as_of_utc=None,
                score_as_of_utc=when.isoformat(), model_release_id=(r.get("model_release_id") or None),
                original_tier=(r.get("tier") or r.get("model_status") or "NONE"), release_role="RESEARCH",
                ev=r.get("ev") if scored else None, p_win=r.get("p_win") if scored else None,
                p_push=None, _run_key=key, _run_dir=str(folder), _seal=ARCHIVE_STATUS, _source="UNSEALED_FILE",
                _ledger_sha=sha, _row_no=n, _teams_only=True,
                _unique_pair=len(set(sides[(r.get("away"), r.get("home"))])) == len(sides[(r.get("away"), r.get("home"))])))
    return rows, runs


def load_rows(scoring_db: Path, data_dir: Path, sports=SPORTS) -> tuple[list[dict], dict]:
    rows, runs = [], {}
    if "NHL" in sports:
        r, s = nhl_rows_from_modeldata(scoring_db)
        rows += r
        runs.update(s)
    if "NCAAFB" in sports:
        r, s = ncaafb_rows_from_folders(data_dir)
        rows += r
        runs.update(s)
    return rows, runs


# ------------------------------------------------------------------------------------------------ linking
def _match(t: dict, leg: dict, r: dict, line: Optional[float]) -> bool:
    from .sheet_links import _contract_match, _num
    if not r.get("_teams_only"):
        return _contract_match(t, leg, r, line)
    if not r.get("_unique_pair") or (r.get("away"), r.get("home")) != (t["away"], t["home"]):
        return False
    if r.get("market") != t["market"] or r.get("side") != t["direction"]:
        return False
    if t["market"] in ("Spread", "Total"):
        rl = _num(r.get("line"))
        return rl is not None and line is not None and abs(rl - line) < 1e-9
    return True


def classify(t: dict, strict: list[dict], rows: list[dict], strict_rows: list[dict]) -> list[dict]:
    """Non-primary ``user_paste_prebet`` links for one ticket (possibly none). ``strict`` is the strict result."""
    from .sheet_links import _contract_match, _not_signal, _num, _signal, _ticket_line, expectation
    if t["sport"] not in SPORTS or not strict or strict[0]["reason_code"] not in ELIGIBLE or t["is_live"]:
        return []
    legs = json.loads(t["legs_json"]) if t["legs_json"] else []
    placed = _t(t["placed_utc"])
    if t["bet_type"] != "Single" or len(legs) != 1 or placed is None:
        return []
    leg, line = legs[0], _ticket_line(t)
    if leg.get("period") not in (None, "Game"):
        return []
    ok = []
    for r in rows:
        if r.get("sport") != t["sport"] or not _match(t, leg, r, line):
            continue
        when = _t(r.get("score_as_of_utc"))
        kick = [k for k in (_t(leg.get("event_date")), _t(r.get("start_time_utc"))) if k]
        if when and kick and when <= placed < min(kick):
            ok.append((when, r))
    if not ok:
        return []
    latest = max(w for w, _ in ok)
    for r in strict_rows:                          # D1 across all evidence for this contract
        if r.get("sport") != t["sport"] or not _contract_match(t, leg, r, line):
            continue
        sc = _t(r.get("score_as_of_utc"))
        if sc is None or latest <= sc <= placed:
            return []
    base = {k: v for k, v in strict[0].items() if k not in ("attribution_class", "reason_code", "reason",
                                                            "archive_status", "run_key")}
    links = []
    for _, r in (x for x in ok if x[0] == latest):
        price = _num(r.get("american_odds"))
        sig = _signal(r)
        if sig:
            basis, rel, seg = sig
            exact = price is not None and t["price_american"] is not None and abs(price - t["price_american"]) < 1e-9
            cls = code = "PASTE_SIGNAL_EXACT" if exact else "PASTE_SIGNAL_PRICE_DIFF"
            ev_scored = _num(r.get("ev"))
            note = None if exact or price is None else f"sheet {price:+g}, placed {t['price_american']:+g}"
        else:
            basis, rel, seg, strict_code = _not_signal(r)
            cls, code = "PASTE_SCORED_NOT_SIGNAL", "PASTE_" + strict_code
            ev_scored = _num(r.get("ev"))
            note = "model did not evaluate this side" if strict_code == "MISSING_PROBABILITY" else "against model"
        evidence = (f"quote time unknown; pasted no later than {r['score_as_of_utc']}; "
                    f"quote_status={r.get('quote_status')}; ledger_sha256={r.get('_ledger_sha')}; "
                    f"strict result {strict[0]['reason_code']}; research only, not cash")
        links.append({**base, "run_key": r["_run_key"], "run_dir": r["_run_dir"], "archive_status": ARCHIVE_STATUS,
                      "strict_reason_code": strict[0]["reason_code"], "ledger_sha256": r.get("_ledger_sha"),
                      "row_no": r.get("_row_no"), "row_source": r["_source"], "quote_id": None,
                      "release_role": r.get("release_role"), "line_scored": _num(r.get("line")),
                      "price_scored": price, "quote_as_of_utc": None, "score_as_of_utc": r["score_as_of_utc"],
                      "chronology": CHRONOLOGY, "attribution_basis": BASIS, "attribution_class": cls,
                      "reason_code": code, "reason": f"{note} | {evidence}" if note else evidence,
                      "release_id": rel, "signal_basis": basis if sig else f"NOT_SIGNAL:{basis}", "segment": seg,
                      "ev_scored": ev_scored, **expectation(r, basis, t["sport"], t["market"], t["price_american"])})
    uniq, seen = [], set()
    for lk in links:                                # D3: one link per release view
        k = (lk["release_id"], lk["segment"], lk["attribution_class"], lk["reason_code"])
        if k not in seen:
            seen.add(k)
            uniq.append(lk)
    order = {c: i for i, c in enumerate(CLASSES)}
    uniq.sort(key=lambda lk: (order[lk["attribution_class"]], lk["reason_code"] == "PASTE_MISSING_PROBABILITY",
                              lk.get("release_role") != "CHAMPION", str(lk["release_id"])))
    return uniq


__all__ = ["AGAINST_MODEL_CODES", "ARCHIVE_STATUS", "BASIS", "CHRONOLOGY", "CLASSES", "ELIGIBLE", "REASON_CODES",
           "SIGNAL_CLASSES", "SPORTS", "classify", "load_rows"]
