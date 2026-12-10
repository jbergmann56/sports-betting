"""Retrospective NFL ticket attribution under the slate-cutoff champion (migration step F4).

Every settled single, pregame, full-game NFL Spread / Total / Moneyline ticket in the accounts ledger is evaluated by
the slate-cutoff champion (``NFL_REV2_CAL_SLATE_20261208``), using only information available before the game: the
frozen scorer's team features from games completed before that week's slate boundary, and the line and price on the
ticket. The stale champion (``NFL_REV2_CAL_20261024``, Week-10 features) is run beside it. This answers "would the
current champion have recommended this bet at the price taken?".

It is NOT pre-bet evidence. The class is ``RETROSPECTIVE_CURRENT_AUTHORITY`` and is reported apart from the strict
pre-bet links everywhere. Nothing is written to a database; the accounts DB is opened read-only; output goes to a
report folder outside the repository.

Determinability, from the frozen rule (``score`` in the pinned model source), by market:
* Spread: the tier reads only the model margin and the spread line -> determinable from the ticket's line.
* Total: the tier reads only the model total and the total line -> determinable from the ticket's line.
* Moneyline: the rule reads the spread line and BOTH moneyline prices -> determinable only when a captured Bovada
  board for the same game, at or before placement, supplies them. Otherwise UNDETERMINED (never guessed).

For Spread and Total the scorer is run with a one-game board in which the fields the target market's rule does not
read are filled with fixed placeholders; ``tests/test_retro_nfl.py`` proves the target market's tier is unchanged when
those placeholders change. Placeholders are never reported. EV is computed at the ticket's own price.
"""
from __future__ import annotations

import argparse
import csv
import json
import sqlite3
import tempfile
from collections import defaultdict
from contextlib import closing
from datetime import date as Date, datetime, timezone
from pathlib import Path
from typing import Optional

from gambling.models.nfl import live

CLASS = "RETROSPECTIVE_CURRENT_AUTHORITY"
QUALIFYING = ("A", "B+")
PLACEHOLDER = dict(ml=-110.0, price=-110.0, total=44.5, spread=0.0)


def _ro(p: Path) -> sqlite3.Connection:
    return sqlite3.connect(Path(p).resolve().as_uri() + "?mode=ro", uri=True)


def payout(price: float) -> float:
    return price / 100 if price > 0 else 100 / -price


def load_tickets(accounts_db: Path) -> tuple[int, list[dict], list[dict]]:
    """(run_id, in-scope tickets, out-of-scope tickets with reason)."""
    keep, skip = [], []
    cols = ("bovada_reference", "placed_utc", "settled_utc", "ticket_status", "bet_type", "market", "market_scope",
            "is_live", "away", "home", "selection", "direction", "price_american", "risk_cents", "net_pnl_cents",
            "result", "legs_json", "period")
    with closing(_ro(accounts_db)) as c:
        rid = c.execute("SELECT run_id FROM latest_passed_run").fetchone()[0]
        for row in c.execute(f"SELECT {', '.join(cols)} FROM c_raw_tickets WHERE run_id=? AND sport='NFL'", (rid,)):
            t = dict(zip(cols, row))
            leg = json.loads(t["legs_json"])[0] if t["legs_json"] else {}
            reason = ("NOT_SINGLE" if t["bet_type"] != "Single" else "LIVE_BET" if t["is_live"] else
                      "NOT_SETTLED" if t["ticket_status"] != "SETTLED" else
                      "OUT_OF_MODEL_SCOPE" if t["market"] not in ("Spread", "Total", "Moneyline") else
                      "NOT_FULL_GAME" if leg.get("period") not in (None, "Game") else None)
            t["start_utc"] = leg.get("event_date")
            (skip if reason else keep).append({**t, "skip_reason": reason})
    return rid, keep, skip


def locate_game(games: list[dict], t: dict) -> Optional[dict]:
    a, h = live.TEAMS.get(t["away"]), live.TEAMS.get(t["home"])
    if not a or not h or not t.get("start_utc"):
        return None
    d = Date.fromisoformat(t["start_utc"][:10])
    hit = [g for g in games if g["season"] == str(live.SEASON) and g["game_type"] == "REG"
           and live._norm(g["away_team"]) == a and live._norm(g["home_team"]) == h
           and abs((Date.fromisoformat(g["gameday"]) - d).days) <= 1]
    return hit[0] if len(hit) == 1 else None


def ticket_line(t: dict) -> Optional[float]:
    if t["market"] == "Moneyline":
        return None
    return float(t["selection"].split()[-1])


def _row(away: str, home: str, kind: str, t: dict) -> list:
    """One-game board for ``kind`` (Spread/Total). Fields the market's rule does not read are placeholders."""
    p = float(t["price_american"])
    if kind == "Spread":
        line = ticket_line(t)
        away_line = line if t["direction"] == "Away" else -line
        return [away, home, away_line, p, p, PLACEHOLDER["ml"], PLACEHOLDER["ml"], PLACEHOLDER["total"], PLACEHOLDER["price"],
                PLACEHOLDER["price"]]
    return [away, home, PLACEHOLDER["spread"], PLACEHOLDER["price"], PLACEHOLDER["price"], PLACEHOLDER["ml"],
            PLACEHOLDER["ml"], ticket_line(t), p, p]


def _score(work: Path, week: int, games_csv: Path, wi: dict, board: list, cutoff: str) -> list[dict]:
    work.mkdir(parents=True, exist_ok=True)
    bj = work / "board.json"
    live.write_board([board], bj)
    return live.run_week_scorer(work / cutoff.lower(), bj, games_csv, week, wi["cutoff"], wi["prev_games"],
                                feature_cutoff=cutoff)["rows"]


def evaluate_ticket(t: dict, game: dict, rows_by_cutoff: dict) -> dict:
    """Champion outcome per cutoff for the ticket's market."""
    out = {}
    code_home = live._norm(game["home_team"])
    code_away = live._norm(game["away_team"])
    ticket_side = (t["selection"] if t["market"] == "Moneyline" else
                   t["direction"] if t["market"] == "Total" else None)
    for label, rows in rows_by_cutoff.items():
        r = next((x for x in rows if x["market"] == t["market"]), None)
        if r is None:
            out[label] = dict(tier=None)
            continue
        sel = r["champion_selection"]
        if t["market"] == "Total":
            same = sel == t["direction"]
        elif t["market"] == "Spread":
            same = sel == (code_away if t["direction"] == "Away" else code_home)
        else:
            same = sel == (code_away if t["direction"] == "Away" else code_home)
        p = float(r["champion_p"]) if r["champion_p"] else None
        price = float(t["price_american"])
        ev = p * payout(price) - (1 - p) if p is not None else None
        out[label] = dict(tier=r["champion_tier"], selection=sel, same_side=same, p=p, ev=ev,
                          qualifies=bool(same and r["champion_tier"] in QUALIFYING and ev is not None and ev > 0))
    return out


def evaluate(accounts_db: Path, games_csv: Path, captures: Optional[Path] = None, work: Optional[Path] = None) -> dict:
    games = live.read_games(games_csv)
    rid, tickets, skipped = load_tickets(accounts_db)
    work = Path(work or tempfile.mkdtemp(prefix="retro_nfl_"))
    boards = _capture_boards(captures) if captures else {}
    results, cache = [], {}
    for t in tickets:
        g = locate_game(games, t)
        base = dict(ticket=t["bovada_reference"], placed_utc=t["placed_utc"], market=t["market"],
                    selection=t["selection"], price=t["price_american"], stake=t["risk_cents"] / 100,
                    pnl=t["net_pnl_cents"] / 100, result=t["result"], away=t["away"], home=t["home"])
        if g is None:
            results.append({**base, "week": None, "status": "UNDETERMINED", "reason": "GAME_NOT_FOUND_IN_SCHEDULE"})
            continue
        week = int(g["week"])
        wi = live.week_inputs(games, week)
        if wi["prev_complete"] != wi["prev_games"]:
            results.append({**base, "week": week, "status": "UNDETERMINED", "reason": "PRIOR_WEEK_INCOMPLETE_IN_SCHEDULE"})
            continue
        a, h = live._norm(g["away_team"]), live._norm(g["home_team"])
        evidence = "TICKET_LINE_ONLY"
        if t["market"] == "Moneyline":
            row = boards.get((a, h, g["gameday"]), [])
            row = [b for b in row if b["as_of"] <= t["placed_utc"]]
            if not row:
                results.append({**base, "week": week, "status": "UNDETERMINED",
                                "reason": "MONEYLINE_NEEDS_BOTH_PRICES_AND_SPREAD_NO_CAPTURED_BOARD_BEFORE_PLACEMENT"})
                continue
            board = sorted(row, key=lambda b: b["as_of"])[-1]
            brow, evidence = board["row"], f"CAPTURED_BOARD {board['as_of']}"
        else:
            brow = _row(a, h, t["market"], t)
        key = (week, json.dumps(brow))
        if key not in cache:
            cache[key] = {lab: _score(work / f"w{week}_{len(cache)}", week, games_csv, wi, brow, cut)
                          for lab, cut in (("slate_champion", live.CUTOFF_SLATE), ("stale_champion", live.CUTOFF_FROZEN))}
        res = evaluate_ticket(t, g, cache[key])
        results.append({**base, "week": week, "status": "DETERMINED", "reason": "", "evidence": evidence, **{
            f"{lab}_{k}": v for lab, d in res.items() for k, v in d.items()}})
    return dict(run_id=rid, tickets=results, out_of_scope=skipped)


def _capture_boards(captures: Path) -> dict:
    """{(away, home, gameday): [{as_of, row}]} of complete six-side NFL boards found in capture quotes.csv files."""
    from gambling.core.quotes import from_capture_csv
    from gambling.pipeline.common import central_date
    out = defaultdict(list)
    for p in sorted(Path(captures).glob("*/quotes.csv")):
        try:
            quotes = live.coded(q for q in from_capture_csv(p, sport="NFL"))
        except Exception:   # noqa: BLE001 - a capture without NFL rows is not an error here
            continue
        for row_ in live.board_rows(quotes)[0]:
            q = next(x for x in quotes if x.away == row_[0] and x.home == row_[1])
            as_of = q.quote_as_of_utc
            if as_of:
                out[(row_[0], row_[1], central_date(q.start_utc))].append({"as_of": as_of, "row": row_})
    return out


def summarize(res: dict) -> dict:
    seg = defaultdict(lambda: dict(n=0, stake=0.0, pnl=0.0))
    ever = dict(determined=0, undetermined=0)
    reasons = defaultdict(int)
    for r in res["tickets"]:
        if r["status"] != "DETERMINED":
            ever["undetermined"] += 1
            reasons[r["reason"]] += 1
            continue
        ever["determined"] += 1
        for lab in ("slate_champion", "stale_champion"):
            if r.get(f"{lab}_qualifies"):
                for key in ((lab, "ALL", "ALL", "ALL"), (lab, r["market"], r[f"{lab}_tier"], "ALL"),
                            (lab, r["market"], r[f"{lab}_tier"], r["week"])):
                    s = seg["|".join(map(str, key))]
                    s["n"] += 1
                    s["stake"] += r["stake"]
                    s["pnl"] = round(s["pnl"] + r["pnl"], 2)
    return dict(class_=CLASS, counts=ever, undetermined_reasons=dict(reasons), segments=dict(seg),
                determined_not_qualified={lab: sum(1 for r in res["tickets"] if r["status"] == "DETERMINED"
                                                   and not r.get(f"{lab}_qualifies"))
                                          for lab in ("slate_champion", "stale_champion")})


def write_report(res: dict, summary: dict, out_dir: Path, accounts_db: Path) -> None:
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=False)
    cols = list(dict.fromkeys(k for r in res["tickets"] for k in r))
    with open(out_dir / "tickets.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols, lineterminator="\n")
        w.writeheader()
        w.writerows(res["tickets"])
    with open(out_dir / "out_of_scope.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["bovada_reference", "market", "skip_reason", "selection", "net_pnl_cents"],
                           extrasaction="ignore", lineterminator="\n")
        w.writeheader()
        w.writerows(res["out_of_scope"])
    (out_dir / "segments.json").write_text(json.dumps(
        dict(summary, accounts_run_id=res["run_id"], accounts_db=str(accounts_db)), indent=1, default=str), encoding="utf-8")
    (out_dir / "README.md").write_text(
        f"# Retrospective NFL attribution ({CLASS})\n\nNot pre-bet evidence. Settled pregame single NFL tickets re-scored "
        "by the slate-cutoff champion at the price taken; stale champion shown beside it. Moneyline tickets need a "
        "captured board and are UNDETERMINED otherwise. See gambling/performance/retro_nfl.py.\n", encoding="utf-8")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--accounts-db", required=True)
    ap.add_argument("--games", required=True)
    ap.add_argument("--captures")
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    res = evaluate(Path(a.accounts_db), Path(a.games), Path(a.captures) if a.captures else None)
    s = summarize(res)
    write_report(res, s, Path(a.out), Path(a.accounts_db))
    print(json.dumps(s["counts"]), json.dumps(s["determined_not_qualified"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
