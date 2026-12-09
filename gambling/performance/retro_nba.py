"""Retrospective NBA ticket attribution under the current authoritative releases.

Every settled single, pregame, full-game NBA ticket in the accounts ledger is evaluated by the release that is
authoritative today (R4 champion; R3 challenger shown beside it), using only information available before the
game: the frozen structural forecast from history strictly before the game date, and the line and price on the
ticket. This answers "would the current champion have recommended this bet at the price taken?".

It is NOT pre-bet evidence. The class is ``RETROSPECTIVE_CURRENT_AUTHORITY`` and is kept apart from the strict
pre-bet links (``EXACT_PREBET_PRODUCTION_QUALIFIED``) everywhere it is reported. Nothing is written to any
database; the accounts and scoring databases are opened read-only.

Determinability, by market (frozen V27 rules, unchanged):
* Spread B: bet side is the side the structural margin favours, is the underdog, and |edge| >= 5. Needs only the
  ticket's line -> always determinable.
* Total Under B: Under with market total - predicted total >= 10. Needs only the ticket's total -> determinable;
  an Over bet is never a tier (R4 totals are Under-only).
* Moneyline B+: needs the no-vig probability, i.e. BOTH prices. Taken from a captured Bovada board for the same
  event at or before placement when one exists. Without it, the ticket's own price still bounds the no-vig
  probability from below (p_novig >= p_imp/(p_imp+1)); if that bound is >= 0.30 the bet side cannot be B+ (Pass).
  Otherwise UNDETERMINED (never guessed).

Probabilities and EV for a qualifying ticket are the frozen V3 tier values at the ticket's own price (push-aware).
"""
from __future__ import annotations

import argparse
import csv
import json
import sqlite3
import tempfile
from collections import defaultdict
from datetime import date as Date, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

from gambling.accounts.sheet_links import ev_bucket
from gambling.models.nba import fullmarket as fm
from gambling.models.nba import r4_legacy as r4
from gambling.results.espn import nba_history_rows, write_nba_history

CENTRAL = ZoneInfo("America/Chicago")
V3_RELEASE = "NBA_V3_FULL_MARKET_20261122"   # broad research layer (registry)
CLASS = "RETROSPECTIVE_CURRENT_AUTHORITY"
BASE_HISTORY = r4.FIXTURE / "inputs" / "nba_history_through_2026-11-11.csv"
BOVADA_NAMES = {"L.A. Clippers": "LA Clippers", "L.A. Lakers": "Los Angeles Lakers"}
CLIPPERS = {"LA Clippers", "Los Angeles Clippers"}
RELEASE = {"R4": "NBA_R4_V27_20261030", "R3": "NBA_R3_20261029"}


def _ro(p: Path) -> sqlite3.Connection:
    return sqlite3.connect(Path(p).resolve().as_uri() + "?mode=ro", uri=True)


def _imp(o: float) -> float:
    return 100 / (o + 100) if o > 0 else -o / (-o + 100)


def load_tickets(accounts_db: Path) -> tuple[int, list[dict], list[dict]]:
    """(run_id, in-scope tickets, out-of-scope tickets with reason)."""
    c = _ro(accounts_db)
    rid = c.execute("SELECT run_id FROM latest_passed_run").fetchone()[0]
    keep, skip = [], []
    cols = ("bovada_reference", "placed_utc", "settled_utc", "ticket_status", "bet_type", "market", "market_scope",
            "is_live", "away", "home", "selection", "direction", "price_american", "risk_cents", "net_pnl_cents",
            "result", "legs_json")
    for row in c.execute(f"SELECT {', '.join(cols)} FROM c_raw_tickets WHERE run_id=? AND sport='NBA'", (rid,)):
        t = dict(zip(cols, row))
        reason = ("NOT_SINGLE" if t["bet_type"] != "Single" else "LIVE_BET" if t["is_live"] else
                  "OUT_OF_MODEL_SCOPE" if t["market_scope"] != "MODEL_MARKET" else
                  "NOT_SETTLED" if t["ticket_status"] != "SETTLED" else None)
        leg = json.loads(t["legs_json"])[0] if t["legs_json"] else {}
        t["event_id"] = str(leg.get("event_id", ""))
        t["start_utc"] = leg.get("event_date")
        if not reason and (leg.get("period") not in (None, "Game")):
            reason = "NOT_FULL_GAME"
        (skip if reason else keep).append({**t, "skip_reason": reason})
    c.close()
    return rid, keep, skip


def _line(t: dict):
    sel = t["selection"] or ""
    if t["market"] == "Moneyline":
        return None
    tok = sel.split()[-1]
    return float(tok)


def _team(name: str) -> str:
    return BOVADA_NAMES.get(name, name)


def _board_prices(scoring_db: Path, event_id: str, placed_utc: str) -> dict:
    """Latest captured price per (market, side) for the event at or before placement."""
    con = _ro(scoring_db)
    out = {}
    for market, side, line, odds, cap in con.execute(
            "SELECT market, side, line, odds_american, quote_captured_utc FROM market_quotes WHERE event_id=? "
            "AND julianday(quote_captured_utc) <= julianday(?) ORDER BY quote_captured_utc", (event_id, placed_utc)):
        if odds is not None:
            out[(market, side)] = (line, float(odds), cap)
    con.close()
    return out


def _histories(scoring_db: Path, dates: list[str], work: Path) -> dict:
    """{date: history CSV with games strictly before date} built from the frozen base + recorded ESPN finals."""
    con = _ro(scoring_db)
    through = (Date.fromisoformat(max(dates)) - timedelta(days=1)).isoformat()
    feed = nba_history_rows(con, BASE_HISTORY, through)
    con.close()
    full = work / "history_full.csv"
    write_nba_history(BASE_HISTORY, feed["rows"], full)
    with open(full, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
        cols = list(rows[0])
    out = {}
    for d in dates:
        p = work / f"history_before_{d}.csv"
        with open(p, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=cols, lineterminator="\n")
            w.writeheader()
            w.writerows(r for r in rows if r["date"] < d)
        out[d] = p
    return out, {r[k] for r in rows for k in ("away", "home")}


def recorded_scores(accounts_db: Path) -> dict:
    """Recorded scores of the same releases (ChatGPT era, in the accounts baseline): {(selection, odds): [...]}."""
    c = _ro(accounts_db)
    out = defaultdict(list)
    label = {fm.R4_LABEL: "R4", "PREVIOUS_DEPLOYED_SCORER_RESTORED_R4": "R4", fm.R3_LABEL: "R3"}
    for sel, odds, tier, quote, start, ver in c.execute(
            "SELECT scored_selection, odds, tier, quote_utc, game_start_utc, model_version FROM "
            "pnl_baseline_model_scoring_history WHERE sport='NBA' AND market='Moneyline'"):
        if ver in label and odds not in (None, ""):
            out[(label[ver], sel.replace(" ML", "").strip(), float(odds))].append((tier, quote, start))
    c.close()
    return out


def evaluate(accounts_db: Path, scoring_db: Path) -> dict:
    v3, cfg = fm.load_v3()
    recorded = recorded_scores(accounts_db)
    rid, tickets, skipped = load_tickets(accounts_db)
    for t in tickets:
        t["game_date"] = datetime.fromisoformat(t["start_utc"].replace("Z", "+00:00")).astimezone(CENTRAL).date().isoformat()
        t["away_h"], t["home_h"] = _team(t["away"]), _team(t["home"])
    out = []
    with tempfile.TemporaryDirectory() as d:
        hist, known = _histories(scoring_db, sorted({t["game_date"] for t in tickets}), Path(d))
        split = CLIPPERS <= known
        by_date = defaultdict(list)
        for t in tickets:
            by_date[t["game_date"]].append(t)
        for day, ts in sorted(by_date.items()):
            games = sorted({(day, t["away_h"], t["home_h"]) for t in ts
                            if not (split and CLIPPERS & {t["away_h"], t["home_h"]})})
            struct = {}
            for model in ("R4", "R3"):
                try:
                    for s in fm.structural_forecasts(model, hist[day], games):
                        struct[(model, s["Away"], s["Home"])] = s
                except ValueError as exc:
                    for g in games:
                        struct[(model, g[1], g[2])] = {"error": str(exc)}
            for t in ts:
                for model in ("R4", "R3"):
                    row = _classify(t, model, struct, split, v3, cfg, scoring_db, recorded)
                    if model == "R4":   # research bucket once per ticket, on the champion forecast (incl. negative)
                        row["research_segment"] = ev_bucket(row.get("broad_ev"))
                    out.append(row)
    return dict(accounts_run_id=rid, rows=out, skipped=skipped)


def _classify(t, model, struct, split, v3, cfg, scoring_db, recorded=None) -> dict:
    base = dict(bovada_reference=t["bovada_reference"], placed_utc=t["placed_utc"], settled_utc=t["settled_utc"],
                game_date=t["game_date"],
                event_id=t["event_id"], game=f"{t['away']} @ {t['home']}", market=t["market"], selection=t["selection"],
                side=t["direction"], line=_line(t), price_american=t["price_american"], stake=t["risk_cents"] / 100,
                pnl=(t["net_pnl_cents"] or 0) / 100, result=t["result"], model=model, release_id=RELEASE[model],
                attribution_class=CLASS)
    if split and CLIPPERS & {t["away_h"], t["home_h"]}:
        return {**base, "retro_status": "BLOCKED_SPLIT_TEAM_IDENTITY", "retro_tier": None,
                "reason": "history holds both Clippers spellings (open research decision)"}
    s = struct.get((model, t["away_h"], t["home_h"]))
    if not s or "error" in s:
        return {**base, "retro_status": "UNDETERMINED", "retro_tier": None,
                "reason": f"structural forecast unavailable: {s.get('error') if s else 'missing'}"}
    hm, mt, hp = s["Model_Home_Margin"], s["Predicted_Total"], s["Structural_Home_Win_P"]
    odds, line, side = float(t["price_american"]), base["line"], t["direction"]
    diag = dict(model_home_margin=hm, model_total=mt, structural_home_win_p=hp)
    if t["market"] == "Spread":
        away_line = line if side == "Away" else -line
        r = v3["score_spread"](hm, away_line, odds, odds, cfg)[side.lower()]
        return _priced(base, diag, r, model, "line on ticket")
    if t["market"] == "Total":
        r = v3["score_total"](mt, line, odds, odds, cfg)[side.lower()]
        return _priced(base, diag, r, model, "total on ticket")
    # Moneyline
    board = _board_prices(scoring_db, t["event_id"], t["placed_utc"])
    a, h = board.get(("Moneyline", "Away")), board.get(("Moneyline", "Home"))
    if a and h:
        ao, ho = (odds, h[1]) if side == "Away" else (a[1], odds)
        r = v3["score_moneyline"](hp, ao, ho, cfg)[side.lower()]
        return _priced(base, diag, r, model, f"opposite price from captured board {max(a[2], h[2])}")
    hits = [h for h in (recorded or {}).get((model, (t["selection"] or "").replace(" ML", "").strip(), odds), [])
            if h[1] and h[1] <= t["placed_utc"] and h[2] and h[2][:10] in (t["start_utc"] or "")[:10]]
    if hits:
        tier, quote, _ = max(hits, key=lambda h: h[1])
        status = "RETRO_RECORDED_TIER_B_PLUS" if tier == "B+" else "EVALUATED_PASS"
        if model == "R3" and tier == "B+":
            status = "CHALLENGER_" + status
        return {**base, **diag, "retro_status": status, "retro_tier": tier,
                "reason": f"no captured board; tier from the release's own recorded score of this contract at this price "
                          f"(quote {quote}, before placement)"}
    bound = _imp(odds) / (_imp(odds) + 1)
    if bound >= 0.30:
        return {**base, **diag, "retro_status": "EVALUATED_PASS", "retro_tier": "Pass",
                "reason": f"no captured board; no-vig P >= {bound:.3f} >= 0.30 so B+ is impossible on this side"}
    return {**base, **diag, "retro_status": "UNDETERMINED", "retro_tier": None,
            "reason": "moneyline B+ needs both prices; no captured board at or before placement"}


def _priced(base, diag, r, model, basis) -> dict:
    tier = r["tier"]
    if model == "R3" and base["market"] == "Total" and tier == "B":
        tier = "Shadow"
    out = {**base, **diag, "retro_tier": tier, "reason": basis}
    if r.get("broad_ev") is not None:          # broad V3 research layer at the ticket's own line and price
        out.update(broad_p_win=r.get("broad_p_win"), broad_p_push=r.get("broad_p_push"), broad_ev=r["broad_ev"])
    t = r.get("tier_score")
    if tier in ("B", "B+") and t:
        out.update(p_win=t["p_win"], p_push=t["p_push"], p_loss=t["p_loss"], ev=t["ev"], full_kelly=t["full_kelly"])
        out["retro_status"] = ("RETRO_QUALIFIED_POSITIVE_EV" if t["full_kelly"] > 0 else "RETRO_TIER_NO_POSITIVE_EV")
        if model == "R3":
            out["retro_status"] = "CHALLENGER_" + out["retro_status"]
    else:
        out["retro_status"] = "EVALUATED_PASS" if tier in ("Pass", "Lean", "Shadow") else "EVALUATED_PASS"
    return out


def summarize(res: dict) -> list[dict]:
    agg = defaultdict(lambda: dict(n=0, stake=0.0, pnl=0.0, wins=0))
    for r in res["rows"]:
        k = (r["model"], r["retro_status"], r["market"])
        a = agg[k]
        a["n"] += 1; a["stake"] += r["stake"]; a["pnl"] += r["pnl"]; a["wins"] += r["result"] == "WIN"  # noqa: E702
    out = []
    for (model, status, market), a in sorted(agg.items()):
        out.append(dict(model=model, retro_status=status, market=market, tickets=a["n"], wins=a["wins"],
                        stake=round(a["stake"], 2), cash_pnl=round(a["pnl"], 2),
                        roi=round(a["pnl"] / a["stake"], 4) if a["stake"] else None))
    return out


def _stats() -> dict:
    return dict(n=0, stake=0.0, pnl=0.0, wins=0, losses=0, pushes=0, prob_bets=0, sum_p_win=None, sum_p_push=None,
                expected_pnl=None)          # probability sums stay null (not zero) until a bet has a probability


def _add(a: dict, r: dict, p_win, p_push, ev) -> None:
    """Accumulate one settled ticket: cash, observed W/L/P and, where the model gave a probability, the predicted
    win and push probabilities and the expected P&L at the ticket's price."""
    a["n"] += 1
    a["stake"] = round(a["stake"] + float(r["stake"]), 2)
    a["pnl"] = round(a["pnl"] + float(r["pnl"]), 2)
    res = r.get("result")
    a["wins"] += res == "WIN"; a["losses"] += res == "LOSS"; a["pushes"] += res == "PUSH"  # noqa: E702
    if p_win not in (None, "") and ev not in (None, ""):
        a["prob_bets"] += 1
        a["sum_p_win"] = round((a["sum_p_win"] or 0) + float(p_win), 6)
        a["sum_p_push"] = round((a["sum_p_push"] or 0) + float(p_push or 0), 6)
        a["expected_pnl"] = round((a["expected_pnl"] or 0) + float(r["stake"]) * float(ev), 2)


def by_segment(res: dict) -> dict:
    """{(release_id, market, tier): {n, stake, pnl}} for qualifying R4/R3 tickets (for the bet-sheet cash block)."""
    seg = defaultdict(_stats)
    for r in res["rows"]:
        if r["retro_status"].endswith("RETRO_QUALIFIED_POSITIVE_EV"):
            _add(seg[(r["release_id"], r["market"], r["retro_tier"])], r, r.get("p_win"), r.get("p_push"), r.get("ev"))
    return dict(seg)


def by_research_segment(res: dict) -> dict:
    """{(V3 release, market, EV bucket): stats}: every settled ticket by its broad V3 EV at the ticket's own line and
    price (EV_NEGATIVE and EV_UNAVAILABLE included), evaluated once on the champion's forecast."""
    seg = defaultdict(_stats)
    for r in res["rows"]:
        if r.get("research_segment"):
            _add(seg[(V3_RELEASE, r["market"], r["research_segment"])], r, r.get("broad_p_win"), r.get("broad_p_push"),
                 r.get("broad_ev"))
    return dict(seg)


def write_report(res: dict, out: Path) -> dict:
    out.mkdir(parents=True, exist_ok=False)
    cols = ["bovada_reference", "placed_utc", "settled_utc", "game_date", "event_id", "game", "market", "selection", "side", "line",
            "price_american", "stake", "pnl", "result", "model", "release_id", "attribution_class", "retro_status",
            "retro_tier", "p_win", "p_push", "p_loss", "ev", "full_kelly", "model_home_margin", "model_total",
            "structural_home_win_p", "broad_p_win", "broad_p_push", "broad_ev", "research_segment", "reason"]
    with open(out / "tickets.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols, lineterminator="\n", extrasaction="ignore")
        w.writeheader(); w.writerows(res["rows"])  # noqa: E702
    with open(out / "out_of_scope.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["bovada_reference", "placed_utc", "market", "selection", "skip_reason",
                                          "risk_cents", "net_pnl_cents"], lineterminator="\n", extrasaction="ignore")
        w.writeheader(); w.writerows(res["skipped"])  # noqa: E702
    summ = summarize(res)
    with open(out / "summary.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(summ[0]), lineterminator="\n")
        w.writeheader(); w.writerows(summ)  # noqa: E702
    basis = {RELEASE["R4"]: "retrospective_champion", RELEASE["R3"]: "retrospective_challenger",
             V3_RELEASE: "retrospective_champion"}       # V3 research is evaluated on the champion's forecast
    seg = {f"{k[0]}|{k[1]}|{k[2]}": {**v, "attribution_basis": basis[k[0]]} for k, v in by_segment(res).items()}
    rseg = {f"{k[0]}|{k[1]}|{k[2]}": {**v, "attribution_basis": basis[k[0]]}
            for k, v in by_research_segment(res).items()}
    (out / "segments.json").write_text(json.dumps(dict(attribution_class=CLASS, accounts_run_id=res["accounts_run_id"],
                                                       segments=seg, research_segments=rseg), indent=2),
                                       encoding="utf-8")
    return dict(summary=summ, segments=seg, research_segments=rseg)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Retrospective NBA ticket attribution under the current releases")
    ap.add_argument("--accounts-db", required=True)
    ap.add_argument("--scoring-db", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    res = evaluate(Path(a.accounts_db), Path(a.scoring_db))
    rep = write_report(res, Path(a.out))
    for r in rep["summary"]:
        print(r)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
