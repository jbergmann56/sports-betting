"""Read-only NBA scheduled-run checks. The report is outside the sealed run."""
import argparse
import json
import re
from datetime import date, datetime, timedelta
from html import escape
from pathlib import Path

from .common import CENTRAL, sha
from .nba import reproduce_nba_run
from .run_archive import verify


def classified_attempts(log, annotations):
    """One post-07:00 slot for the daily task (no retries). Preserve every attempt."""
    occupied = set()
    for block in re.split(r"(?m)^==== ", log)[1:]:
        header, _, body = block.partition("\n")
        stamp = re.search(r"\b\d{2}/\d{2}/\d{4}\b", header)
        if not stamp:
            continue
        day = datetime.strptime(stamp[0], "%m/%d/%Y").date()
        code = re.search(r"(?m)^exit (\d+)", block)
        run = re.search(r"NBA run (\d{8}T\d{6}Z):", block)
        capture = re.search(r'"run_id":\s*"(\d{8}T\d{6}Z_\w+)"', block)
        start = header.split("====")[0].strip()
        clock = re.search(r"\b(\d{1,2}):\d{2}", start)
        marker = re.fullmatch(r"\[nba-origin\] (daily|manual)", body.partition("\n")[0].strip())
        cid = capture[1] if capture else ""
        origin = marker[1] if marker else "legacy"
        note = annotations.get((start, cid)) if origin == "legacy" else None
        if note or origin == "manual":
            label = "Manual"
        elif origin == "daily" and (not clock or int(clock[1]) < 7 or day in occupied):
            label = "Extra"
        else:
            label = "Daily" if origin == "daily" else "Legacy"
            occupied.add(day)
        attempt = day, code[1] if code else "incomplete", run[1] if run else "", cid
        yield attempt, label, start, note or ""


def attempts(log):
    for attempt, *_ in classified_attempts(log, {}):
        yield attempt


def inspect(data, day, code, run, capture, backup=None):
    row = dict(Date=str(day), Run=run, Exit=code, Capture="missing", Source="local", Scoring="unchecked",
               Archive="unchecked", Replay="unchecked", Result="BLOCKED", Detail="")
    try:
        if not capture:
            return row
        source = data / "captures" / capture
        if backup and not source.exists():
            source = backup / "captures" / capture
            row["Source"] = "backup capture"
        receipt = json.loads((source / "manifest.json").read_text())
        if receipt["run_id"] != capture or receipt["sports"]["NBA"]["status"] != "OK":
            return row
        row["Capture"] = "OK"
        if not run:
            return row
        folder = data / "daily" / "NBA" / "runs" / str(day) / run
        if backup and not folder.exists():
            folder = backup / folder.relative_to(data)
            row["Source"] = "backup run"
        if not folder.is_dir():
            row["Archive"] = "missing"
            return row
        row["Archive"] = verify(folder)["status"]
        if row["Archive"] != "INTACT":
            return row
        m = json.loads((folder / "manifest.json").read_text())
        sheet = m["sheet"]
        if (m["run_id"] != run or m["run_date_ct"] != str(day) or not m["dates"]
                or set(m["dates"]) != set(m["slates"]) or sheet["validation_problems"]
                or sheet["rows"] <= 0 or sheet["rows"] != sum(s["v1"] for s in m["slates"].values())
                or sha(folder / "betsheet_v1.csv") != sheet["csv_sha256"]):
            return row
        row["Scoring"] = f'{sheet["rows"]} rows'
        skipped = m.get("dates_not_scored", {})
        row["Detail"] = "; ".join(f"{d} {reason}" for d, reason in skipped.items())
        digest = sha(source / "quotes.csv")
        for slate in m["dates"]:
            date.fromisoformat(slate)
            sub = folder / "slates" / slate
            meta = json.loads((sub / "manifest.json").read_text())
            if (meta["inputs"]["board"]["source_kind"] != "PUBLIC_FEED_CAPTURE"
                    or meta["inputs"]["capture_quotes_csv"]["sha256"] != digest
                    or sha(sub / "inputs" / "capture_quotes.csv") != digest):
                row["Capture"] = "mismatch"
                return row
            result = reproduce_nba_run(sub)
            if (result.get("result") != "REPRODUCED" or result.get("archive") != "INTACT"
                    or any(result.get(model + "_" + field) not in ("IDENTICAL", "WITHIN_1E-9")
                           for model in ("R4", "R3") for field in ("features", "forecasts"))):
                row.update(Replay="incomplete", Detail=f"{slate} {result.get('result', 'input check failed')}")
                return row
        row["Replay"] = "REPRODUCED"
        if code == "0" and all(d > str(day) and reason.startswith("NO_PRICED_GAME") for d, reason in skipped.items()):
            row["Result"] = "CLEAN"
    except Exception as exc:
        row["Detail"] = f"{type(exc).__name__}: {exc}"
    return row


def dashboard(data, today, backup=None):
    log = (data / "logs" / "morning.log").read_text(encoding="utf-8", errors="replace")
    path = data / "logs" / "nba-manual-attempts.jsonl"
    annotations = {}
    if path.is_file():
        for line in path.read_text(encoding="utf-8-sig").splitlines():
            if line.strip():
                entry = json.loads(line)
                if entry["start"] and entry["capture"] and entry["reason"]:
                    annotations[entry["start"], entry["capture"]] = entry["reason"]
    runs = list(classified_attempts(log, annotations))
    rows, streak = [], 0
    for i in range(7):
        day = today - timedelta(days=i)
        daily = []
        for attempt, label, start, note in runs:
            if attempt[0] != day:
                continue
            row = inspect(data, *attempt, backup=backup)
            row.update(Attempt=label, Start=start, CaptureID=attempt[3])
            if note:
                row["Detail"] = " ".join(filter(None, [note, row.get("Detail")]))
            rows.append(row)
            if label in ("Daily", "Legacy"):
                daily.append(row)
        if not daily:
            rows.append(dict(inspect(data, day, "missing", "", ""), Attempt="Missing", Start="", CaptureID=""))
        if i == streak and daily and all(r["Result"] == "CLEAN" for r in daily):
            streak += 1
    return rows, streak


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=Path("data"))
    parser.add_argument("--through", type=date.fromisoformat, default=datetime.now(CENTRAL).date())
    parser.add_argument("--backup", type=Path, help="Optional read-only run_archive mirror")
    args = parser.parse_args()
    rows, streak = dashboard(args.data, args.through, args.backup)
    directory = args.data / "reports" / "nba-certification"
    directory.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(CENTRAL)
    title = f"NBA morning verification · {streak}/7 consecutive clean days"
    columns = ("Start", "Attempt", "Result", "Exit", "Capture", "Scoring", "Archive", "Replay",
               "Source", "Run", "CaptureID", "Detail")
    for row in rows:
        row["Start"] = row["Start"] or row["Date"]
    body = "".join("<tr>" + "".join(f"<td>{escape(str(row[k]))}</td>" for k in columns) + "</tr>" for row in rows)
    head = "".join(f"<th>{k}</th>" for k in columns)
    page = f"""<!doctype html><meta charset=utf-8><title>{title}</title>
<style>body{{font:15px system-ui;color:#17334b;margin:3vw}}table{{border-collapse:collapse}}
td,th{{text-align:left;padding:10px;border-bottom:1px solid #ccd9dc}}th{{background:#e3f3ef}}</style>
<h1>{title}</h1><p>Through {args.through} CT · Checked {stamp.isoformat(timespec='seconds')}</p>
<table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>
<p>Daily and unmarked legacy attempts count. Manual and extra launches are audit only.
A missing or failed scheduled morning breaks the streak.
Replay checks both releases' forecasts and features. Seven days trigger review only.</p>"""
    report = directory / f"{stamp:%Y%m%dT%H%M%S%f}.html"
    report.write_text(page, encoding="utf-8")
    (directory / "latest.html").write_text(page, encoding="utf-8")
    print(title, report)
    for row in rows:
        print(row)


if __name__ == "__main__":
    main()
