"""Research-only RC1 prospective analysis. No registry, live database or sheet writes."""
import json
import math
import sqlite3
from contextlib import closing
from datetime import date, datetime, timezone
from pathlib import Path

from gambling.pipeline.common import CENTRAL, sha
from gambling.pipeline.nba_certification import classified_attempts
from scripts.research.nba.lac import RC, digest, fm, forecast, identity

FIRST = date(2026, 12, 19)
LIMIT = 30
PIN = "d335199c22047bb74f62daa18c9f2ee9c2890d5ec9ad438239d1c7593a49c3b8"
BASE = Path(__file__).resolve().parents[3]
DATA = Path("C:/Github/Sports-Betting/data")
OUT = Path.home() / "Documents/ChatGPT/Gambling/docs/research" / RC
FIELDS = ("Model_Home_Margin", "Predicted_Total", "Structural_Home_Win_P")


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def normalized(path):
    return digest(Path(path).read_bytes().replace(b"\r\n", b"\n"))


def pins():
    p = BASE / "docs/research/nba/lac-v1/results/candidate.json"
    require(normalized(p) == PIN, "candidate changed")
    meta = json.loads(p.read_bytes())
    require(meta["candidate"] == RC and meta["parent"] == fm.RELEASE_ID["R4"]
            and meta["release_hash"] == fm.PINNED_MANIFEST["R4"]
            and normalized(identity.__file__) == meta["adapter_sha256"]
            and normalized(Path(__file__).with_name("lac.py")) == meta["script_sha256"],
            "frozen adapter or parent changed")
    fm.verify_release("R4")


def daily(log, day):
    attempts = [a for a, label, *_ in classified_attempts(log, {})
                if a[0] == day and label == "Daily"]
    require(len(attempts) == 1, "no unique scheduled morning")
    _, code, run, capture = attempts[0]
    require(code == "0" and run and capture, "failed or incomplete morning")
    return run, capture


def morning_time(t, day):
    ct = t.astimezone(CENTRAL)
    return ct.date() == day and 7 <= ct.hour < 12


def snapshot(data, day, run, capture, now):
    folder = data/"daily"/"NBA"/"runs"/str(day)/run
    source = data/"captures"/capture
    receipt = json.loads((source/"manifest.json").read_bytes())
    require(receipt["source"] == "BOVADA_PUBLIC_EVENT_FEED" and receipt["run_id"] == capture
            and receipt["sports"]["NBA"]["status"] == "OK", "capture rejected")
    require(identity.verify(folder)["status"] == "INTACT", "run seal")
    root = json.loads((folder/"manifest.json").read_bytes())
    require(root["run_id"] == run and root["run_date_ct"] == str(day)
            and not root["sheet"]["validation_problems"], "invalid run")
    if str(day) not in root["dates"]:
        return None
    slate = folder/"slates"/str(day)
    require(identity.verify(slate)["status"] == "INTACT", "slate seal")
    m = json.loads((slate/"manifest.json").read_bytes())
    start = datetime.fromisoformat(m["started_utc"])
    inputs = m["inputs"]
    require(m["slate_date"] == str(day) and m["run_id"] == run
            and m["releases"]["champion"] == fm.RELEASE_ID["R4"]
            and morning_time(start, day) and start <= now
            and inputs["board"]["source_kind"] == "PUBLIC_FEED_CAPTURE", "wrong slate")
    quotes = slate/"inputs/capture_quotes.csv"
    require(sha(quotes) == inputs["capture_quotes_csv"]["sha256"] == sha(source/"quotes.csv"),
            "capture mismatch")
    games = [r for r in identity.read(quotes) if r["sport"] == "NBA" and r["physical_game"] == "1"
             and "Clippers" in r["description"] and r["start_utc"]
             and datetime.fromisoformat(r["start_utc"]).astimezone(CENTRAL).date() == day]
    if not games:
        return None
    keys = {(r["event_id"], r["description"], r["start_utc"]) for r in games}
    require(len(keys) == 1, "ambiguous game")
    event, game, tip = keys.pop()
    away, home = map(identity.canonical, game.split(" @ "))
    require(event and (away == identity.NAME) != (home == identity.NAME)
            and now < datetime.fromisoformat(tip) and all(r["live"] == "0" for r in games),
            "unresolved or started game")
    offered = [r for r in games if r["quote_status"] == "OFFERED_PREGAME"
               and r["market"] in ("Moneyline", "Spread", "Total") and r["price_id"]]
    require(offered and all(0 <= (start-datetime.fromisoformat(r["snapshot_as_of_utc"])).total_seconds()
                            <= 900 for r in offered), "no fresh morning evidence")
    hist = slate/inputs["history"]["file"]
    require(sha(hist) == inputs["history"]["sha256"], "history mismatch")
    raw = identity.read(hist)
    require(identity.CLIPPERS <= {r[s] for r in raw for s in ("away", "home")}, "split missing")
    checks = identity.crosscheck(identity.reconcile(raw)[0], data/"gambling.sqlite")
    require(checks["espn_id_12"] > 0, "missing identity evidence")
    predictions = forecast(str(day), raw, [(str(day), away, home)])
    pair = {arm: {k: rows[0][k] for k in FIELDS} for arm, rows in predictions.items()}
    require(all(all(map(math.isfinite, p.values())) and 0 < p[FIELDS[2]] < 1 for p in pair.values()),
            "invalid forecast")
    return dict(day=str(day), run=run, capture=capture, event=event, away=away, home=home,
                tip=tip, history=sha(hist), quotes=sha(quotes), slate_seal=sha(slate/"run_archive.json"),
                checks=checks, pair=pair, prices=sorted({(r["price_id"], r["snapshot_as_of_utc"])
                                                        for r in offered}))


def save(folder, key, row):
    folder.mkdir(parents=True, exist_ok=True)
    data = json.dumps(row, sort_keys=True, allow_nan=False).encode()
    with (folder/(key+".json")).open("xb") as f:
        f.write(json.dumps(dict(record=row, sha256=digest(data)), indent=2).encode())


def ledger(out):
    rows = {}
    for path in sorted((out/"pairs").glob("*.json")):
        entry = json.loads(path.read_bytes())
        r = entry["record"]
        require(digest(json.dumps(r, sort_keys=True, allow_nan=False).encode()) == entry["sha256"]
                and r["candidate"] == RC and r["pin"] == PIN and r["day"] == path.stem
                and date.fromisoformat(path.stem) >= FIRST and set(r["pair"]) == {"split", "unified"}
                and datetime.fromisoformat(r["frozen"]) < datetime.fromisoformat(r["tip"])
                and r["event"] not in {x["event"] for x in rows.values()}, "invalid ledger")
        rows[path.stem] = r
    require(len(rows) <= LIMIT, "too many pairs")
    return rows


def coverage(db, rows, day):
    with closing(sqlite3.connect(db.resolve().as_uri()+"?mode=ro", uri=True)) as con:
        finals = list(con.execute(
            "SELECT game_date,away_team,home_team,espn_game_id FROM official_game_results "
            "WHERE sport='NBA' AND status='Final' AND game_date BETWEEN ? AND ? "
            "AND (away_team LIKE '%Clippers%' OR home_team LIKE '%Clippers%') ORDER BY game_date",
            (str(FIRST), str(day))))
    missed, matched = [], []
    for d, a, h, eid in finals:
        if d not in rows:
            missed.append([d, eid])
        else:
            require((identity.canonical(a), identity.canonical(h)) == (rows[d]["away"], rows[d]["home"])
                    and d not in matched, "final identity mismatch")
            matched.append(d)
    return dict(missed=missed, matched=matched, awaiting_final=sorted(set(rows)-set(matched)))


def analyze():
    start = datetime.now(timezone.utc)
    day = start.astimezone(CENTRAL).date()
    report = dict(candidate=RC, pin=PIN, started=start.isoformat(), target=LIMIT,
                  analysis=normalized(__file__), production_authorized=False)
    try:
        pins()
        rows = ledger(OUT)
        report.update(count=len(rows), **coverage(DATA/"gambling.sqlite", rows, day))
        if len(rows) == LIMIT:
            report["status"] = "COMPLETE" if len(report["matched"]) == LIMIT else "WAIT_FINALS"
        elif str(day) in rows:
            report["status"] = "ALREADY_FROZEN"
        elif day < FIRST:
            report["status"] = "ARMED"
        else:
            require(morning_time(start, day), "outside morning window")
            run, capture = daily((DATA/"logs/morning.log").read_text(errors="replace"), day)
            report.update(run=run, capture=capture)
            pair = snapshot(DATA, day, run, capture, start)
            if pair is None:
                report["status"] = "NO_LAC_ON_BOARD"
            else:
                freeze = datetime.now(timezone.utc)
                require(morning_time(freeze, day) and freeze < datetime.fromisoformat(pair["tip"])
                        and pair["event"] not in {r["event"] for r in rows.values()}
                        and str(day) not in {d for d, _ in report["missed"]}, "late or duplicate")
                pair.update(candidate=RC, pin=PIN, frozen=freeze.isoformat(), analysis=report["analysis"])
                save(OUT/"pairs", str(day), pair)
                rows = ledger(OUT)
                report.update(status="FROZEN", count=len(rows), **coverage(DATA/"gambling.sqlite", rows, day))
    except Exception as exc:
        report.update(status="BLOCKED", reason=f"{type(exc).__name__}: {exc}")
    report["ended"] = datetime.now(timezone.utc).isoformat()
    save(OUT/"audit", start.strftime("%Y%m%dT%H%M%S%fZ"), report)
    return report
