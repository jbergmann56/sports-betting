"""Project a verified v4 run into the shared chat template. Never edit an archive."""
import argparse
import csv
from datetime import datetime, timedelta, timezone
import hashlib
import json
import math
from pathlib import Path
from zoneinfo import ZoneInfo

from gambling.pipeline.nfl_v1 import adjusted_kelly
from scripts.nfl_history import annotate, utc
from scripts.verify_nfl_run import require, verify_saved

CT = ZoneInfo("America/Chicago")
TEMPLATE = Path(__file__).resolve().parents[1] / "docs/betsheets/all-sports-inline.html"


def instant(value):
    stamp = datetime.fromisoformat(value.replace("Z", "+00:00"))
    require(stamp.tzinfo is not None, "missing offset")
    return stamp.astimezone(CT)


def cohorts(window):
    result = {}
    for g in window["nonadditive_views"]:
        if g["kind"] != "signal" or g["signal_basis"] != "ORIGINAL_MODEL":
            continue
        key = g["release"], g["role"], g["market"], g["tier"], g["segment"]
        require(key not in result and g["bets"] > 0 and g["pnl_usd"] is not None, "ambiguous cash")
        result[key] = dict(bets=g["bets"], pnl=g["pnl_usd"])
    return result


def windows(report, accounts):
    if not report:
        return {}, {}, "4W and YTD unavailable without a verified Phase 8 report."
    require(report["scope"] == "PRIVATE_NFL_ORIGINAL_PREBET" and
            str(report["accounts_run"]) == str(accounts["run_id"]) and
            str(report["link_run"]) == str(accounts["link_run_id"]), "account identity mismatch")
    spans = sorted((instant(x["from_utc"]), instant(x["to_utc"])) for x in report["exports"])
    start, end = spans[0]
    for lo, hi in spans:
        require(lo <= end and lo < hi, "incomplete account coverage")
        end = max(end, hi)
    if accounts.get("exposure", {}).get("coverage_to"):
        require(end == instant(accounts["exposure"]["coverage_to"]), "account cutoff mismatch")
    stop = end.date() - timedelta(days=end.weekday())
    key = f"{stop - timedelta(days=1)}/4w"
    four = cohorts(report["windows"][key]) if key in report["windows"] else {}
    # Calendar YTD: Phase 8's "ytd" window exists only when coverage reaches January 1 Central of the cutoff's year;
    # older reports fall back to to_date when the export itself begins at the year boundary.
    complete = "ytd" in report["windows"] or start == datetime(end.year, 1, 1, tzinfo=CT)
    year = cohorts(report["windows"].get("ytd") or report["windows"]["to_date"]) if complete else {}
    note = f"Linked settlements {start:%Y-%m-%d} through {end:%Y-%m-%d %H:%M} CT. "
    note += f"4W through {key[:10]}. " if key in report["windows"] else "4W unavailable. "
    if not complete:
        note += "YTD unavailable without a January 1 window."
    return four, year, note


def pct(x):
    return "—" if x in (None, "") else f"{float(x):.2%}"


def project(records, review, four=None, year=None):
    index = {(r["contract_id"], r["model_release_id"]): r for r in records}
    require(len(records) == len(index) == len(review), "row count or duplicate identity")
    rows = []
    for v in review:
        r = index.pop((v["Contract"], v["Model"]), None)
        require(r is not None, "missing or repeated contract and release")
        for field, col in (("EV", "ev"), ("Odds", "american_odds"), ("Role", "release_role"),
                           ("Tier", "original_tier"), ("Full Kelly", "full_kelly"), ("Market", "market"),
                           ("Scoring", "model_status"), ("Reason", "status_reason"),
                           ("Bets", "cash_n_bets"), ("Segment P&L / bet", "cash_pnl_per_bet")):
            require(v[field] == r.get(col), f"review mismatch {field}")
        require((v["Adjusted Kelly"], v["Kelly basis"]) == adjusted_kelly(r), "Kelly mismatch")
        start = instant(r["start_time_utc"]) if r["start_time_utc"] else None
        key = v["Model"], v["Role"], v["Market"], v["Tier"], v["Tier"]
        count, amount = v["Bets"], v["Segment P&L / bet"]
        cash = f"${amount:,.2f} (n={count})" if count and amount is not None else "— (no verified sample)"
        prior = v["Prior line"]
        release = v["Model"]
        model = release.removeprefix("NFL_")
        if model.rsplit("_", 1)[-1].isdigit():
            model = model.rsplit("_", 1)[0]
        details = [
            f"{v['Role']} · {release} · Tier {v['Tier'] or '—'} · {r['status']} · {v['Qualification']}",
            f"Release wager permission {r['release_wager_authorized']} · Bet status {v['Bet status']}",
            f"Model P {pct(v['Model P'])} · {v['EV basis'] or '—'} · {v['Scoring']} · {v['Reason'] or r.get('ev_null_reason') or '—'}",
            f"Prior line {prior if prior not in ('', None) else '—'} · Prior odds {v['Prior odds'] or '—'} · Prior EV {pct(v['Prior EV'])} · {v['Movement']} · {v['Signal']}",
            f"nfelo P {pct(v['nfelo P'])} · {v['nfelo status']} · Kelly {v['Kelly basis']}",
            f"Segment P&L per bet {cash} · {r.get('cash_coverage') or 'Coverage unavailable'}",
            f"Quote {r.get('quote_as_of_utc') or '—'} · Score {r.get('score_as_of_utc') or '—'}",
        ]
        rows.append(dict(
            utc=start.astimezone(timezone.utc).isoformat() if start else None,
            time=start.strftime("%a %m/%d · %I:%M %p").replace("· 0", "· ") if start else "Start unavailable",
            game=v["Matchup"], release=release, contract=v["Contract"], bet=v["Bet"], market=v["Market"], odds=v["Odds"],
            model=model.replace("_", " "), tier=v["Tier"], ev=v["EV"], external=v["nfelo EV"],
            full=v["Full Kelly"], adjusted=v["Adjusted Kelly"], diagnostic="Uncalibrated" in v["Kelly basis"],
            role=v["Role"].title(), status=r["status"].replace("_", " ").title().replace(" Ev", " EV"),
            signal=v["Signal"], movement=v["Movement"], betStatus=v["Bet status"],
            four=(four or {}).get(key), year=(year or {}).get(key), details=details))
    return sorted(rows, key=lambda row: row["utc"] or "~")


def restate(data, meta, records, review):
    """Copies of the sealed rows with cash, segment sample and bet status from the latest reconciled link run.
    Model values, tiers, Kelly and permissions are untouched; the sealed archive is never written."""
    import copy
    from gambling.pipeline import nfl_view
    checked = datetime.now(timezone.utc).isoformat()
    accounts = nfl_view.linked_accounts(Path(data) / "accounts/accounts.sqlite", checked)
    require(accounts, "no reconciled link run")
    records, review = copy.deepcopy(records), copy.deepcopy(review)
    index = {(r["contract_id"], r["model_release_id"]): r for r in records}
    for v in review:
        r = index[(v["Contract"], v["Model"])]
        nfl_view.apply_links(r, accounts)
        v.update({"Bet status": r["nfl_bet_status"], "Bets": r["cash_n_bets"],
                  "Segment P&L / bet": r["cash_pnl_per_bet"]})
    original = meta.get("accounts") or {}
    identity = dict(run_id=accounts["accounts_run_id"], link_run_id=accounts["link_run_id"],
                    exposure=dict(coverage_to=coverage_to(Path(data) / "accounts/accounts.sqlite",
                                                          accounts["accounts_run_id"])))
    prefix = (f"Retrospective: cash, segment sample and bet status from import {accounts['accounts_run_id']}, "
              f"link run {accounts['link_run_id']} (checked {checked[:16]}Z); the sealed run was scored with import "
              f"{original.get('run_id', '—')}, link run {original.get('link_run_id', '—')}. Model values, tiers, Kelly "
              f"and permissions unchanged. ")
    return records, review, identity, prefix


def bet_statuses(path, link_run_id, cutoff):
    """Actual wager status per contract from one link run's primary NFL ticket links (event, market, side are the
    linker's resolved Bovada identity; no team, day or price matching here). Same rule as NBA: tickets on the side
    give their state; none on the side is NOT_BET when the export covers the quote, else NOT_BET as of the export."""
    import sqlite3
    from collections import defaultdict
    from contextlib import closing
    tickets = defaultdict(list)
    if path and link_run_id is not None and Path(path).is_file():
        with closing(sqlite3.connect(Path(path).resolve().as_uri() + "?mode=ro", uri=True)) as db:
            db.row_factory = sqlite3.Row
            for t in db.execute(
                    "SELECT * FROM ticket_sheet_links WHERE link_run_id=? AND sport='NFL' AND is_primary=1 "
                    "AND attribution_class<>'MULTI_LEG' AND event_id IS NOT NULL ORDER BY placed_utc",
                    (link_run_id,)):
                tickets[(str(t["event_id"]), t["market"], t["side"])].append(dict(t))

    def status(r):
        mine = tickets.get((str(r.get("event_id")), r.get("market"), r.get("side")), [])
        if not mine:
            if not cutoff:
                return "UNKNOWN: no account export imported"
            quoted = r.get("quote_as_of_utc") or r.get("score_as_of_utc")
            if quoted and instant(cutoff) >= instant(quoted):
                return "NOT_BET"
            return f"NOT_BET as of the {instant(cutoff):%m/%d} export"
        parts = []
        for t in mine:
            st = "OPEN" if t["ticket_status"] != "SETTLED" else f"SETTLED_{t['result'] or 'UNKNOWN'}"
            line, price = _num(r.get("line")), _num(r.get("american_odds"))
            if ((t["line_placed"] is not None and line is not None and abs(t["line_placed"] - line) > 1e-9) or
                    (t["price_placed"] is not None and price is not None and abs(t["price_placed"] - price) > 1e-9)):
                at = f"{t['line_placed']:+g} " if t["line_placed"] is not None and r.get("market") == "Spread" else (
                     f"{t['line_placed']:g} " if t["line_placed"] is not None else "")
                st += f" (bet at {at}{t['price_placed']:+g})"
            parts.append(st)
        return parts[0] if len(parts) == 1 else f"{len(parts)} tickets: " + "; ".join(parts)
    return status


def _num(value):
    try:
        return None if value in (None, "") else float(value)
    except (TypeError, ValueError):
        return None


def apply_bet_status(records, review, identity, accounts_db):
    """Copies of the review rows with actual bet status from the identity's link run."""
    import copy
    status = bet_statuses(accounts_db, (identity or {}).get("link_run_id"),
                          ((identity or {}).get("exposure") or {}).get("coverage_to"))
    index = {(r["contract_id"], r["model_release_id"]): r for r in records}
    review = copy.deepcopy(review)
    for v in review:
        v["Bet status"] = status(index[(v["Contract"], v["Model"])])
    return review


def coverage_to(path, run_id):
    """End of the reconciled export coverage for this accounts run (the latest COMPLETE window), or None."""
    import sqlite3
    from contextlib import closing
    with closing(sqlite3.connect(Path(path).resolve().as_uri() + "?mode=ro", uri=True)) as db:
        names = {r[0] for r in db.execute("SELECT name FROM sqlite_master")}
        if "coverage_windows" not in names:
            return None
        row = db.execute("SELECT max(to_utc) FROM coverage_windows WHERE status='COMPLETE'").fetchone()
    return row[0] if row and row[0] else None


def render(run, week, rows, note):
    data = dict(title=f"NFL · Week {week}", subtitle=f"Bovada · v4 · {run} · Central time",
                benchmark="nfelo", rows=rows, showRole=True,
                note="* Uncalibrated display only. — Unavailable. Expand for original segment and permissions. " + note)
    payload = json.dumps(data, allow_nan=False, separators=(",", ":")).replace("<", "\\u003c")
    root = "nfl-" + hashlib.sha256(run.encode()).hexdigest()[:20]
    return TEMPLATE.read_text(encoding="utf8").replace("sports-board", root).replace("__PAYLOAD__", payload)


def check_workbook(path, records):
    from openpyxl import load_workbook

    workbook = load_workbook(path, read_only=True, data_only=True)
    try:
        for tab in ("All Rows", "Positive EV"):
            index = {(r["contract_id"], r["model_release_id"]): r for r in records
                     if tab == "All Rows" or (r["ev"] or 0) > 0}
            values = workbook[tab].values
            fields = next(values)
            for cells in values:
                row = dict(zip(fields, cells))
                saved = index.pop((row["contract_id"], row["model_release_id"]), None)
                require(saved is not None, "unexpected workbook row")
                for field in ("original_tier", "release_role", "ev", "american_odds", "full_kelly",
                              "adjusted_kelly", "cash_n_bets", "cash_pnl_per_bet"):
                    actual, expected = row[field], saved[field]
                    same_number = (isinstance(actual, (float, int)) and isinstance(expected, (float, int))
                                   and math.isclose(actual, expected, rel_tol=1e-14))
                    require(actual == expected or same_number, f"workbook mismatch {field}")
            require(not index, "incomplete workbook")
    finally:
        workbook.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("folder", "data", "output"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--phase8", type=Path)
    parser.add_argument("--sha256")
    parser.add_argument("--closing-as-of", type=utc, help="Separate retrospective overlay with offset")
    parser.add_argument("--retrospective", action="store_true",
                        help="Restate cash, segment sample and bet status from the latest reconciled link run "
                             "(model values unchanged); the Phase 8 report must match that link run")
    args = parser.parse_args()
    folder = args.folder
    require(not args.output.resolve().is_relative_to(folder.resolve()), "output inside sealed archive")
    check = verify_saved(folder, args.data, strict_scheduled=True)
    require(check["pipeline"] in ("gambling.pipeline.nfl/4", "gambling.pipeline.nfl/5"), "requires v4 or v5")
    meta = json.loads((folder / "manifest.json").read_bytes())
    ledger = json.loads((folder / "betsheet_v1.json").read_bytes())
    html = (folder / "betsheet_interactive.html").read_text(encoding="utf8")
    view, _ = json.JSONDecoder().raw_decode(html.split("const data=", 1)[1])
    require(ledger["run_id"] == view["run"] == meta["run_id"] and view["week"] == meta["week"], "run mismatch")
    with (folder / "betsheet_v1.csv").open(encoding="utf-8-sig", newline="") as f:
        csv_rows = list(csv.DictReader(f))
    require(len(csv_rows) == len(ledger["rows"]), "CSV count")
    for row, saved in zip(csv_rows, ledger["rows"]):
        for field in ("contract_id", "model_release_id", "original_tier", "ev", "american_odds", "full_kelly",
                      "adjusted_kelly", "cash_n_bets", "cash_pnl_per_bet"):
            require(row[field] == ("" if saved[field] is None else str(saved[field])), f"CSV mismatch {field}")
    check_workbook(folder / "betsheet_v1.xlsx", ledger["rows"])
    report = None
    if args.phase8:
        raw = args.phase8.read_bytes()
        require(hashlib.sha256(raw).hexdigest() == args.sha256, "Phase 8 digest")
        report = json.loads(raw)
    project(ledger["rows"], view["rows"])          # the sealed values first, exactly as recorded
    records, review, identity, prefix = ledger["rows"], view["rows"], meta["accounts"], ""
    if args.retrospective:
        records, review, identity, prefix = restate(args.data, meta, ledger["rows"], view["rows"])
    review = apply_bet_status(records, review, identity, args.data / "accounts/accounts.sqlite")
    four, year, note = windows(report, identity)
    note = prefix + note
    rows = project(records, review, four, year)
    cutoff = (identity or {}).get("exposure", {}).get("coverage_to")
    if cutoff:
        note += f" Segment sample through {instant(cutoff):%Y-%m-%d %H:%M} CT."
    note += annotate(args.data, meta, ledger["rows"], rows, args.closing_as_of)
    page = render(view["run"], view["week"], rows, note)
    with args.output.open("x", encoding="utf8") as f:
        f.write(page)
    print(check["run"], len(rows), "rows", sum((r["ev"] or 0) > 0 for r in rows), "positive", note)


if __name__ == "__main__":
    main()
