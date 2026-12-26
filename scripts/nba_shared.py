"""Shared assistant delivery adapter. No forecast, eligibility, Kelly or settlement calculations."""
import argparse
import csv
import hashlib
import io
import json
import os
import re
import subprocess
import sys
import tempfile
from contextlib import redirect_stdout
from datetime import date, datetime
from pathlib import Path


def require(value, message):
    if not value:
        raise ValueError(message)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def capture_csv(path):
    """A capture seal covers the board and response bodies. Also bind the derived CSV to that board."""
    from gambling.db.ingest import load_capture
    path = Path(path)
    require(path.is_dir() or path.name == "quotes.csv", "Expected capture directory or quotes.csv")
    folder = path if path.is_dir() else path.parent
    cap = load_capture(folder)
    require(cap.manifest["sports"]["NBA"]["status"] == "OK", "Invalid NBA capture")
    fields = ("market", "side", "selection", "line", "odds_american", "odds_decimal", "quote_status",
              "status_detail", "market_id", "outcome_id", "price_id")
    expected = []
    for event in cap.board:
        prov = event["provenance"] or {}
        for q in event["quotes"]:
            row = {k: event[k] for k in ("sport", "event_id", "description", "start_utc")}
            row.update(live=int(event["live"]), physical_game=int(event["physical_game"]),
                       snapshot_as_of_utc=prov.get("snapshot_as_of_utc"), cdn_age_seconds=prov.get("cdn_age_seconds"),
                       source_attempt_id=prov.get("attempt_id"), source_variant=prov.get("variant"))
            row.update({k: q.get(k) for k in fields})
            expected.append({k: "" if v is None else str(v) for k, v in row.items()})
    with (folder / "quotes.csv").open(encoding="utf-8-sig", newline="") as f:
        require(expected and list(csv.DictReader(f)) == expected, "Quotes differ from the captured board")
    return folder / "quotes.csv"


def run_folder(runs, key):
    from gambling.pipeline.common import CENTRAL
    require(re.fullmatch(r"\d{8}T\d{6}Z", key), "Invalid run ID")
    day = datetime.fromisoformat(key).astimezone(CENTRAL).date()
    return runs / str(day) / key


def read_run(folder):
    from gambling.pipeline.run_archive import verify
    require(verify(folder)["status"] == "INTACT", f"Unverified run {folder}")
    manifest = json.loads((folder / "manifest.json").read_bytes())
    sheet = manifest["sheet"]
    ledger = folder / "betsheet_v1.json"
    require(sha(ledger) == sheet["json_sha256"], "Ledger hash mismatch")
    data = json.loads(ledger.read_bytes())
    require(data["run_id"] == manifest["run_id"] == folder.name and manifest["sport"] == "NBA"
            and data["contract"] == "betsheet_run_v1" and len(data["rows"]) == sheet["rows"],
            "Ledger identity or count mismatch")
    for day, slate in manifest["slates"].items():
        child = folder / "slates" / date.fromisoformat(day).isoformat()
        require(verify(child)["status"] == "INTACT" and
                sha(child / "manifest.json") == slate["manifest_sha256"], "Unverified slate " + day)
    require(sum(s["rows"] for s in manifest["slates"].values()) == len(data["rows"]),
            "Slate count mismatch")
    return manifest, data["rows"]


def removed_rows(folder, manifest):
    from gambling.pipeline import nba_v1, run_archive
    expected = manifest["sheet"].get("removed_signals_off_board", [])
    if not expected:
        return []
    removed = []
    for day, slate in manifest["slates"].items():
        if not slate.get("previous"):
            continue
        # Runtime folders rotate. Resolve only the referenced run under the shared data root.
        prev = Path(slate["previous"])
        require(prev.name == day and prev.parent.name == "slates", "Unknown prior slate layout")
        old = run_folder(folder.parent.parent, prev.parents[1].name) / "slates" / day
        require(run_archive.verify(old)["status"] == "INTACT", "Unverified prior slate")
        rows = json.loads((folder / "slates" / day / "betsheet_v1.json").read_bytes())["rows"]
        removed.extend(nba_v1.off_board_removed(rows, nba_v1.previous_positive_view(old)))
    require(len(removed) == len(expected) and all(all(r.get(k) == v for k, v in e.items())
            for e, r in zip(expected, removed)), "Removed signal mismatch")
    return removed


def compare_prices(paste, rows):
    """Join only physical game and side identities. No imputation or price shopping."""
    book = {}
    for r in rows:
        if r.get("source_kind") != "PUBLIC_FEED_CAPTURE":
            continue
        key = (r['away'] + " @ " + r['home'], r['market'], r['side'])
        identity = (r['event_id'], r['quote_id'], r['quote_as_of_utc'], r['line'], r['american_odds'],
                    r['quote_status'], r['bookmaker'])
        book.setdefault(key, set()).add(identity)
    for p in paste:
        key = (p['description'], p['market'], p['side'])
        candidates = book.get(key, set())
        values = [""] * 5
        status = "AMBIGUOUS" if candidates else "NO_PUBLIC_QUOTE"
        if len(candidates) == 1:
            event, quote, stamp, line, odds, state, bookmaker = next(iter(candidates))
            if (bookmaker == "Bovada" and state == "OFFERED_PREGAME" and str(quote).startswith("BOVADA:") and stamp
                    and odds not in ("", None)):
                values = [line, odds, event, quote, stamp]
                def number(x):
                    return None if x in ("", None) else float(x)
                same = number(p["line"]) == number(line) and number(p["odds_american"]) == number(odds)
                status = "MATCH" if same else "DIFFERENT"
            else:
                status = "UNAVAILABLE"
        if p["quote_status"] != "OFFERED_PREGAME":
            status = "MISSING_PASTED_QUOTE"
        yield [*key, p["line"], p["odds_american"], p["snapshot_as_of_utc"], *values, status]


def deliver(root, folder, runtime_sha, comparison=None):
    from gambling.pipeline import nba_master, run_archive
    from gambling.betsheets.contract import positive_ev_view
    manifest, rows = read_run(folder)
    positive = positive_ev_view(rows)
    require(len(positive) == manifest["sheet"]["positive_ev_rows"], "Positive ledger mismatch")
    receipt = dict(run=folder.name, source=str(folder), scored_by=manifest["code_commit"],
                   rendered_by=runtime_sha, ledger_sha256=sha(folder / "betsheet_v1.json"),
                   dates=manifest["dates"], unscored=manifest.get("dates_not_scored", {}),
                   rows=len(rows), sources=sorted({r["source_kind"] for r in rows}),
                   releases=sorted({r["model_release_id"] for r in rows}),
                   quote_times_utc=sorted({r["quote_as_of_utc"] for r in rows if r["quote_as_of_utc"]}),
                   games=len({r["event_id"] for r in rows}), positive_rows=len(positive))
    if comparison:
        receipt["comparison_sha256"] = comparison["raw_sha256"]
        receipt["comparison_utc"] = comparison["as_of_utc"]
    dest = root / folder.name / hashlib.sha256(json.dumps(
        [receipt, sha(Path(__file__))], sort_keys=True).encode()).hexdigest()[:16]
    if dest.exists():
        require(run_archive.verify(dest)["status"] == "INTACT", "Delivery was changed")
        return dest
    dest.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest.parent) as temp:
        out = Path(temp) / "delivery"
        out.mkdir()
        nba_master.write_master(out, positive, removed=removed_rows(folder, manifest), all_rows=rows,
                                pnl_current_to=manifest["sheet"].get("pnl_current_to_utc"))
        inline = out / "nba_inline.html"
        html = inline.read_text(encoding="utf8")
        payload = json.loads(html.split("data-source>", 1)[1].split("</script>", 1)[0])
        (out / "inline.json").write_text(json.dumps(payload, indent=2), encoding="utf8")
        active = [r for r in payload["rows"] if (r["ev"] or 0) > 0]
        require(html.count("<th ") == 8 and len(active) == len(nba_master.master_rows(positive)),
                "Inline and master signals disagree")
        receipt.update(active=len(active), contracts=len({r["contract"] for r in active}),
                       original_inline_identical=sha(inline) == sha(folder / inline.name))
        if comparison:
            with (out / "price-comparison.csv").open("x", newline="", encoding="utf-8-sig") as stream:
                writer = csv.writer(stream)
                writer.writerow(["Game", "Market", "Side", "Pasted line", "Pasted odds", "Pasted UTC",
                                 "Bovada line", "Bovada odds", "Event ID", "Quote ID", "Snapshot UTC", "Status"])
                writer.writerows(compare_prices(comparison["rows"], rows))
        (out / "receipt.json").write_text(json.dumps(receipt, indent=2), encoding="utf8")
        require(run_archive.verify(folder)["status"] == "INTACT", "Run changed during delivery")
        run_archive.seal(out)
        require(run_archive.verify(out)["status"] == "INTACT", "Delivery seal failed")
        out.rename(dest)
    return dest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repo", type=Path)
    mode = parser.add_mutually_exclusive_group()
    for arg in ("run-id", "board", "capture"):
        mode.add_argument("--" + arg)
    parser.add_argument("--compare")
    parser.add_argument("--date", type=date.fromisoformat)
    parser.add_argument("--as-of")
    args = parser.parse_args()
    runtime = Path.cwd()
    data = args.repo / "data"
    for name in ("data", ".venv"):
        require((runtime / name).samefile(args.repo / name), "Runtime junction mismatch " + name)
    require(Path(sys.executable).samefile(args.repo / ".venv/Scripts/python.exe"), "Python mismatch")
    def git(*cmd):
        return subprocess.check_output(["git", *cmd], text=True).strip()
    require(not git("status", "--porcelain", "--", "gambling", "docs/betsheets", "scripts"),
            "Runtime has local code changes")
    runtime_sha = git("rev-parse", "HEAD")
    sys.path.insert(0, str(runtime))
    os.environ["GAMBLING_DATA_DIR"] = str(data)
    from gambling.pipeline import nba_board, nba_run
    from gambling import cli
    require(Path(nba_run.__file__).resolve().is_relative_to(runtime.resolve()), "Imported another engine")
    runs = data / nba_run.RUNS
    comparison = None
    if args.board or args.compare:
        require(args.date and args.as_of, "Pasted prices require their date and actual read time")
        require(Path(args.board or args.compare).suffix.lower() in (".md", ".txt", ".json"),
                "Use a normalized board JSON or pipe table for pasted prices")
    elif args.as_of:
        parser.error("--as-of only applies to a paste")
    if args.board or args.capture:
        require(args.date and not args.compare, "New scoring requires exactly one input and slate date")
        season = json.loads((runtime / "scripts/betsheet_schedule.json").read_bytes())["sports"]["NBA"]["season"]
        require(date.fromisoformat(season["start"]) <= args.date <= date.fromisoformat(season["end"]),
                "Outside the configured NBA regular season")
        if args.capture:
            source = ["--capture", str(capture_csv(args.capture))]
        else:
            source = ["--board", args.board, "--as-of", args.as_of]
        output = io.StringIO()
        with redirect_stdout(output):
            code = cli.main(["daily", "NBA", "--date", args.date.isoformat(), *source])
        print(output.getvalue())
        keys = re.findall(r"^NBA run (\d{8}T\d{6}Z):", output.getvalue(), re.MULTILINE)
        require(code == 0 and len(keys) == 1, "No unique successful NBA run")
        key = keys[0]
    else:
        key = args.run_id
        if not key:
            current = json.loads((runs.parent / "NBA_current.json").read_bytes())
            require(current["sport"] == "NBA", "Wrong current pointer")
            key = Path(current["run_dir"]).name
            require(current["files"], "Current NBA files missing")
            for name, item in current["files"].items():
                require(Path(name).name == name and sha(runs.parent / name) == item["sha256"]
                        and sha(run_folder(runs, key) / Path(item["source"]).name) == item["sha256"],
                        "Current pointer and archive disagree")
        if args.compare:
            comparison = nba_board.load_board(Path(args.compare), as_of_utc=args.as_of,
                                             slate=str(args.date), scoring_db=None)
    folder = run_folder(runs, key)
    if args.date:
        require(json.loads((folder / "manifest.json").read_bytes())["dates"] == [str(args.date)],
                "Expected single slate date does not match the run")
    dest = deliver(data / "reports/nba-shared", folder, runtime_sha, comparison)
    print((dest / "receipt.json").read_text(encoding="utf8"))
    print("Shared inline sheet", dest / "nba_inline.html")
    print("Full sealed ledger", folder / "betsheet_v1.xlsx")


if __name__ == "__main__":
    main()
