"""Retrospective comparison of four archived November 7 captures."""
import hashlib
import json
import sqlite3
import zipfile
from contextlib import closing
from datetime import datetime

from .paired_ml_projection import ARCHIVE_SHA, SQLITE_MEMBER, SQLITE_SHA, V4, V5


def audit(path):
    def require(ok):
        if not ok:
            raise ValueError("November 7 evidence mismatch")

    require(hashlib.sha256(path.read_bytes()).hexdigest() == ARCHIVE_SHA)
    with zipfile.ZipFile(path) as z:
        raw = z.read(SQLITE_MEMBER)
    require(hashlib.sha256(raw).hexdigest() == SQLITE_SHA)
    boards, scores = [], []
    suffixes = ("040139Z", "041852Z_COUNTS_FIXED", "060842Z_TOTALS_FWD_SEED", "201640Z_UPDATE")
    ts = datetime.fromisoformat
    with closing(sqlite3.connect(":memory:")) as db:
        db.deserialize(raw)
        db.execute("PRAGMA query_only=ON")
        for suffix, size in zip(suffixes, (34, 4, 34, 38)):
            batch = "NCAABB_20261107_" + suffix
            rows = db.execute("SELECT event_id,raw_board_json FROM events WHERE sport='NCAABB' "
                              "AND batch_id=?", (batch,)).fetchall()
            board = {k: json.loads(v) for k, v in rows}
            require(len(board) == len(rows) == size)
            require(all(r["season_week"] == 1 and r["game_date"] == "2026-11-07"
                        for r in board.values()))
            if boards:
                require(all(ts(r["games_count_observed_utc"]) < ts(r["quote_captured_utc"])
                            for r in board.values()))
            boards.append(board)
            data = {}
            for k, v, m, side, p, t, done in db.execute(
                    "SELECT event_id,model_version,market,selection_side,model_probability,"
                    "quote_captured_utc,scored_at_utc FROM model_scores WHERE sport='NCAABB' "
                    "AND batch_id=?", (batch,)):
                require(ts(board[k]["quote_captured_utc"]) == ts(t) < ts(done)
                        < ts(board[k]["start_time_utc"]))
                if v == V5 and side in ("Home", "Under"):
                    continue
                key = k, v, m
                require(key not in data and 0 <= p <= 1)
                data[key] = p if side in ("Away", "Over") else 1 - p
            scores.append(data)

    def counts(r):
        return r["away_games_before"], r["home_games_before"]

    original, fix, seed, update = boards
    require(original.keys() == seed.keys() and fix.keys() <= original.keys())
    require(all(counts(r) == (0, 0) for r in original.values()))
    for board in (fix, seed, update):
        for k in board.keys() & seed.keys():
            require(all(board[k][f] == seed[k][f] for f in
                        ("espn_game_id", "away_id", "home_id", "start_time_utc")))
            require(counts(board[k]) == counts(seed[k]))
    for k in original:
        for f in original[k].keys() | seed[k].keys():
            if original[k].get(f) != seed[k].get(f):
                require(f.endswith("_utc") or f in ("games_count_policy", "away_games_before",
                        "home_games_before", "over_odds", "under_odds"))
    late = {k for k, r in update.items() if ts(r["quote_captured_utc"]) >= ts(r["start_time_utc"])}
    require(not any(k in late for k, _, _ in scores[3]))
    result = dict(common=len(update.keys() & original.keys()), late=len(late),
                  fix_retained=len(update.keys() & fix.keys()),
                  changed_games=sum(counts(r) != (0, 0) for r in seed.values()),
                  changed_sides=sum(x > 0 for r in seed.values() for x in counts(r)),
                  games_before=sum(sum(counts(r)) for r in seed.values()))
    for version in (V4, V5):
        for market in ("Moneyline", "Spread", "Total"):
            deltas = []
            for k, r in seed.items():
                key = k, version, market
                if key not in scores[0] or key not in scores[2]:
                    continue
                if market == "Total" and any(r[f] != original[k][f] for f in ("over_odds", "under_odds")):
                    continue
                deltas.append(abs(scores[2][key] - scores[0][key]))
            result[version, market] = (len(deltas), sum(x > 1e-9 for x in deltas),
                                       sum(deltas) / len(deltas), max(deltas))
    for i, data in enumerate(scores[:3]):
        paired = [(p, data[k, V5, m]) for (k, v, m), p in data.items()
                  if v == V4 and m == "Total" and (k, V5, m) in data]
        result["totals", i] = (len(paired), max(abs(x-y) for x, y in paired),
                               min(x for x, _ in paired), max(x for x, _ in paired))
    return result
