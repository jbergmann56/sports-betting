"""B: continue the NHL V11 research state from a registered checkpoint with official finals, then settle paper.

Research only; V11 (release 0015, CHALLENGER, $0 authorized) runs only through its own ``sync_state.py`` and
``sync_gs.py``. Nothing is rescored, refit, re-tiered or promoted. Run on a copy of ``gambling.sqlite`` first.

Inputs:
  --parent     the checkpoint to continue (SHA-256 of a registered ``nhl-v11-state.json``)
  --rows       official finals, one per line: date,gameId,gameType,gameState,startUTC,away,home,awayScore,homeScore,
               lastPeriodType (NHL ``/v1/score/<date>``; regular season only)
  --receipts   per-date retrieval receipts for --rows: date,status,bytes,sha256,retrieved_utc,games
  --native     optional index lines ``date sha256 path``: raw ``/v1/score/<date>`` JSON saved by an earlier run. A date
               is imported natively (official game IDs) only if every game in the file is final and equals --rows;
               otherwise, and for dates with no raw file, the date is imported from --rows as CSV (no official ID).
  --through    last date to import (default: the last date in --rows whose games are all final)
Steps: materialize the parent, import each date after the parent's last game through --through (refusing any
conflicting final), settle canonical paper (``settle``) and Grand Salami (``sync_gs settle``) with cutoff
``--through + 1 day``, compare every state game with --rows, register the child checkpoint, write a receipt.
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import hashlib
import json
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from gambling.betsheets.nhl import v11_state  # noqa: E402
from gambling.modeldata.store import open_store  # noqa: E402

ACTOR = "nhl-state-continue"
FINAL = {"OFF", "FINAL"}


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def read_rows(path: Path) -> dict:
    by_date = defaultdict(dict)
    for r in csv.reader(path.read_text(encoding="utf-8").splitlines()):
        if not r:
            continue
        d, gid, gtype, state, start, away, home, ag, hg, period = r
        if gtype != "2":
            raise SystemExit(f"not a regular-season game: {r}")
        by_date[d][gid] = dict(state=state, away=away, home=home, ag=int(ag), hg=int(hg), period=period, start=start)
    return by_date


def native_games(raw: bytes, day: str) -> dict:
    j = json.loads(raw)
    out = {}
    for g in j.get("games", []):
        if g.get("gameDate") != day:
            continue
        period = (g.get("periodDescriptor") or {}).get("periodType") or (g.get("gameOutcome") or {}).get("lastPeriodType")
        out[str(g["id"])] = dict(state=g["gameState"], away=g["awayTeam"]["abbrev"], home=g["homeTeam"]["abbrev"],
                                 ag=g["awayTeam"].get("score"), hg=g["homeTeam"].get("score"), period=period)
    return out


def v11(args, cwd, *cmd):
    p = subprocess.run([sys.executable, *cmd], cwd=cwd, capture_output=True, text=True)
    if p.returncode:
        raise SystemExit(f"V11 {' '.join(cmd[:3])} failed: {p.stderr.strip()[-500:]}")
    return json.loads(p.stdout)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--db", required=True, type=Path)
    ap.add_argument("--parent", required=True)
    ap.add_argument("--v11", required=True, type=Path)
    ap.add_argument("--rows", required=True, type=Path)
    ap.add_argument("--receipts", required=True, type=Path)
    ap.add_argument("--native", type=Path)
    ap.add_argument("--through")
    ap.add_argument("--work", required=True, type=Path)
    a = ap.parse_args(argv)
    a.work.mkdir(parents=True, exist_ok=False)
    rows = read_rows(a.rows)
    retrieval = {l.split(",")[0]: l.split(",") for l in a.receipts.read_text(encoding="utf-8").splitlines() if l}
    complete = [d for d in sorted(rows) if all(g["state"] in FINAL for g in rows[d].values())]
    through = a.through or complete[-1]
    store = open_store(a.db, migrate=False)
    receipt = {"format": "nhl-state-continue/1", "started_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
               "parent_sha256": a.parent, "rows_sha256": sha(a.rows.read_bytes()),
               "retrieval_receipts_sha256": sha(a.receipts.read_bytes()), "through": through, "dates": [],
               "authorized_stake_usd": 0, "model_promotion": False}
    try:
        state = a.work / "nhl.sqlite"
        v11_state.materialize(store, a.parent, state)
        parent = v11_state.load(store, a.parent)
        last = max(g[0] for g in parent["tables"]["games"])
        start = (dt.date.fromisoformat(last) + dt.timedelta(days=1)).isoformat()
        cutoff = (dt.date.fromisoformat(through) + dt.timedelta(days=1)).isoformat()
        native = {}
        if a.native:
            for line in a.native.read_text(encoding="utf-8").splitlines():
                if line.strip():
                    d, digest, path = line.split()
                    native[d] = (digest, Path(path))
        dates = [d for d in sorted(rows) if start <= d <= through]
        if [d for d in dates if d not in complete]:
            raise SystemExit("a date to import has a game that is not final")
        csv_rows, rdir = [], a.work / "receipts"
        rdir.mkdir()
        for d in dates:
            entry = {"date": d, "games": len(rows[d]), "retrieved": retrieval.get(d, [None] * 5)[4],
                     "official_response_sha256": retrieval.get(d, [None] * 4)[3]}
            if d in native:
                digest, path = native[d]
                raw = path.read_bytes()
                if sha(raw) != digest:
                    raise SystemExit(f"{path}: hash mismatch")
                ng = native_games(raw, d)
                key = lambda g: (g["away"], g["home"], g["ag"], g["hg"], g["period"])
                if {k: key(g) for k, g in ng.items()} == {k: key(g) for k, g in rows[d].items()} \
                        and all(g["state"] in FINAL for g in ng.values()):
                    (a.work / f"native_{d}.json").write_bytes(raw)
                    r = v11(a, a.v11, "sync_state.py", "--db", str(state), "import-native", "--date", d, "--cutoff",
                            cutoff, "--json", str(a.work / f"native_{d}.json"), "--receipts", str(rdir))
                    entry.update(mode="NATIVE_JSON", raw_sha256=digest,
                                 raw_equals_tonight_fetch=digest == entry["official_response_sha256"], v11=r)
                    receipt["dates"].append(entry)
                    continue
                entry["native_rejected"] = "raw file not all final or differs from official rows"
            for gid, g in sorted(rows[d].items()):
                csv_rows.append([d, g["away"], g["home"], g["ag"], g["hg"], g["period"],
                                 f"https://api-web.nhle.com/v1/score/{d} (gameId {gid}; retrieved {entry['retrieved']}; "
                                 f"response sha256 {entry['official_response_sha256']})"])
            entry["mode"] = "OFFICIAL_ROWS_CSV"
            receipt["dates"].append(entry)
        if csv_rows:
            f = a.work / "official_finals.csv"
            with f.open("w", newline="", encoding="utf-8") as fh:
                w = csv.writer(fh)
                w.writerow(["date", "away", "home", "away_goals", "home_goals", "outcome", "source"])
                w.writerows(csv_rows)
            receipt["csv"] = {"rows": len(csv_rows), "sha256": sha(f.read_bytes()),
                              "v11": v11(a, a.v11, "sync_state.py", "--db", str(state), "import-csv", "--cutoff", cutoff,
                                         "--results", str(f))}
        receipt["settle"] = v11(a, a.v11, "sync_state.py", "--db", str(state), "settle", "--cutoff", cutoff)
        receipt["gs_settle"] = v11(a, a.v11, "sync_gs.py", "--db", str(state), "settle", "--cutoff", cutoff)
        # Every state game must equal the official rows on its date (score and decision period).
        import sqlite3
        con = sqlite3.connect(state)
        bad, covered = [], 0
        for d_, away, home, ag, hg, outcome, oid in con.execute(
                "SELECT date,away,home,ag,hg,outcome,official_id FROM games"):
            match = [(k, g) for k, g in rows.get(d_, {}).items() if g["away"] == away and g["home"] == home]
            if len(match) != 1 or (match[0][1]["ag"], match[0][1]["hg"], match[0][1]["period"]) != (ag, hg, outcome) \
                    or (oid and oid != match[0][0]):
                bad.append([d_, away, home, ag, hg, outcome, oid])
            covered += 1
        counts = {t: con.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
                  for t in ("games", "snapshots", "settlements", "legacy_paper", "gs_snapshots", "gs_grades")}
        counts["games_with_official_id"] = con.execute("SELECT COUNT(*) FROM games WHERE official_id IS NOT NULL").fetchone()[0]
        con.close()
        expected = sum(len(rows[d]) for d in rows if d <= through)
        receipt["check"] = {"state_games": covered, "official_games_through": expected, "mismatches": bad, **counts}
        if bad or covered != expected:
            raise SystemExit(f"state does not equal the official rows: {len(bad)} mismatches, {covered} vs {expected}")
        receipt["child_state"] = v11_state.register(store, state, ACTOR, a.parent)
        receipt["finished_utc"] = dt.datetime.now(dt.timezone.utc).isoformat()
        raw = json.dumps(receipt, indent=2, sort_keys=True).encode()
        (a.work / "STATE_CONTINUE_RECEIPT.json").write_bytes(raw)
        store.register_source(a.rows.read_bytes(), a.rows.name, "PUBLIC_MARKET",
                              "NHL official /v1/score finals (regular season), browser fetch", ACTOR)
        store.register_source(a.receipts.read_bytes(), a.receipts.name, "PUBLIC_MARKET",
                              "NHL official /v1/score per-date retrieval receipts", ACTOR)
        store.register_source(raw, "STATE_CONTINUE_RECEIPT.json", "MODEL_INTERNAL",
                              f"NHL V11 state continuation {a.parent[:12]} -> {receipt['child_state']['sha256'][:12]}", ACTOR)
        print(raw.decode())
    finally:
        store.con.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
