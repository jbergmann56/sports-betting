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


def attempts(log):
    for block in re.split(r"(?m)^==== ", log)[1:]:
        stamp = re.search(r"\b\d{2}/\d{2}/\d{4}\b", block.splitlines()[0])
        if not stamp:
            continue
        day = datetime.strptime(stamp[0], "%m/%d/%Y").date()
        code = re.search(r"(?m)^exit (\d+)", block)
        run = re.search(r"NBA run (\d{8}T\d{6}Z):", block)
        capture = re.search(r'"run_id":\s*"(\d{8}T\d{6}Z_\w+)"', block)
        yield day, code[1] if code else "incomplete", run[1] if run else "", capture[1] if capture else ""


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
    runs = list(attempts(log))
    rows, streak = [], 0
    for i in range(7):
        day = today - timedelta(days=i)
        daily = [inspect(data, *r, backup=backup) for r in runs if r[0] == day]
        rows.extend(daily or [inspect(data, day, "missing", "", "")])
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
    body = "".join("<tr>" + "".join(f"<td>{escape(str(v))}</td>" for v in row.values()) + "</tr>" for row in rows)
    head = "".join(f"<th>{k}</th>" for k in rows[0])
    page = f"""<!doctype html><meta charset=utf-8><title>{title}</title>
<style>body{{font:15px system-ui;color:#17334b;margin:3vw}}table{{border-collapse:collapse}}
td,th{{text-align:left;padding:10px;border-bottom:1px solid #ccd9dc}}th{{background:#e3f3ef}}</style>
<h1>{title}</h1><p>Through {args.through} CT · Checked {stamp.isoformat(timespec='seconds')}</p>
<table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>
<p>Morning batch log only. Every attempt must pass. Missing days break the streak.
Replay checks both releases' forecasts and features. Seven days trigger review only.</p>"""
    report = directory / f"{stamp:%Y%m%dT%H%M%S%f}.html"
    report.write_text(page, encoding="utf-8")
    (directory / "latest.html").write_text(page, encoding="utf-8")
    print(title, report)
    for row in rows:
        print(row)


if __name__ == "__main__":
    main()
