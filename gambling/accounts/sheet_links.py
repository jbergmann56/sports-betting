"""Link Bovada tickets to the sealed bet-sheet rows they were bet from (docs/betsheets/attribution-spec.md).

Approved 2026-12-09:
* D1 latest run that scored the contract before placement;
* D2 a different price still counts, flagged;
* D3 a contract with signals from several releases is credited to each release's view, never twice in totals
  (one primary link per ticket);
* D4 bets on scored non-signal rows are kept as "against model";
* D5 NBA and NFL first.

Inputs:
* tickets of the latest passed accounts import (``c_raw_tickets``);
* recorded sheet runs (``pipeline_runs`` in gambling.sqlite) and each run folder's ``betsheet_v1.csv``, which falls
  back to the recorded ``pipeline_sheet_rows``.

A run folder whose seal is broken is not used. Output: an append-only link run in the accounts database.
"""
from __future__ import annotations

import csv
import hashlib
import json
import sqlite3
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from gambling.betsheets import contract as c

LINKER = "gambling.accounts.sheet_links/1"
SPORTS = ("NBA", "NFL")
SIGNAL_CLASSES = ("SHEET_SIGNAL_EXACT", "SHEET_SIGNAL_PRICE_DIFF")
EV_BUCKETS = ((0.02, "0-2%"), (0.05, "2-5%"), (0.10, "5-10%"), (float("inf"), "10%+"))


def _num(v) -> Optional[float]:
    try:
        return None if v in (None, "") else float(v)
    except (TypeError, ValueError):
        return None


def _t(v) -> Optional[datetime]:
    if not v:
        return None
    return datetime.fromisoformat(str(v).replace("Z", "+00:00")).astimezone(timezone.utc)


def ev_bucket(ev: Optional[float]) -> str:
    for top, name in EV_BUCKETS:
        if ev is not None and ev < top:
            return name
    return "unknown"


def research_segment(release_id: str, ev: Optional[float]) -> str:
    return f"{release_id.split('_')[1] if '_' in release_id else release_id} EV {ev_bucket(ev)}"


# ------------------------------------------------------------------------------------------------ tickets
def load_tickets(accounts_db: Path) -> tuple[int, list[dict]]:
    """Every ticket of the latest passed import (all sports: the weekly package reconciles to the cent)."""
    with closing(sqlite3.connect(Path(accounts_db).resolve().as_uri() + "?mode=ro", uri=True)) as con:
        rid = con.execute("SELECT run_id FROM latest_passed_run").fetchone()[0]
        cols = ("bovada_reference", "placed_utc", "settled_utc", "ticket_status", "bet_type", "legs", "legs_json",
                "sport", "market", "is_live", "away", "home", "selection", "direction", "price_american",
                "risk_cents", "net_pnl_cents", "result", "period")
        rows = [dict(zip(cols, r)) for r in con.execute(
            f"SELECT {', '.join(cols)} FROM c_raw_tickets WHERE run_id=? ORDER BY placed_utc", (rid,))]
    return rid, rows


def _ticket_line(t: dict) -> Optional[float]:
    if t["market"] not in ("Spread", "Total"):
        return None
    try:
        return float(str(t["selection"]).split()[-1])
    except (ValueError, IndexError):
        return None


# ------------------------------------------------------------------------------------------------ sheet rows
def _local_run_dir(run_dir: str, data_dir: Path) -> Path:
    """A recorded run path (possibly Windows) mapped onto this machine's data folder."""
    p = Path(run_dir)
    if p.is_dir():
        return p
    parts = str(run_dir).replace("\\", "/").split("/")
    if "daily" in parts:
        return Path(data_dir).joinpath(*parts[parts.index("daily"):])
    return p


def load_sheet_rows(scoring_db: Path, data_dir: Path, sports=SPORTS) -> tuple[list[dict], dict]:
    """Every recorded run row of ``sports`` with its run key, folder and seal status."""
    from gambling.pipeline import run_archive
    rows, seals = [], {}
    with closing(sqlite3.connect(Path(scoring_db).resolve().as_uri() + "?mode=ro", uri=True)) as con:
        runs = con.execute(f"SELECT run_key, sport, run_dir, started_utc FROM pipeline_runs WHERE sport IN "
                           f"({','.join('?' * len(sports))})", sports).fetchall()
        for run_key, sport, run_dir, started in runs:
            local = _local_run_dir(run_dir, data_dir)
            seal = run_archive.verify(local)["status"] if local.is_dir() else "FOLDER_MISSING"
            seals[run_key] = seal
            v1 = local / "betsheet_v1.csv"
            if v1.is_file():
                with open(v1, newline="", encoding="utf-8") as f:
                    rs = list(csv.DictReader(f))
            else:
                rs = [json.loads(j) for (j,) in con.execute(
                    "SELECT row_json FROM pipeline_sheet_rows WHERE run_key=? ORDER BY row_no", (run_key,))]
            for r in rs:
                r.setdefault("sport", sport)
                rows.append({**r, "_run_key": run_key, "_run_dir": str(local), "_seal": seal,
                             "_started": started})
    return rows, seals


def _same_event(t: dict, leg: dict, r: dict) -> bool:
    if str(r.get("event_id")) == str(leg.get("event_id")):
        return True
    return r.get("away") == t["away"] and r.get("home") == t["home"] and \
        str(r.get("start_time_utc", ""))[:10] == str(leg.get("event_date", ""))[:10]


def _contract_match(t: dict, leg: dict, r: dict, line: Optional[float]) -> bool:
    if r.get("market") != t["market"] or r.get("side") != t["direction"] or not _same_event(t, leg, r):
        return False
    if t["market"] in ("Spread", "Total"):
        rl = _num(r.get("line"))
        return rl is not None and line is not None and abs(rl - line) < 1e-9
    return True


def _scored_before(r: dict, placed: datetime) -> bool:
    q, s = _t(r.get("quote_as_of_utc")), _t(r.get("score_as_of_utc")) or _t(r.get("_started"))
    return q is not None and s is not None and q <= s <= placed and q <= placed


def _signal(r: dict) -> Optional[tuple[str, str, str]]:
    """(basis, release, segment) when the row is a positive-EV signal."""
    pos = c.positive_ev_view([r])
    if not pos:
        return None
    basis = pos[0]["ev_signal_basis"]
    if basis == "ORIGINAL_MODEL":
        return basis, r.get("model_release_id"), r.get("original_tier") or "NONE"
    rel = r.get("research_release_id") or "RESEARCH"
    return basis, rel, research_segment(rel, _num(r.get("research_ev")))


# ------------------------------------------------------------------------------------------------ linking
def classify(t: dict, rows: list[dict], first_run_utc: dict) -> list[dict]:
    """The link rows for one ticket (first is primary)."""
    base = dict(bovada_reference=t["bovada_reference"], sport=t["sport"], market=t["market"], side=t["direction"],
                away=t["away"], home=t["home"], placed_utc=t["placed_utc"], settled_utc=t["settled_utc"],
                ticket_status=t["ticket_status"], result=t["result"], risk_cents=t["risk_cents"],
                net_pnl_cents=t["net_pnl_cents"], price_placed=t["price_american"], line_placed=_ticket_line(t))
    legs = json.loads(t["legs_json"]) if t["legs_json"] else []
    if t["bet_type"] != "Single" or len(legs) != 1:
        return [{**base, "attribution_class": "MULTI_LEG", "reason": f"{t['bet_type']} ({len(legs)} legs)"}]
    leg = legs[0]
    base["event_id"] = str(leg.get("event_id", ""))
    if t["sport"] not in SPORTS:
        return [{**base, "attribution_class": "NOT_ON_SHEET", "reason": "sport not in the first build (D5)"}]
    if t["is_live"] or (leg.get("period") not in (None, "Game")):
        return [{**base, "attribution_class": "NOT_ON_SHEET",
                 "reason": "live bet" if t["is_live"] else f"period {leg.get('period')}"}]
    placed = _t(t["placed_utc"])
    first = first_run_utc.get(t["sport"])
    if first is None or placed < first:
        return [{**base, "attribution_class": "PRE_ARCHIVE", "reason": "placed before the first recorded sheet run"}]
    line = base["line_placed"]
    cands = [r for r in rows if r.get("sport") == t["sport"] and _contract_match(t, leg, r, line)
             and _scored_before(r, placed)]
    broken = [r for r in cands if r["_seal"] == "MODIFIED"]
    cands = [r for r in cands if r["_seal"] != "MODIFIED"]
    if not cands:
        if broken:
            reason = "seal broken on the only matching run"
        elif any(r.get("sport") == t["sport"] and _same_event(t, leg, r) for r in rows):
            reason = "game on a recorded sheet, but not this side and line scored before placement"
        else:
            reason = "no recorded run covered this game (gap in the run archive)"
        return [{**base, "attribution_class": "NOT_ON_SHEET", "reason": reason}]
    latest = max(_t(r.get("score_as_of_utc")) or _t(r["_started"]) for r in cands)          # D1
    run_rows = [r for r in cands if (_t(r.get("score_as_of_utc")) or _t(r["_started"])) == latest]
    links = []
    for r in run_rows:
        sig = _signal(r)
        price = _num(r.get("american_odds"))
        common = dict(run_key=r["_run_key"], run_dir=r["_run_dir"], archive_status=r["_seal"],
                      release_role=r.get("release_role"), line_scored=_num(r.get("line")), price_scored=price,
                      quote_as_of_utc=r.get("quote_as_of_utc"), score_as_of_utc=r.get("score_as_of_utc"))
        if sig:
            basis, rel, seg = sig
            exact = price is not None and t["price_american"] is not None and abs(price - t["price_american"]) < 1e-9
            links.append({**base, **common, "attribution_class": "SHEET_SIGNAL_EXACT" if exact
                          else "SHEET_SIGNAL_PRICE_DIFF", "reason": None if exact else
                          f"sheet {price:+g}, placed {t['price_american']:+g}", "release_id": rel,
                          "signal_basis": basis, "segment": seg,
                          "ev_scored": _num(r.get("ev" if basis == "ORIGINAL_MODEL" else "research_ev"))})
        else:
            links.append({**base, **common, "attribution_class": "SHEET_SCORED_NOT_SIGNAL",
                          "reason": "on the sheet without a positive-EV signal (against model, D4)",
                          "release_id": r.get("model_release_id"), "signal_basis": "NOT_SIGNAL",
                          "segment": r.get("original_tier") or "NONE", "ev_scored": _num(r.get("ev"))})
    # one link per release view (D3): research rows repeat the same V3 signal under R4 and R3; keep one
    uniq, seen = [], set()
    for lk in links:
        k = (lk["release_id"], lk["segment"], lk["attribution_class"])
        if k not in seen:
            seen.add(k)
            uniq.append(lk)
    order = {"SHEET_SIGNAL_EXACT": 0, "SHEET_SIGNAL_PRICE_DIFF": 1, "SHEET_SCORED_NOT_SIGNAL": 2}
    role = {"CHAMPION": 0, "CHALLENGER": 1}
    uniq.sort(key=lambda lk: (order[lk["attribution_class"]], lk["signal_basis"] != "ORIGINAL_MODEL",
                              role.get(lk.get("release_role"), 2)))
    return uniq


COLUMNS = ("link_run_id", "bovada_reference", "link_no", "is_primary", "attribution_class", "reason", "sport",
           "event_id", "market", "side", "away", "home", "placed_utc", "settled_utc", "ticket_status", "result",
           "risk_cents", "net_pnl_cents", "line_placed", "price_placed", "run_key", "run_dir", "archive_status",
           "release_id", "release_role", "signal_basis", "segment", "line_scored", "price_scored", "ev_scored",
           "quote_as_of_utc", "score_as_of_utc")


def link_tickets(accounts_db: Path, scoring_db: Path, data_dir: Path, now: Optional[datetime] = None,
                 sports=SPORTS) -> dict:
    """Append one link run for the latest accounts import; return its summary."""
    from gambling.accounts.importer import open_accounts_db
    rid, tickets = load_tickets(accounts_db)
    rows, seals = load_sheet_rows(scoring_db, data_dir, sports)
    first = {}
    for r in rows:
        s = _t(r["_started"])
        if s and (r["sport"] not in first or s < first[r["sport"]]):
            first[r["sport"]] = s
    out, counts = [], {}
    for t in tickets:
        links = classify(t, rows, first)
        for i, lk in enumerate(links, 1):
            out.append({**lk, "link_no": i, "is_primary": int(i == 1)})
        counts[links[0]["attribution_class"]] = counts.get(links[0]["attribution_class"], 0) + 1
    sha = hashlib.sha256(Path(scoring_db).read_bytes()).hexdigest()
    with closing(open_accounts_db(accounts_db, scoring_db)) as con:
        prev = con.execute("SELECT accounts_run_id, scoring_db_sha256, counts_json FROM link_runs "
                           "ORDER BY link_run_id DESC LIMIT 1").fetchone()
        if prev and prev[0] == rid and prev[1] == sha:
            return {"status": "UNCHANGED", "accounts_run_id": rid, "counts": json.loads(prev[2])}
        cur = con.execute("INSERT INTO link_runs (accounts_run_id, created_utc, linker, scoring_db_sha256, sports, "
                          "counts_json) VALUES (?, ?, ?, ?, ?, ?)",
                          (rid, (now or datetime.now(timezone.utc)).isoformat(), LINKER, sha, json.dumps(list(sports)),
                           json.dumps(counts, sort_keys=True)))
        lrid = cur.lastrowid
        con.executemany(f"INSERT INTO ticket_sheet_links ({', '.join(COLUMNS)}) VALUES ({', '.join('?' * len(COLUMNS))})",
                        [tuple({**lk, "link_run_id": lrid}.get(k) for k in COLUMNS) for lk in out])
        con.commit()
    return {"status": "LINKED", "link_run_id": lrid, "accounts_run_id": rid, "tickets": len(tickets),
            "links": len(out), "counts": counts, "runs": len(seals),
            "runs_with_broken_seal": sorted(k for k, v in seals.items() if v == "MODIFIED")}


def signal_links(accounts_db: Path) -> Optional[dict]:
    """The latest link run's settled signal links (exact and price-difference, D2), for the sheet's cash columns.
    None when no link run exists yet (the sheet then falls back to the legacy strict links)."""
    with closing(sqlite3.connect(Path(accounts_db).resolve().as_uri() + "?mode=ro", uri=True)) as con:
        try:
            meta = con.execute("SELECT link_run_id, accounts_run_id FROM link_runs ORDER BY link_run_id DESC "
                               "LIMIT 1").fetchone()
        except sqlite3.OperationalError:
            return None
        if meta is None:
            return None
        rows = con.execute("SELECT release_id, market, segment, risk_cents, net_pnl_cents, settled_utc FROM "
                           "ticket_sheet_links WHERE link_run_id=? AND attribution_class IN (?, ?) "
                           "AND ticket_status='SETTLED'", (meta[0], *SIGNAL_CLASSES)).fetchall()
    return {"link_run_id": meta[0], "accounts_run_id": meta[1],
            "links": [dict(release_id=r[0], market=r[1], segment=r[2], stake=(r[3] or 0) / 100,
                           pnl=(r[4] or 0) / 100, settled_utc=r[5]) for r in rows]}


__all__ = ["LINKER", "SIGNAL_CLASSES", "classify", "ev_bucket", "link_tickets", "load_sheet_rows", "load_tickets",
           "research_segment", "signal_links"]
