"""Shared cash-history freshness and reconciliation check for every sport's bet sheet (2026-12-28).

Why: an older attribution package stayed in use after a newer weekly export had added a week of settled tickets.
The models were unchanged; the cash history was stale. Every sheet now checks, before its cash columns are filled,
the three places actual cash lives:

A. the operational accounts database (``data/accounts/accounts.sqlite``): authoritative for actual cash;
B. the newest valid database backup (``db_backups/db_backup_<UTC>/accounts.sqlite.xz`` + ``BACKUP_MANIFEST.json``):
   a recovery and freshness check. Its import and coverage are read from the decompressed snapshot itself (hash
   checked), never from folder names or file dates. Results are cached by the snapshot's SHA-256, so intraday runs
   do not decompress it again;
C. the newest valid weekly P&L export (``pnl_weekly/<date>/MANIFEST.json`` and its files, checksums verified): an
   independent reconciliation over its own coverage. An incomplete newest folder is skipped for the latest valid one.

Rules:
- Read only. Nothing here imports, relinks, restores, merges or overwrites a database or an export. A database
  behind a newer backup or export is reported ``STALE_DATABASE`` for the owner's established recovery/import step.
- Reconciliation is in integer cents over the export's own coverage: ticket references, sport, single/multi-leg,
  settlement time, status, result, stake and net P&L. Duplicates and missing tickets are counted; references are
  never written to a receipt.
- A cash-history problem never stops scoring or the sheet. ``signal_links`` marks the cash columns unavailable with
  the status when the database is stale or disagrees with the export; otherwise the verified values stay, with
  their coverage.

Statuses (``freshness_status``): CURRENT, CURRENT_DATABASE_EXPORT_LAG, STALE_DATABASE, STALE_ATTRIBUTION,
RECONCILIATION_MISMATCH, SOURCE_UNAVAILABLE, plus per-sport INCOMPLETE_COVERAGE, NO_VERIFIED_LINKS, UNSUPPORTED.
"""
from __future__ import annotations

import csv
import hashlib
import json
import lzma
import os
import shutil
import sqlite3
import tempfile
from contextlib import closing
from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path
from typing import Optional

from .cash_windows import CT, FIRST_EXPORT, TRACKING_START, tracked_start

VERSION = "gambling.accounts.freshness/1"
RECEIPT = "cash_reconciliation_receipt.json"
DEFAULT_BACKUPS = Path(r"G:\My Drive\Analytics\Gambling\db_backups")
DEFAULT_EXPORTS = Path(r"G:\My Drive\Analytics\Gambling\pnl_weekly")
EXPORT_FILES = ("MANIFEST.json", "tickets.csv", "ticket_sheet_links.csv", "segment_pnl.csv", "unattributed.csv",
                "lookback_pnl.csv")
# Statuses that replace a sheet's cash values. SOURCE_UNAVAILABLE means the authoritative accounts database could not
# be assessed (missing, unreadable, failed integrity check, or the check itself raised): cash is withheld, fail closed.
# An unreachable optional backup or weekly export is only a warning and never produces SOURCE_UNAVAILABLE.
BLOCKING = ("STALE_DATABASE", "RECONCILIATION_MISMATCH", "SOURCE_UNAVAILABLE")
SUPPORTED = ("NBA", "NFL", "NHL", "NCAAFB", "NCAABB")
UNSUPPORTED = {"MLB": "no MLB pipeline in this repository", "NHL Grand Salami": "aggregate wagers have no strict "
               "ticket links; cash stays unavailable (nhl_cash.GS_UNAVAILABLE)"}
SETTLED = ("SETTLED", "VOID")       # a void/push is a settled ticket with 0 net cash, never "no data"
STALE_AFTER_DAYS = 8                # one missed Tuesday export


def _utc(v) -> Optional[datetime]:
    if not v:
        return None
    try:
        t = datetime.fromisoformat(str(v).replace("Z", "+00:00"))
    except ValueError:
        return None
    return t.astimezone(timezone.utc) if t.tzinfo else None


def _sha(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _midnight(day: date) -> datetime:
    return datetime.combine(day, time.min, CT).astimezone(timezone.utc)


def last_complete_day(cutoff: Optional[datetime]) -> Optional[date]:
    """The last Central day wholly inside coverage ending at ``cutoff``."""
    if cutoff is None:
        return None
    return cutoff.astimezone(CT).date() - timedelta(days=1)   # the cutoff's own day is partial (or just begun)


def ct_day(value) -> Optional[str]:
    """Central calendar date of an ISO instant (None when unparseable)."""
    t = _utc(value)
    return t.astimezone(CT).date().isoformat() if t else None


def is_multi(t: dict) -> bool:
    """A ticket with more than one leg, or classified MULTI, is never a single-sport bet."""
    legs = t.get("legs")
    try:
        many = legs is not None and int(legs) > 1
    except (TypeError, ValueError):
        many = False
    return many or t.get("sport") == "MULTI" or t.get("market") == "MULTI"


# ---------------------------------------------------------------- A. operational database


def inspect_db(path: Path) -> dict:
    """Read-only facts about an accounts database. ``tickets`` holds the latest passed run's tickets (private;
    never written to a receipt)."""
    path = Path(path)
    out = dict(path=str(path), available=False)
    if not path.is_file():
        return dict(out, problem="accounts database not found")
    try:
        with closing(sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)) as con:
            con.row_factory = sqlite3.Row
            out["integrity"] = con.execute("PRAGMA quick_check").fetchone()[0]
            imp = con.execute("SELECT import_id, started_utc FROM import_runs ORDER BY import_id DESC LIMIT 1"
                              ).fetchone() if _has(con, "import_runs") else None
            dq = con.execute("SELECT run_id, status, started_utc FROM dq_runs ORDER BY run_id DESC LIMIT 1").fetchone()
            passed = con.execute("SELECT max(run_id) FROM dq_runs WHERE status='PASSED'").fetchone()[0]
            link = con.execute("SELECT link_run_id, accounts_run_id, created_utc, linker FROM link_runs "
                               "ORDER BY link_run_id DESC LIMIT 1").fetchone() if _has(con, "link_runs") else None
            spans = [(r[0], r[1]) for r in con.execute(
                "SELECT from_utc, to_utc FROM coverage_windows WHERE covers=1 AND status='COMPLETE' ORDER BY from_utc")]
            have = {r[1] for r in con.execute("PRAGMA table_info(c_raw_tickets)")}
            cols = [c for c in ("bovada_reference", "sport", "market", "legs", "ticket_status", "result",
                                "placed_utc", "settled_utc", "risk_cents", "net_pnl_cents") if c in have]
            tickets = [dict(r) for r in con.execute(
                f"SELECT {', '.join(cols)} FROM c_raw_tickets WHERE run_id=?", (passed,))] if passed else []
            linked = {}
            if link:
                for r in con.execute("SELECT sport, attribution_class, count(DISTINCT bovada_reference) FROM "
                                     "ticket_sheet_links WHERE link_run_id=? AND is_primary=1 GROUP BY 1, 2",
                                     (link["link_run_id"],)):
                    linked.setdefault(r[0], {})[r[1]] = r[2]
    except sqlite3.Error as exc:
        return dict(out, problem=f"unreadable: {type(exc).__name__}: {exc}")
    cover_end = max((_utc(hi) for _, hi in spans if _utc(hi)), default=None)
    settled = [t for t in tickets if t["ticket_status"] in SETTLED and _utc(t["settled_utc"])]
    out.update(
        available=True, latest_import_id=imp["import_id"] if imp else None,
        latest_import_utc=imp["started_utc"] if imp else None,
        latest_dq_run_id=dq["run_id"] if dq else None, latest_dq_status=dq["status"] if dq else None,
        latest_passed_import_id=passed, link_run_id=link["link_run_id"] if link else None,
        link_accounts_run_id=link["accounts_run_id"] if link else None, linker=link["linker"] if link else None,
        link_created_utc=link["created_utc"] if link else None,
        attribution_current=bool(link) and link["accounts_run_id"] == passed,
        coverage_spans=[[lo, hi] for lo, hi in spans], coverage_end_utc=cover_end.isoformat() if cover_end else None,
        latest_complete_settlement_date_ct=(d.isoformat() if (d := last_complete_day(cover_end)) else None),
        latest_settled_utc=max((t["settled_utc"] for t in settled), key=lambda v: _utc(v), default=None),
        missing_coverage=gaps(spans), tickets=tickets, primary_links_by_sport=linked)
    return out


def _has(con, table: str) -> bool:
    return con.execute("SELECT 1 FROM sqlite_master WHERE name=?", (table,)).fetchone() is not None


def gaps(spans, start: datetime = FIRST_EXPORT) -> list[list[str]]:
    """Uncovered periods between the tracking floor and the last covered instant."""
    out, cursor = [], start.astimezone(timezone.utc)
    for lo, hi in sorted((_utc(a), _utc(b)) for a, b in spans if _utc(a) and _utc(b)):
        if hi <= cursor:
            continue
        if lo > cursor:
            out.append([cursor.isoformat(), lo.isoformat()])
        cursor = max(cursor, hi)
    return out


# ---------------------------------------------------------------- B. database backups


def inspect_backups(root: Path, cache: Optional[Path] = None, *, min_free_bytes: int = 1 << 30) -> dict:
    """Newest valid backup: manifest present, accounts snapshot OK, .xz and snapshot SHA-256 as recorded."""
    root = Path(root)
    out = dict(root=str(root), available=False, checked=[])
    if not root.is_dir():
        return dict(out, problem="backup folder not reachable")
    memo = _load(cache)
    for folder in sorted((p for p in root.glob("db_backup_*") if p.is_dir()), reverse=True):
        note = {"folder": folder.name}
        out["checked"].append(note)
        man = folder / "BACKUP_MANIFEST.json"
        if not man.is_file():
            note["problem"] = "no BACKUP_MANIFEST.json (incomplete backup)"
            continue
        try:
            entry = json.loads(man.read_text(encoding="utf-8"))["files"]["accounts"]
        except (ValueError, KeyError, TypeError):
            note["problem"] = "manifest has no accounts entry"
            continue
        xz = folder / str(entry.get("file") or "accounts.sqlite.xz")
        if entry.get("status") != "OK" or not xz.is_file():
            note["problem"] = f"accounts snapshot {entry.get('status')}"
            continue
        if entry.get("xz_sha256") in memo:
            facts = memo[entry["xz_sha256"]]
        else:
            if _sha(xz) != entry.get("xz_sha256"):
                note["problem"] = "accounts.sqlite.xz SHA-256 differs from the manifest"
                continue
            tmp_root = Path(tempfile.gettempdir())
            if shutil.disk_usage(tmp_root).free < min_free_bytes + int(entry.get("snapshot_bytes") or 0):
                return dict(out, problem="too little free disk space to open the backup", folder=folder.name)
            with tempfile.TemporaryDirectory() as tmp:
                copy = Path(tmp) / "accounts.sqlite"
                with lzma.open(xz) as fi, open(copy, "wb") as fo:
                    shutil.copyfileobj(fi, fo, 1 << 20)
                if _sha(copy) != entry.get("snapshot_sha256"):
                    note["problem"] = "decompressed snapshot SHA-256 differs from the manifest"
                    continue
                db = inspect_db(copy)
            facts = {k: db.get(k) for k in ("latest_import_id", "latest_passed_import_id", "link_run_id",
                                             "coverage_end_utc", "latest_settled_utc", "integrity")}
            memo[entry["xz_sha256"]] = facts
            _save(cache, memo)
        return dict(out, available=True, folder=folder.name, created_utc=_created(folder), xz_sha256=entry["xz_sha256"],
                    **facts)
    return dict(out, problem="no valid backup")


def _created(folder: Path) -> Optional[str]:
    try:
        return json.loads((folder / "BACKUP_MANIFEST.json").read_text(encoding="utf-8")).get("created_utc")
    except (OSError, ValueError):
        return None


def _load(cache: Optional[Path]) -> dict:
    try:
        return json.loads(Path(cache).read_text(encoding="utf-8")) if cache else {}
    except (OSError, ValueError):
        return {}


def _save(cache: Optional[Path], memo: dict) -> None:
    if not cache:
        return
    try:
        Path(cache).write_text(json.dumps(memo, indent=1), encoding="utf-8")
    except OSError:
        pass


# ---------------------------------------------------------------- C. weekly exports


def inspect_exports(root: Path) -> dict:
    """Newest valid weekly export: every expected file present, every listed file's SHA-256 as recorded and the
    manifest's own reconciliation balanced. Incomplete newer folders are listed and skipped."""
    root = Path(root)
    out = dict(root=str(root), available=False, checked=[])
    if not root.is_dir():
        return dict(out, problem="weekly export folder not reachable")
    for folder in sorted((p for p in root.iterdir() if p.is_dir()), reverse=True):
        note = {"folder": folder.name}
        out["checked"].append(note)
        missing = [f for f in EXPORT_FILES if not (folder / f).is_file()]
        if missing:
            note["problem"] = "missing " + ", ".join(missing)
            continue
        try:
            man = json.loads((folder / "MANIFEST.json").read_text(encoding="utf-8"))
        except ValueError:
            note["problem"] = "MANIFEST.json unreadable"
            continue
        bad = [n for n, f in (man.get("files") or {}).items()
               if not (folder / n).is_file() or _sha(folder / n) != f.get("sha256")]
        if bad:
            note["problem"] = "checksum mismatch: " + ", ".join(sorted(bad))
            continue
        if not (man.get("reconciliation") or {}).get("balanced"):
            note["problem"] = "export reconciliation not balanced"
            continue
        cutoff = _utc((man.get("export") or {}).get("cutoff_utc"))
        return dict(out, available=True, folder=folder.name, created_utc=man.get("created_utc"),
                    accounts_run_id=man.get("accounts_run_id"), link_run_id=man.get("link_run_id"),
                    coverage_end_utc=cutoff.isoformat() if cutoff else None,
                    latest_complete_settlement_date_ct=(d.isoformat() if (d := last_complete_day(cutoff)) else None),
                    tickets=_read_tickets(folder / "tickets.csv"))
    return dict(out, problem="no valid weekly export")


def _cents(usd) -> Optional[int]:
    if usd in (None, ""):
        return None
    return int(round(float(usd) * 100))


def _read_tickets(path: Path) -> list[dict]:
    with open(path, newline="", encoding="utf-8") as f:
        return [dict(bovada_reference=r["bovada_reference"], sport=r.get("sport"), market=r.get("market"),
                     placed_utc=r.get("placed_utc"),
                     ticket_status=r.get("ticket_status"), result=r.get("result"), settled_utc=r.get("settled_utc"),
                     risk_cents=_cents(r.get("stake_usd")), net_pnl_cents=_cents(r.get("pnl_usd")))
                for r in csv.DictReader(f)]


# ---------------------------------------------------------------- reconciliation and status


FIELDS_COMPARED = ("sport", "ticket_status", "result", "settled_utc", "risk_cents", "net_pnl_cents", "multi")


def reconcile(db_tickets: list[dict], export_tickets: list[dict], through: Optional[datetime]) -> dict:
    """Ticket-by-ticket comparison over tickets placed at or before ``through`` (the export's coverage end)."""
    def keyed(rows):
        seen, dup = {}, 0
        for r in rows:
            placed = _utc(r.get("placed_utc")) if "placed_utc" in r else None
            if through and placed and placed > through:
                continue
            ref = r["bovada_reference"]
            if ref in seen:
                dup += 1
            seen[ref] = dict(r, multi=is_multi(r))
        return seen, dup
    a, dup_a = keyed(db_tickets)
    b, dup_b = keyed(export_tickets)
    if through:   # the export knows nothing after its cutoff; a newer database row is not "missing"
        a = {k: v for k, v in a.items() if k in b or not _utc(v.get("placed_utc")) or _utc(v["placed_utc"]) <= through}
    only_db = sorted(set(a) - set(b))
    only_export = sorted(set(b) - set(a))
    diffs = {f: 0 for f in FIELDS_COMPARED}
    for ref in set(a) & set(b):
        for f in FIELDS_COMPARED:
            x, y = a[ref].get(f), b[ref].get(f)
            if f == "settled_utc":
                x, y = _utc(x), _utc(y)
            if x != y:
                diffs[f] += 1
    settled = lambda rows: sum((r.get("net_pnl_cents") or 0) for r in rows.values() if r.get("ticket_status") in SETTLED)
    diff_cents = settled({k: a[k] for k in set(a) & set(b)}) - settled({k: b[k] for k in set(a) & set(b)})
    ok = not (only_db or only_export or dup_a or dup_b or any(diffs.values()) or diff_cents)
    return dict(status="MATCHED" if ok else "MISMATCH", compared_tickets=len(set(a) & set(b)),
                missing_in_export=len(only_db), missing_in_database=len(only_export), duplicate_in_database=dup_a,
                duplicate_in_export=dup_b, field_differences={k: v for k, v in diffs.items() if v},
                settled_pnl_difference_cents=diff_cents)


def assess(accounts_db: Path, backups: Optional[Path] = DEFAULT_BACKUPS, exports: Optional[Path] = DEFAULT_EXPORTS,
           *, cache: Optional[Path] = None, now: Optional[datetime] = None) -> dict:
    """One freshness and reconciliation verdict for the account cash every sheet uses."""
    now = now or datetime.now(timezone.utc)
    db = inspect_db(accounts_db)
    bk = inspect_backups(backups, cache) if backups else dict(available=False, problem="not configured")
    ex = inspect_exports(exports) if exports else dict(available=False, problem="not configured")
    warnings = []
    if not db["available"] or db.get("integrity") != "ok":
        return _verdict("SOURCE_UNAVAILABLE", db, bk, ex, None, warnings +
                        [db.get("problem") or f"integrity_check: {db.get('integrity')}"], now)
    db_end = _utc(db["coverage_end_utc"])
    stale = []
    if bk.get("available"):
        if (bk.get("latest_passed_import_id") or 0) > (db["latest_passed_import_id"] or 0):
            stale.append(f"backup {bk['folder']} holds passed import {bk['latest_passed_import_id']}, newer than "
                         f"the database's {db['latest_passed_import_id']}")
        if _utc(bk.get("coverage_end_utc")) and db_end and _utc(bk["coverage_end_utc"]) > db_end:
            stale.append(f"backup {bk['folder']} covers settlements to {bk['coverage_end_utc']}, past the database's "
                         f"{db['coverage_end_utc']}")
    else:
        warnings.append(f"backup not inspected: {bk.get('problem')}")
    rec = None
    if ex.get("available"):
        ex_end = _utc(ex["coverage_end_utc"])
        if (ex.get("accounts_run_id") or 0) > (db["latest_passed_import_id"] or 0) or (ex_end and db_end and ex_end > db_end):
            stale.append(f"weekly export {ex['folder']} (import {ex.get('accounts_run_id')}, coverage to "
                         f"{ex['coverage_end_utc']}) is newer than the database")
        rec = reconcile(db["tickets"], ex["tickets"], ex_end)
    else:
        warnings.append(f"weekly export not inspected: {ex.get('problem')}")
    if db_end and (now - db_end) > timedelta(days=STALE_AFTER_DAYS):
        warnings.append(f"newest account coverage ends {db['coverage_end_utc']}, more than {STALE_AFTER_DAYS} days "
                        "ago: a weekly export may be missing")
    if db["missing_coverage"]:
        warnings.append(f"{len(db['missing_coverage'])} uncovered period(s) since {FIRST_EXPORT.date()}")
    if stale:
        status = "STALE_DATABASE"
        warnings += stale
    elif not db["attribution_current"]:
        status = "STALE_ATTRIBUTION"
        warnings.append(f"latest link run {db['link_run_id']} is for import {db['link_accounts_run_id']}, not the "
                        f"latest passed import {db['latest_passed_import_id']}")
    elif rec and rec["status"] != "MATCHED":
        status = "RECONCILIATION_MISMATCH"
    elif ex.get("available") and db_end and _utc(ex["coverage_end_utc"]) and db_end > _utc(ex["coverage_end_utc"]):
        status = "CURRENT_DATABASE_EXPORT_LAG"
    else:
        status = "CURRENT"
    return _verdict(status, db, bk, ex, rec, warnings, now)


def _verdict(status, db, bk, ex, rec, warnings, now) -> dict:
    public = lambda d: {k: v for k, v in d.items() if k not in ("tickets", "checked")}
    return dict(version=VERSION, checked_utc=now.isoformat(), freshness_status=status,
                reconciliation_status=(rec or {}).get("status") or ("EXPORT_UNAVAILABLE" if not ex.get("available")
                                                                     else "NOT_RUN"),
                database=public(db), backup=dict(public(bk), checked=bk.get("checked", [])[:5]),
                weekly_export=dict(public(ex), checked=ex.get("checked", [])[:5]), reconciliation=rec,
                warnings=warnings, _tickets=db.get("tickets") or [])


# ---------------------------------------------------------------- per-sport account cash


CANONICAL_BASIS = "MONDAY_SUNDAY"   # the accounting convention (weekly_report.report_week, attribution-spec)
WEEK_BASES = {
    # Research comparison only. 28 complete CT days ending on the last complete settlement day before the cutoff. With Tuesday exports these
    # are Tuesday-Monday weeks. This basis reproduces the owner's NHL Dec 22 benchmark (Nov 24 - Dec 21).
    "LAST_COMPLETE_DAY": "four 7-day CT blocks ending on the last complete settlement day before the cutoff",
    # The attributed sheet columns (cash_windows.windows) and the weekly export's report week.
    "MONDAY_SUNDAY": "four complete Monday-Sunday CT weeks before the cutoff's own week",
}


def four_week_end(cutoff: datetime, basis: str = CANONICAL_BASIS) -> date:
    from .weekly_report import report_week
    if basis == "MONDAY_SUNDAY":
        return report_week(cutoff)[1]
    if basis == "LAST_COMPLETE_DAY":
        return last_complete_day(cutoff)
    raise ValueError(f"unknown week basis {basis!r}")


def sport_cash(verdict: dict, sport: str, *, as_of: Optional[datetime] = None,
               basis: str = CANONICAL_BASIS) -> dict:
    """Account-level single-ticket cash for one sport (every settled ticket of that sport, attributed or not):
    rolling four weeks and tracked YTD, each week reconciled into the four-week total. Each ticket counts once;
    voids and pushes count as settled bets at $0; multi-leg tickets are excluded from every sport and counted."""
    db = verdict["database"]
    if sport in UNSUPPORTED:
        return dict(sport=sport, status="UNSUPPORTED", reason=UNSUPPORTED[sport])
    if not db.get("available"):
        return dict(sport=sport, status="SOURCE_UNAVAILABLE")
    spans = [(_utc(lo), _utc(hi)) for lo, hi in db["coverage_spans"]]
    spans = sorted((lo, hi) for lo, hi in spans if lo and hi)
    end = _utc(db["coverage_end_utc"])
    cutoff = min(end, as_of) if as_of and end else end
    if cutoff is None:
        return dict(sport=sport, status="INCOMPLETE_COVERAGE", reason="no covered export window")
    last = four_week_end(cutoff, basis)
    weeks = [(last - timedelta(days=27 - 7 * i), last - timedelta(days=21 - 7 * i)) for i in range(4)]
    year_start = tracked_start(cutoff, spans).date()
    every = verdict.get("_tickets", [])
    rows = [t for t in every if t.get("sport") == sport]
    multi = sum(1 for t in every if is_multi(t))
    singles = [t for t in rows if not is_multi(t) and t["ticket_status"] in SETTLED and _utc(t["settled_utc"])]
    open_count = sum(1 for t in rows if t["ticket_status"] == "OPEN")

    def window(lo: datetime, hi: datetime, inclusive: bool) -> dict:
        if not _covers(spans, lo, hi):
            return dict(status="INCOMPLETE_COVERAGE", bets=None, pnl_cents=None)
        picked = [t for t in singles if lo <= _utc(t["settled_utc"]) and
                  (_utc(t["settled_utc"]) <= hi if inclusive else _utc(t["settled_utc"]) < hi)]
        if any(not isinstance(t["net_pnl_cents"], int) for t in picked):
            return dict(status="MISSING_SETTLEMENT_CENTS", bets=None, pnl_cents=None)
        if not picked:   # a verified zero requires a settled ticket (docs/betsheets/tracked-cash.md)
            return dict(status="NO_SETTLED_TICKETS", bets=0, pnl_cents=None, voids_or_pushes=0)
        return dict(status="VERIFIED", bets=len(picked), pnl_cents=sum(t["net_pnl_cents"] for t in picked),
                    voids_or_pushes=sum(1 for t in picked if t["ticket_status"] == "VOID"
                                        or t["result"] in ("PUSH", "VOID")))
    week_rows = [dict(start_ct=lo.isoformat(), end_ct=hi.isoformat(),
                      **window(_midnight(lo), _midnight(hi + timedelta(days=1)), False)) for lo, hi in weeks]
    four = window(_midnight(weeks[0][0]), _midnight(last + timedelta(days=1)), False)
    ytd = window(_midnight(year_start), cutoff, True)
    good = ("VERIFIED", "NO_SETTLED_TICKETS")
    internal = (four["status"] in good and all(w["status"] in good for w in week_rows)
                and sum(w["bets"] for w in week_rows) == four["bets"]
                and sum(w["pnl_cents"] or 0 for w in week_rows) == (four["pnl_cents"] or 0))
    from .sheet_links import SIGNAL_CLASSES
    linked = db.get("primary_links_by_sport", {}).get(sport, {})
    ok = four["status"] in good and ytd["status"] in good and internal
    return dict(sport=sport, view="account_cash_single_tickets", week_basis=basis,
                status="VERIFIED" if ok else next(x["status"] for x in (four, ytd, *week_rows) if x["status"] not in good),
                cutoff_utc=cutoff.isoformat(), four_week_start=weeks[0][0].isoformat(), four_week_end=last.isoformat(),
                four_week_bets=four.get("bets"), four_week_cash_pnl=_usd(four.get("pnl_cents")),
                four_week_pnl_cents=four.get("pnl_cents"),
                weeks=[dict(start_ct=w["start_ct"], end_ct=w["end_ct"], status=w["status"], bets=w.get("bets"),
                            pnl=_usd(w.get("pnl_cents")), pnl_cents=w.get("pnl_cents"),
                            voids_or_pushes=w.get("voids_or_pushes")) for w in week_rows],
                weeks_reconcile_to_four_week=internal,
                ytd_start=year_start.isoformat(), ytd_label="Tracked YTD" if year_start.year == 2026 else "YTD",
                ytd_opening_note=(f"{TRACKING_START.date()} unverified; first verified export day {FIRST_EXPORT.date()}"
                                  if year_start == FIRST_EXPORT.date() else None),
                ytd_bets=ytd.get("bets"), ytd_cash_pnl=_usd(ytd.get("pnl_cents")), ytd_pnl_cents=ytd.get("pnl_cents"),
                open_tickets=open_count, multi_leg_tickets_excluded_all_sports=multi,
                attributed_ticket_count=sum(v for k, v in linked.items() if k in SIGNAL_CLASSES),
                unattributed_ticket_count=sum(v for k, v in linked.items() if k not in SIGNAL_CLASSES))


def _usd(cents) -> Optional[float]:
    return None if cents is None else round(cents / 100, 2)


def _covers(spans, lo: datetime, hi: datetime) -> bool:
    if lo < FIRST_EXPORT.astimezone(timezone.utc) or hi < lo:
        return False
    cursor = lo
    for a, b in spans:
        if a > cursor:
            break
        cursor = max(cursor, b)
    return cursor >= hi


# ---------------------------------------------------------------- run receipts


_MEMO: dict = {}


def cached_assess(accounts_db: Path, **kw) -> dict:
    """One verdict per process and accounts-database state (path, size, mtime)."""
    p = Path(accounts_db)
    try:
        key = (str(p.resolve()), p.stat().st_size, p.stat().st_mtime_ns)
    except OSError:
        key = (str(p), None, None)
    if key not in _MEMO:
        _MEMO[key] = assess(p, backups=kw.get("backups", default_backups(p)),
                            exports=kw.get("exports", default_exports(p)), cache=kw.get("cache", _cache_for(p)))
    return _MEMO[key]


def default_backups(accounts_db: Optional[Path] = None) -> Optional[Path]:
    """``GAMBLING_DB_BACKUPS``, else the Drive backups folder, only for the operational accounts database."""
    from gambling.ops import operational
    v = os.environ.get("GAMBLING_DB_BACKUPS")
    if v:
        return Path(v)
    return DEFAULT_BACKUPS if operational(accounts_db) and DEFAULT_BACKUPS.exists() else None


def default_exports(accounts_db: Optional[Path] = None) -> Optional[Path]:
    """``GAMBLING_PNL_WEEKLY``, else the Drive weekly-export folder, only for the operational accounts database."""
    from gambling.ops import operational
    v = os.environ.get("GAMBLING_PNL_WEEKLY")
    if v:
        return Path(v)
    return DEFAULT_EXPORTS if operational(accounts_db) and DEFAULT_EXPORTS.exists() else None


def _cache_for(accounts_db: Path) -> Path:
    return Path(accounts_db).with_name("freshness_backup_cache.json")


def blocking_reason(accounts_db: Path) -> Optional[str]:
    """The status that must replace cash values on a sheet, or None. Never raises, and never stops scoring.

    Fails closed: if the assessment itself raises, cash is withheld as SOURCE_UNAVAILABLE, the same status
    ``record_run`` writes to the run's receipt."""
    try:
        v = cached_assess(accounts_db)
    except Exception:  # noqa: BLE001 - withhold cash, keep scoring
        return "SOURCE_UNAVAILABLE"
    return v["freshness_status"] if v["freshness_status"] in BLOCKING else None


def receipts_root(data_dir: Optional[Path] = None, accounts_db: Optional[Path] = None) -> Optional[Path]:
    """``data/reports/cash_receipts``: outside every sealed run folder, so a receipt never changes a run's archive
    hash, is never pinned into the model store and never enters an exchange snapshot."""
    v = os.environ.get("GAMBLING_CASH_RECEIPTS")
    if v:
        return Path(v)
    if data_dir:
        return Path(data_dir) / "reports" / "cash_receipts"
    if accounts_db:
        return Path(accounts_db).resolve().parent.parent / "reports" / "cash_receipts"
    return None


def record_run(sport: str, *, slate_date: Optional[str], run_id: Optional[str], accounts_db: Optional[Path],
               data_dir: Optional[Path] = None, run_dir: Optional[Path] = None, archive_sha256: Optional[str] = None,
               published=None, mode: Optional[str] = None, as_of: Optional[datetime] = None) -> dict:
    """Write one cash reconciliation receipt for a sheet run. Never raises; never blocks the run.

    Written to ``<receipts>/<SPORT>/<slate>/<run_id>.json`` and ``<receipts>/<SPORT>/latest.json``."""
    from gambling.ops import run_identity
    from gambling.pipeline.common import git_commit
    rec = dict(version=VERSION, sport=sport, slate_date=slate_date, run_id=run_id,
               run_folder=run_identity(run_dir) if run_dir else None, run_archive_sha256=archive_sha256,
               run_mode=mode or os.environ.get("GAMBLING_RUN_MODE", "unknown"),
               generated_at_utc=datetime.now(timezone.utc).isoformat(), application_commit=None,
               cash_check_executed=False)
    try:
        rec["application_commit"] = git_commit()
    except Exception:  # noqa: BLE001
        pass
    try:
        if sport in UNSUPPORTED:
            rec.update(freshness_status="UNSUPPORTED", reconciliation_status="NOT_RUN", warnings=[UNSUPPORTED[sport]])
        elif not accounts_db or not Path(accounts_db).is_file():
            rec.update(freshness_status="SOURCE_UNAVAILABLE", reconciliation_status="NOT_RUN",
                       warnings=["accounts database not supplied or not found; cash columns show a dash"])
        else:
            v = cached_assess(Path(accounts_db))
            db, bk, ex, r = v["database"], v["backup"], v["weekly_export"], v["reconciliation"] or {}
            cash = sport_cash(v, sport, as_of=as_of)
            rec.update(cash_check_executed=True,
                       accounts_import_id=db.get("latest_passed_import_id"), accounts_link_run_id=db.get("link_run_id"),
                       attribution_current=db.get("attribution_current"), accounts_coverage_end=db.get("coverage_end_utc"),
                       latest_complete_settlement_date_ct=db.get("latest_complete_settlement_date_ct"),
                       latest_settled_utc=db.get("latest_settled_utc"), missing_coverage=db.get("missing_coverage"),
                       latest_backup=bk.get("folder"), latest_backup_date=bk.get("created_utc"),
                       latest_backup_import_id=bk.get("latest_passed_import_id"),
                       latest_backup_coverage_end=bk.get("coverage_end_utc"),
                       latest_weekly_export_date=ex.get("folder"), weekly_export_import_id=ex.get("accounts_run_id"),
                       weekly_export_coverage_end=ex.get("coverage_end_utc"),
                       freshness_status=v["freshness_status"], reconciliation_status=v["reconciliation_status"],
                       missing_ticket_count=(r["missing_in_export"] + r["missing_in_database"]) if r else None,
                       duplicate_ticket_count=(r["duplicate_in_database"] + r["duplicate_in_export"]) if r else None,
                       reconciliation_difference_cents=r.get("settled_pnl_difference_cents") if r else None,
                       reconciliation=r or None, warnings=v["warnings"],
                       cash_columns=("UNAVAILABLE: " + v["freshness_status"]) if v["freshness_status"] in BLOCKING
                       else "VERIFIED VALUES WITH COVERAGE",
                       account_cash=cash,
                       comparison_last_complete_day_basis=dict(
                           sport_cash(v, sport, as_of=as_of, basis="LAST_COMPLETE_DAY"),
                           label="RESEARCH COMPARISON ONLY - not the canonical reporting calendar"))
            for k in ("four_week_start", "four_week_end", "four_week_bets", "four_week_cash_pnl", "ytd_start",
                      "ytd_bets", "ytd_cash_pnl", "attributed_ticket_count", "unattributed_ticket_count"):
                rec[k] = cash.get(k)
    except Exception as exc:  # noqa: BLE001 - a broken check never stops the sheet
        rec.update(freshness_status="SOURCE_UNAVAILABLE", warnings=[f"check failed: {type(exc).__name__}: {exc}"])
    rec["published_output_files"] = sorted(str(Path(p).name) for p in (published or []))
    root = receipts_root(data_dir, accounts_db)
    if root is None:
        rec["write_error"] = "no receipts folder"
        return rec
    try:
        day = root / sport.replace(" ", "_") / str(slate_date or "undated")
        day.mkdir(parents=True, exist_ok=True)
        name = f"{run_id or datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')}.json"
        body = json.dumps(rec, indent=2, default=str)
        (day / name).write_text(body, encoding="utf-8")
        (day.parent / "latest.json").write_text(body, encoding="utf-8")
        rec["receipt_path"] = str(day / name)
    except OSError as exc:
        rec["write_error"] = str(exc)
    if data_dir:   # refresh the all-sport health summary (local + Drive operational_status); never raises
        from gambling.ops import health
        rec["health_summary"] = health.write(Path(data_dir))
    return rec


def main(argv=None) -> int:
    """``python -m gambling.accounts.freshness [--sport NHL ...]``: print the verdict and per-sport account cash."""
    import argparse
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--accounts-db", default="data/accounts/accounts.sqlite")
    ap.add_argument("--backups", default=None)
    ap.add_argument("--exports", default=None)
    ap.add_argument("--sport", action="append", default=None)
    ap.add_argument("--basis", default=CANONICAL_BASIS, choices=sorted(WEEK_BASES))
    a = ap.parse_args(argv)
    v = assess(Path(a.accounts_db), backups=Path(a.backups) if a.backups else default_backups(Path(a.accounts_db)),
               exports=Path(a.exports) if a.exports else default_exports(Path(a.accounts_db)),
               cache=_cache_for(Path(a.accounts_db)))
    out = {k: v[k] for k in ("freshness_status", "reconciliation_status", "database", "backup", "weekly_export",
                             "reconciliation", "warnings")}
    out["database"] = {k: x for k, x in out["database"].items() if k != "path"}
    out["sports"] = {s: sport_cash(v, s, basis=a.basis) for s in (a.sport or list(SUPPORTED))}
    print(json.dumps(out, indent=2, default=str))
    return 0 if v["freshness_status"] not in BLOCKING else 2


if __name__ == "__main__":
    raise SystemExit(main())
