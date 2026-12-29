"""Link Bovada tickets to the sealed bet-sheet rows they were bet from (docs/betsheets/attribution-spec.md).

Approved 2026-12-09:
* D1 latest run that scored the contract before placement;
* D2 a different price still counts, flagged;
* D3 a contract with signals from several releases is credited to each release's view, never twice in totals
  (one primary link per ticket);
* D4 bets on scored non-signal rows are kept as "against model";
* D5 NBA and NFL first (NCAABB, NCAAFB and NHL added later; NHL in /7 from sealed V11 morning runs).

Linker /8 (2026-12-23) also writes ``user_paste_prebet`` links for NHL and NCAAFB tickets the strict path could not
credit, from user-pasted runs (``paste_links``), to their own table ``ticket_paste_links`` (migration 0007). They are
never in ``ticket_sheet_links``, so never primary, never in ``signal_links`` (sheet cash) or strict counts.

Inputs:
* tickets of the latest passed accounts import (``c_raw_tickets``);
* recorded sheet runs (``pipeline_runs`` in gambling.sqlite) and each run folder's ``betsheet_v1.csv``, which falls
  back to the recorded ``pipeline_sheet_rows``.

Strict pre-bet evidence (attribution spec section 3 rule 7; PR #73 consolidation gate, linker /3): a row is admissible
only when its run folder verifies INTACT and the scored sheet it was read from (``betsheet_v1.csv``) is one of the
sealed files. MODIFIED, UNSEALED, FOLDER_MISSING and ARTIFACT_NOT_SEALED runs never give an ``original_prebet`` link;
the ticket keeps reason ``SEAL_BROKEN`` with the run's evidence status in ``archive_status`` and the reason text.
The recorded database rows are read only for those runs, so the reason can name what was found.

Probabilities (PR #73 G2): ``p_win_scored`` / ``p_push_scored`` / ``ev_placed`` are unconditional (all settlements).
A row whose model output is conditional on a decisive result (integer line, push probability unknown) carries
``p_win_decisive_scored`` and ``ev_conditional_placed`` instead; its unconditional expectation stays NULL with
``expectation_status``. An NFL moneyline's expectation stays NULL until the tie-refund settlement rule is verified.
Output: an append-only link run in the accounts database.
"""
from __future__ import annotations

import csv
import hashlib
import json
import math
import sqlite3
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from gambling.betsheets import contract as c

LINKER = "gambling.accounts.sheet_links/8"   # /8: user_paste_prebet links (NHL, NCAAFB); /7: NHL V11 morning runs
ADMISSIBLE_SEAL = "INTACT"
SEALED_SHEET = "betsheet_v1.csv"
SPORTS = ("NBA", "NFL", "NCAABB", "NCAAFB", "NHL")
FILE_SPORTS = ("NCAAFB", "NHL")      # sealed run folders only; never recorded in pipeline_runs
SIGNAL_CLASSES = ("SHEET_SIGNAL_EXACT", "SHEET_SIGNAL_PRICE_DIFF")
# research EV buckets (agreed with ChatGPT 2026-12-09): lower bound inclusive, upper bound exclusive
EV_BUCKETS = ((0.0, "EV_NEGATIVE"), (0.02, "EV_0_2"), (0.05, "EV_2_5"), (0.10, "EV_5_10"), (float("inf"), "EV_10_PLUS"))
EV_UNAVAILABLE = "EV_UNAVAILABLE"
MODEL_MARKETS = ("Moneyline", "Spread", "Total")
ATTRIBUTION_BASIS = "original_prebet"


def _num(v) -> Optional[float]:
    try:
        return None if v in (None, "") else float(v)
    except (TypeError, ValueError):
        return None


def _t(v) -> Optional[datetime]:
    if not v:
        return None
    try:
        stamp = datetime.fromisoformat(str(v).replace("Z", "+00:00"))
        return stamp.astimezone(timezone.utc) if stamp.tzinfo else None
    except (ValueError, OverflowError):
        return None


def ev_bucket(ev: Optional[float]) -> str:
    """EV_NEGATIVE (<0), EV_0_2 [0, 2%), EV_2_5 [2, 5%), EV_5_10 [5, 10%), EV_10_PLUS (>=10%), EV_UNAVAILABLE."""
    if ev is None or ev != ev:
        return EV_UNAVAILABLE
    for top, name in EV_BUCKETS:
        if ev < top:
            return name
    return EV_BUCKETS[-1][1]


def research_segment(release_id: str, ev: Optional[float]) -> str:
    """The research segment of a broad-layer EV (the release id is carried separately)."""
    return ev_bucket(ev)


def american_profit(price: Optional[float]) -> Optional[float]:
    if price is None or price == 0:
        return None
    return price / 100 if price > 0 else 100 / abs(price)


def ev_at_price(p_win: Optional[float], p_push: Optional[float], price: Optional[float]) -> Optional[float]:
    """Push-aware EV per unit staked at an American price: P(win) * profit - P(loss)."""
    b = american_profit(price)
    if p_win is None or p_push is None or b is None:      # an unknown push probability is never read as zero
        return None
    p_loss = 1 - p_win - p_push
    return p_win * b - p_loss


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
    parts = str(run_dir).replace("\\", "/").split("/")
    if "daily" not in parts:
        return p
    tail = parts[parts.index("daily"):]
    mapped = Path(data_dir).joinpath(*tail)
    if mapped.is_dir():
        return mapped
    # the folder was moved after it was recorded (2026-12-14: daily/NBA/runs/<date>/<run> became
    # daily/NBA/<date>/<run>): find the same run id under the sport's folder, keeping any slates/<date> tail
    if len(tail) >= 3:
        sport_dir = Path(data_dir) / tail[0] / tail[1]
        run_id = next((t for t in reversed(tail) if len(t) == 16 and t.endswith("Z") and t[8] == "T"), None)
        if run_id and sport_dir.is_dir():
            rest = tail[tail.index(run_id) + 1:]
            hits = sorted(d for d in sport_dir.rglob(run_id) if d.is_dir() and (d.joinpath(*rest)).is_dir())
            if len(hits) == 1:
                return hits[0].joinpath(*rest)
    return mapped


def evidence_status(run_dir: Path) -> str:
    """INTACT only when the folder verifies and the scored sheet is one of its sealed files; else the failure."""
    from gambling.pipeline import run_archive
    run_dir = Path(run_dir)
    if not run_dir.is_dir():
        return "FOLDER_MISSING"
    status = run_archive.verify(run_dir)["status"]
    if status != "INTACT":
        return status
    index = json.loads((run_dir / run_archive.ARCHIVE_INDEX).read_text(encoding="utf-8"))
    return "INTACT" if any(f["path"] == SEALED_SHEET for f in index.get("files", [])) else "ARTIFACT_NOT_SEALED"


def _nba_receipts(con, data_dir):
    """Index authenticated pregame observations by their full offered contract and capture time."""
    from urllib.parse import urlsplit
    tables = {r[0] for r in con.execute("SELECT name FROM sqlite_master WHERE type IN ('table','view')")}
    if not {"quote_observations", "fetch_attempts"} <= tables:
        return {}
    root = (Path(data_dir) / "captures").resolve()
    digests, receipts = {}, {}
    sql = """SELECT q.event_id,q.price_id,q.market,q.side,q.line,q.odds_american,
                    q.quote_captured_utc,q.start_utc,f.received_utc,f.url,f.run_id,f.body_file,f.body_sha256
             FROM quote_observations q JOIN fetch_attempts f USING(attempt_id)
             WHERE q.sport='NBA' AND f.sport='NBA' AND q.pregame_quote=1 AND q.period='Game'
               AND q.quote_status='OFFERED_PREGAME' AND f.outcome='OK' AND f.http_status=200
               AND q.received_utc=f.received_utc"""
    for event, price, market, side, line, odds, quote, tip, received, url, run, name, sha in con.execute(sql):
        if not all((event, price, odds, url, run, name, sha)):
            continue
        try:
            src = urlsplit(url)
            if src.scheme != "https" or src.hostname not in ("www.bovada.lv", "bovada.lv"):
                continue
            path = (root / run / name).resolve()
            if not path.is_relative_to(root):
                continue
            if path not in digests:
                with path.open("rb") as f:
                    digests[path] = hashlib.sha256(f.read()).hexdigest()
        except (ValueError, OSError):
            continue
        q, ts, start = _t(quote), _t(received), _t(tip)
        if digests[path] == sha and q and ts and start and q <= ts < start:
            key = (str(event), f"BOVADA:{price}", market, side, line, odds, q, start)
            receipts.setdefault(key, set()).add((ts, sha))
    return receipts


def _receipt(r, receipts):
    key = (str(r.get("event_id")), r.get("quote_id"), r.get("market"), r.get("side"),
           _num(r.get("line")), _num(r.get("american_odds")), _t(r.get("quote_as_of_utc")),
           _t(r.get("start_time_utc")))
    score = _t(r.get("score_as_of_utc"))
    matches = {digest for ts, digest in receipts.get(key, ()) if score and ts <= score}
    return next(iter(matches)) if len(matches) == 1 else None


def load_sheet_rows(scoring_db: Path, data_dir: Path, sports=SPORTS) -> tuple[list[dict], dict]:
    """Every recorded run row of ``sports`` with its run key, folder, evidence status and row source."""
    rows, seals = [], {}
    with closing(sqlite3.connect(Path(scoring_db).resolve().as_uri() + "?mode=ro", uri=True)) as con:
        receipts = _nba_receipts(con, data_dir) if "NBA" in sports else {}
        runs = con.execute(f"SELECT run_key, sport, run_dir, started_utc FROM pipeline_runs WHERE sport IN "
                           f"({','.join('?' * len(sports))})", sports).fetchall()
        for run_key, sport, run_dir, started in runs:
            local = _local_run_dir(run_dir, data_dir)
            seal = evidence_status(local)
            seals[run_key] = seal
            v1 = local / SEALED_SHEET
            source = "SEALED_FILE" if seal == ADMISSIBLE_SEAL else "RECORDED_ROWS"
            if v1.is_file():
                with open(v1, newline="", encoding="utf-8") as f:
                    rs = list(csv.DictReader(f))
            else:
                rs = [json.loads(j) for (j,) in con.execute(
                    "SELECT row_json FROM pipeline_sheet_rows WHERE run_key=? ORDER BY row_no", (run_key,))]
            nos = {}
            for n, q, rel in con.execute(
                    "SELECT row_no, quote_id, model_release_id FROM pipeline_sheet_rows WHERE run_key=?", (run_key,)):
                key = (q, rel)
                nos[key] = None if sport == "NBA" and key in nos else n
            for r in rs:
                r.setdefault("sport", sport)
                if sport == "NBA":
                    r["sport"] = sport
                    r["_receipt_sha"] = _receipt(r, receipts)
                rows.append({**r, "_run_key": run_key, "_run_dir": str(local), "_seal": seal, "_source": source,
                             "_started": started, "_row_no": nos.get((r.get("quote_id"), r.get("model_release_id")))})
    if "NCAAFB" in sports:
        from .ncaafb_rows import load_rows
        file_rows, file_seals = load_rows(data_dir)
        rows.extend(file_rows)
        seals.update(file_seals)
    if "NHL" in sports:
        from .nhl_rows import load_rows as load_nhl
        file_rows, file_seals = load_nhl(data_dir)
        rows.extend(file_rows)
        seals.update(file_seals)
    return rows, seals


def _same_event(t: dict, leg: dict, r: dict) -> bool:
    if t["sport"] == "NBA":
        return bool(leg.get("event_id")) and str(r.get("event_id")) == str(leg["event_id"])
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


def _chronology(r: dict, placed: datetime) -> str:
    """VERIFIED (quote <= score <= kickoff and score <= placement), AFTER_KICKOFF, AFTER_PLACEMENT, or UNVERIFIED.

    Every time must be explicit on the row (PR #79 verification): a missing score time is never replaced by the run's
    start, and a row scored or quoted at or after the game's start is not pre-bet evidence for a pregame ticket."""
    q, sc, ko = _t(r.get("quote_as_of_utc")), _t(r.get("score_as_of_utc")), _t(r.get("start_time_utc"))
    if q is None or sc is None or ko is None or q > sc:
        return "UNVERIFIED"
    if sc >= ko or q >= ko:
        return "AFTER_KICKOFF"
    return "VERIFIED" if sc <= placed and q <= placed else "AFTER_PLACEMENT"


def _probabilities(r: dict, basis: str) -> tuple[Optional[float], Optional[float]]:
    if basis == "RESEARCH_BROAD_V3":
        return _num(r.get("research_p_win")), _num(r.get("research_p_push"))
    return _num(r.get("p_win")), _num(r.get("p_push"))


BASES = ("UNCONDITIONAL", "CONDITIONAL_DECISIVE")


def _probability_problem(pw, pp, pd, declared) -> Optional[str]:
    """Why a row's probabilities cannot be used (PR #79 verification), or None. Checks range, the simplex
    (P(win) + P(push) <= 1), agreement of P(win | decisive) with P(win) / (1 - P(push)), and the declared basis."""
    for name, v in (("p_win", pw), ("p_push", pp), ("p_win_given_decisive", pd)):
        if v is not None and not (math.isfinite(v) and 0.0 <= v <= 1.0):
            return f"{name} out of range"
    if declared is not None and declared not in BASES:
        return f"unknown probability_basis {declared}"
    if declared == "CONDITIONAL_DECISIVE" and pw is not None:
        return "conditional basis with an unconditional p_win"
    if declared == "UNCONDITIONAL" and pw is None:
        return "unconditional basis without p_win"
    if pw is not None and pp is not None:
        if pw + pp > 1 + 1e-9:
            return "p_win + p_push > 1"
        if pd is not None and pp < 1 and abs(pd - pw / (1 - pp)) > 1e-6:
            return "p_win_given_decisive disagrees with p_win / (1 - p_push)"
    return None


def expectation(r: dict, basis: str, sport: str, market: str, price: Optional[float]) -> dict:
    """Unconditional and decisive-outcome views of one credited row at the ticket's price (PR #73 G2).

    Unconditional: P(win), P(push) and push-aware EV, compared with all settlements. Conditional: P(win | decisive)
    and EV given a decisive result, compared with wins and losses only. Never converted into each other."""
    out = dict(probability_basis=None, p_win_scored=None, p_push_scored=None, ev_placed=None,
               p_win_decisive_scored=None, ev_conditional_placed=None, expectation_status="NO_MODEL_PROBABILITY")
    if basis == "NOT_EVALUATED":
        return out
    pw, pp = _probabilities(r, basis)
    pd = _num(r.get("research_p_win_given_decisive" if basis == "RESEARCH_BROAD_V3" else "p_win_given_decisive"))
    declared = (r.get("probability_basis") if basis == "ORIGINAL_MODEL" else None) or None
    b = american_profit(price)
    problem = _probability_problem(pw, pp, pd, declared)
    if problem:                       # fail closed: a malformed row gives no expectation of either kind
        out["expectation_status"] = f"INVALID_PROBABILITY: {problem}"
        return out
    if pw is not None:
        out.update(probability_basis=declared or "UNCONDITIONAL", p_win_scored=pw, p_push_scored=pp)
        if pd is None and pp is not None and pp < 1:
            pd = pw / (1 - pp)
        if pp is None:
            out["expectation_status"] = "PUSH_PROBABILITY_UNKNOWN"
        elif sport == "NFL" and market == "Moneyline":
            out["expectation_status"] = "NFL_MONEYLINE_TIE_RULE_UNVERIFIED"
        else:
            out["ev_placed"] = ev_at_price(pw, pp, price)
            out["expectation_status"] = "AVAILABLE" if out["ev_placed"] is not None else "NO_PRICE"
    elif pd is not None:
        out.update(probability_basis=declared or "CONDITIONAL_DECISIVE",
                   expectation_status="CONDITIONAL_ONLY_PUSH_PROBABILITY_UNKNOWN")
    if pd is not None:
        out["p_win_decisive_scored"] = pd
        out["ev_conditional_placed"] = pd * b - (1 - pd) if b is not None else None
    return out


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


def _not_signal(r: dict) -> tuple[str, str, str, str]:
    """(basis, release, segment, reason_code) for a scored row without a positive-EV signal.

    "Against model" needs the model to have judged this side: a frozen-model EV, a frozen tier of Pass, or a broad
    research EV. A row the model never evaluated is MISSING_PROBABILITY, not against the model."""
    if _num(r.get("ev")) is not None:
        return "ORIGINAL_MODEL", r.get("model_release_id"), r.get("original_tier") or "NONE", "AGAINST_MODEL_EV"
    if r.get("original_tier") == "Pass":
        return "ORIGINAL_MODEL", r.get("model_release_id"), "Pass", "AGAINST_MODEL_PASS"
    rev = _num(r.get("research_ev"))
    if rev is not None:
        rel = r.get("research_release_id") or "RESEARCH"
        return "RESEARCH_BROAD_V3", rel, research_segment(rel, rev), "AGAINST_MODEL_RESEARCH_EV"
    return "NOT_EVALUATED", r.get("model_release_id"), r.get("original_tier") or "NONE", "MISSING_PROBABILITY"


# ------------------------------------------------------------------------------------------------ linking
def _no_link(base: dict, cls: str, code: str, reason: str) -> list[dict]:
    return [{**base, "attribution_class": cls, "reason_code": code, "reason": reason}]


# Retrospective timing evidence only. The game book reports minutes, so use
# the beginning of the documented minute as an exclusive lower bound on tip.
# No model, capture, CLV or scheduling path consumes these adjudications.
_REVIEWED_NBA_STARTS = {
    ("34624998", "San Antonio Spurs", "Memphis Grizzlies",
     _t("2026-12-09T02:30:00Z"), _t("2026-12-09T02:45:00Z")): (
         _t("2026-12-09T02:48:00Z"), "0022601230",
         "https://statsdmz.nba.com/pdfs/20261208/20261208_SASMEM_book.pdf#page=9"),
}


def _timing_review(ticket, leg, row):
    if (ticket["away"], ticket["home"]) != (row.get("away"), row.get("home")):
        return None
    key = (str(leg.get("event_id")), ticket["away"], ticket["home"],
           _t(row.get("start_time_utc")), _t(leg.get("event_date")))
    return _REVIEWED_NBA_STARTS.get(key)


def classify(t: dict, rows: list[dict], first_run_utc: dict) -> list[dict]:
    """The link rows for one ticket (first is primary). Every ticket gets a reason_code."""
    base = dict(bovada_reference=t["bovada_reference"], sport=t["sport"], market=t["market"], side=t["direction"],
                away=t["away"], home=t["home"], placed_utc=t["placed_utc"], settled_utc=t["settled_utc"],
                ticket_status=t["ticket_status"], result=t["result"], risk_cents=t["risk_cents"],
                net_pnl_cents=t["net_pnl_cents"], price_placed=t["price_american"], line_placed=_ticket_line(t))
    legs = json.loads(t["legs_json"]) if t["legs_json"] else []
    if t["bet_type"] != "Single" or len(legs) != 1:
        return _no_link(base, "MULTI_LEG", "MULTI_LEG", f"{t['bet_type']} ({len(legs)} legs)")
    leg = legs[0]
    base["event_id"] = str(leg.get("event_id", ""))
    if t["sport"] not in SPORTS:
        return _no_link(base, "NOT_ON_SHEET", "UNSUPPORTED_SPORT", "sport not in the first build (D5)")
    if t["is_live"]:
        return _no_link(base, "NOT_ON_SHEET", "LIVE_BET", "live bet")
    if leg.get("period") not in (None, "Game"):
        return _no_link(base, "NOT_ON_SHEET", "NON_FULL_GAME", f"period {leg.get('period')}")
    if t["market"] not in MODEL_MARKETS:
        return _no_link(base, "NOT_ON_SHEET", "UNSUPPORTED_MARKET", f"market {t['market']}")
    placed = _t(t["placed_utc"])
    if placed is None:               # placement outside the export's coverage: no chronology, never a strict link
        return _no_link(base, "NOT_ON_SHEET", "CHRONOLOGY_UNVERIFIED",
                        f"placement time not in the export ({t['ticket_status']})")
    first = first_run_utc.get(t["sport"])
    if first is None or placed < first:
        return _no_link(base, "PRE_ARCHIVE", "PRE_ARCHIVE", "placed before the first recorded sheet run")
    line = base["line_placed"]
    same = [r for r in rows if r.get("sport") == t["sport"] and _contract_match(t, leg, r, line)]
    timed = [(r, _chronology(r, placed)) for r in same]
    if same and t["sport"] == "NBA":
        event_time = _t(leg.get("event_date"))
        for r, ch in timed:
            if ch != "VERIFIED":
                continue
            review = _timing_review(t, leg, r)
            if not event_time or placed >= (review[0] if review else min(event_time, _t(r["start_time_utc"]))):
                return _no_link(base, "NOT_ON_SHEET", "CHRONOLOGY_UNVERIFIED",
                                "TIP_UNVERIFIED: placement must precede the verified pregame cutoff")
    cands = [r for r, ch in timed if ch == "VERIFIED" and r["_seal"] == ADMISSIBLE_SEAL]
    if not cands:
        invalid = [r for r, ch in timed if ch == "VERIFIED"]
        if invalid:
            last = max(invalid, key=lambda r: _t(r["score_as_of_utc"]))
            found = sorted({r["_seal"] for r in invalid})
            return _no_link({**base, "archive_status": last["_seal"], "run_key": last["_run_key"]}, "NOT_ON_SHEET",
                            "SEAL_BROKEN", f"matching run evidence not INTACT ({', '.join(found)}); no strict link")
        if any(ch == "UNVERIFIED" for _, ch in timed):
            return _no_link(base, "NOT_ON_SHEET", "CHRONOLOGY_UNVERIFIED",
                            "this contract and line was scored, but a quote, score or kickoff time is missing or out "
                            "of order")
        if any(ch == "AFTER_KICKOFF" for _, ch in timed) and not any(ch == "AFTER_PLACEMENT" for _, ch in timed):
            return _no_link(base, "NOT_ON_SHEET", "CHRONOLOGY_UNVERIFIED",
                            "this contract and line was scored only at or after kickoff; not pre-bet evidence")
        if same:
            return _no_link(base, "NOT_ON_SHEET", "SCORED_AFTER_PLACEMENT",
                            "this contract and line was scored only after placement")
        if any(r.get("sport") == t["sport"] and _same_event(t, leg, r) for r in rows):
            return _no_link(base, "NOT_ON_SHEET", "MISMATCHED_LINE_OR_SIDE",
                            "game on a recorded sheet, but not this side and line")
        return _no_link(base, "NOT_ON_SHEET", "MISSING_EVENT",
                        "no recorded run covered this event (gap in the run archive)")
    # D1: the latest RUN that scored the contract before placement. Releases in one run carry score times a few
    # seconds apart (R4 before R3), so the run is chosen by its latest row and every release row of that run is
    # credited; comparing single row timestamps would keep only the last-scored release (R3) and drop R4.
    latest = max(_t(r["score_as_of_utc"]) for r in cands)
    latest_runs = {r["_run_key"] for r in cands if _t(r["score_as_of_utc"]) == latest}
    run_rows = [r for r in cands if r["_run_key"] in latest_runs]
    if t["sport"] == "NBA":
        if len({r["_run_key"] for r in run_rows}) != 1 or len({
                r.get("model_release_id") for r in run_rows}) != len(run_rows):
            return _no_link(base, "NOT_ON_SHEET", "CHRONOLOGY_UNVERIFIED", "AMBIGUOUS_LATEST_ROW")
        if not _num(t.get("price_american")) or any(not _num(r.get("american_odds")) for r in run_rows):
            return _no_link(base, "NOT_ON_SHEET", "CHRONOLOGY_UNVERIFIED", "missing price")
        if any(str(r.get("release_wager_authorized")).upper() not in ("TRUE", "FALSE")
               or r.get("quote_status") != "OFFERED_PREGAME" for r in run_rows):
            return _no_link(base, "NOT_ON_SHEET", "CHRONOLOGY_UNVERIFIED", "UNVERIFIED_ORIGINAL_ROW")
        if leg.get("period") != "Game" or t.get("is_live") != 0 or any(
                not r.get("_receipt_sha") or r.get("_row_no") is None or not r.get("quote_id")
                or not r.get("model_release_id") or not r.get("release_role") for r in run_rows):
            return _no_link(base, "NOT_ON_SHEET", "CHRONOLOGY_UNVERIFIED", "MISSING_PREGAME_RECEIPT")
    links = []
    for r in run_rows:
        price = _num(r.get("american_odds"))
        common = dict(run_key=r["_run_key"], run_dir=r["_run_dir"], archive_status=r["_seal"], row_no=r.get("_row_no"),
                      row_source=r.get("_source", "SEALED_FILE"),
                      quote_id=r.get("quote_id"), release_role=r.get("release_role"), line_scored=_num(r.get("line")),
                      price_scored=price, quote_as_of_utc=r.get("quote_as_of_utc"),
                      score_as_of_utc=r["score_as_of_utc"], chronology="VERIFIED",
                      attribution_basis=ATTRIBUTION_BASIS)
        sig = _signal(r)
        if sig:
            basis, rel, seg = sig
            exact = price is not None and t["price_american"] is not None and abs(price - t["price_american"]) < 1e-9
            cls, code = ("SHEET_SIGNAL_EXACT", "SIGNAL_EXACT") if exact else \
                ("SHEET_SIGNAL_PRICE_DIFF", "SIGNAL_PRICE_DIFF")
            reason = None if exact else f"sheet {price:+g}, placed {t['price_american']:+g}"
            ev_scored = _num(r.get("ev" if basis == "ORIGINAL_MODEL" else "research_ev"))
        else:
            basis, rel, seg, code = _not_signal(r)
            cls = "SHEET_SCORED_NOT_SIGNAL"
            reason = ("on the sheet, model did not evaluate this side" if code == "MISSING_PROBABILITY"
                      else "on the sheet without a positive-EV signal (against model, D4)")
            ev_scored = _num(r.get("research_ev" if basis == "RESEARCH_BROAD_V3" else "ev"))
        if t["sport"] == "NBA":
            evidence = (f"receipt_sha256={r['_receipt_sha']} ticket_start={leg['event_date']} "
                        f"sheet_start={r['start_time_utc']} original_release={r['model_release_id']} "
                        f"original_wager_authorized={r['release_wager_authorized']}")
            review = _timing_review(t, leg, r)
            if review:
                cutoff, game_id, url = review
                evidence += f" reviewed_tip_bound={cutoff.isoformat()} nba_game={game_id} source={url}"
            reason = f"{reason} | {evidence}" if reason else evidence
        links.append({**base, **common, "attribution_class": cls, "reason_code": code, "reason": reason,
                      "release_id": rel, "signal_basis": basis if sig else f"NOT_SIGNAL:{basis}", "segment": seg,
                      "ev_scored": ev_scored,
                      **expectation(r, basis, t["sport"], t["market"], t["price_american"])})
    # one link per release view (D3): research rows repeat the same V3 view under R4 and R3; keep one
    uniq, seen = [], set()
    for lk in links:
        k = (lk["release_id"], lk["segment"], lk["attribution_class"], lk["reason_code"])
        if k not in seen:
            seen.add(k)
            uniq.append(lk)
    order = {"SHEET_SIGNAL_EXACT": 0, "SHEET_SIGNAL_PRICE_DIFF": 1, "SHEET_SCORED_NOT_SIGNAL": 2}
    role = {"CHAMPION": 0, "CHALLENGER": 1}
    uniq.sort(key=lambda lk: (order[lk["attribution_class"]], lk["reason_code"] == "MISSING_PROBABILITY",
                              not lk["signal_basis"].endswith("ORIGINAL_MODEL"), role.get(lk.get("release_role"), 2)))
    return uniq


COLUMNS = ("link_run_id", "bovada_reference", "link_no", "is_primary", "attribution_class", "reason_code", "reason",
           "attribution_basis", "sport", "event_id", "market", "side", "away", "home", "placed_utc", "settled_utc",
           "ticket_status", "result", "risk_cents", "net_pnl_cents", "line_placed", "price_placed", "run_key",
           "row_no", "quote_id", "run_dir", "archive_status", "chronology", "release_id", "release_role",
           "signal_basis", "segment", "line_scored", "price_scored", "ev_scored", "p_win_scored", "p_push_scored",
           "ev_placed", "quote_as_of_utc", "score_as_of_utc", "probability_basis", "p_win_decisive_scored",
           "ev_conditional_placed", "expectation_status", "row_source")
REASON_CODES = ("SIGNAL_EXACT", "SIGNAL_PRICE_DIFF", "AGAINST_MODEL_EV", "AGAINST_MODEL_PASS",
                "AGAINST_MODEL_RESEARCH_EV", "MISSING_PROBABILITY", "MULTI_LEG", "UNSUPPORTED_SPORT", "LIVE_BET",
                "NON_FULL_GAME", "UNSUPPORTED_MARKET", "PRE_ARCHIVE", "SEAL_BROKEN", "CHRONOLOGY_UNVERIFIED",
                "SCORED_AFTER_PLACEMENT", "MISMATCHED_LINE_OR_SIDE", "MISSING_EVENT")
AGAINST_MODEL_CODES = ("AGAINST_MODEL_EV", "AGAINST_MODEL_PASS", "AGAINST_MODEL_RESEARCH_EV")
# user_paste_prebet links (migration 0007): their own table, never in ticket_sheet_links
PASTE_COLUMNS = ("link_run_id", "bovada_reference", "link_no", "attribution_class", "reason_code", "reason",
                 "attribution_basis", "strict_reason_code", "sport", "event_id", "market", "side", "away", "home",
                 "placed_utc", "settled_utc", "ticket_status", "result", "risk_cents", "net_pnl_cents", "line_placed",
                 "price_placed", "run_key", "row_no", "run_dir", "ledger_sha256", "archive_status", "row_source",
                 "chronology", "quote_as_of_utc", "score_as_of_utc", "release_id", "release_role", "signal_basis",
                 "segment", "line_scored", "price_scored", "ev_scored", "p_win_scored", "p_push_scored", "ev_placed",
                 "probability_basis", "p_win_decisive_scored", "ev_conditional_placed", "expectation_status")


def link_tickets(accounts_db: Path, scoring_db: Path, data_dir: Path, now: Optional[datetime] = None,
                 sports=SPORTS) -> dict:
    """Append one link run for the latest accounts import; return its summary."""
    from gambling.accounts.importer import open_accounts_db
    rid, tickets = load_tickets(accounts_db)
    from .ncaabb_history import configured
    try:
        history = configured(accounts_db, scoring_db) if "NCAABB" in sports else None
    except (OSError, ValueError, KeyError, sqlite3.Error) as exc:
        import warnings
        warnings.warn(f"NCAABB original cash BLOCKED ({type(exc).__name__}). Check private evidence and DQ.")
        history = None
        revision_suffix = "/NCAABB-BLOCKED"
    else:
        revision_suffix = ""
    decisions = {}
    revision = LINKER + revision_suffix
    if history:
        if history["dq"] != rid:
            raise ValueError("Account run changed during NCAABB refresh")
        decisions = {row["ref"]: row["decision"] for row in history["rows"]}
        if set(decisions) != {t["bovada_reference"] for t in tickets if t["sport"] == "NCAABB"}:
            raise ValueError("NCAABB ticket population changed")
        revision += "/" + history["fingerprint"]
    rows, seals = load_sheet_rows(scoring_db, data_dir, sports)
    from . import paste_links
    paste_rows, paste_runs = paste_links.load_rows(scoring_db, data_dir, sports)
    first = {}
    for r in rows:
        s = _t(r["_started"])
        if s and (r["sport"] not in first or s < first[r["sport"]]):
            first[r["sport"]] = s
    out, pasted_out, counts, paste_counts = [], [], {}, {}
    for t in tickets:
        links = classify(t, rows, first)
        pasted = paste_links.classify(t, links, paste_rows, rows) if paste_rows else []
        if pasted:                    # its own table: never a primary link, never signal cash
            key = f"{t['sport']}:{pasted[0]['attribution_class']}"
            paste_counts[key] = paste_counts.get(key, 0) + 1
            pasted_out += [{**lk, "link_no": i} for i, lk in enumerate(pasted, 1)]
        if revision_suffix and t["sport"] == "NCAABB":
            for link in links:
                link["reason"] = (link.get("reason") or "") + " | Original cash: BLOCKED"
        if history and t["sport"] == "NCAABB":
            for link in links:
                link["reason"] = (link.get("reason") or "") + " | Original cash: " + decisions[t["bovada_reference"]]
        for i, lk in enumerate(links, 1):
            out.append({**lk, "link_no": i, "is_primary": int(i == 1)})
        counts[links[0]["attribution_class"]] = counts.get(links[0]["attribution_class"], 0) + 1
    sha = hashlib.sha256(Path(scoring_db).read_bytes()).hexdigest()
    with closing(open_accounts_db(accounts_db, scoring_db)) as con:
        # The connection uses manual transactions. Publish the run and every
        # ticket together. Closing rolls back on error or an unchanged replay.
        con.execute("BEGIN IMMEDIATE")
        latest = con.execute("SELECT run_id FROM latest_passed_run").fetchone()
        if latest is None or latest[0] != rid:
            raise RuntimeError("Account import changed while linking. Retry with the latest snapshot.")
        prev = con.execute("SELECT accounts_run_id, scoring_db_sha256, counts_json, linker, sports, link_run_id FROM link_runs "
                           "ORDER BY link_run_id DESC LIMIT 1").fetchone()
        # External seals and raw receipt files may change while the scoring DB is unchanged.
        cols = COLUMNS[1:]
        prior = con.execute(f"SELECT {', '.join(cols)} FROM ticket_sheet_links WHERE link_run_id=? "
                            "ORDER BY bovada_reference, link_no", (prev[5],)).fetchall() if prev else []
        current = sorted((tuple(lk.get(k) for k in cols) for lk in out), key=lambda r: r[:2])
        pcols = PASTE_COLUMNS[1:]
        prior_paste = con.execute(f"SELECT {', '.join(pcols)} FROM ticket_paste_links WHERE link_run_id=? "
                                  "ORDER BY bovada_reference, link_no", (prev[5],)).fetchall() if prev else []
        current_paste = sorted((tuple(lk.get(k) for k in pcols) for lk in pasted_out), key=lambda r: (r[0], r[1]))
        if (prev and prev[0] == rid and prev[1] == sha and prev[3] == revision
                and json.loads(prev[4]) == list(sports) and list(map(tuple, prior)) == current
                and list(map(tuple, prior_paste)) == current_paste):
            return {"status": "UNCHANGED", "accounts_run_id": rid, "counts": json.loads(prev[2])}
        cur = con.execute("INSERT INTO link_runs (accounts_run_id, created_utc, linker, scoring_db_sha256, sports, "
                          "counts_json) VALUES (?, ?, ?, ?, ?, ?)",
                          (rid, (now or datetime.now(timezone.utc)).isoformat(), revision, sha, json.dumps(list(sports)),
                           json.dumps(counts, sort_keys=True)))
        lrid = cur.lastrowid
        con.executemany(f"INSERT INTO ticket_sheet_links ({', '.join(COLUMNS)}) VALUES ({', '.join('?' * len(COLUMNS))})",
                        [tuple({**lk, "link_run_id": lrid}.get(k) for k in COLUMNS) for lk in out])
        con.executemany(f"INSERT INTO ticket_paste_links ({', '.join(PASTE_COLUMNS)}) "
                        f"VALUES ({', '.join('?' * len(PASTE_COLUMNS))})",
                        [tuple({**lk, "link_run_id": lrid}.get(k) for k in PASTE_COLUMNS) for lk in pasted_out])
        con.commit()
    return {"status": "LINKED", "link_run_id": lrid, "accounts_run_id": rid, "tickets": len(tickets),
            "links": len(out), "counts": counts, "runs": len(seals),
            "user_paste_prebet": {"tickets_by_first_class": paste_counts, "links": len(pasted_out),
                                  "runs_by_status": {st: sum(1 for v in paste_runs.values() if v == st)
                                                     for st in sorted(set(paste_runs.values()))}},
            "runs_with_broken_seal": sorted(k for k, v in seals.items() if v == "MODIFIED"),
            "runs_by_evidence_status": {st: sum(1 for v in seals.values() if v == st) for st in sorted(set(seals.values()))},
            # recorded rows only (no research layer): attribution of research signals is incomplete for these runs
            "runs_without_folder": sorted(k for k, v in seals.items() if v == "FOLDER_MISSING")}


def current_linker(revision: str) -> bool:
    """The optional NCAABB history fingerprint does not supersede the NBA linker."""
    version, _, suffix = revision.rpartition("/")
    return revision == LINKER or (version == LINKER and (suffix == "NCAABB-BLOCKED" or
           (len(suffix) == 64 and all(c in "0123456789abcdef" for c in suffix))))


def signal_links(accounts_db: Path) -> Optional[dict]:
    """The latest link run's settled signal links (exact and price-difference, D2), for the sheet's cash columns.
    None when no link run exists yet (the sheet then falls back to the legacy strict links)."""
    with closing(sqlite3.connect(Path(accounts_db).resolve().as_uri() + "?mode=ro", uri=True)) as con:
        con.execute("BEGIN")
        try:
            meta = con.execute("SELECT link_run_id, accounts_run_id, linker FROM link_runs ORDER BY link_run_id DESC "
                               "LIMIT 1").fetchone()
        except sqlite3.OperationalError:
            return None
        if meta is None:
            return None
        from .cash_windows import distinct_links
        meta_info = dict(link_run_id=meta[0], accounts_run_id=meta[1], links=[])
        dq = con.execute("SELECT run_id, status, raw_transactions, started_utc FROM dq_runs "
                         "ORDER BY run_id DESC LIMIT 1").fetchone()
        imported = con.execute("SELECT started_utc FROM import_runs ORDER BY import_id DESC LIMIT 1").fetchone()
        if (not current_linker(meta[2]) or not dq or dq[0] != meta[1] or dq[1] != "PASSED"
                or dq[2] != con.execute("SELECT count(*) FROM raw_transactions").fetchone()[0]
                or (imported and (not _t(imported[0]) or not _t(dq[3]) or _t(imported[0]) > _t(dq[3])))):
            return dict(meta_info, blocked="RELINK_REQUIRED")
        spans = con.execute("SELECT from_utc,to_utc FROM coverage_windows "
                            "WHERE covers=1 AND status='COMPLETE' ORDER BY from_utc").fetchall()
        con.row_factory = sqlite3.Row
        rows = con.execute("""
            SELECT l.*, t.settled_utc AS raw_time, t.net_pnl_cents AS raw_net,
                   t.risk_cents AS raw_stake, t.ticket_status AS raw_status
            FROM ticket_sheet_links l LEFT JOIN c_raw_tickets t
              ON t.run_id=? AND t.bovada_reference=l.bovada_reference AND t.sport=l.sport
            WHERE l.link_run_id=? AND l.attribution_class IN (?,?) AND l.ticket_status='SETTLED'
              AND l.chronology='VERIFIED' AND l.attribution_basis='original_prebet'
              AND l.archive_status='INTACT' AND l.row_source='SEALED_FILE'
            ORDER BY l.bovada_reference,l.link_no""", (meta[1], meta[0], *SIGNAL_CLASSES)).fetchall()
        if any(r["raw_status"] != "SETTLED" or r["raw_time"] != r["settled_utc"]
               or r["raw_net"] != r["net_pnl_cents"] or r["raw_stake"] != r["risk_cents"] for r in rows):
            return dict(meta_info, blocked="SETTLEMENT_MISMATCH")
        result = dict(meta_info, spans=spans, links=distinct_links(rows))
    # Freshness and reconciliation against the newest backup and weekly export (gambling.accounts.freshness).
    # A stale database or one that disagrees with the export never fills cash columns; scoring is unaffected.
    from .freshness import blocking_reason
    stale = blocking_reason(accounts_db)
    if stale:
        return dict(meta_info, blocked=stale)
    return result


__all__ = ["AGAINST_MODEL_CODES", "COLUMNS", "PASTE_COLUMNS", "LINKER", "REASON_CODES", "SIGNAL_CLASSES", "ev_at_price", "classify", "ev_bucket", "link_tickets", "load_sheet_rows", "load_tickets",
           "research_segment", "signal_links"]
