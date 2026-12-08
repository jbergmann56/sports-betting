"""Export a reconciled, market-only NCAABB cash manifest from a Bovada accounts DB.

The source contains actual wagers. Outputs are private data and must not be committed.
Model/segment cohorts are deliberately empty unless wager-level prebet evidence is
independently certified for the entire selected population.
"""

import argparse
import csv
import hashlib
import json
import sqlite3
from collections import defaultdict
from pathlib import Path


LEDGER_COLUMNS = ("wager_id", "sport", "status", "market", "net_pnl_cents", "stake_cents", "settled_date_chicago")
COHORT_COLUMNS = ("sport", "market", "match_basis", "direction", "model_or_role", "tier", "bets", "pnl_cents", "risk_cents")
EXACT_COLUMNS = ("model_version", "market", "segment", "bets", "pnl_cents", "risk_cents")


def export(source: Path, output: Path):
    source = source.resolve()
    output = output.resolve()
    if not source.is_file():
        raise ValueError(f"Missing source database: {source}")
    if output.exists() and any(output.iterdir()):
        raise ValueError("Output directory must be empty to avoid mixing ledger versions")
    db = sqlite3.connect(source.as_uri() + "?mode=ro", uri=True)
    try:
        db.row_factory = sqlite3.Row
        metadata = {r[0]: json.loads(r[1]) for r in db.execute("SELECT key,json_value FROM metadata")}
        observed = metadata.get("updated_as_of_utc_2026_12_01")
        if not isinstance(observed, str) or not observed.startswith("2026-12-02T"):
            raise ValueError("Expected December 1 refreshed accounts snapshot provenance")
        records = [dict(r) for r in db.execute(
            "SELECT wager_id,sport,status,market,net_pnl_cents,stake_cents,settled_date_chicago "
            "FROM sportsbook_wagers WHERE sport='NCAABB' ORDER BY wager_id"
        )]
        if len(records) != len({r["wager_id"] for r in records}):
            raise ValueError("Duplicate NCAABB wager IDs")
        if any(r["status"] not in ("Settled", "Void") for r in records):
            raise ValueError("Unexpected NCAABB wager state")
        settled = [r for r in records if r["status"] == "Settled"]
        if not settled or any(not r["settled_date_chicago"] for r in settled):
            raise ValueError("Missing NCAABB settlements or dates")
        as_of_date = max(r["settled_date_chicago"] for r in settled)
        if as_of_date != "2026-12-01":
            raise ValueError("This exporter expects settlements through December 1")
        by_market = defaultdict(list)
        for row in settled:
            by_market[row["market"]].append(row)
        summary = {r["market"]: dict(r) for r in db.execute(
            "SELECT market,bets,stake_cents,pnl_cents FROM pnl_by_sport_market WHERE sport='NCAABB'"
        )}
        if set(summary) != {r["market"] for r in records}:
            raise ValueError("Market summary coverage mismatch")
        for market, control in summary.items():
            # The database's market controls count void tickets and their returned
            # stake; the cash manifest intentionally includes settled bets only.
            group = [r for r in records if r["market"] == market]
            actual = (len(group), sum(r["stake_cents"] for r in group), sum(r["net_pnl_cents"] for r in group))
            expected = (control["bets"], control["stake_cents"], control["pnl_cents"])
            if actual != expected:
                raise ValueError(f"{market}: accounts summary mismatch")
        sport_control = db.execute(
            "SELECT bets,stake_cents,pnl_cents FROM pnl_by_sport WHERE sport='NCAABB'"
        ).fetchone()
        if sport_control is None or tuple(sport_control) != (
            len(records), sum(r["stake_cents"] for r in records), sum(r["net_pnl_cents"] for r in records)
        ):
            raise ValueError("NCAABB sport summary mismatch")
    finally:
        db.close()

    output.mkdir(parents=True, exist_ok=True)
    def write(name, columns, rows):
        path = output / name
        with path.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=columns)
            writer.writeheader()
            writer.writerows(rows)
        return {"path": name, "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}

    sources = {"ledger": write("ledger.csv", LEDGER_COLUMNS, settled)}
    cohorts = [{"sport": "NCAABB", "market": market.lower(), "match_basis": "parent",
                "direction": "", "model_or_role": "", "tier": "", "bets": len(rows),
                "pnl_cents": sum(r["net_pnl_cents"] for r in rows),
                "risk_cents": sum(r["stake_cents"] for r in rows)}
               for market, rows in sorted(by_market.items())]
    sources["cohorts"] = write("cohorts.csv", COHORT_COLUMNS, cohorts)
    sources["exact_segments"] = write("exact_segments.csv", EXACT_COLUMNS, [])
    manifest = {"schema_version": 1, "sport": "NCAABB", "as_of_date": as_of_date,
                "source_observed_utc": observed, "attribution_scope": "market_only",
                "covered_markets": [r["market"] for r in cohorts],
                "settled_totals": {"bets": len(settled),
                                   "pnl_cents": sum(r["net_pnl_cents"] for r in settled),
                                   "risk_cents": sum(r["stake_cents"] for r in settled)},
                "excluded_void_bets": len(records) - len(settled), "sources": sources}
    (output / "cash_manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return manifest


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    print(json.dumps(export(args.source, args.output), indent=2))

