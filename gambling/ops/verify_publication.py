"""Read-only verification of a sport's published ``_current`` betsheet files (Phase G; corrected 2026-12-29).

It opens the actual published files, not an intermediate DataFrame. Checks, each PASS / FAIL / UNVERIFIABLE /
NOT_APPLICABLE:

1. **pointer**: ``<SPORT>_current.json`` exists, names this sport and a run.
2. **current_files**: every listed copy was replaced in this publication. A copy that could not be replaced (``LOCKED``)
   keeps an older version; it FAILS this check, with the file, the publication it still belongs to and its age.
3. **hashes**: every replaced copy has the SHA-256 its pointer recorded.
4. **originals**: every replaced copy has its original in the run folder, with the same SHA-256, and, when the run is
   sealed, the original is listed in ``run_archive.json`` with that hash. A missing, modified or unlisted original
   FAILS; a run folder that cannot be reached is UNVERIFIABLE (never PASS).
5. **readable**: each CSV parses and each workbook opens.
6. **workbook_equals_csv**: the workbook and the CSV it should match hold the same rows and the same value in every
   shared cash column.
7. **cash_columns_present**: the all-rows sheet has cash columns (blank with a reason is fine; absent FAILS).
8. **cash_ids**: every row that carries cash values prints a populated import ID and link run (when the sheet has those
   columns), one value each across the sheet. Rows whose cash is legitimately unavailable may be blank. A sheet with
   cash values and no ID columns is UNVERIFIABLE.
9. **receipt** / **receipt_ids**: the newest cash receipt belongs to this run, and the sheet's import ID and link run
   equal the receipt's.
10. **drive_copy**: the Drive mirror reported success for every file and the pointer, the mounted Drive copies
    hash-equal the local ones and the Drive pointer names the same run. That verifies the mounted Drive folder only;
    cloud upload is ``cloud_sync: NOT_VERIFIED``.

Overall: FAIL if any check fails; PASS only if every applicable check passed; otherwise PARTIAL (something could not
be verified, listed in ``unverifiable``). NO_PUBLICATION when there is no pointer. Ticket references are never read.
"""
from __future__ import annotations

import csv
import hashlib
import json
import os
from datetime import datetime, timezone
from pathlib import Path, PureWindowsPath
from typing import Optional

from gambling.ops import RUN_STAMP, operational, run_identity

VERSION = "gambling.ops.verify_publication/2"
CASH_HINTS = ("cash", "4w", "ytd", "four_", "year_")
VALUE_HINTS = ("bets", "pnl", "p&l")
IMPORT_COLUMNS = ("nba_cash_import_id", "nfl_cash_import_id", "nhl_cash_import_id", "Cash import", "cash_import_id")
LINK_COLUMNS = ("nba_cash_link_run_id", "nfl_cash_link_run_id", "nhl_cash_link_run_id", "Cash link run",
                "cash_link_run_id")
# (workbook, CSV it must equal) per sport; NCAAFB publishes its combined workbook beside all.csv
PAIRS = {"NCAAFB": ("betsheet_current.xlsx", "betsheet_all_current.csv"),
         "NHL": ("betsheet_pos_ev_current.xlsx", "betsheet_pos_ev_current.csv")}   # NHL publishes no all-rows workbook
DEFAULT_PAIR = ("betsheet_all_current.xlsx", "betsheet_all_current.csv")


def _sha(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def _read_json(p: Path) -> Optional[dict]:
    try:
        return json.loads(Path(p).read_text(encoding="utf-8-sig"))
    except (OSError, ValueError):
        return None


def _csv_rows(path: Path) -> list[dict]:
    with open(path, newline="", encoding="utf-8-sig") as fh:
        return list(csv.DictReader(fh))


def _xlsx_rows(path: Path, columns: Optional[list] = None) -> list[dict]:
    """Rows of the workbook sheet that holds the CSV's columns: the sheet, and header row among its first five,
    with the largest overlap with ``columns``; ties go to the fuller sheet (a positive-EV view shares the columns)."""
    from openpyxl import load_workbook
    wb = load_workbook(path, read_only=True, data_only=True)
    try:
        best = None
        for ws in wb.worksheets:
            for i, row in enumerate(ws.iter_rows(values_only=True, max_row=5)):
                names = [str(v) if v is not None else "" for v in (row or ())]
                score = len(set(names) & set(columns)) if columns else sum(1 for n in names if n)
                key = (score, ws.max_row or 0)
                if score > 1 and (best is None or key > best[0]):
                    best = (key, ws.title, i, names)
        if best is None:
            return []
        _, title, at, header = best
        out = []
        for row in wb[title].iter_rows(values_only=True, min_row=at + 2):
            if row is None or all(v in (None, "") for v in row):
                continue
            out.append({h: row[k] if k < len(row) else None for k, h in enumerate(header) if h})
        return out
    finally:
        wb.close()


def _norm(v) -> str:
    if v is None:
        return ""
    if isinstance(v, (int, float)):
        return f"{float(v):.2f}"
    s = str(v).strip()
    if s in ("None", "nan", "NaN"):
        return ""
    try:
        return f"{float(s.replace('$', '').replace(',', '')):.2f}"
    except ValueError:
        return s


def _blank(v) -> bool:
    return _norm(v) in ("", "—", "-")


def _id(v) -> str:
    """'8', '8.0' and 8 are the same ID."""
    n = _norm(v)
    return n[:-3] if n.endswith(".00") else n


def _age_hours(iso: Optional[str], now: datetime) -> Optional[float]:
    try:
        t = datetime.fromisoformat(str(iso).replace("Z", "+00:00"))
    except (TypeError, ValueError):
        return None
    return round((now - t).total_seconds() / 3600, 1) if t.tzinfo else None


def _file_name(path_text) -> str:
    t = str(path_text or "")
    return (PureWindowsPath(t) if "\\" in t else Path(t)).name


def _cash_value_columns(columns) -> list[str]:
    return [c for c in columns if any(h in c.lower() for h in CASH_HINTS) and any(h in c.lower() for h in VALUE_HINTS)
            and "status" not in c.lower() and "per_bet" not in c.lower()]


def locate_run(run_text: str, data_dir: Path) -> Path:
    """The run folder as recorded, else the same path under this data folder. Runs are recorded through a runtime's
    ``data`` junction (``...\\runtime-main-X\\data\\daily\\...``) or the main data folder; both point into it."""
    p = Path(run_text)
    if p.is_dir():
        return p
    parts = (PureWindowsPath(run_text) if "\\" in run_text else Path(run_text)).parts
    for i in range(len(parts) - 1, -1, -1):
        if parts[i].lower() == "data":
            candidate = Path(data_dir).joinpath(*parts[i + 1:])
            if candidate.is_dir():
                return candidate
            break
    return p


def check_originals(files: dict, run_dir: Path) -> tuple[str, list[str]]:
    """Every replaced copy against its original in the run folder and, when sealed, the run archive."""
    if not run_dir.is_dir():
        return "UNVERIFIABLE", [f"run folder {run_identity(run_dir)} not reachable from here; originals not checked"]
    base = run_dir.parent if run_dir.name == "daily_betsheet" and not (run_dir / "run_archive.json").is_file() \
        else run_dir
    index = _read_json(base / "run_archive.json")
    sealed = {f["path"]: f["sha256"] for f in (index or {}).get("files", []) if isinstance(f, dict)}
    problems = []
    for name, info in files.items():
        if info.get("status") != "UPDATED":
            continue
        if not info.get("source"):
            problems.append(f"{name}: pointer names no original")
            continue
        src = run_dir / _file_name(info["source"])
        if not src.is_file():
            problems.append(f"{name}: original {src.name} missing from the run")
            continue
        digest = _sha(src)
        if digest != info.get("sha256"):
            problems.append(f"{name}: original {src.name} changed since publication")
        if index is not None:
            rel = str(src.relative_to(base)).replace("\\", "/")
            if rel not in sealed:
                problems.append(f"{name}: original {rel} not in the sealed archive")
            elif sealed[rel] != digest:
                problems.append(f"{name}: original {rel} differs from the sealed archive")
    return ("FAIL" if problems else "PASS"), problems


def check_cash_ids(rows: list[dict], receipt: Optional[dict]) -> tuple[dict, list[str], list[str], dict]:
    """IDs on rows that carry cash values: populated, single-valued and equal to the receipt.
    Returns (checks, failures, unverifiable, info)."""
    checks, failures, unverifiable, info = {}, [], [], {}
    if not rows:
        return checks, failures, unverifiable, info
    cols = list(rows[0])
    value_cols = _cash_value_columns(cols)
    imp_cols = [c for c in IMPORT_COLUMNS if c in cols]
    link_cols = [c for c in LINK_COLUMNS if c in cols]
    with_cash = [r for r in rows if any(not _blank(r.get(c)) for c in value_cols)]
    all_imp = sorted({_id(r.get(c)) for r in rows for c in imp_cols if _id(r.get(c))})
    all_link = sorted({_id(r.get(c)) for r in rows for c in link_cols if _id(r.get(c))})
    info.update(rows_with_cash=len(with_cash), sheet_import_ids=all_imp, sheet_link_run_ids=all_link)
    if not with_cash:
        checks["cash_ids"] = "NOT_APPLICABLE"          # no cash values: unavailable states keep their reasons
        return checks, failures, unverifiable, info
    if not imp_cols or not link_cols:
        checks["cash_ids"] = "UNVERIFIABLE"
        unverifiable.append("sheet carries cash values but prints no import ID / link run columns")
        return checks, failures, unverifiable, info
    blanks = sum(1 for r in with_cash for c in imp_cols + link_cols if not _id(r.get(c)))
    bad = []
    if blanks:
        bad.append(f"{blanks} blank import/link IDs on rows with cash values")
    if len(all_imp) > 1 or len(all_link) > 1:
        bad.append(f"mixed IDs on the sheet: import {all_imp}, link run {all_link}")
    checks["cash_ids"] = "FAIL" if bad else "PASS"
    failures += bad
    if receipt is None:
        checks["receipt_ids"] = "UNVERIFIABLE"
        unverifiable.append("no receipt to compare the sheet's import ID and link run with")
    else:
        r_imp, r_link = _id(receipt.get("accounts_import_id")), _id(receipt.get("accounts_link_run_id"))
        if not r_imp or not r_link:
            checks["receipt_ids"] = "UNVERIFIABLE"
            unverifiable.append("receipt has no import ID / link run to compare")
        elif all_imp != [r_imp] or all_link != [r_link]:
            checks["receipt_ids"] = "FAIL"
            failures.append(f"sheet import/link run {all_imp}/{all_link} differs from the receipt {r_imp}/{r_link}")
        else:
            checks["receipt_ids"] = "PASS"
    return checks, failures, unverifiable, info


def verify(data_dir: Path, sport: str, *, drive_daily: Optional[Path] = None, now: Optional[datetime] = None) -> dict:
    now = now or datetime.now(timezone.utc)
    sport = sport.upper()
    sport_dir = Path(data_dir) / "daily" / sport
    out = dict(format=VERSION, sport=sport, checked_utc=now.replace(microsecond=0).isoformat(), checks={},
               failures=[], warnings=[], unverifiable=[])
    pointer = _read_json(sport_dir / f"{sport}_current.json")
    if not pointer:
        return dict(out, status="NO_PUBLICATION", failures=["no current-copy pointer"])
    run_text = str(pointer.get("run_dir") or "")
    run_dir = locate_run(run_text, Path(data_dir)) if run_text else Path(run_text)
    out.update(published_run=run_identity(run_text) or None, published_utc=pointer.get("published_utc"))
    ok = pointer.get("sport") in (None, sport) and bool(out["published_run"])
    out["checks"]["pointer"] = "PASS" if ok else "FAIL"
    if not ok:
        out["failures"].append("pointer names another sport or no run")

    files = pointer.get("files") or {}
    retained = []
    for name, info in files.items():
        if info.get("status") != "UPDATED":
            src = info.get("retained_from_run")
            age = _age_hours(info.get("retained_published_utc") or info.get("retained_mtime_utc"), now)
            retained.append(f"{name}: {info.get('status')}, still the copy from "
                            f"{run_identity(src) if src else 'an earlier publication'}"
                            + (f", {age} h old" if age is not None else ""))
    out["checks"]["current_files"] = "FAIL" if retained else "PASS"
    out["failures"] += retained

    hash_bad, readable_bad = [], []
    for name, info in files.items():
        p = sport_dir / name
        if not p.is_file():
            hash_bad.append(f"{name}: missing")
            continue
        if info.get("status") == "UPDATED" and _sha(p) != info.get("sha256"):
            hash_bad.append(f"{name}: hash differs from the pointer")
        try:
            if name.endswith(".csv"):
                _csv_rows(p)
            elif name.endswith(".xlsx"):
                _xlsx_rows(p)
        except Exception as exc:  # noqa: BLE001
            readable_bad.append(f"{name}: unreadable ({type(exc).__name__})")
    out["checks"]["hashes"] = "FAIL" if hash_bad else "PASS"
    out["checks"]["readable"] = "FAIL" if readable_bad else "PASS"
    out["failures"] += hash_bad + readable_bad

    status, problems = check_originals(files, run_dir)
    out["checks"]["originals"] = status
    (out["unverifiable"] if status == "UNVERIFIABLE" else out["failures"]).extend(problems)

    receipt = _read_json(Path(data_dir) / "reports" / "cash_receipts" / sport / "latest.json")
    wb_name, csv_name = PAIRS.get(sport, DEFAULT_PAIR)
    csv_p, xlsx_p = sport_dir / f"{sport}_{csv_name}", sport_dir / f"{sport}_{wb_name}"
    rows = []
    if csv_p.is_file():
        try:
            rows = _csv_rows(csv_p)
        except Exception:  # noqa: BLE001 - reported by "readable"
            rows = []
    if csv_p.is_file() and xlsx_p.is_file():
        try:
            x = _xlsx_rows(xlsx_p, list(rows[0]) if rows else None)
            shared = [k for k in (rows[0] if rows else {}) if any(h in k.lower() for h in CASH_HINTS)
                      and k in (x[0] if x else {})]
            diffs = sum(1 for a, b in zip(rows, x) for k in shared if _norm(a.get(k)) != _norm(b.get(k)))
            out.update(rows=len(rows), workbook_rows=len(x), cash_columns_compared=len(shared))
            needs_cash = bool(_cash_value_columns(list(rows[0]) if rows else []))
            same = len(rows) == len(x) and diffs == 0 and (bool(shared) or not needs_cash)
            out["checks"]["workbook_equals_csv"] = "PASS" if same else "FAIL"
            if not same:
                out["failures"].append(f"workbook vs CSV: {len(x)} vs {len(rows)} rows, {len(shared)} shared cash "
                                       f"columns, {diffs} cash cells differ")
        except Exception as exc:  # noqa: BLE001
            out["checks"]["workbook_equals_csv"] = "UNVERIFIABLE"
            out["unverifiable"].append(f"workbook/CSV comparison failed: {type(exc).__name__}: {exc}"[:200])
    else:
        out["checks"]["workbook_equals_csv"] = "UNVERIFIABLE"
        out["unverifiable"].append(f"{xlsx_p.name} or {csv_p.name} not published")
    if rows:
        has_cash = bool([k for k in rows[0] if any(h in k.lower() for h in CASH_HINTS)])
        out["checks"]["cash_columns_present"] = "PASS" if has_cash else "FAIL"
        if not has_cash:
            out["failures"].append("published sheet has no cash columns")
    checks, failures, unverifiable, info = check_cash_ids(rows, receipt)
    out["checks"].update(checks)
    out.update(info)
    out["failures"] += failures
    out["unverifiable"] += unverifiable

    if receipt is None:
        out["checks"]["receipt"] = "UNVERIFIABLE"
        out["unverifiable"].append("no cash receipt for this sport yet")
    else:
        rid = run_identity(receipt.get("run_folder"))
        if not RUN_STAMP.match(rid or "") and receipt.get("run_id"):
            # older receipts stored a sub-folder's name (NCAAFB daily_betsheet, NHL scored, an NBA slate day)
            rid = run_identity(receipt["run_id"]) or rid
        same_run = rid == out["published_run"]
        out["checks"]["receipt"] = "PASS" if same_run else "FAIL"
        if not same_run:
            out["failures"].append(f"newest receipt is for run {rid}, not the published run {out['published_run']}")
        out.update(receipt_run=rid, receipt_freshness_status=receipt.get("freshness_status"),
                   receipt_accounts_import_id=receipt.get("accounts_import_id"),
                   receipt_link_run_id=receipt.get("accounts_link_run_id"))

    mirror = pointer.get("drive_mirror") or {}
    from gambling.pipeline.current_copy import DRIVE_DAILY
    root = drive_daily or (Path(os.environ["GAMBLING_DRIVE_DAILY"]) if os.environ.get("GAMBLING_DRIVE_DAILY")
                           else (DRIVE_DAILY if operational(data_dir) else None))
    out["drive_mirror_reported"] = mirror.get("status")
    if root is None or not Path(root).exists():
        out["checks"]["drive_copy"] = "UNVERIFIABLE" if mirror.get("folder") else "NOT_APPLICABLE"
        if mirror.get("folder"):
            out["unverifiable"].append("mounted Drive folder not reachable from here")
    else:
        bad = []
        if mirror.get("status") != "WRITTEN_LOCAL_DRIVE_FOLDER" or mirror.get("pointer", "UPDATED") != "UPDATED":
            bad.append(f"Drive mirror reported {mirror.get('status')} (pointer {mirror.get('pointer')})")
        for n in files:
            d = Path(root) / sport / n
            if not d.is_file() or _sha(d) != _sha(sport_dir / n):
                bad.append(f"Drive copy of {n} differs or is missing")
        remote = _read_json(Path(root) / sport / f"{sport}_current.json")
        if not remote or run_identity(remote.get("run_dir")) != out["published_run"]:
            bad.append("Drive pointer names another run")
        out["checks"]["drive_copy"] = "FAIL" if bad else "PASS"
        out["failures"] += bad
    out["cloud_sync"] = "NOT_VERIFIED"

    vals = set(out["checks"].values())
    out["status"] = "FAIL" if "FAIL" in vals else ("PARTIAL" if "UNVERIFIABLE" in vals else "PASS")
    return out


def main(argv=None) -> int:
    import argparse
    ap = argparse.ArgumentParser(description="Verify published _current betsheet files")
    ap.add_argument("--data", default="data")
    ap.add_argument("--sport", action="append", default=None)
    ap.add_argument("--write", action="store_true", help="also write data/daily/_status/publication_<SPORT>.json")
    a = ap.parse_args(argv)
    results = [verify(Path(a.data), s) for s in (a.sport or ["NBA", "NFL", "NHL", "NCAAFB", "NCAABB"])]
    if a.write:
        for r in results:
            d = Path(a.data) / "daily" / "_status"
            d.mkdir(parents=True, exist_ok=True)
            (d / f"publication_{r['sport']}.json").write_text(json.dumps(r, indent=2, default=str), encoding="utf-8")
    print(json.dumps([{k: r.get(k) for k in ("sport", "status", "published_run", "checks", "failures", "unverifiable")}
                      for r in results], indent=1, default=str))
    return 0 if all(r["status"] in ("PASS", "NO_PUBLICATION") for r in results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
