"""Regrade the original ML94 projection on the bookmaker team axis, in memory."""
from contextlib import closing
import hashlib
import io
import json
import sqlite3
import zipfile

import numpy as np
import pandas as pd

from .paired_ml_projection import (ARCHIVE_SHA, COHORTS, SQLITE_MEMBER, SQLITE_SHA,
                                   RESULT_MEMBER, RESULT_SHA, V4, V5, _time, _implied)


def align(root):
    def check(ok):
        if not ok:
            raise ValueError("ML94 identity, chronology or probability mismatch")

    old = root / "docs/research/implementations/2026-12-14-ncaabb-ml94-projection.csv"
    check(hashlib.sha256(old.read_bytes()).hexdigest() ==
          "115384da3d54c99988ab1ba53c2308e8b999e2fc92c5edb7767afa4ee67fd5ed")
    original = pd.read_csv(old, dtype=str).set_index(["batch_id", "event_id"])
    archive = root / "data/GAMBLING_ROLLING_AUTHORITATIVE_QUOTES_AND_SCORES.zip"
    check(hashlib.sha256(archive.read_bytes()).hexdigest() == ARCHIVE_SHA)
    with zipfile.ZipFile(archive) as z:
        raw, db = z.read(RESULT_MEMBER), z.read(SQLITE_MEMBER)
    check(hashlib.sha256(raw).hexdigest() == RESULT_SHA and hashlib.sha256(db).hexdigest() == SQLITE_SHA)
    results = pd.read_csv(io.BytesIO(raw))
    results = results[results.sport.eq("NCAABB") & results.status.eq("Final")].set_index("espn_game_id")
    check(results.index.is_unique and original.index.is_unique)
    rows = []
    with closing(sqlite3.connect(":memory:")) as con:
        con.deserialize(db)
        con.execute("PRAGMA query_only=ON")
        for day, batch, size, expected in COHORTS:
            events = con.execute("SELECT event_id,raw_board_json FROM events "
                                 "WHERE batch_id=? AND sport='NCAABB'", (batch,)).fetchall()
            check(len(events) == len(dict(events)) == size)
            before = len(rows)
            for event, data in events:
                board = json.loads(data)
                if board["moneyline_time_status"] != "Verified before scheduled tip":
                    continue
                oldrow = original.loc[(batch, str(event))]
                game = int(board["espn_game_id"])
                result = results.loc[game]
                away, home = int(board["away_id"]), int(board["home_id"])
                check(int(oldrow.espn_game_id) == game and result.game_date == board["game_date"] == day)
                check(away != home and {away, home} == {result.away_id, result.home_id})
                rev = away == result.home_id
                check(result.away_score != result.home_score and
                      int(oldrow.away_win) == int(result.away_score > result.home_score))
                winner = result.away_id if result.away_score > result.home_score else result.home_id
                tip = _time(board["start_time_utc"])
                quote = _time(board["moneyline_snapshot_utc"])
                check(quote == _time(oldrow.quote_captured_utc) and tip < _time(result.observed_utc))
                scores = con.execute("""
                    SELECT s.model_version,s.source_file,s.selection_side,s.model_probability,
                           s.quoted_odds,s.quote_captured_utc,s.scored_at_utc,q.side,q.odds_american,
                           q.quote_captured_utc FROM model_scores s JOIN market_quotes q
                    ON s.quote_id=q.quote_id AND s.event_id=q.event_id AND s.batch_id=q.batch_id
                    AND s.market=q.market AND s.sport=q.sport
                    WHERE s.batch_id=? AND s.event_id=? AND s.sport='NCAABB' AND s.market='Moneyline'
                    """, (batch, event)).fetchall()
                seen = set()
                for model, source, side, p, price, t, done, qside, odds, qt in scores:
                    check(side == qside and side in ("Home", "Away") and model in (V4, V5))
                    check(price == odds == board[side.lower()+"_moneyline"])
                    check(_time(qt) == _time(t) == quote < _time(done) < tip)
                    target = float(oldrow.v4_away_p if model == V4 else oldrow.v5_away_p)
                    check(abs((p if side == "Away" else 1-p) - target) <= 1e-9)
                    if source == "V4_scored_markets.csv":
                        check(model == V4 and side == oldrow.v4_selected_side)
                    seen.add((model, source, side))
                required = {(V4, "V4_scored_markets.csv", oldrow.v4_selected_side),
                            (V5, "V5_opportunities.csv", "Away"), (V5, "V5_opportunities.csv", "Home")}
                check(required <= seen and len(seen) == len(scores))
                pa, ph = (_implied(board[s+"_moneyline"]) for s in ("away", "home"))
                check(abs(pa/(pa+ph) - float(oldrow.market_no_vig_away_p)) <= 1e-12)
                rows.append((day, game, away, home, bool(rev), int(winner == away),
                             float(oldrow.v4_away_p), float(oldrow.v5_away_p),
                             float(oldrow.market_no_vig_away_p), len(scores)))
            check(len(rows)-before == expected)
    a = pd.DataFrame(rows, columns="date espn_id board_away board_home reversed_order away_win V4 V5 market links".split())
    check(a.espn_id.is_unique and len(a) == 94 and a.links.sum() == 362)
    check(set(a.loc[a.reversed_order, "espn_id"]) == {401920887, 401909564})
    return a.sort_values(["date", "espn_id"]).reset_index(drop=True)


def metrics(a):
    """Game-weighted losses and original fixed bins, no probability clipping."""
    rows = []
    groups = [("all", a), *a.groupby("date")]
    groups += [("omit "+d, a[a.date != d]) for d in a.date.unique()]
    for model in ("V4", "V5", "market"):
        bins = pd.cut(a[model], [0, .10, .25, .50, 1], right=False)
        for name, g in groups + list(a.groupby(bins, observed=True)):
            p, y = g[model], g.away_win
            if not ((p > 0) & (p < 1)).all():
                raise ValueError("Invalid log-loss input")
            rows.append((model, str(name), len(g), p.mean(), y.mean(), ((p-y)**2).mean(),
                         -(y*np.log(p)+(1-y)*np.log1p(-p)).mean()))
    return pd.DataFrame(rows, columns="model cohort n mean_p observed brier logloss".split())
