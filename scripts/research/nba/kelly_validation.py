"""Read-only NBA V3 fractional Kelly diagnostics using pinned sheet values only."""
import csv
import hashlib
import io
import json
import math
import sqlite3
from collections import Counter, defaultdict
from contextlib import closing
from datetime import datetime, timezone
from itertools import product
from pathlib import Path
from statistics import mean

from gambling.db.ingest import load_capture
from gambling.models.nba import fullmarket as fm
from gambling.pipeline.common import CENTRAL

GRID = (0, .125, .25, .5, 1)
SPLIT = "2026-12-15"
ts = datetime.fromisoformat


def digest(data):
    return hashlib.sha256(data).hexdigest()


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def pinned(db, run, path):
    [(key,)] = db.execute("SELECT source_sha256 FROM md_run_inputs WHERE run_id=? AND stage_path=?", (run, path))
    data = b"".join(r[0] for r in db.execute(
        "SELECT data FROM md_source_file_chunks WHERE sha256=? ORDER BY chunk_no", (key,)))
    check(digest(data) == key, "pin checksum")
    return data


def grade(r, away, home):
    if r["market"] == "Total":
        margin = (away + home - float(r["line"])) * (1 if r["side"] == "Over" else -1)
    else:
        margin = (away - home) * (1 if r["side"] == "Away" else -1) + float(r["line"] or 0)
    return (margin > 0) - (margin < 0)


def collect(db):
    counts, hashes, chosen = Counter(), {}, {}
    for p in db.execute("""SELECT * FROM pipeline_runs WHERE sport='NBA'
            AND slate_date BETWEEN '2026-12-08' AND '2026-12-18' ORDER BY started_utc,run_key"""):
        day, run = p["slate_date"], p["run_id"]
        rid = "NBA_LIVE_" + run + "_" + day
        meta = json.loads(p["manifest_json"])
        if meta["inputs"].get("board", {}).get("source_kind") != "PUBLIC_FEED_CAPTURE":
            counts["runs_without_public_label"] += 1
            continue
        if str(ts(p["started_utc"]).astimezone(CENTRAL).date()) != day:
            counts["advance_runs"] += 1
            continue
        versions = {r[0] for r in db.execute("SELECT release_id FROM md_run_releases WHERE run_id=?", (rid,))}
        check({fm.RELEASE_ID["R4"], fm.V3_RELEASE_ID} <= versions, "unregistered release")
        sheet = pinned(db, rid, "betsheet_v1.csv")
        check(digest(pinned(db, rid, "manifest.json")) == p["manifest_sha256"], "manifest pin")
        history = meta["inputs"]["history"]
        [(stage,)] = db.execute("SELECT stage_path FROM md_run_inputs WHERE run_id=? AND source_sha256=? "
                                "AND stage_path LIKE 'inputs/nba_history%'", (rid, history["sha256"]))
        hist = pinned(db, rid, stage)
        check(digest(hist) == history["sha256"] and max(r["date"] for r in csv.DictReader(
            io.StringIO(hist.decode("utf-8-sig")))) < day, "history cutoff")
        path = Path(meta["inputs"]["capture_quotes_csv"]["path"])
        cap = load_capture(path.parent)
        check(cap.manifest["sports"]["NBA"]["status"] == "OK" and
              digest(path.read_bytes()) == p["capture_sha256"] == meta["inputs"]["capture_quotes_csv"]["sha256"],
              "quote source")
        [(board, manifest)] = db.execute("SELECT board_sha256,manifest_sha256 FROM fetch_runs WHERE run_id=?",
                                        (cap.run_id,))
        check((board, manifest) == (cap.board_sha256, cap.manifest_sha256), "capture hashes")
        hashes[rid] = dict(sheet=digest(sheet), history=digest(hist), quotes=p["capture_sha256"],
                           capture=cap.run_id, board=board, manifest=manifest)
        games = defaultdict(list)
        for r in csv.DictReader(io.StringIO(sheet.decode("utf-8-sig"))):
            if r["model_release_id"] == fm.RELEASE_ID["R4"]:
                games[r["event_id"]].append(r)
        for event, rows in games.items():
            first = rows[0]
            key = day, first["away"], first["home"]
            if key in chosen:
                counts["repeat_games"] += 1
                continue
            if not first["start_time_utc"] or ts(p["recorded_utc"]) >= ts(first["start_time_utc"]):
                counts["late_or_unknown"] += 1
                continue
            chosen[key] = (rid, cap.run_id, rows, p["started_utc"])
    samples, signals, outcomes = [], [], []
    for (day, a, h), (rid, batch, rows, started) in chosen.items():
        if any("Clippers" in team for team in (a, h)):
            counts["identity_block"] += 1
            continue
        if len(rows) != 6 or any(r["research_probability_source"] != "BROAD_V3_CALIBRATED"
                                or r["research_release_id"] != fm.V3_RELEASE_ID for r in rows):
            counts["incomplete_or_unscored"] += 1
            continue
        quotes = {(q["market"], q["side"]): q for q in db.execute("""
            SELECT q.*, f.outcome, f.url, f.snapshot_as_of_utc FROM quote_observations q
            JOIN fetch_attempts f USING(attempt_id) WHERE q.batch_id=? AND q.sport='NBA'
            AND q.event_id=? AND q.period='Game'""", (batch, rows[0]["event_id"]))}
        def verified(r):
            q = quotes.get((r["market"], r["side"]))
            return (q and q["away"] == a and q["home"] == h and q["outcome"] == "OK"
                    and r["selection"] == q["selection"] and math.isclose(q["break_even_probability"], float(r["break_even"]), abs_tol=1e-10)
                    and q["physical_game"] and q["pregame_quote"] and q["url"].startswith("https://www.bovada.lv/")
                    and r["bookmaker"] == "Bovada" and q["market_id"] and q["outcome_id"] and q["price_id"]
                    and q["quote_status"] == r["quote_status"] == "OFFERED_PREGAME"
                    and r["quote_id"] == "BOVADA:" + q["price_id"] and float(r["american_odds"]) == q["odds_american"]
                    and (float(r["line"]) if r["line"] else None) == q["line"]
                    and r["start_time_utc"] == q["start_utc"]
                    and r["quote_as_of_utc"] == q["quote_captured_utc"] == q["snapshot_as_of_utc"]
                    and ts(r["quote_as_of_utc"]) <= ts(q["received_utc"]) <= ts(started) < ts(q["start_utc"])
                    and (ts(started)-ts(r["quote_as_of_utc"])).total_seconds() <= 900)
        if not all(map(verified, rows)):
            counts["receipt_or_freshness"] += 1
            continue
        result = list(db.execute("""SELECT away_score,home_score,espn_game_id,observed_utc FROM official_game_results
                WHERE sport='NBA' AND game_date=? AND away_team=? AND home_team=? AND status='Final'""", (day,a,h)))
        if len(result) != 1:
            counts["unresolved_final"] += 1
            continue
        x, y, game, seen = result[0]
        check(ts(seen) > ts(rows[0]["start_time_utc"]) and x != y, "invalid final")
        if day < SPLIT:
            check(ts(seen) < ts("2026-12-15T06:00:00+00:00"), "development outcome unavailable")
        outcomes.append(tuple(result[0]))
        counts["included_games"] += 1
        for market in ("Spread", "Moneyline", "Total"):
            pair = [r for r in rows if r["market"] == market]
            check(len(pair) == 2 and len({r["side"] for r in pair}) == 2, "incomplete pair")
            left, right = sorted(pair, key=lambda r:r["side"])
            label = grade(left,x,y)
            check(label == -grade(right,x,y), "side disagreement")
            if label:
                prob = float(left["research_p_win_given_decisive"])
                book = float(left["break_even"]) / sum(float(r["break_even"]) for r in pair)
                samples.append(dict(day=day, market=market, game=game, y=int(label>0), p=prob, book=book))
            else:
                counts["pushes"] += 1
            for r in pair:
                if float(r["research_ev"]) <= 0:
                    continue
                if float(r["ev"] or 0) > 0:
                    counts["native_overlap"] += 1
                    continue
                k = float(r["research_full_kelly"])
                check(0 < k < 1, "invalid pinned Kelly")
                payoff = (quotes[market,r["side"]]["odds_decimal"] - 1) if grade(r,x,y)>0 else grade(r,x,y)
                signals.append(dict(day=day, game=game, market=market, full=k, payoff=payoff))
    return counts, hashes, digest(json.dumps(outcomes).encode()), samples, signals


def loss(r, k):
    p = r[k]
    return (p-r["y"])**2, -math.log(p if r["y"] else 1-p)


def log_score(r, fraction):
    return math.log1p(fraction * r["full"] * r["payoff"])


def interval(rows, metric):
    """Exhaustive paired game-date bootstrap for the fixed five/four-date partitions."""
    blocks = defaultdict(list)
    for r in rows:
        blocks[r["day"]].append(metric(r))
    if len(blocks) < 2:
        return None
    check(len(blocks) <= 5, "unexpected number of dates")
    groups = [(sum(x),len(x)) for x in blocks.values()]
    draws = sorted(sum(x for x,n in sample)/sum(n for x,n in sample)
                   for sample in product(groups,repeat=len(groups)))
    return [draws[int(len(draws)*p)] for p in (.025,.975)]


def slope(rows):
    """Calibration of excess probability over no-vig, with no intercept. Never applied to stakes."""
    denom = sum((r["p"]-r["book"])**2 for r in rows)
    if denom < 1e-12:
        return None
    return sum((r["p"]-r["book"])*(r["y"]-r["book"]) for r in rows) / denom


def summarize(rows, signals):
    def scores(group):
        return dict(n=len(group), games=len({r["game"] for r in group}),
                    excess_slope=slope(group),
                    max_abs_gap=max(abs(r["p"]-r["book"]) for r in group),
                    excess_slope_omit_date={d:slope([r for r in group if r["day"] != d])
                                            for d in sorted({r["day"] for r in group})},
                    v3_brier=mean(loss(r,"p")[0] for r in group),
                    book_brier=mean(loss(r,"book")[0] for r in group),
                    brier_delta_interval=interval(group, lambda r:loss(r,"p")[0]-loss(r,"book")[0]),
                    v3_log_loss=mean(loss(r,"p")[1] for r in group),
                    book_log_loss=mean(loss(r,"book")[1] for r in group))
    metrics = {m:scores([r for r in rows if r["market"]==m]) for m in ("Moneyline","Spread","Total")}
    dates = sorted({r["day"] for r in signals})
    growth = {str(f):mean(log_score(r,f) for r in signals) for f in GRID} if signals else {}
    omit = {d:mean(log_score(r,.25) for r in signals if r["day"] != d) for d in dates} if len(dates)>1 else {}
    return dict(all_markets=scores(rows), markets=metrics, dates=sorted({r["day"] for r in rows}),
                n_signals=len(signals), signal_dates=len(dates), signal_games=len({r["game"] for r in signals}),
                signal_markets=Counter(r["market"] for r in signals), wins=sum(r["payoff"]>0 for r in signals),
                mean_log_growth=growth, quarter_omit_date=omit,
                quarter_interval=interval(signals,lambda r:log_score(r,.25)))


def run(database, output):
    start = datetime.now(timezone.utc)
    fm.verify_release("R4")
    fm.load_v3()
    with closing(sqlite3.connect(database.resolve().as_uri()+"?mode=ro",uri=True)) as db:
        db.row_factory = sqlite3.Row
        db.execute("BEGIN")
        counts, hashes, finals, rows, signals = collect(db)
    report = dict(start=start.isoformat(), exclusions_and_counts=counts, sources=hashes, finals_sha256=finals,
                  r4=fm.PINNED_MANIFEST["R4"], v3_code=fm.V3_CODE_SHA, v3_config=fm.V3_CONFIG_SHA,
                  script=digest(Path(__file__).read_bytes().replace(b"\r\n",b"\n")), authorization=False)
    for name, dev in (("development",True),("later",False)):
        report[name]=summarize([r for r in rows if (r["day"] < SPLIT)==dev],
                               [r for r in signals if (r["day"] < SPLIT)==dev])
    report["end"]=datetime.now(timezone.utc).isoformat()
    with output.open("xb") as f:
        f.write((json.dumps(report,indent=2,allow_nan=False)+"\n").encode())
    return report
