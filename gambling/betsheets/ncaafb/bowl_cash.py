"""Private results only. Reconstruct cash-wallet amounts from reconciled ticket lifecycles."""

import json
import sqlite3
from collections import defaultdict
from contextlib import closing
from decimal import Decimal

from ...accounts.sheet_links import _ticket_line
from .bowl_inputs import stamp
from .r13_bridge import sha


def cents(value):
    amount = Decimal(str(value)) * 100
    if not amount.is_finite() or amount != amount.to_integral_value():
        raise ValueError("Invalid cent value")
    return int(amount)


def split_wallet(transactions, net):
    cash = bonus = 0
    for item in transactions:
        delta = item["aggregate"]["wallet"]["delta"]
        parts = {k: cents(v["total"]) for k, v in delta["byType"].items()}
        if set(parts) - {"LockedFunds", "UnlockedFunds", "BonusFunds"}:
            raise ValueError("Unknown wallet fund")
        if sum(parts.values()) != cents(delta["total"]):
            raise ValueError("Wallet split mismatch")
        cash += parts.get("UnlockedFunds", 0) + parts.get("LockedFunds", 0)
        bonus += parts.get("BonusFunds", 0)
    if cash + bonus != net:
        raise ValueError("Unreconciled lifecycle")
    return cash, bonus


def reviewed_matches(decisions, history, tickets):
    """An explicit, unique reviewed link is required even if ticket identities match."""
    links = defaultdict(list)
    for row in history:
        links[(row["run"], row["quote_id"], row["model_version"])].append(row)
    used = set()
    groups = defaultdict(list)
    for link in decisions:
        ref = str(link["bovada_reference"])
        if (
            ref in used
            or link["reviewed"] is not True
            or not link["reviewer"].strip()
            or not link["evidence_reference"].strip()
        ):
            raise ValueError("Unreviewed or duplicate link")
        used.add(ref)
        ticket, cash = tickets[ref]
        (row,) = links[link["run"], str(link["quote_id"]), link["model_version"]]
        (leg,) = json.loads(ticket["legs_json"])
        line = _ticket_line(ticket)
        if (
            row["ledger_sha256"] != link["ledger_sha256"]
            or not row["ev"]
            or not row["segment"]
            or row["matchup_status"] != "CONFIRMED"
            or not row["quote_id"]
            or row["event_id"] != str(leg["event_id"])
            or leg.get("period") != "Game"
            or row["market"] != ticket["market"]
            or row["side"] != ticket["direction"]
            or float(row["odds"]) != ticket["price_american"]
            or (row["market"] != "Moneyline" and float(row["line"]) != line)
            or not stamp(row["quote_as_of_utc"])
            <= stamp(row["score_utc"])
            <= stamp(ticket["placed_utc"])
            < min(stamp(row["start_utc"]), stamp(leg["event_date"]))
            or stamp(link["reviewed_utc"]) < stamp(ticket["placed_utc"])
        ):
            raise ValueError("Reviewed contract or chronology mismatch")
        groups[row["model_version"], row["market"], row["segment"]].append(cash)
    return [
        dict(
            model_version=k[0],
            market=k[1],
            segment=k[2],
            bets=len(values),
            pnl=sum(values) / 100,
            per_bet=sum(values) / 100 / len(values),
        )
        for k, values in groups.items()
    ]


def apply_links(rows, account):
    for r in rows:
        for link in account.get("links", []):
            if (r["model_version"], r["market"], r["segment"]) == (
                link["model_version"],
                link["market"],
                link["segment"],
            ):
                r.update(
                    cash_attribution_status="REVIEWED_EXACT_SEGMENT_SOURCE_DECLARED",
                    cash_bets=link["bets"],
                    cash_pnl=link["pnl"],
                    cash_pnl_per_bet=link["per_bet"],
                    cash_coverage="REPEATED_HISTORICAL_SEGMENT_NON_ADDITIVE",
                )


def read_cash(db, history=()):
    if not db.is_file():
        return {"status": "NO_ACCOUNTS_DB"}
    with closing(sqlite3.connect(db.resolve().as_uri() + "?mode=ro", uri=True)) as c:
        c.row_factory = sqlite3.Row
        c.execute("BEGIN")
        dq = c.execute("SELECT * FROM dq_runs ORDER BY run_id DESC LIMIT 1").fetchone()
        if not dq or dq["status"] != "PASSED" or not json.loads(dq["gates_json"]):
            return {"status": "RECONCILIATION_REQUIRED"}
        run = dq["run_id"]
        if c.execute("SELECT count(*) FROM raw_transactions").fetchone()[0] != dq["raw_transactions"]:
            return {"status": "RECONCILIATION_REQUIRED"}
        for file in c.execute("SELECT content,sha256 FROM export_files WHERE role='json'"):
            if sha(file["content"]) != file["sha256"]:
                return {"status": "EXPORT_HASH_MISMATCH"}
        exports = [
            dict(x)
            for x in c.execute(
                """
            SELECT f.file_name, f.sha256, w.from_utc, w.to_utc, e.unique_ids
            FROM coverage_windows w JOIN export_files f USING(stem) JOIN export_runs e USING(stem)
            WHERE f.role='json' AND w.status='COMPLETE' AND e.status='COMPLETE'
            AND e.finished_at_utc <= ? ORDER BY w.to_utc""",
                (dq["started_utc"],),
            )
        ]
        if not exports:
            return {"status": "NO_COMPLETE_WINDOW"}
        windows = [(stamp(r["from_utc"]), stamp(r["to_utc"])) for r in exports]
        tickets = list(
            c.execute(
                """SELECT * FROM c_raw_tickets WHERE run_id=? AND sport='NCAAFB'
                 AND is_live=0 AND ticket_status='SETTLED' AND net_pnl_basis='RAW_LIFECYCLE'
                 AND bet_type='Single' AND legs=1 AND market_scope='MODEL_MARKET'""",
                (run,),
            )
        )
        groups = defaultdict(list)
        refs, used = {}, set()
        for t in tickets:
            ids = json.loads(t["raw_transaction_ids"])
            ref = t["bovada_reference"]
            if (
                not ref
                or str(ref) in refs
                or not ids
                or len(set(ids)) != len(ids)
                or used.intersection(ids)
            ):
                raise ValueError("Ambiguous ticket or duplicate transaction")
            used.update(ids)
            if not stamp(t["placed_utc"]) <= stamp(t["settled_utc"]):
                raise ValueError("Ticket timing")
            if any(
                not any(start <= stamp(t[k]) <= end for start, end in windows)
                for k in ("placed_utc", "settled_utc")
            ):
                raise ValueError("Ticket outside complete exports")
            items = []
            for tid in ids:
                (item,) = c.execute(
                    "SELECT item_json,wallet_currency FROM raw_transactions WHERE transaction_id=?",
                    (tid,),
                ).fetchall()
                if item["wallet_currency"] != "USD":
                    raise ValueError("Unknown account currency")
                items.append(json.loads(item["item_json"], parse_float=Decimal))
            cash, bonus = split_wallet(items, t["net_pnl_cents"])
            refs[str(ref)] = (t, cash)
            for label in ("All", t["market"]):
                groups[label].append((cash, bonus))
        summary = []
        for label, group in groups.items():
            cash = sum(x[0] for x in group)
            summary.append(
                dict(
                    market=label,
                    tickets=len(group),
                    cash_pnl=cash / 100,
                    cash_per_ticket=cash / 100 / len(group),
                    bonus_pnl=sum(x[1] for x in group) / 100,
                )
            )
        report = dict(
            status="VERIFIED_ACCOUNT_ONLY",
            run=run,
            as_of=exports[-1]["to_utc"],
            exports=exports,
            summary=summary,
            model_link="NO_VERIFIED_SEGMENT_LINK",
        )
        file = db.with_name("ncaafb_reviewed_links.json")
        if file.exists():
            raw = file.read_bytes()
            report["review_sha256"] = sha(raw)
            try:
                links = reviewed_matches(json.loads(raw), history, refs)
                if links:
                    report.update(links=links, model_link="REVIEWED_EXACT_SEGMENT_SOURCE_DECLARED")
            except (KeyError, ValueError, TypeError, AttributeError):
                report["model_link"] = "BLOCKED_INVALID_REVIEW"
        return report


def account_report(db, history=()):
    try:
        return read_cash(db, history)
    except (sqlite3.Error, KeyError, TypeError, ValueError, ArithmeticError, OSError):
        return {"status": "BLOCKED_ACCOUNT_VERIFICATION"}
