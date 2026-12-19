"""Read-only paired validation of R4's LAC identity adapter. See decision record."""
import csv
import hashlib
import json
import math
import sqlite3
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path
from statistics import mean
from tempfile import TemporaryDirectory

from gambling.models.nba import fullmarket as fm
from gambling.pipeline import nba_identity as identity

RC = "NBA_R4_V27_LAC_20261218_RC1"
PINS = {"2026-12-10": "135832", "2026-12-13": "130300",
        "2026-12-16": "130314", "2026-12-18": "130307"}
METRICS = ("margin_mae", "total_mae", "brier", "log_loss")


def digest(data):
    return hashlib.sha256(data).hexdigest()


def history(con, day):
    run = f"NBA_LIVE_{day.replace('-', '')}T{PINS[day]}Z_{day}"
    [(pin,)] = con.execute("SELECT source_sha256 FROM md_run_inputs WHERE run_id=? "
                           "AND stage_path LIKE 'inputs/nba_history_through_%'", (run,))
    data = b"".join(x for x, in con.execute(
        "SELECT data FROM md_source_file_chunks WHERE sha256=? ORDER BY chunk_no", (pin,)))
    if digest(data) != pin:
        raise ValueError("damaged pin")
    rows = list(csv.DictReader(data.decode("utf-8-sig").splitlines()))
    if max(r["date"] for r in rows) >= day:
        raise ValueError("history leakage")
    return rows, pin


def loss(pred, away, home):
    p = pred["Structural_Home_Win_P"]
    if not 0 < p < 1 or away == home:
        raise ValueError("invalid forecast or result")
    return dict(zip(METRICS, [abs(pred["Model_Home_Margin"] - (home-away)),
                              abs(pred["Predicted_Total"] - (home+away)),
                              (p - int(home > away))**2,
                              -math.log(p if home > away else 1-p)]))


def forecast(day, rows, matchups):
    if any(r["date"] >= day for r in rows):
        raise ValueError("history leakage")
    derived, _ = identity.reconcile(rows)
    with TemporaryDirectory() as tmp:
        path = Path(tmp) / "history.csv"
        results = {}
        for name, sample in (("split", rows), ("unified", derived)):
            with path.open("w", newline="", encoding="utf8") as fp:
                writer = csv.DictWriter(fp, fieldnames=list(rows[0]), lineterminator="\n")
                writer.writeheader()
                writer.writerows(sample)
            results[name] = fm.structural_forecasts("R4", path, matchups)
    return results


def evaluate(db, out):
    start = datetime.now(timezone.utc)
    with closing(sqlite3.connect(db.resolve().as_uri()+"?mode=ro", uri=True)) as con:
        con.execute("BEGIN")
        sources = {day: history(con, day) for day in PINS}
        finals = list(con.execute(
            "SELECT game_date,away_team,home_team,away_score,home_score,espn_game_id,observed_utc "
            "FROM official_game_results WHERE sport='NBA' AND status='Final' "
            "AND game_date BETWEEN '2026-11-12' AND '2026-12-17' ORDER BY game_date,espn_game_id"))
    master = sources["2026-12-18"][0]
    checks = identity.crosscheck(identity.reconcile(master)[0], db)
    games = {}
    for day, a, h, x, y, eid, seen in finals:
        key = (day, identity.canonical(a), identity.canonical(h))
        if key in games:
            raise ValueError("duplicate game")
        games[key] = (x, y, eid, seen)
    dates = sorted(d for d, a, h in games if identity.NAME in (a, h))
    if len(dates) != 15 or len(set(dates)) != 15:
        raise ValueError("unexpected sample")
    ledger = []
    for day in dates:
        rows = sources[day][0] if day in sources else [g for g in master if g["date"] < day]
        keys = [k for k in games if k[0] == day]
        preds = forecast(day, rows, keys)
        for i, key in enumerate(keys):
            x, y, eid, seen = games[key]
            row = dict(day=day, away=key[1], home=key[2], lac=identity.NAME in key[1:],
                       archived=day in sources, cutoff=max(g["date"] for g in rows),
                       espn=eid, observed=seen, away_score=x, home_score=y)
            for name, values in preds.items():
                pred = values[i]
                if (pred["Date"], pred["Away"], pred["Home"]) != key:
                    raise ValueError("wrong matchup")
                for field in ("Model_Home_Margin", "Predicted_Total", "Structural_Home_Win_P"):
                    row[name+"_"+field] = pred[field]
                row.update({name+"_"+k: v for k, v in loss(pred, x, y).items()})
            ledger.append(row)
        print(day, len(keys), flush=True)
    report = dict(candidate=RC, authorization=False, parent=fm.RELEASE_ID["R4"],
                  release_hash=fm.PINNED_MANIFEST["R4"], checks=checks,
                  history={day: pair[1] for day, pair in sources.items()},
                  finals_sha256=digest(json.dumps(finals).encode()),
                  adapter_sha256=digest(Path(identity.__file__).read_bytes().replace(b"\r\n", b"\n")),
                  script_sha256=digest(Path(__file__).read_bytes().replace(b"\r\n", b"\n")),
                  started=start.isoformat(), ended=datetime.now(timezone.utc).isoformat())
    out.mkdir(parents=True, exist_ok=False)
    with (out/"paired.csv").open("x", newline="", encoding="utf8") as f:
        writer = csv.DictWriter(f, fieldnames=list(ledger[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(ledger)
    report["ledger_sha256"] = digest((out/"paired.csv").read_bytes())
    (out/"candidate.json").write_bytes((json.dumps(report, indent=2)+"\n").encode())
