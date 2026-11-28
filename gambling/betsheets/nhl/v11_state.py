"""Immutable NHL chronology/paper checkpoint in existing md_source_files.

A checkpoint is a compatibility snapshot, not a new game registry. Its digest
is explicit; a derived local SQLite is disposable. Never ingest account DBs.
"""
from __future__ import annotations

import argparse
import json
import sqlite3
from contextlib import closing
from pathlib import Path

from .v11_bridge import sha

# Ordered columns match V11's frozen state.py and gs_state.py schema.
TABLES = {
    "games": ("date away home ag hg outcome source official_id raw_sha evidence", 3),
    "imports": ("sha kind source imported_utc", 2),
    "snapshots": ("date sha source evidence observed_utc forecast_json", 1),
    "legacy_paper": ("key row_json", 1),
    "settlements": ("key date snapshot_sha row_json", 1),
    "gs_snapshots": ("date sha spec_json rows_json source evidence observed_utc", 1),
    "gs_grades": ("key date snapshot_sha grade_json paper_json", 1),
}
BASE = set(TABLES) - {"gs_snapshots", "gs_grades"}
SCHEMA = """
CREATE TABLE games(date TEXT,away TEXT,home TEXT,ag INTEGER,hg INTEGER,outcome TEXT,source TEXT,official_id TEXT UNIQUE,raw_sha TEXT,evidence TEXT,PRIMARY KEY(date,away,home));
CREATE TABLE imports(sha TEXT,kind TEXT,source TEXT,imported_utc TEXT,PRIMARY KEY(sha,kind));
CREATE TABLE snapshots(date TEXT PRIMARY KEY,sha TEXT NOT NULL,source TEXT NOT NULL,evidence TEXT NOT NULL,observed_utc TEXT,forecast_json TEXT NOT NULL);
CREATE TABLE legacy_paper(key TEXT PRIMARY KEY,row_json TEXT NOT NULL);
CREATE TABLE settlements(key TEXT PRIMARY KEY,date TEXT NOT NULL,snapshot_sha TEXT NOT NULL,row_json TEXT NOT NULL);
"""
GS_SCHEMA = """
CREATE TABLE gs_snapshots(date TEXT PRIMARY KEY,sha TEXT NOT NULL,spec_json TEXT NOT NULL,rows_json TEXT NOT NULL,source TEXT NOT NULL,evidence TEXT NOT NULL,observed_utc TEXT);
CREATE TABLE gs_grades(key TEXT PRIMARY KEY,date TEXT NOT NULL,snapshot_sha TEXT NOT NULL,grade_json TEXT NOT NULL,paper_json TEXT);
"""
PAPER_FIELDS = set("Away goals|Date|Evidence Class|Flat Net Units|Flat Stake Units|Game|Graded|Home goals|Line|Market|Model|Model EV at quote|MomentumNHL EV|Odds|Original Tier|Selection|Snapshot / source|Timing Warning".split("|"))


def encode(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def validate_paper(raw):
    row = json.loads(raw)
    if not isinstance(row, dict) or set(row) != PAPER_FIELDS:
        raise ValueError("unexpected paper fields; no account rows allowed")
    if float(row["Flat Stake Units"]) != 1:
        raise ValueError("paper stake must be one hypothetical unit")


def validate_forecasts(raw):
    rows = json.loads(raw)
    if not isinstance(rows, list):
        raise ValueError("invalid research forecasts")
    for row in rows:
        if not isinstance(row, dict) or float(row["authorized_stake_usd"]) != 0:
            raise ValueError("only zero-authorized research forecasts allowed")
        if any(k.lower() in {"ticket", "wager_id", "transaction_id", "account_id",
                             "balance", "stake_usd", "payout"} for k in row):
            raise ValueError("account field in research forecast")


def validate(obj):
    if set(obj) != {"format", "parent_sha256", "tables"} or obj["format"] != "nhl-v11-state/1":
        raise ValueError("invalid state checkpoint")
    tables = obj["tables"]
    if not BASE <= set(tables) <= set(TABLES) or (("gs_snapshots" in tables) != ("gs_grades" in tables)):
        raise ValueError("unexpected state tables")
    for name, rows in tables.items():
        cols, n = TABLES[name]
        keys = set()
        for row in rows:
            if len(row) != len(cols.split()) or not all(v is None or type(v) in (str, int) for v in row):
                raise ValueError("unexpected state row")
            key = tuple(row[:n])
            if any(v is None for v in key) or key in keys:
                raise ValueError("missing or duplicate state key")
            keys.add(key)
            if name in ("legacy_paper", "settlements"):
                validate_paper(row[-1])
            elif name == "snapshots":
                validate_forecasts(row[-1])
            elif name == "gs_snapshots":
                validate_forecasts(row[3])
            elif name == "gs_grades" and row[-1] is not None:
                validate_paper(row[-1])
    return obj


def load(store, digest):
    raw = store.read_source(digest)
    if sha(raw) != digest:
        raise ValueError("state checkpoint checksum mismatch")
    obj = validate(json.loads(raw))
    if encode(obj) != raw:
        raise ValueError("state checkpoint is not canonical")
    return obj


def extract(path, parent=None):
    path = Path(path).resolve()
    if not path.is_file():
        raise FileNotFoundError(path)
    with closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)) as con:
        con.execute("BEGIN")
        if con.execute("PRAGMA quick_check").fetchone()[0] != "ok":
            raise ValueError("state integrity check failed")
        names = {r[0] for r in con.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        if not BASE <= names <= set(TABLES):
            raise ValueError("not a research-only V11 state database")
        tables = {}
        for name, (cols, n) in TABLES.items():
            if name not in names:
                continue
            fields = cols.split()
            actual = [r[1] for r in con.execute(f"PRAGMA table_info({name})")]
            if actual != fields:
                raise ValueError(f"unexpected schema: {name}")
            tables[name] = [list(r) for r in con.execute(
                f"SELECT {','.join(fields)} FROM {name} ORDER BY {','.join(fields[:n])}")]
    return validate({"format": "nhl-v11-state/1", "parent_sha256": parent, "tables": tables})


def reconcile(old, new):
    counts = {}
    for name, rows in new["tables"].items():
        n = TABLES[name][1]
        prior = {tuple(r[:n]): r for r in old.get("tables", {}).get(name, [])}
        current = {tuple(r[:n]): r for r in rows}
        if set(prior) - set(current):
            raise ValueError(f"state history removed: {name}")
        upgrades = 0
        for key, before in prior.items():
            after = current[key]
            if before == after:
                continue
            # Match immutable final scores/outcome; permit only the existing
            # V11 official-ID addition or verified native evidence upgrade.
            if (name != "games" or before[:6] != after[:6] or not after[7]
                    or (before[7] and before[7] != after[7])
                    or (before[7] and (before[9] == "NHL_NATIVE_HTTP_CAPTURE"
                                      or after[9] != "NHL_NATIVE_HTTP_CAPTURE"))):
                raise ValueError(f"conflicting historical state: {name}")
            upgrades += 1
        counts[name] = {"new": len(current) - len(prior), "matched": len(prior)-upgrades,
                        "evidence_upgrades": upgrades}
    if set(old.get("tables", {})) - set(new["tables"]):
        raise ValueError("state tables removed")
    return counts


def register(store, path, actor, parent=None):
    if not actor.strip():
        raise ValueError("actor required")
    obj = extract(path, parent)
    with store.tx():
        old = load(store, parent) if parent else {}
        counts = reconcile(old, obj)
        raw = encode(obj)
        digest = sha(raw)
        # A repeat with identical tables and same parent has the same digest.
        prior = store.fetchone("SELECT sha256 FROM md_source_files WHERE sha256 = ?", (digest,))
        got = store.register_source(raw, "nhl-v11-state.json", "MODEL_INTERNAL",
                                    "V11 research-only state checkpoint", actor)
        if got != digest or store.read_source(got) != raw:
            raise ValueError("state readback mismatch")
        if prior:
            # Duplicate checkpoint: no new rows have been enrolled.
            counts = {name: {"new": 0, "matched": len(rows), "evidence_upgrades": 0}
                      for name, rows in obj["tables"].items()}
    return {"sha256": digest, "parent_sha256": parent, "tables": counts,
            "files_found": 1, "new": 0 if prior else 1, "duplicates": 1 if prior else 0,
            "conflicts": [], "missing": [], "checksum_verified": True, "model_promotion": False}


def materialize(store, digest, path):
    obj = load(store, digest)
    path = Path(path)
    if path.exists():
        raise FileExistsError(path)
    try:
        with closing(sqlite3.connect(path)) as con:
            con.executescript(SCHEMA)
            if "gs_snapshots" in obj["tables"]:
                con.executescript(GS_SCHEMA)
            with con:
                for name, rows in obj["tables"].items():
                    marks = ",".join("?" for _ in TABLES[name][0].split())
                    con.executemany(f"INSERT INTO {name} VALUES ({marks})", rows)
            if con.execute("PRAGMA integrity_check").fetchone()[0] != "ok":
                raise ValueError("derived state integrity check failed")
        if extract(path, obj["parent_sha256"]) != obj:
            raise ValueError("derived state roundtrip mismatch")
    except BaseException:
        path.unlink(missing_ok=True)
        raise
    return path


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--modeldata-db", required=True, type=Path)
    p.add_argument("--state-db", required=True, type=Path)
    p.add_argument("--actor", required=True)
    p.add_argument("--parent-sha256")
    a = p.parse_args()
    if not a.modeldata_db.is_file():
        raise FileNotFoundError("existing migrated modeldata DB required")
    from gambling.modeldata import open_store
    s = open_store(a.modeldata_db, migrate=False)
    try:
        print(json.dumps(register(s, a.state_db, a.actor, a.parent_sha256), indent=2))
    finally:
        s.con.close()


if __name__ == "__main__":
    main()
