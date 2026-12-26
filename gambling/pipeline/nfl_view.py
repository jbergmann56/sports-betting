"""NFL interactive review. Reads saved model values and verified account links only."""
from collections import defaultdict
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from gambling.accounts.sheet_links import SIGNAL_CLASSES
from gambling.betsheets.v1_common import _chrono


def _number(x):
    return None if x in ("", None) else float(x)


def _key(r):
    return (r["event_id"], r["market"], r["side"], r["model_release_id"])


def _instant(value):
    when = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if when.tzinfo is None:
        raise ValueError("Account evidence needs a timestamp with offset")
    return when


def account_snapshot(accounts_db, as_of, scoring_db=None):
    """Read strict NFL samples, cash windows and tickets for the same account import."""
    from gambling.pipeline.nfl_v1 import load_nfl_tickets
    from gambling.accounts.sheet_links import signal_links
    from gambling.pipeline.nba_fullmarket import actual_attributable
    actual = actual_attributable(Path(accounts_db), Path(scoring_db) if scoring_db else None,
                                  settled_through_utc=as_of, sport="NFL")
    links = linked_accounts(accounts_db, as_of)
    if links and links["accounts_run_id"] != actual["run_id"]:
        links = {}
    actual["sheet_links"] = signal_links(Path(accounts_db))
    sl = actual["sheet_links"] or {}
    if sl and not sl.get("blocked") and sl.get("accounts_run_id") == actual["run_id"]:
        actual["nfl_tickets"] = load_nfl_tickets(Path(accounts_db), sl["link_run_id"])
        spans = [hi for _, hi in sl.get("spans") or []]
        actual["nfl_tickets_cutoff"] = max(spans) if spans else None
    return actual, links


def linked_accounts(path, cutoff):
    """Read one reconciled import. No matching by team, day or price."""
    if not path or not cutoff:
        return {}
    with closing(sqlite3.connect(Path(path).resolve().as_uri() + "?mode=ro", uri=True)) as db:
        db.row_factory = sqlite3.Row
        db.execute("BEGIN")
        if not db.execute("SELECT 1 FROM sqlite_master WHERE name='latest_ticket_sheet_links'").fetchone():
            return {}
        meta = db.execute("SELECT link_run_id, accounts_run_id FROM link_runs "
                          "WHERE link_run_id=(SELECT link_run_id FROM latest_link_run) "
                          "AND accounts_run_id=(SELECT run_id FROM latest_passed_run)").fetchone()
        if not meta:
            return {}
        links = db.execute("SELECT * FROM latest_ticket_sheet_links WHERE sport='NFL' AND link_run_id=? "
                           "AND archive_status='INTACT' AND chronology='VERIFIED' "
                           "AND attribution_basis='original_prebet'", (meta["link_run_id"],)).fetchall()
    return summarize_links(links, cutoff) | dict(meta)


def summarize_links(links, cutoff):
    statuses = defaultdict(set)
    settled = defaultdict(dict)
    for link in links:
        kind = link["attribution_class"]
        if kind not in (*SIGNAL_CLASSES, "SHEET_SCORED_NOT_SIGNAL"):
            continue
        k = (link["run_key"], link["quote_id"], link["release_id"], link["market"], link["side"],
             _number(link["line_scored"]), _number(link["price_scored"]))
        statuses[k].add("BET · " + ("price changed" if kind == "SHEET_SIGNAL_PRICE_DIFF" else
                                    "non-signal" if kind == "SHEET_SCORED_NOT_SIGNAL" else "exact"))
        if (kind in SIGNAL_CLASSES and link["ticket_status"] == "SETTLED" and link["settled_utc"]
                and _instant(link["settled_utc"]) <= _instant(cutoff) and link["net_pnl_cents"] is not None):
            segment = link["release_id"], link["market"], link["segment"]
            settled[segment][link["bovada_reference"]] = (link["net_pnl_cents"], link["risk_cents"])
    return dict(statuses={k: ", ".join(sorted(v)) for k, v in statuses.items()},
                cash={k: (len(v), sum(x[0] for x in v.values()) / 100,
                          sum(x[1] for x in v.values()) / 100 if all(x[1] is not None for x in v.values()) else None)
                      for k, v in settled.items()})


def apply_links(r, accounts):
    """Overlay confirmed links on a copy or new export. Never infer a negative bet."""
    if not accounts:
        return
    release = r["model_release_id"]
    run = f"NFL:2026-W{int(r['nfl_week']):02d}:{r['run_id']}"
    k = (run, r["quote_id"], release, r["market"], r["side"], _number(r["line"]), _number(r["american_odds"]))
    r["nfl_bet_status"] = accounts["statuses"].get(k, "UNKNOWN")
    segment = release, r["market"], r["original_tier"]
    count, pnl, stake = accounts["cash"].get(segment, (None, None, None))
    r.update(cash_n_bets=count, cash_pnl=pnl, cash_stake=stake,
             cash_pnl_per_bet=round(pnl / count, 2) if count else None,
             cash_coverage=("SETTLED_SIGNAL_LINKS" if count else "NO_SETTLED_SIGNAL_LINKS")
             + f" (link run {accounts.get('link_run_id')})")


def review_rows(rows, previous, accounts=None):
    from gambling.pipeline.nfl_v1 import adjusted_kelly, baseline_ev, contract_id, signal_status
    accounts = accounts or {}
    prior = {_key(r): r for r in previous or []}
    current = [dict(r) for r in rows]
    signal_status(current, previous)
    result = []
    for r in sorted(current, key=_chrono):
        old = prior.get(_key(r), {})
        v5 = "nfl_cash_4w_status" in r          # nfl/5 rows carry their own per-contract status and cash windows
        recorded = r.get("nfl_bet_status")
        apply_links(r, accounts)
        if v5:
            r["nfl_bet_status"] = recorded
        release = r["model_release_id"]
        bet = r.get("nfl_bet_status") or "UNKNOWN"
        count, cash = r.get("cash_n_bets"), r.get("cash_pnl_per_bet")
        p = r.get("p_win_given_decisive")
        if p in ("", None):
            p = r.get("p_win")
        adj, method = adjusted_kelly(r)
        line = _number(r["line"])
        betline = (r.get("selection") or r["side"]) + (" ML" if r["market"] == "Moneyline" else "" if line is None else
                                    f" {line:+g}" if r["market"] == "Spread" else f" {line:g}")
        result.append({
            "Start CT": r["start_time_ct"], "Matchup": r["away"] + " @ " + r["home"], "Bet": betline,
            "Odds": r["american_odds"], "Market": r["market"], "Role": r.get("release_role"),
            "Model": release, "Tier": r["original_tier"], "Model P": p, "EV": r["ev"],
            "EV basis": r["ev_basis"], "Full Kelly": r["full_kelly"], "Adjusted Kelly": adj,
            "Kelly basis": method, "Segment P&L / bet": cash, "Bets": count, "Bet status": bet,
            **({"4W Bets/P&L": _window(r, "4w"), "YTD Bets/P&L": _window(r, "ytd"),
                "Opening": _opening_text(r), "From open": _from_open(r)} if v5 else {}),
            "Signal": r["nfl_signal_status"], "Qualification": r["nfl_qualification"],
            "nfelo P": r["nfl_baseline_p_win"], "nfelo EV": baseline_ev(r) if r.get("model_status") not in
            ("UNSCORED", "BLOCKED") else None, "nfelo status": r["nfl_baseline_status"],
            "Movement": r.get("new_vs_previous"), "Prior line": old.get("line"), "Prior odds": old.get("american_odds"),
            "Prior EV": old.get("ev"), "Prior run": old.get("run_id"), "Scoring": r["model_status"],
            "Reason": r["status_reason"], "Contract": r.get("contract_id") or contract_id(r),
        })
    return result


def _window(r, label):
    """'n / $pnl' for a verified cash window, else its coverage status (nfl/5)."""
    bets, pnl = r.get(f"nfl_cash_{label}_bets"), r.get(f"nfl_cash_{label}_pnl")
    if bets not in (None, "") and pnl not in (None, ""):
        return f"{int(float(bets))} / ${float(pnl):,.2f}"
    status = r.get(f"nfl_cash_{label}_status")
    return None if status in (None, "", "NOT_APPLICABLE") else status.replace("_", " ").lower()


def _opening_text(r):
    odds = _number(r.get("nfl_open_odds"))
    if odds is None:
        return None
    line = _number(r.get("nfl_open_line"))
    at = r.get("nfl_open_as_of_utc") or ""
    try:
        from datetime import datetime
        from zoneinfo import ZoneInfo
        at = datetime.fromisoformat(at.replace("Z", "+00:00")).astimezone(ZoneInfo("America/Chicago")).strftime("%a %m/%d %I:%M %p")
    except ValueError:
        pass
    text = ("" if line is None else (f"{line:+g} " if r["market"] == "Spread" else f"{line:g} ")) + f"{odds:+g}"
    return f"{text} · {at}"


def _from_open(r):
    """Signed line change, then decimal-odds change, from the opening quote to this sheet's quote."""
    dl, dd = _number(r.get("nfl_open_line_change")), _number(r.get("nfl_open_decimal_change"))
    if dl is None and dd is None:
        return None
    parts = []
    if dl:
        parts.append(f"line {dl:+g}")
    if dd:
        parts.append(f"price {dd:+.3f} dec")
    return ", ".join(parts) or "unchanged"


def render(rows, previous, accounts=None):
    values = review_rows(rows, previous, accounts)
    template = Path(__file__).with_name("nfl_view.html").read_text(encoding="utf-8")
    payload = dict(rows=values, week=rows[0]["nfl_week"], run=rows[0]["run_id"],
                   links=(accounts or {}).get("link_run_id"))
    return template.replace("__PAYLOAD__", json.dumps(payload, allow_nan=False).replace("<", "\\u003c"))
