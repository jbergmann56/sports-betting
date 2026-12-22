"""Private, versioned NCAABB history. The accounts and scoring stores are read only."""

import hashlib
import json
import sqlite3
from contextlib import closing
from datetime import UTC, datetime
from pathlib import Path

from .ncaabb_attribution import check, digest, read, require_current, run

VERSION = "ncaabb-original-v1"
DDL = (
    """CREATE TABLE IF NOT EXISTS history_runs(
        id INTEGER PRIMARY KEY, created_utc TEXT NOT NULL, dq_run INTEGER NOT NULL,
        fingerprint TEXT NOT NULL, cutoff TEXT NOT NULL, four_start TEXT NOT NULL,
        four_stop TEXT NOT NULL, year_complete INTEGER NOT NULL, source_manifest TEXT NOT NULL)""",
    """CREATE TABLE IF NOT EXISTS ticket_history(
        run_id INTEGER NOT NULL REFERENCES history_runs(id), bovada_reference TEXT NOT NULL,
        decision TEXT NOT NULL, ticket_status TEXT NOT NULL, model_version TEXT, market TEXT,
        segment TEXT, net_pnl_cents INTEGER, settled_utc TEXT, evidence_json TEXT NOT NULL,
        PRIMARY KEY(run_id, bovada_reference))""",
    """CREATE VIEW IF NOT EXISTS latest_ncaabb_attribution AS
        SELECT * FROM ticket_history WHERE run_id=(SELECT MAX(id) FROM history_runs)""",
)


def refresh(config):
    """Reconcile from a passed account snapshot, then publish one atomic private history run."""
    config = Path(config)
    cfg = json.loads(config.read_text(encoding="utf-8-sig"))
    accounts, model, store = [
        Path(cfg[k]).resolve() for k in ("accounts", "model", "store")
    ]
    check(
        store not in {accounts, model} and store.name == "ncaabb_history.sqlite",
        "Unsafe destination",
    )
    snapshots = {
        name: digest(path) for name, path in (("model", model), ("accounts", accounts))
    }
    rid, rows, span = run(accounts, model, cfg)
    first, stop, _year, end, complete = span
    encoded = [json.dumps(r, sort_keys=True, allow_nan=False) for r in rows]
    source = json.dumps(
        {
            "version": VERSION,
            "dq": rid,
            "span": list(map(str, span)),
            "evidence": {k: v["sha256"] for k, v in cfg["evidence"].items()},
        },
        sort_keys=True,
    )
    fingerprint = hashlib.sha256(json.dumps([source, encoded]).encode()).hexdigest()
    source = json.dumps(
        dict(json.loads(source), database_sha256=snapshots), sort_keys=True
    )
    with closing(sqlite3.connect(store, timeout=30)) as db, db:
        db.execute("PRAGMA foreign_keys=ON")
        db.execute("BEGIN IMMEDIATE")
        for stmt in DDL:
            db.execute(stmt)
        with closing(read(accounts)) as acct:
            check(require_current(acct) == rid, "Account snapshot changed")
        latest = db.execute(
            "SELECT id, fingerprint FROM history_runs ORDER BY id DESC LIMIT 1"
        ).fetchone()
        if not latest or latest[1] != fingerprint:
            run_id = db.execute(
                "INSERT INTO history_runs VALUES(NULL,?,?,?,?,?,?,?,?)",
                (
                    datetime.now(UTC).isoformat(),
                    rid,
                    fingerprint,
                    end.isoformat(),
                    str(first),
                    str(stop),
                    int(complete),
                    source,
                ),
            ).lastrowid
            db.executemany(
                "INSERT INTO ticket_history VALUES(?,?,?,?,?,?,?,?,?,?)",
                [
                    (
                        run_id,
                        r["ref"],
                        r["decision"],
                        r["state"],
                        r["version"],
                        r["market"],
                        r["segment"],
                        r["net"],
                        r["settled"],
                        s,
                    )
                    for r, s in zip(rows, encoded, strict=True)
                ],
            )
        else:
            run_id = latest[0]
        saved = db.execute(
            "SELECT evidence_json FROM latest_ncaabb_attribution ORDER BY bovada_reference"
        ).fetchall()
        check(
            [json.loads(x[0]) for x in saved] == sorted(rows, key=lambda x: x["ref"]),
            "Saved attribution mismatch",
        )
    return {
        "run_id": run_id,
        "dq": rid,
        "fingerprint": fingerprint,
        "rows": rows,
        "span": span,
    }


def apply(payload, history):
    from gambling.betsheets.ncaabb.running_cash import RECORD_KEYS, apply_history

    first, stop, year, end, complete = history["span"]
    records = [
        {k: r[k] for k in RECORD_KEYS}
        for r in history["rows"]
        if r["state"] == "SETTLED" and r["segment"]
    ]
    apply_history(
        payload, records, first, stop, year, end, complete, four_complete=True
    )
    payload["cashAsOf"] = end.astimezone(year.tzinfo).date().isoformat()
    payload["cashAttribution"] = "Verified original V4 release, market and segment only"
    provenance = payload.setdefault("provenance", [])
    provenance[:] = [
        row
        for row in provenance
        if row[0] not in ("Cash", "Attribution fingerprint", "Verified windows")
    ]
    provenance.extend(
        [
            ["Cash", payload["cashAttribution"]],
            ["Attribution fingerprint", history["fingerprint"]],
            [
                "Verified windows",
                f"4W from {first} to {stop} exclusive CT. Tracked YTD from {year.date()} CT. "
                f"Tracked period complete = {complete}. Cutoff {end.isoformat()}",
            ],
        ]
    )
    return payload


def configured(accounts_db, scoring_db=None):
    """Only refresh an explicitly configured local deployment for this account file."""
    config = Path(accounts_db).parent / "ncaabb.json"
    if not config.is_file():
        return None
    cfg = json.loads(config.read_text(encoding="utf-8-sig"))
    check(
        Path(cfg["accounts"]).resolve() == Path(accounts_db).resolve(),
        "Wrong account source",
    )
    if scoring_db is not None:
        check(
            Path(cfg["model"]).resolve() == Path(scoring_db).resolve(),
            "Wrong scoring source",
        )
    return refresh(config)
