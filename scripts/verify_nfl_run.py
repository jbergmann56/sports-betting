"""Read-only NFL run verification. Run from the repository with python -m scripts.verify_nfl_run."""
import argparse
import csv
import hashlib
import json
import sqlite3
from collections import Counter
from contextlib import closing
from itertools import product
from pathlib import Path

from gambling.core.quotes import SIDES
from gambling.pipeline.nfl import SHEET_RELEASES
from gambling.pipeline.nfl_archive import reproduce_nfl_run
from gambling.pipeline.run_archive import verify


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def key(row):
    return row["quote_id"], row["model_release_id"]


def number(x):
    return None if x in ("", None) else float(x)


def check_rows(quotes, rows, games=None):
    """Check prices and the Cartesian product, including excluded model rows."""
    sides = {(market, side) for market, choices in SIDES.items() for side in choices}
    events = {q["event_id"] for q in quotes}
    require(events and (games is None or len(events) == games), "unexpected game count")
    expected = Counter((e, m, s) for e in events for m, s in sides)
    require(Counter((q["event_id"], q["market"], q["side"]) for q in quotes) == expected,
            "missing or duplicate main-market side")
    require(Counter(map(key, rows)) == Counter(product([q["quote_id"] for q in quotes], SHEET_RELEASES)),
            "wrong release or quote population")
    lookup = {q["quote_id"]: q for q in quotes}
    require(len(lookup) == len(quotes), "duplicate quote ID")
    for r in rows:
        q = lookup[r["quote_id"]]
        for field in ("event_id", "market", "side", "quote_as_of_utc"):
            require(q[field] == r[field], (key(r), field))
        for field in ("line", "american_odds"):
            require(number(q[field]) == number(r[field]), (key(r), field))
        if r["model_status"] in ("BLOCKED", "UNSCORED"):
            require(r["status_reason"] and not any(r[k] for k in
                    ("p_win", "p_win_given_decisive", "ev", "full_kelly", "adjusted_kelly")), key(r))
    return dict(games=len(events), sides=len(quotes), rows=len(rows),
                roles=Counter(r["release_role"] for r in rows), statuses=Counter(r["status"] for r in rows))


def verify_saved(folder, data, games=None):
    from gambling.core.quotes import from_capture_csv
    inputs = folder / "inputs"
    require(verify(folder)["status"] == "INTACT", "archive seal")
    m = json.loads((folder / "manifest.json").read_text(encoding="utf-8"))
    quotes = [dict(event_id=q.event_id, market=q.market, side=q.side, quote_id=q.quote_id,
                   line=q.line, american_odds=q.american_odds, quote_as_of_utc=q.quote_as_of_utc)
              for q in from_capture_csv(inputs / "board_capture.csv", sport="NFL")]
    rows = read(folder / "betsheet.csv")
    result = check_rows(quotes, rows, games)
    v1 = read(folder / "betsheet_v1.csv")
    check_rows(quotes, v1, games)
    require(Counter(map(key, read(folder / "betsheet_v1_positive_ev.csv"))) ==
            Counter(key(r) for r in rows if float(r["ev"] or 0) > 0), "positive filter")
    run_key = f"NFL:{m['slate_date']}:{m['run_id']}"
    pin = f"NFL_LIVE_{m['run_id']}_{m['slate_date']}"
    with closing(sqlite3.connect((data.resolve() / "gambling.sqlite").as_uri() + "?mode=ro", uri=True)) as db:
        db.execute("BEGIN")
        stored = db.execute("SELECT betsheet_sha256,capture_sha256 FROM pipeline_runs WHERE run_key=?",
                            (run_key,)).fetchone()
        require(stored == (digest(folder / "betsheet.csv"), m["inputs"]["capture_quotes_csv"]["sha256"]),
                "SQLite hashes")
        dbrows = [json.loads(j) for j, in db.execute("SELECT row_json FROM pipeline_sheet_rows WHERE run_key=?",
                                                     (run_key,))]
        require(sorted(dbrows, key=key) == sorted(rows, key=key), "SQLite row mismatch")
        require({r for r, in db.execute("SELECT release_id FROM md_run_releases WHERE run_id=?", (pin,))}
                == set(SHEET_RELEASES), "model release pins")
        pins = db.execute("SELECT count(*) FROM md_run_inputs WHERE run_id=?", (pin,)).fetchone()[0]
        require(pins > 0, "missing input pins")
    replay = reproduce_nfl_run(folder)
    require(replay["result"] == "REPRODUCED", replay)
    return dict(**result, run=run_key, pipeline=m["pipeline"], pins=pins, sha256=stored[0],
                source=m["inputs"]["board"]["source_kind"], replay=replay["result"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--data", type=Path, required=True)
    parser.add_argument("--games", type=int)
    args = parser.parse_args()
    print(json.dumps(verify_saved(args.folder, args.data, args.games), indent=2))
