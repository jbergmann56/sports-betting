"""Bound prior game-count coverage without assuming every final is D1 eligible."""
import csv
import hashlib
import io
import json
import sqlite3
import zipfile
from collections import Counter
from contextlib import closing
from datetime import datetime as stamp

from .paired_ml_projection import (ARCHIVE_SHA, COHORTS, RESULT_MEMBER, RESULT_SHA,
                                   SQLITE_MEMBER, SQLITE_SHA, V4, V5)


def audit(path, prior_path=None):
    """Aggregate only. Require an ordered event clock and unique result IDs."""
    def check(test):
        if not test:
            raise ValueError("Coverage source or chronology changed")

    check(hashlib.sha256(path.read_bytes()).hexdigest() == ARCHIVE_SHA)
    with zipfile.ZipFile(path) as archive:
        db = archive.read(SQLITE_MEMBER)
        raw = archive.read(RESULT_MEMBER)
    check(hashlib.sha256(db).hexdigest() == SQLITE_SHA)
    check(hashlib.sha256(raw).hexdigest() == RESULT_SHA)
    finals = [r for r in csv.DictReader(io.StringIO(raw.decode("utf-8-sig")))
              if r["sport"] == "NCAABB"]
    check(len(finals) == len({r["espn_game_id"] for r in finals}) == 155)
    check(all(r["status"] == "Final" and r["away_score"] and r["home_score"] for r in finals))
    ts = stamp.fromisoformat
    if prior_path is not None:
        prior = prior_path.read_bytes()
        check(hashlib.sha256(prior).hexdigest() ==
              "e1e3cc4dbef8a08b30154e0d68069df1a3ea9966854ecd9808e00889acb16efa")
        teams = {int(r["team_id"]) for r in csv.DictReader(io.StringIO(prior.decode()))}
        finals = [r for r in finals if float(r["away_id"]) in teams and float(r["home_id"]) in teams]
    report = []
    with closing(sqlite3.connect(":memory:")) as con:
        con.deserialize(db)
        con.execute("PRAGMA query_only=ON")
        for day, batch, n, _ in COHORTS:
            def rows(table, cols):
                return con.execute(f"SELECT {cols} FROM {table} WHERE sport='NCAABB' AND batch_id=?",
                                   (batch,)).fetchall()

            events = rows("events", "event_id,raw_board_json,quote_captured_utc,start_utc")
            board = {k: json.loads(raw) for k, raw, _, _ in events}
            check(len(events) == len(board) == n)
            observed, = {ts(r["games_count_observed_utc"]) for r in board.values()}
            quote, = {ts(t) for _, _, t, _ in events}
            tips = {k: ts(t) for k, _, _, t in events}
            check(all(r["game_date"] == day and ts(r["quote_captured_utc"]) == quote
                      and ts(r["start_time_utc"]) == tips[k] for k, r in board.items()))
            quotes = rows("market_quotes", "event_id,quote_captured_utc")
            check(Counter(k for k, _ in quotes) == Counter({k: 6 for k in board}))
            check(all(ts(t) == quote for _, t in quotes))
            scores = rows("model_scores", "event_id,quote_captured_utc,scored_at_utc,"
                          "scored_time_provenance,model_probability_asof_utc,model_version")
            done, = {ts(s[2]) for s in scores}
            check(observed < quote < done < min(tips.values()))
            check(all(k in board and ts(t) == quote and p == "RUN_COMPLETION_TIMESTAMP"
                      and a is None and v in (V4, V5) for k, t, _, p, a, v in scores))
            eligible = [r for r in finals if r["game_date"] < day and ts(r["observed_utc"]) < observed]
            counts = Counter(float(r[side + "_id"]) for r in eligible for side in ("away", "home"))
            pairs = [(r[side + "_games_before"], counts[int(r[side + "_id"])])
                     for r in board.values() for side in ("away", "home")]
            check(all(int(x) == x and x >= 0 for x, _ in pairs))
            report.append(dict(day=day, observed=observed.isoformat(), quote=quote.isoformat(),
                               done=done.isoformat(), first_tip=min(tips.values()).isoformat(),
                               finals=len(eligible), claimed=sum(x for x, _ in pairs),
                               covered=sum(min(x, y) for x, y in pairs),
                               short=sum(x > y for x, y in pairs), positive=sum(x > 0 for x, y in pairs),
                               excess=sum(x < y for x, y in pairs), quotes=len(quotes),
                               score_events=len({s[0] for s in scores}),
                               v4=sum(s[-1] == V4 for s in scores), v5=sum(s[-1] == V5 for s in scores)))
    return report
