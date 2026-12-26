"""Project a verified v4 or v5 NFL run into the shared chat template. Never edit an archive.

v4 (gambling.pipeline.nfl/4): 4W/YTD come only from a digest-checked Phase 8 report (``--phase8``); bet status uses
the shared per-contract rule (nfl_v1.bet_status) on the identity's link run.
v5 (gambling.pipeline.nfl/5): the sealed strict ledger (betsheet_v1.json) and its scheduled review are the only source
for the 4W/YTD cash windows (numbers only for VERIFIED / VERIFIED_TRACKED), the recorded ticket status, Opening and
From open. A disagreement between them stops the export. A Phase 8 report is refused because its windows have a
different as-of. ``--retrospective`` restates those values as a labelled overlay through the shared
gambling.accounts.cash_windows.windows and nfl_v1.bet_status, reading the same account snapshot as the pipeline. If
that snapshot is unavailable, the sealed values are kept and the reason is stated.
The scheduled companion (gambling.cli._publish_nfl_inline) and the chat command both call ``export_inline``."""
import argparse
from collections import Counter
import csv
from datetime import datetime, timedelta, timezone
import hashlib
import json
import math
from pathlib import Path
import sqlite3
from zoneinfo import ZoneInfo

from gambling.accounts.cash_windows import FIELDS, TRACKING_START, tracked_start
from gambling.pipeline.nfl_v1 import adjusted_kelly, apply_account_fields, bet_status as shared_bet_status, load_nfl_tickets
from scripts.nfl_history import annotate, utc
from scripts.verify_nfl_run import require, verify_saved

CT = ZoneInfo("America/Chicago")
TEMPLATE = Path(__file__).resolve().parents[1] / "docs/betsheets/all-sports-inline.html"
V4, V5 = "gambling.pipeline.nfl/4", "gambling.pipeline.nfl/5"
VERIFIED = ("VERIFIED", "VERIFIED_TRACKED")          # the only window statuses that show numbers
TRACKING_START_CT = TRACKING_START.date().isoformat()                     # docs/betsheets/tracked-cash.md
V5_FIELDS = ("nfl_bet_status", "nfl_baseline_ev", "nfl_open_line", "nfl_open_odds", "nfl_open_as_of_utc",
             "nfl_open_line_change", "nfl_open_decimal_change") + tuple("nfl_cash_" + k for k in FIELDS)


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
    require(accounts, "the sealed run has no account identity to match the Phase 8 report")
    require(report["scope"] == "PRIVATE_NFL_ORIGINAL_PREBET" and
            str(report["accounts_run"]) == str(accounts["run_id"]) and
            str(report["link_run"]) == str(accounts["link_run_id"]), "account identity mismatch")
    spans = sorted((instant(x["from_utc"]), instant(x["to_utc"])) for x in report["exports"])
    start, end = spans[0]
    for lo, hi in spans:
        require(lo <= end and lo < hi, "incomplete account coverage")
        end = max(end, hi)
    if (accounts.get("exposure") or {}).get("coverage_to"):
        require(end == instant(accounts["exposure"]["coverage_to"]), "account cutoff mismatch")
    stop = end.date() - timedelta(days=end.weekday())
    key = f"{stop - timedelta(days=1)}/4w"
    four = cohorts(report["windows"][key]) if key in report["windows"] else {}
    floor = tracked_start(end, spans)
    window = report["windows"].get("ytd") if floor.month == 1 and start <= floor else None
    if window is None and start == floor:
        window = report["windows"].get("to_date")
    year = cohorts(window) if window is not None else {}
    note = f"Linked settlements {start:%Y-%m-%d} through {end:%Y-%m-%d %H:%M} CT. "
    note += f"4W through {key[:10]}. " if key in report["windows"] else "4W unavailable. "
    note += f"Tracked YTD from {floor:%Y-%m-%d} CT." if window is not None else "Tracked YTD unavailable."
    return four, year, note


def is_v5(records):
    """nfl/5 rows carry their own cash windows and per-contract status (same test as nfl_view.review_rows)."""
    flags = {"nfl_cash_4w_status" in r for r in records}
    require(len(flags) <= 1, "mixed v4 and v5 rows")
    return flags == {True}


def _blank(x):
    return x in (None, "")


def v5_cell(r, label):
    """{bets, pnl} for a VERIFIED / VERIFIED_TRACKED window of the ledger row, else None (status kept in details).
    A verified status without values, or values without a verified status, is refused."""
    status = r.get(f"nfl_cash_{label}_status")
    bets, pnl = r.get(f"nfl_cash_{label}_bets"), r.get(f"nfl_cash_{label}_pnl")
    if status in VERIFIED:
        n, amount = _num(bets), _num(pnl)
        require(n is not None and amount is not None and n == int(n) and n > 0, f"{label} {status} window values")
        return dict(bets=int(n), pnl=amount)
    require(_blank(bets) and _blank(pnl), f"{label} cash values without a verified status")
    return None


def v5_review_check(v, r):
    """The scheduled review's v5 cells must be exactly the scheduled formatter applied to the ledger row."""
    from gambling.pipeline import nfl_view
    for field, expected in (("Bet status", r.get("nfl_bet_status") or "UNKNOWN"),
                            ("4W Bets/P&L", nfl_view._window(r, "4w")),
                            ("YTD Bets/P&L", nfl_view._window(r, "ytd")),
                            ("Opening", nfl_view._opening_text(r)),
                            ("From open", nfl_view._from_open(r))):
        require(field in v and v[field] == expected, f"review mismatch {field}")


def _ct(value):
    return f"{instant(value):%Y-%m-%d %H:%M} CT" if not _blank(value) else "—"


def _tracked(r):
    return r.get("nfl_cash_ytd_status") == "VERIFIED_TRACKED" or str(r.get("nfl_cash_ytd_start_ct") or "").startswith("2026")


def v5_details(v, r):
    status = lambda label: r.get(f"nfl_cash_{label}_status") or "NOT_RECORDED"
    return [
        f"4W {r.get('nfl_cash_4w_start_ct') or '—'} to {r.get('nfl_cash_4w_end_ct') or '—'} CT · "
        f"{v['4W Bets/P&L'] or '—'} · {status('4w')}",
        f"{'Tracked YTD' if _tracked(r) else 'YTD'} from {r.get('nfl_cash_ytd_start_ct') or '—'} CT · "
        f"{v['YTD Bets/P&L'] or '—'} · {status('ytd')}",
        f"Cash cutoff {_ct(r.get('nfl_cash_cutoff_utc'))} · import {r.get('nfl_cash_import_id') or '—'} · "
        f"link run {r.get('nfl_cash_link_run_id') or '—'}",
        f"Opening {v['Opening'] or '—'} · From open {v['From open'] or '—'} (sealed sheet values; "
        f"the price history panel is a separate capture annotation)",
    ]


def v5_note(records, as_of=None):
    """Tracked start, window ends and cutoff exactly as recorded in the (sealed or overlaid) v5 rows."""
    def distinct(field, key=str):
        return sorted({str(r[field]) for r in records if not _blank(r.get(field))}, key=key)

    def join(values, fmt=str):
        return ", ".join(fmt(x) for x in values) or "—"

    def counts(label):
        tally = Counter(r.get(f"nfl_cash_{label}_status") or "NOT_RECORDED" for r in records)
        return ", ".join(f"{k} {n}" for k, n in sorted(tally.items()))

    sample = f"Segment sample: strict links settled through the quote as-of {_ct(as_of)}. "
    if not any(r.get("nfl_cash_4w_status") for r in records):
        return "4W and YTD unavailable: the sealed v5 run recorded no account snapshot. " + sample
    ytd = distinct("nfl_cash_ytd_start_ct")
    tracked = any(_tracked(r) for r in records)
    return (f"v5 cash windows (import {join(distinct('nfl_cash_import_id'))}, link run "
            f"{join(distinct('nfl_cash_link_run_id'))}): 4W {join(distinct('nfl_cash_4w_start_ct'))} to "
            f"{join(distinct('nfl_cash_4w_end_ct'))} CT. {'tracked YTD' if tracked else 'YTD'} from {join(ytd)} CT"
            + (f" (verified start, all-sport tracking start {TRACKING_START_CT} CT)" if tracked else "")
            + f". Cash cutoff {join(distinct('nfl_cash_cutoff_utc', key=instant), _ct)}. Numbers only for VERIFIED or "
            f"VERIFIED_TRACKED; 4W coverage {counts('4w')}; YTD coverage {counts('ytd')}. " + sample)


def pct(x):
    return "—" if x in (None, "") else f"{float(x):.2%}"


def project(records, review, four=None, year=None):
    """Compact rows from the sealed ledger and its scheduled review; any disagreement raises. v5 rows take their cash
    windows from the ledger itself; ``four`` / ``year`` (Phase 8 cohorts) apply to v4 only."""
    v5 = is_v5(records)
    require(not (v5 and (four or year)), "Phase 8 windows cannot be mixed with v5 as-of cash windows")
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
        if v5:
            v5_review_check(v, r)
            cells = v5_cell(r, "4w"), v5_cell(r, "ytd")
        else:
            cells = (four or {}).get(key), (year or {}).get(key)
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
        ] + (v5_details(v, r) if v5 else [])
        rows.append(dict(
            utc=start.astimezone(timezone.utc).isoformat() if start else None,
            time=start.strftime("%a %m/%d · %I:%M %p").replace("· 0", "· ") if start else "Start unavailable",
            game=v["Matchup"], release=release, contract=v["Contract"], bet=v["Bet"], market=v["Market"], odds=v["Odds"],
            model=model.replace("_", " "), tier=v["Tier"], ev=v["EV"], external=v["nfelo EV"],
            full=v["Full Kelly"], adjusted=v["Adjusted Kelly"], diagnostic="Uncalibrated" in v["Kelly basis"],
            role=v["Role"].title(), status=r["status"].replace("_", " ").title().replace(" Ev", " EV"),
            signal=v["Signal"], movement=v["Movement"], betStatus=v["Bet status"],
            four=cells[0], year=cells[1], details=details))
    return sorted(rows, key=lambda row: row["utc"] or "~")


def restate_v5(data, meta, records, review):
    """Labelled v5 overlay: bet status (shared nfl_v1.bet_status), segment sample and 4W/YTD (shared
    cash_windows.windows, capped at each row's quote time) from the latest account snapshot at the sealed run's quote
    as-of. If no usable snapshot exists, the sealed values are returned unchanged with the reason stated."""
    import copy
    from gambling.pipeline import nfl_view
    db = Path(data) / "accounts/accounts.sqlite"
    as_of = ((meta.get("inputs") or {}).get("capture_quotes_csv") or {}).get("quote_as_of_utc_min")
    original = meta.get("accounts") or {}
    actual = links = None
    if not db.is_file():
        reason = "no accounts database"
    elif not as_of:
        reason = "the sealed manifest records no quote as-of"
    else:
        reason = None
        try:
            actual, links = nfl_view.account_snapshot(db, as_of)
        except sqlite3.Error as exc:
            reason = f"account snapshot unreadable ({type(exc).__name__})"
        if actual is not None:
            sl = actual.get("sheet_links") or {}
            reason = ("no passed accounts run" if actual.get("run_id") is None else
                      "no link run" if not sl else
                      f"link run {sl.get('link_run_id')} {sl['blocked']}" if sl.get("blocked") else
                      "the latest link run belongs to another import" if sl.get("accounts_run_id") != actual["run_id"]
                      else None)
    if not reason and (not links or links.get("link_run_id") != sl.get("link_run_id")):
        reason = "strict samples and cash windows lack a common link run"
    if reason:
        return records, review, original, (f"Retrospective v5 overlay unavailable ({reason}); the sealed v5 values "
                                           f"are shown unchanged. ")
    checked = datetime.now(timezone.utc).isoformat()
    records, review = copy.deepcopy(records), copy.deepcopy(review)
    index = {(r["contract_id"], r["model_release_id"]): r for r in records}
    for v in review:
        r = index[(v["Contract"], v["Model"])]
        apply_account_fields(r, actual, links)
        v.update({"Bet status": r["nfl_bet_status"] or "UNKNOWN", "Bets": r["cash_n_bets"],
                  "Segment P&L / bet": r["cash_pnl_per_bet"],
                  "4W Bets/P&L": nfl_view._window(r, "4w"), "YTD Bets/P&L": nfl_view._window(r, "ytd")})
    sl = actual["sheet_links"]
    identity = dict(run_id=actual["run_id"], link_run_id=sl["link_run_id"],
                    exposure=dict(coverage_to=(actual.get("exposure") or {}).get("coverage_to")))
    prefix = (f"Retrospective v5 overlay: bet status, segment sample and 4W/YTD from import {actual['run_id']}, "
              f"link run {sl['link_run_id']} (checked {checked[:16]}Z), via the shared cash windows and bet status at "
              f"the sealed quote as-of {_ct(as_of)}; no window reaches past its row's quote. "
              + ("" if links else "Segment sample unchanged: no strict link run for this import. ")
              + f"The sealed run was scored with import {original.get('run_id', '—')}, link run "
              f"{original.get('link_run_id', '—')}. Model values, tiers, Kelly, opening prices and permissions "
              f"unchanged. ")
    return records, review, identity, prefix


def restate(data, meta, records, review):
    """Copies of the sealed rows with cash, segment sample and bet status from the latest reconciled link run.
    Model values, tiers, Kelly and permissions are untouched; the sealed archive is never written.
    v5 rows go through ``restate_v5`` (shared windows and bet status, the sealed as-of)."""
    if is_v5(records):
        return restate_v5(data, meta, records, review)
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
    give their state; none on the side is NOT_BET when the export covers the quote, else NOT_BET as of the export.
    Delegates to the pipeline's nfl_v1.load_nfl_tickets and nfl_v1.bet_status (one rule for chat and scheduled
    sheets). Without a readable link run, a known export gives UNKNOWN, never an inferred NOT_BET."""
    linked = bool(path) and link_run_id is not None and Path(path).is_file()
    actual = dict(exposure=dict(coverage_to=cutoff), nfl_tickets_cutoff=cutoff,
                  nfl_tickets=load_nfl_tickets(Path(path), link_run_id) if linked else None)

    def status(r):
        if not linked and not cutoff:
            return "UNKNOWN: no account export imported"
        return shared_bet_status(actual, r)
    return status


def _num(value):
    try:
        number = float(value)
        return number if math.isfinite(number) else None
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


def render(run, week, rows, note, version="v4"):
    require(version in ("v4", "v5"), "unknown pipeline version")
    data = dict(title=f"NFL · Week {week}", subtitle=f"Bovada · {version} · {run} · Central time",
                benchmark="nfelo", rows=rows, showRole=True,
                note="* Uncalibrated display only. — Unavailable. Expand for original segment and permissions. " + note)
    payload = json.dumps(data, allow_nan=False, separators=(",", ":")).replace("<", "\\u003c")
    root = "nfl-" + hashlib.sha256(run.encode()).hexdigest()[:20]
    return TEMPLATE.read_text(encoding="utf8").replace("sports-board", root).replace("__PAYLOAD__", payload)


def check_workbook(path, records):
    from openpyxl import load_workbook

    extra = V5_FIELDS if is_v5(records) else ()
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
                              "adjusted_kelly", "cash_n_bets", "cash_pnl_per_bet") + extra:
                    actual, expected = row[field], saved[field]
                    same_number = (isinstance(actual, (float, int)) and isinstance(expected, (float, int))
                                   and math.isclose(actual, expected, rel_tol=1e-14))
                    require(actual == expected or (actual is None and expected == "") or same_number, f"workbook mismatch {field}")
            require(not index, "incomplete workbook")
    finally:
        workbook.close()


def export_inline(folder, data, output, *, phase8=None, sha256=None, closing_as_of=None, retrospective=False):
    """Verify one sealed NFL run and write its compact chat board to ``output`` (exclusive create; never inside the
    archive). The scheduled companion calls this with defaults and the chat command calls it with its options, so
    sealed values and checks are the same on both paths."""
    folder, data, output = Path(folder), Path(data), Path(output)
    require(not output.resolve().is_relative_to(folder.resolve()), "output inside sealed archive")
    check = verify_saved(folder, data, strict_scheduled=True)
    require(check["pipeline"] in (V4, V5), "requires v4 or v5")
    v5 = check["pipeline"] == V5
    meta = json.loads((folder / "manifest.json").read_bytes())
    ledger = json.loads((folder / "betsheet_v1.json").read_bytes())
    html = (folder / "betsheet_interactive.html").read_text(encoding="utf8")
    view, _ = json.JSONDecoder().raw_decode(html.split("const data=", 1)[1])
    require(meta.get("pipeline") == check["pipeline"], "pipeline mismatch")
    require(ledger["run_id"] == view["run"] == meta["run_id"] and view["week"] == meta["week"], "run mismatch")
    require(is_v5(ledger["rows"]) == v5, "ledger columns do not match the pipeline version")
    require(not (v5 and phase8), "a Phase 8 report cannot be mixed with v5 as-of cash windows")
    with (folder / "betsheet_v1.csv").open(encoding="utf-8-sig", newline="") as f:
        csv_rows = list(csv.DictReader(f))
    require(len(csv_rows) == len(ledger["rows"]), "CSV count")
    fields = ("contract_id", "model_release_id", "original_tier", "ev", "american_odds", "full_kelly",
              "adjusted_kelly", "cash_n_bets", "cash_pnl_per_bet") + (V5_FIELDS if v5 else ())
    for row, saved in zip(csv_rows, ledger["rows"]):
        for field in fields:
            require(row[field] == ("" if saved[field] is None else str(saved[field])), f"CSV mismatch {field}")
    check_workbook(folder / "betsheet_v1.xlsx", ledger["rows"])
    report = None
    if phase8:
        raw = Path(phase8).read_bytes()
        require(hashlib.sha256(raw).hexdigest() == sha256, "Phase 8 digest")
        report = json.loads(raw)
    project(ledger["rows"], view["rows"])          # the sealed values first, exactly as recorded
    records, review, identity, prefix = ledger["rows"], view["rows"], meta.get("accounts"), ""
    if retrospective:
        records, review, identity, prefix = restate(data, meta, ledger["rows"], view["rows"])
    if v5:
        # ledger and review are the only authority; no Phase 8 cohorts and no ticket re-read outside restate_v5
        as_of = ((meta.get("inputs") or {}).get("capture_quotes_csv") or {}).get("quote_as_of_utc_min")
        note = prefix + v5_note(records, as_of)
        rows = project(records, review)
    else:
        review = apply_bet_status(records, review, identity, data / "accounts/accounts.sqlite")
        four, year, note = windows(report, identity)
        note = prefix + note
        rows = project(records, review, four, year)
        cutoff = ((identity or {}).get("exposure") or {}).get("coverage_to")
        if cutoff:
            note += f" Segment sample through {instant(cutoff):%Y-%m-%d %H:%M} CT."
    note += annotate(data, meta, ledger["rows"], rows, closing_as_of)
    page = render(view["run"], view["week"], rows, note, version="v5" if v5 else "v4")
    with output.open("x", encoding="utf8") as f:
        f.write(page)
    return dict(run=check["run"], pipeline=check["pipeline"], rows=len(rows),
                positive=sum((r["ev"] or 0) > 0 for r in rows), note=note)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("folder", "data", "output"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--phase8", type=Path, help="v4 only: digest-checked Phase 8 report for 4W/YTD")
    parser.add_argument("--sha256")
    parser.add_argument("--closing-as-of", type=utc, help="Separate retrospective overlay with offset")
    parser.add_argument("--retrospective", action="store_true",
                        help="Restate cash, segment sample and bet status from the latest reconciled link run "
                             "(model values unchanged). v4: the Phase 8 report must match that link run. v5: shared "
                             "cash windows and bet status at the sealed quote as-of")
    args = parser.parse_args()
    result = export_inline(args.folder, args.data, args.output, phase8=args.phase8, sha256=args.sha256,
                           closing_as_of=args.closing_as_of, retrospective=args.retrospective)
    print(result["run"], result["rows"], "rows", result["positive"], "positive", result["note"])


if __name__ == "__main__":
    main()
