"""All-sport operational health summary, generated from machine-readable records (2026-12-28).

Sources, read only: each sport's newest cash reconciliation receipt (``data/reports/cash_receipts/<SPORT>/latest.json``,
gambling.accounts.freshness), its current-copy pointer (``data/daily/<SPORT>/<SPORT>_current.json``), its capture
status (``data/daily/<SPORT>/capture_status.json``) and free disk space.

Written to ``data/daily/_status/health.json`` and ``health.md``, plus sanitized per-sport receipts in
``data/daily/_status/cash_receipts/``. The morning NBA task's existing robocopy carries ``data/daily`` to
``G:\\My Drive\\Analytics\\Gambling\\run_archive\\daily``. When that Drive folder is present, the summary is also
copied straight to ``G:\\My Drive\\Analytics\\Gambling\\operational_status`` after every run, so intraday results
show without waiting for the next morning.

The summary holds no ticket references and no local paths (folder names only). It carries account-level cash totals,
which stay in the private Drive reporting location, never in GitHub. Nothing here decides or changes a status: it
reports what the receipts say, and a missing record is shown as missing, never as success.
"""
from __future__ import annotations

import json
import os
import re
import shutil
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from gambling.ops import RUN_STAMP, run_identity

VERSION = "gambling.ops.health/2"
SPORTS = ("NBA", "NFL", "NHL", "NCAAFB", "NCAABB", "MLB")
DRIVE = Path(r"G:\My Drive\Analytics\Gambling\operational_status")
PATHY = re.compile(r"(?<![A-Za-z])[A-Za-z]:[\\/][^\"',;]*|/(?:home|Users|mnt|sessions)/[^\"',;]*")
STALE_HOURS = 30


def _read(p: Path) -> Optional[dict]:
    try:
        return json.loads(Path(p).read_text(encoding="utf-8-sig"))
    except (OSError, ValueError):
        return None


def sanitize(obj):
    """Folder names instead of local paths, everywhere in a JSON-like value."""
    if isinstance(obj, dict):
        return {k: sanitize(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [sanitize(v) for v in obj]
    if isinstance(obj, str) and PATHY.search(obj):
        return PATHY.sub(lambda m: Path(m.group(0).replace("\\", "/")).name or "<path>", obj)
    return obj


def _age_hours(iso: Optional[str], now: datetime) -> Optional[float]:
    try:
        t = datetime.fromisoformat(str(iso).replace("Z", "+00:00"))
    except (TypeError, ValueError):
        return None
    return round((now - t.astimezone(timezone.utc)).total_seconds() / 3600, 1) if t.tzinfo else None


def sport_health(data_dir: Path, sport: str, now: datetime) -> dict:
    daily = Path(data_dir) / "daily" / sport
    publication = _read(Path(data_dir) / "daily" / "_status" / f"publication_{sport}.json")
    receipt = _read(Path(data_dir) / "reports" / "cash_receipts" / sport / "latest.json")
    current = _read(daily / f"{sport}_current.json")
    capture = _read(daily / "capture_status.json")
    out = dict(sport=sport)
    if sport == "MLB":
        return dict(out, status="UNSUPPORTED", reason="no MLB pipeline in this repository")
    if current:
        files = current.get("files") or {}
        out.update(published_run=run_identity(current.get("run_dir")) or None,
                   published_utc=current.get("published_utc"),
                   published_age_hours=_age_hours(current.get("published_utc"), now),
                   published_file_states=sorted({v.get("status") for v in files.values()}),
                   published_files=len(files))
    else:
        out["published_run"] = None
    if capture:
        out.update(last_capture_state=capture.get("state"), last_capture_step=capture.get("step"),
                   last_capture_utc=capture.get("checked_utc"), last_capture_mode=capture.get("mode"),
                   last_good_sheet=Path(str(capture.get("last_good_run") or "")).name or None)
    if receipt:
        out.update({k: receipt.get(k) for k in (
            "run_id", "slate_date", "run_mode", "generated_at_utc", "application_commit", "freshness_status",
            "reconciliation_status", "accounts_import_id", "accounts_link_run_id", "accounts_coverage_end",
            "latest_backup", "latest_weekly_export_date", "four_week_start", "four_week_end", "four_week_bets",
            "four_week_cash_pnl", "ytd_start", "ytd_bets", "ytd_cash_pnl", "warnings")})
        out["receipt_age_hours"] = _age_hours(receipt.get("generated_at_utc"), now)
    exceptions = []
    if not receipt:
        exceptions.append("no cash reconciliation receipt yet")
    elif receipt.get("freshness_status") not in ("CURRENT", "CURRENT_DATABASE_EXPORT_LAG"):
        exceptions.append(f"cash history {receipt.get('freshness_status')}")
    if not current:
        exceptions.append("no current-copy pointer")
    elif (out.get("published_age_hours") or 0) > STALE_HOURS:
        exceptions.append(f"current copy is {out['published_age_hours']} h old")
    receipt_run = run_identity(receipt.get("run_folder")) if receipt else None
    if receipt and not RUN_STAMP.match(receipt_run or "") and receipt.get("run_id"):
        receipt_run = run_identity(receipt["run_id"]) or receipt_run   # older receipts stored a sub-folder's name
    if receipt:
        out["receipt_run"] = receipt_run
    if current and receipt and out.get("published_run") and receipt_run and out["published_run"] != receipt_run:
        exceptions.append("current copy and newest receipt name different runs")
    if capture and capture.get("state") == "FAILED":
        exceptions.append("last capture FAILED")
    # Fully healthy needs a PASSED publication check of this very publication, made after it was published.
    if publication:
        out.update(publication_check=publication.get("status"), publication_checked_utc=publication.get("checked_utc"),
                   publication_checks=publication.get("checks"), publication_run=publication.get("published_run"))
    else:
        out["publication_check"] = "NOT_RUN"
    if current:
        checked, published = publication and publication.get("checked_utc"), out.get("published_utc")
        if not publication:
            exceptions.append("publication not verified yet")
        elif publication.get("published_run") != out.get("published_run") or (
                checked and published and _age_hours(published, now) is not None
                and _age_hours(checked, now) is not None and _age_hours(checked, now) > _age_hours(published, now)):
            exceptions.append(f"publication check is for {publication.get('published_run')}, not the current "
                              f"publication {out.get('published_run')}")
        elif publication.get("status") == "FAIL":
            exceptions += [f"publication: {x}" for x in publication.get("failures") or []] or ["publication FAILED"]
        elif publication.get("status") != "PASS":
            exceptions.append(f"publication {publication.get('status')}: "
                              + "; ".join(publication.get("unverifiable") or ["not every check could run"]))
    out["exceptions"] = exceptions
    out["status"] = "OK" if not exceptions else "ATTENTION"
    return out


def build(data_dir: Path, now: Optional[datetime] = None) -> dict:
    now = now or datetime.now(timezone.utc)
    try:
        usage = shutil.disk_usage(Path(data_dir))
        disk = dict(free_gb=round(usage.free / 1e9, 2), total_gb=round(usage.total / 1e9, 1))
    except OSError:
        disk = dict(free_gb=None)
    return sanitize(dict(format=VERSION, generated_utc=now.replace(microsecond=0).isoformat(), disk=disk,
                         note="Generated from receipts, current-copy pointers and capture status. A pending or "
                              "missing record is never reported as success.",
                         sports=[sport_health(data_dir, s, now) for s in SPORTS]))


def markdown(h: dict) -> str:
    lines = [f"# Betsheet operational health · {h['generated_utc']}", "",
             f"Free disk: {h['disk'].get('free_gb')} GB", "",
             "| Sport | Status | Published run | Published UTC | Publication check | Receipt run | Cash freshness "
             "| Export reconciliation | Import / link run | Coverage end | Runtime | Exceptions |",
             "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    for s in h["sports"]:
        lines.append("| " + " | ".join(str(x if x not in (None, "") else "—") for x in (
            s["sport"], s.get("status"), s.get("published_run"), s.get("published_utc"), s.get("publication_check"),
            s.get("run_id"),
            s.get("freshness_status"), s.get("reconciliation_status"),
            f"{s.get('accounts_import_id')} / {s.get('accounts_link_run_id')}" if s.get("accounts_import_id") else None,
            s.get("accounts_coverage_end"), (s.get("application_commit") or "")[:8] or None,
            "; ".join(s.get("exceptions") or []) or s.get("reason"))) + " |")
    return "\n".join(lines) + "\n"


def _replace(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f".{path.name}.tmp")
    tmp.write_text(text, encoding="utf-8")
    os.replace(tmp, path)


def write(data_dir: Path, drive: Optional[Path] = None, now: Optional[datetime] = None,
          verify_sport: Optional[str] = None) -> dict:
    """Write the summary locally and, when the Drive folder exists, to Drive. With ``verify_sport``, first verify that
    sport's published files (gambling.ops.verify_publication) and keep the result. Never raises."""
    result = {"local": None, "drive": None}
    try:
        local = Path(data_dir) / "daily" / "_status"
        if verify_sport:
            from gambling.ops.verify_publication import verify
            pub = verify(Path(data_dir), verify_sport, now=now)
            _replace(local / f"publication_{verify_sport.upper()}.json", json.dumps(sanitize(pub), indent=2, default=str))
            result["publication"] = {k: pub.get(k) for k in ("status", "failures")}
        h = build(data_dir, now)
        _replace(local / "health.json", json.dumps(h, indent=2, default=str))
        _replace(local / "health.md", markdown(h))
        for s in SPORTS:
            rec = _read(Path(data_dir) / "reports" / "cash_receipts" / s / "latest.json")
            if rec:
                _replace(local / "cash_receipts" / f"{s}_latest.json", json.dumps(sanitize(rec), indent=2, default=str))
        result["local"] = "WRITTEN"
        from gambling.ops import operational
        env = os.environ.get("GAMBLING_OPERATIONAL_STATUS")
        target = drive if drive is not None else (Path(env) if env else (
            DRIVE if operational(data_dir) and DRIVE.parent.exists() else None))
        if target is not None:
            from gambling.ops import disk
            if disk.check(Path(data_dir)).get("status") == "BLOCKED":
                result["drive"] = "SKIPPED_DISK"
            else:
                for p in [local / "health.json", local / "health.md", *sorted(local.glob("publication_*.json")),
                          *sorted((local / "cash_receipts").glob("*.json"))]:
                    rel = p.relative_to(local)
                    _replace(Path(target) / rel, p.read_text(encoding="utf-8"))
                result["drive"] = "WRITTEN_LOCAL_DRIVE_FOLDER (cloud sync not verified)"
    except Exception as exc:  # noqa: BLE001 - a status page must never fail a run
        result["error"] = f"{type(exc).__name__}: {exc}"
    return result


def main(argv=None) -> int:
    import argparse
    ap = argparse.ArgumentParser(description="Write the all-sport operational health summary")
    ap.add_argument("--data", default="data")
    ap.add_argument("--drive", default=None, help="override the Drive folder (default: operational_status on G:)")
    a = ap.parse_args(argv)
    r = write(Path(a.data), Path(a.drive) if a.drive else None)
    print(json.dumps(r))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
