"""Read-only verification of a sport's published ``_current`` betsheet files (Phase G, 2026-12-28).

It opens the actual published files, not an intermediate DataFrame, and checks:

1. **pointer**: ``<SPORT>_current.json`` exists, names this sport, and names a run folder that exists.
2. **hashes**: every copy marked ``UPDATED`` has the SHA-256 the pointer recorded, and that hash equals the source file
   in the run folder, so the current copy is the sealed run's file. A ``LOCKED`` copy keeps its previous version; it
   is reported with its age, never as new.
3. **readable**: each CSV parses and each workbook opens with openpyxl.
4. **workbook = CSV**: the all-rows workbook and CSV have the same number of data rows and the same values in every
   shared cash column (cell by cell, numbers compared to the cent).
5. **receipt**: the newest cash receipt names the same run folder, and the import / link run the sheet's own cash
   columns print equal the receipt's.
6. **drive**: the Drive copies (when the folder is reachable) have the same hashes as the local copies. That shows the
   local Drive folder holds the right files; cloud upload is not observable here and is reported ``NOT_VERIFIED``.

Statuses: PASS, FAIL, PARTIAL (some checks could not run), NO_PUBLICATION. Ticket references are never read or written.
"""
from __future__ import annotations

import csv
import hashlib
import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

VERSION = "gambling.ops.verify_publication/1"
CASH_HINTS = ("cash", "4w", "ytd")
IMPORT_COLUMNS = ("nba_cash_import_id", "nfl_cash_import_id", "nhl_cash_import_id", "Cash import", "cash_import_id")
LINK_COLUMNS = ("nba_cash_link_run_id", "nfl_cash_link_run_id", "nhl_cash_link_run_id", "Cash link run",
                "cash_link_run_id")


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
    with the largest overlap with ``columns`` (any sheet's first text row when no columns are given)."""
    from openpyxl import load_workbook
    wb = load_workbook(path, read_only=True, data_only=True)
    try:
        best = None
        for ws in wb.worksheets:
            for i, row in enumerate(ws.iter_rows(values_only=True, max_row=5)):
                names = [str(v) if v is not None else "" for v in (row or ())]
                score = len(set(names) & set(columns)) if columns else sum(1 for n in names if n)
                key = (score, ws.max_row or 0)      # ties (a positive-EV view shares the columns): the fuller sheet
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


def _name(path_text) -> str:
    """Folder name of a path written on Windows or POSIX."""
    from pathlib import PureWindowsPath
    t = str(path_text or "")
    p = PureWindowsPath(t) if "\\" in t else Path(t)
    if p.name == "daily_betsheet":         # NCAAFB publishes from <run>/daily_betsheet
        p = p.parent
    return p.name if t else ""


def _norm(v):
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


def _age_hours(path: Path, now: datetime) -> Optional[float]:
    try:
        return round((now.timestamp() - path.stat().st_mtime) / 3600, 1)
    except OSError:
        return None


def verify(data_dir: Path, sport: str, *, drive_daily: Optional[Path] = None, now: Optional[datetime] = None) -> dict:
    now = now or datetime.now(timezone.utc)
    sport = sport.upper()
    sport_dir = Path(data_dir) / "daily" / sport
    out = dict(format=VERSION, sport=sport, checked_utc=now.replace(microsecond=0).isoformat(), checks={},
               failures=[], warnings=[])
    pointer = _read_json(sport_dir / f"{sport}_current.json")
    if not pointer:
        return dict(out, status="NO_PUBLICATION", failures=["no current-copy pointer"])
    run_dir = Path(str(pointer.get("run_dir") or ""))
    run_name = _name(pointer.get("run_dir"))
    out.update(published_run=run_name or None, published_utc=pointer.get("published_utc"))
    ok = pointer.get("sport") in (None, sport) and run_name != ""
    out["checks"]["pointer"] = "PASS" if ok else "FAIL"
    if not ok:
        out["failures"].append("pointer names another sport or no run")
    run_present = run_dir.is_dir()
    if not run_present:
        out["warnings"].append("run folder not reachable from here; source-hash check skipped")

    files = pointer.get("files") or {}
    hash_ok, readable_ok, stale = True, True, []
    for name, info in files.items():
        p = sport_dir / name
        if not p.is_file():
            hash_ok = False
            out["failures"].append(f"{name}: missing")
            continue
        if info.get("status") != "UPDATED":
            stale.append(f"{name}: {info.get('status')}, previous version kept, {_age_hours(p, now)} h old")
        elif _sha(p) != info.get("sha256"):
            hash_ok = False
            out["failures"].append(f"{name}: hash differs from the pointer")
        if run_present and info.get("source"):
            src = run_dir / _name(info["source"])
            if src.is_file() and info.get("status") == "UPDATED" and _sha(src) != _sha(p):
                hash_ok = False
                out["failures"].append(f"{name}: differs from the sealed run's {src.name}")
        try:
            if name.endswith(".csv"):
                _csv_rows(p)
            elif name.endswith(".xlsx"):
                _xlsx_rows(p)
        except Exception as exc:  # noqa: BLE001
            readable_ok = False
            out["failures"].append(f"{name}: unreadable ({type(exc).__name__})")
    out["checks"]["hashes"] = "PASS" if hash_ok else "FAIL"
    out["checks"]["readable"] = "PASS" if readable_ok else "FAIL"
    if stale:
        out["checks"]["locked_copies"] = "ATTENTION"
        out["warnings"] += stale

    csv_p, xlsx_p = sport_dir / f"{sport}_betsheet_all_current.csv", sport_dir / f"{sport}_betsheet_all_current.xlsx"
    if csv_p.is_file() and xlsx_p.is_file():
        try:
            c = _csv_rows(csv_p)
            x = _xlsx_rows(xlsx_p, list(c[0]) if c else None)
            cash_cols = [k for k in (c[0] if c else {}) if any(h in k.lower() for h in CASH_HINTS) and k in (x[0] if x else {})]
            diffs = sum(1 for a, b in zip(c, x) for k in cash_cols if _norm(a.get(k)) != _norm(b.get(k)))
            out["rows"] = len(c)
            out["cash_columns_compared"] = len(cash_cols)
            same = len(c) == len(x) and diffs == 0
            out["checks"]["workbook_equals_csv"] = "PASS" if same else "FAIL"
            if not same:
                out["failures"].append(f"workbook vs CSV: {len(x)} vs {len(c)} rows, {diffs} cash cells differ")
            if not cash_cols:
                out["warnings"].append("no cash columns in the published all-rows sheet")
                out["checks"]["cash_columns_present"] = "FAIL"
                out["failures"].append("published sheet has no cash columns")
            else:
                out["checks"]["cash_columns_present"] = "PASS"
            sheet_import = {str(r.get(k)) for r in c for k in IMPORT_COLUMNS if r.get(k) not in (None, "")}
            sheet_link = {str(r.get(k)) for r in c for k in LINK_COLUMNS if r.get(k) not in (None, "")}
            out["sheet_import_ids"], out["sheet_link_run_ids"] = sorted(sheet_import), sorted(sheet_link)
        except Exception as exc:  # noqa: BLE001
            out["checks"]["workbook_equals_csv"] = "NOT_RUN"
            out["warnings"].append(f"workbook/CSV comparison failed: {type(exc).__name__}: {exc}"[:200])
    else:
        out["checks"]["workbook_equals_csv"] = "NOT_APPLICABLE"

    receipt = _read_json(Path(data_dir) / "reports" / "cash_receipts" / sport / "latest.json")
    if receipt is None:
        out["checks"]["receipt"] = "NOT_RUN"
        out["warnings"].append("no cash receipt for this sport yet")
    else:
        same_run = receipt.get("run_folder") == run_name
        ids_ok = True
        if out.get("sheet_import_ids") and receipt.get("accounts_import_id") is not None:
            ids_ok = out["sheet_import_ids"] == [str(receipt["accounts_import_id"])]
        if out.get("sheet_link_run_ids") and receipt.get("accounts_link_run_id") is not None:
            ids_ok = ids_ok and out["sheet_link_run_ids"] == [str(receipt["accounts_link_run_id"])]
        out["checks"]["receipt"] = "PASS" if same_run and ids_ok else "FAIL"
        if not same_run:
            out["failures"].append(f"newest receipt is for run {receipt.get('run_folder')}, not the published run")
        if not ids_ok:
            out["failures"].append("sheet import/link run differs from the receipt")
        out["receipt_freshness_status"] = receipt.get("freshness_status")

    from gambling.pipeline.current_copy import DRIVE_DAILY
    root = drive_daily or (Path(os.environ["GAMBLING_DRIVE_DAILY"]) if os.environ.get("GAMBLING_DRIVE_DAILY")
                           else (DRIVE_DAILY if os.name == "nt" else None))
    if root is not None and Path(root).exists() and files:
        bad = [n for n in files if not (Path(root) / sport / n).is_file()
               or _sha(Path(root) / sport / n) != _sha(sport_dir / n)]
        out["checks"]["drive_copy"] = "PASS" if not bad else "FAIL"
        if bad:
            out["failures"].append(f"Drive copy differs or missing: {', '.join(sorted(bad))}")
        out["cloud_sync"] = "NOT_VERIFIED"
    else:
        out["checks"]["drive_copy"] = "NOT_RUN"

    vals = set(out["checks"].values())
    out["status"] = "FAIL" if "FAIL" in vals else ("PARTIAL" if vals & {"NOT_RUN"} else "PASS")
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
    print(json.dumps([{k: r.get(k) for k in ("sport", "status", "published_run", "checks", "failures")}
                      for r in results], indent=1, default=str))
    return 0 if all(r["status"] in ("PASS", "NO_PUBLICATION") for r in results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
