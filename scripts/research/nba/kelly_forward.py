"""Prospective NBA V3 research ledger. Read SQLite only. No scoring, pricing or stake changes."""
import csv
import io
import json
import math
import sqlite3
from collections import Counter, defaultdict
from contextlib import closing
from datetime import date, datetime, timezone
from pathlib import Path

from gambling.pipeline.nba_clv import evidence
from gambling.pipeline.nba_master import SHADOW_FRACTION
from scripts.research.nba import kelly_validation as pilot
from scripts.research.nba.kelly_validation import CENTRAL, GRID, check, digest, fm, pinned, ts

FIRST = "2026-12-20"
TARGET = 30
PILOT = "06adb7fd6463f5a0998cc7ce4095958878607713f90d907f2d71a06aa6865917"
ROOT = Path(__file__).resolve().parents[3]
LIVE = Path("C:/Github/Sports-Betting")
OUT = Path.home() / "Documents/ChatGPT/Gambling/docs/research/NBA_V3_KELLY_20261220"
MARKETS = {("Spread","Away"), ("Spread","Home"), ("Moneyline","Away"),
           ("Moneyline","Home"), ("Total","Over"), ("Total","Under")}


def normalized(path):
    return digest(Path(path).read_bytes().replace(b"\r\n", b"\n"))


def verify_policy(db):
    source = ROOT/"docs/research/nba/kelly-20261219.json"
    meta = json.loads(source.read_bytes())
    check(normalized(source) == PILOT and normalized(pilot.__file__) == meta["script"], "pilot drift")
    check((meta["r4"],meta["v3_code"],meta["v3_config"]) ==
          (fm.PINNED_MANIFEST["R4"],fm.V3_CODE_SHA,fm.V3_CONFIG_SHA), "model drift")
    check(SHADOW_FRACTION == .25 and GRID == (0,.125,.25,.5,1), "fraction drift")
    fm.verify_release("R4")
    fm.load_v3()
    roles = dict(db.execute("SELECT release_id,role FROM current_release_status WHERE sport='NBA'"))
    check(roles.get(fm.RELEASE_ID["R4"]) == "CHAMPION" and roles.get(fm.V3_RELEASE_ID) == "SHADOW",
          "unexpected registered roles")


def read_rows(raw):
    return list(csv.DictReader(io.StringIO(raw.decode("utf-8-sig"))))


def signals(rows, receipts, started):
    if len(rows) != 6 or {(r["market"],r["side"]) for r in rows} != MARKETS:
        return "INCOMPLETE", []
    positive = []
    for r in rows:
        if (r["research_probability_source"] != "BROAD_V3_CALIBRATED" or
                r["research_release_id"] != fm.V3_RELEASE_ID or
                r["research_authorization"] != "RESEARCH_ONLY_NOT_AUTHORIZED"):
            return "UNSCORED", []
        q = receipts.get((r["market"],r["side"]))
        if not (q and q["verified"] and q["physical_game"] and q["pregame_quote"]
                and q["price_id"] and q["outcome_id"] and q["market_id"]
                and r["source_kind"] == "PUBLIC_FEED_CAPTURE" and r["bookmaker"] == "Bovada"
                and r["quote_status"] == q["quote_status"] == "OFFERED_PREGAME"
                and r["quote_id"] == "BOVADA:" + q["price_id"]
                and r["start_time_utc"] == q["start_utc"]
                and r["quote_as_of_utc"] == q["quote_captured_utc"]
                and ts(r["quote_as_of_utc"]) <= ts(q["received_utc"]) <= started < ts(q["start_utc"])
                and (started-ts(r["quote_as_of_utc"])).total_seconds() <= 900
                and all(r[k] == q[k] for k in ("away","home","event_id","selection"))
                and float(r["american_odds"]) == q["odds_american"]
                and (float(r["line"]) if r["line"] else None) == q["line"]):
            return "RECEIPT_MISMATCH", []
        ev, native = float(r["research_ev"]), float(r["ev"] or 0)
        check(math.isfinite(ev) and math.isfinite(native), "invalid EV")
        if ev > 0 and native <= 0:
            check(0 < float(r["research_full_kelly"]) < 1, "invalid Full Kelly")
            positive.append({k:r[k] for k in ("market","side","selection","line","american_odds",
                             "research_ev","research_full_kelly","research_p_win_given_decisive",
                             "quote_as_of_utc","quote_id","research_release_id","model_release_id")})
            positive[-1].update({k:q[k] for k in ("attempt_id","received_utc","body_sha256",
                                                   "odds_decimal","market_id","outcome_id")})
    check(len({p["market"] for p in positive}) == len(positive), "opposing signals")
    return ("SIGNAL" if positive else "NO_SIGNAL"), positive


def scan(db, day, now, existing):
    counts, additions, first = Counter(), [], set(existing)
    for p in db.execute("""SELECT * FROM pipeline_runs WHERE sport='NBA' AND slate_date=?
                            ORDER BY started_utc,run_key""",(day,)):
        start = ts(p["started_utc"])
        meta = json.loads(p["manifest_json"])
        if (str(start.astimezone(CENTRAL).date()) != day or
                meta["inputs"].get("board",{}).get("source_kind") != "PUBLIC_FEED_CAPTURE"):
            counts["manual_or_advance_runs"] += 1
            continue
        counts["public_runs"] += 1
        rid = "NBA_LIVE_" + p["run_id"] + "_" + day
        versions = {r[0] for r in db.execute("SELECT release_id FROM md_run_releases WHERE run_id=?", (rid,))}
        check({fm.RELEASE_ID["R4"],fm.V3_RELEASE_ID} <= versions, "missing release pins")
        manifest = pinned(db, rid, "manifest.json")
        check(digest(manifest) == p["manifest_sha256"] and json.loads(manifest) == meta, "manifest mismatch")
        raw = pinned(db, rid, "betsheet_v1.csv")
        groups = defaultdict(list)
        for r in read_rows(raw):
            if r["model_release_id"] == fm.RELEASE_ID["R4"]:
                groups[r["event_id"]].append(r)
        pending = []
        for event, rows in groups.items():
            r = rows[0]
            key = day,r["away"],r["home"]
            if key in first:
                counts["repeat_games"] += 1
                continue
            if not r["start_time_utc"] or ts(p["recorded_utc"]) >= ts(r["start_time_utc"]):
                counts["late_record"] += 1
                continue
            first.add(key)
            tip = ts(r["start_time_utc"])
            if now >= tip or str(tip.astimezone(CENTRAL).date()) != day:
                counts["late_or_wrong_day"] += 1
                continue
            if any("Clippers" in team for team in key[1:]):
                counts["identity_block"] += 1
                continue
            pending.append((event, rows))
        if not pending:
            continue
        hist = meta["inputs"]["history"]
        history = pinned(db, rid, hist["file"])
        check(digest(history) == hist["sha256"] and max(r["date"] for r in read_rows(history)) < day,
              "history leakage")
        capture = pinned(db, rid, "inputs/capture_quotes.csv")
        check(digest(capture) == p["capture_sha256"] == meta["inputs"]["capture_quotes_csv"]["sha256"],
              "capture mismatch")
        attempts = {r["source_attempt_id"] for r in read_rows(capture) if r["sport"] == "NBA"}
        quotes = evidence(db, [rows[0] for _,rows in pending])
        for event, rows in pending:
            matched = {}
            for (eid,m,s), candidates in quotes.items():
                if eid != event:
                    continue
                hits = [q for q in candidates if q["attempt_id"] in attempts]
                if len(hits) == 1:
                    matched[m,s] = hits[0]
            status, picks = signals(rows, matched, start)
            counts[status] += 1
            r = rows[0]
            additions.append(dict(day=day, away=r["away"], home=r["home"], event=event, run=rid,
                                  status=status, signals=picks, tip=r["start_time_utc"],
                                  sheet_sha256=digest(raw), manifest_sha256=digest(manifest),
                                  quotes_sha256=digest(capture), history_sha256=digest(history)))
    return counts, additions


def write_once(path, record):
    path.parent.mkdir(exist_ok=True, parents=True)
    data = json.dumps(record,sort_keys=True,allow_nan=False).encode()
    with path.open("xb") as f:
        f.write(json.dumps(dict(sha256=digest(data),record=record),indent=2).encode())


def checked(path):
    envelope = json.loads(path.read_bytes())
    row = envelope["record"]
    check(digest(json.dumps(row,sort_keys=True,allow_nan=False).encode()) == envelope["sha256"],
          "ledger checksum mismatch")
    return row


def ledger(out):
    games, ids = {}, set()
    for path in sorted((out/"observations").glob("*.json")):
        data = checked(path)
        frozen = ts(data["frozen"])
        check(data["pilot"] == PILOT and data["day"] >= FIRST
              and str(frozen.astimezone(CENTRAL).date()) == data["day"], "wrong cohort")
        for g in data["games"]:
            key = g["day"],g["away"],g["home"]
            check(g["day"] == data["day"] and frozen < ts(g["tip"]) and key not in games
                  and g["event"] not in ids and bool(g["signals"]) == (g["status"] == "SIGNAL"),
                  "duplicate or invalid observation")
            games[key] = g
            ids.add(g["event"])
    return games


def dates(games):
    distinct = sorted({g["day"] for g in games.values() if g["signals"]})
    check(len(distinct) <= TARGET, "signal date limit exceeded")
    return distinct


def persist(out, additions, frozen):
    day = str(frozen.astimezone(CENTRAL).date())
    current = ledger(out)
    days = dates(current)
    check(day >= FIRST and (not days or day >= days[-1]), "no backfill")
    check(len(days) < TARGET or day == days[-1], "collection complete")
    seen = {g["event"] for g in current.values()}
    for g in additions:
        key = g["day"],g["away"],g["home"]
        check(day == g["day"] and frozen < ts(g["tip"]) and key not in current and g["event"] not in seen,
              "late or repeated game")
        current[key] = g
        seen.add(g["event"])
    path = out/"observations"/f"{day}-{frozen.strftime('%H%M%S%f')}.json"
    write_once(path, dict(day=day, frozen=frozen.isoformat(), pilot=PILOT, games=additions,
                          code=normalized(__file__), authorization=False))
    return path


def outcomes(db, games, days):
    """Use only the specified block. Do not inspect validation outcomes during development."""
    values, pending = [], []
    for (day,a,h),g in games.items():
        if day not in days or not g["signals"]:
            continue
        final = list(db.execute("""SELECT away_score,home_score,espn_game_id,observed_utc
                FROM official_game_results WHERE sport='NBA' AND game_date=? AND away_team=? AND home_team=?
                AND status='Final'""",(day,a,h)))
        if not final:
            pending.append(g["event"])
            continue
        check(len(final)==1, "ambiguous final")
        x,y,game,seen = final[0]
        check(ts(seen)>ts(g["tip"]) and x!=y, "invalid final")
        for s in g["signals"]:
            result = pilot.grade(s,x,y)
            values.append(dict(day=day, game=game, market=s["market"], full=float(s["research_full_kelly"]),
                               payoff=s["odds_decimal"]-1 if result>0 else result,
                               final_sha256=digest(json.dumps(tuple(final[0])).encode())))
    return values,pending


def review(db, games, out, today):
    days = dates(games)
    info = dict(count=len(days), dates=days, signals=sum(len(g["signals"]) for g in games.values()),
                target=TARGET, development_locked=False)
    lock = out/"development.json"
    if len(days) < 15 or today <= days[14]:
        check(not lock.exists(), "development history missing")
        return info
    values,pending = outcomes(db,games,days[:15])
    info["pending_development"] = len(pending)
    if pending:
        check(not lock.exists(), "development finals missing")
        return info
    # First fifteen signal dates only. Exact ties go to the smaller fraction.
    scores = {str(f):sum(pilot.log_score(r,f) for r in values)/len(values) for f in GRID}
    best = max(GRID,key=lambda f:scores[str(f)])
    fixed = dict(days=days[:15], candidate=best, scores=scores, pilot=PILOT, authorization=False,
                 inputs=digest(json.dumps(values,sort_keys=True).encode()))
    if not lock.exists():
        write_once(lock,dict(fixed, locked=datetime.now(timezone.utc).isoformat()))
    prior = checked(lock)
    check(all(prior[k] == v for k,v in fixed.items()), "development lock changed")
    info["development_locked"] = True
    if len(days)==TARGET and today > days[-1]:
        _,pending = outcomes(db,games,days[15:])
        info["pending_validation"] = len(pending)
        info["complete"] = not pending
    return info


def analyze():
    start = datetime.now(timezone.utc)
    day = str(start.astimezone(CENTRAL).date())
    audit = dict(start=start.isoformat(),day=day,pilot=PILOT,code=normalized(__file__),authorization=False)
    try:
        with closing(sqlite3.connect((LIVE/"data/gambling.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
            db.row_factory=sqlite3.Row
            db.execute("BEGIN")
            verify_policy(db)
            games = ledger(OUT)
            prior = dates(games)
            audit.update(count=len(prior),target=TARGET)
            status = "ARMED" if day < FIRST else "WAIT_FINALS"
            if day >= FIRST and (len(prior)<TARGET or day==prior[-1]):
                counts,new = scan(db,day,start,games)
                audit["coverage"] = counts
                status = "CHECKED" if counts["public_runs"] else "NO_PUBLIC_BOARD"
                if new:
                    audit["file"] = persist(OUT,new,datetime.now(timezone.utc)).name
                    games = ledger(OUT)
                    status = "DATE_ADDED" if len(dates(games)) > len(prior) else "CHECKED"
            audit.update(review(db,games,OUT,day))
            audit["status"] = "COMPLETE" if audit.get("complete") else status
    except Exception as exc:
        audit.update(status="BLOCKED",reason=f"{type(exc).__name__}: {exc}")
    audit["end"] = datetime.now(timezone.utc).isoformat()
    write_once(OUT/"audit"/start.strftime("%Y%m%dT%H%M%S%fZ.json"), audit)
    return audit
