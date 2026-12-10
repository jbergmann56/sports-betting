"""Synthetic schema-4 checks for the private NCAABB cash manifest exporter."""

import csv
import hashlib
import json
import shutil
import sqlite3
import tempfile
import unittest
from pathlib import Path

from gambling.betsheets.ncaabb.cash_reference import (
    _flag_is,
    _selection_matches_source,
    export,
)


class NcaabbCashReferenceTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.source = self.root / "accounts.sqlite"
        self.output = self.root / "private-export"
        self._create_source()

    def _create_source(self, *, schema_version=4):
        if self.source.exists():
            self.source.unlink()
        db = sqlite3.connect(self.source)
        db.executescript(
            """
            CREATE TABLE pnl_baseline_sportsbook_wagers(
                wager_id TEXT, source_transaction_id TEXT, bovada_reference TEXT,
                market TEXT, stake_cents INTEGER, net_pnl_cents INTEGER,
                settled_date_chicago TEXT, sport TEXT, status TEXT
            );
            CREATE TABLE tickets_after_baseline(
                bovada_reference TEXT, raw_transaction_ids TEXT, ticket_status TEXT,
                baseline_status TEXT, market TEXT, risk_cents INTEGER,
                net_pnl_cents INTEGER, settled_utc TEXT, sport TEXT
            );
            CREATE TABLE pnl_baseline_pnl_by_sport(
                sport TEXT, bets INTEGER, stake_cents INTEGER, itemized_pnl_cents INTEGER
            );
            CREATE TABLE pnl_baseline_pnl_by_sport_market(
                sport TEXT, market TEXT, bets INTEGER, stake_cents INTEGER,
                itemized_pnl_cents INTEGER
            );
            CREATE TABLE dq_runs(run_id INTEGER, status TEXT);
            CREATE TABLE latest_passed_run(run_id INTEGER);
            CREATE TABLE export_runs(
                stem TEXT, unique_ids INTEGER, finished_at_utc TEXT, status TEXT
            );
            INSERT INTO pnl_baseline_sportsbook_wagers VALUES
                ('base-1','tx-1','ref-base-1','Spread',1000,-100,'2026-11-30','NCAABB','Settled'),
                ('base-2','tx-2',NULL,'Moneyline',500,300,'2026-11-30','NCAABB','Settled');
            INSERT INTO tickets_after_baseline VALUES
                ('ref-later-1','["tx-3"]','SETTLED','NOT_IN_BASELINE','Spread',700,-200,'2026-12-02T00:00:00Z','NCAABB'),
                ('ref-later-2','["tx-4"]','SETTLED','BASELINE_OPEN','Moneyline',300,450,'2026-12-02T03:30:00Z','NCAABB'),
                ('ref-void','["tx-5"]','VOID','NOT_IN_BASELINE','Total',100,0,NULL,'NCAABB'),
                ('ref-open','["tx-6"]','OPEN','BASELINE_OPEN','Total',200,0,NULL,'NCAABB');
            INSERT INTO pnl_baseline_pnl_by_sport VALUES('NCAABB',2,1500,200);
            INSERT INTO pnl_baseline_pnl_by_sport_market VALUES
                ('NCAABB','Spread',1,1000,-100),
                ('NCAABB','Moneyline',1,500,300);
            INSERT INTO dq_runs VALUES(7,'PASSED');
            INSERT INTO latest_passed_run VALUES(7);
            INSERT INTO export_runs VALUES(
                'bovada_transactions_2026-11-24_to_2026-12-01',485,
                '2026-12-02T02:03:58Z','COMPLETE'
            );
            """
        )
        db.execute(f"PRAGMA user_version={int(schema_version)}")
        db.commit()
        db.close()

    def _backup_manifest(self):
        backup = self.root / "accounts-backup.sqlite"
        shutil.copyfile(self.source, backup)
        source_hash = hashlib.sha256(self.source.read_bytes()).hexdigest()
        backup_hash = hashlib.sha256(backup.read_bytes()).hexdigest()
        manifest = self.root / "backup-manifest.json"
        manifest.write_text(json.dumps({
            "databases": {
                "accounts": {
                    "source_sha256_before": source_hash,
                    "source_sha256_after": source_hash,
                    "source_unchanged": True,
                    "integrity_check": ["ok"],
                    "foreign_key_violations": 0,
                    "backup": backup.name,
                    "backup_sha256": backup_hash,
                }
            }
        }), encoding="utf-8")
        return manifest

    def _export(self, **kwargs):
        options = {
            "expected_sha256": hashlib.sha256(self.source.read_bytes()).hexdigest(),
            "backup_manifest": self._backup_manifest(),
            "expected_stem": "bovada_transactions_2026-11-24_to_2026-12-01",
        }
        options.update(kwargs)
        return export(
            self.source,
            self.output,
            **options,
        )

    def test_sqlite_flags_accept_numeric_text(self):
        self.assertTrue(_flag_is("1", 1))
        self.assertTrue(_flag_is(0, 0))
        self.assertFalse(_flag_is("0", 1))
        self.assertFalse(_flag_is(None, 0))

    def test_selection_reconciles_to_source_when_display_field_is_missing(self):
        row = {
            "source_row_json": json.dumps({
                "selected_side": "Home",
                "home_team": "Louisville (#11)",
                "away_team": "Morehead State",
            }),
            "quote_side": "Home",
            "cash_market": "Spread",
            "cash_selection": "Louisville -38.5",
            "scored_selection": "Louisville (#11) -38.5",
            "quoted_line": -38.5,
        }
        self.assertTrue(_selection_matches_source(row))
        row["quote_side"] = "Away"
        self.assertFalse(_selection_matches_source(row))

    def test_schema4_manifest_reconciles_settled_rows_and_exclusions(self):
        manifest = self._export()

        self.assertEqual(manifest["backup"]["status"], "VERIFIED")
        self.assertEqual(manifest["schema_version"], 1)
        self.assertEqual(manifest["as_of_date"], "2026-12-01")
        self.assertEqual(manifest["covered_markets"], ["moneyline", "spread"])
        self.assertEqual(
            set(manifest["sources"]), {"ledger", "cohorts", "exact_segments"}
        )
        self.assertEqual(manifest["settled_through_chicago"], "2026-12-01")
        self.assertEqual(manifest["identity_status"], "PARTIAL_REFERENCE_COVERAGE")
        self.assertEqual(manifest["baseline_without_bovada_reference"], 1)
        self.assertEqual(manifest["cohorts"], {
            "baseline_settled": 2,
            "later_baseline_open_settled": 1,
            "later_settled": 2,
        })
        self.assertEqual(manifest["excluded"], {"OPEN": 1, "VOID": 1})
        self.assertEqual(manifest["settled_totals"], {
            "bets": 4, "risk_cents": 2500, "pnl_cents": 450
        })
        self.assertEqual(manifest["markets"]["spread"], {
            "bets": 2, "risk_cents": 1700, "pnl_cents": -300
        })
        self.assertEqual(manifest["markets"]["moneyline"], {
            "bets": 2, "risk_cents": 800, "pnl_cents": 750
        })
        with (self.output / "ledger.csv").open(newline="", encoding="utf-8") as handle:
            self.assertEqual(len(list(csv.DictReader(handle))), 4)
        with (self.output / "exact_segments.csv").open(newline="", encoding="utf-8") as handle:
            self.assertEqual(list(csv.DictReader(handle)), [])

    def test_unknown_schema_fails_before_export(self):
        self._create_source(schema_version=5)
        with self.assertRaisesRegex(ValueError, "schema version 4"):
            self._export()
        self.assertFalse(self.output.exists())

    def test_overlapping_source_transaction_fails_before_export(self):
        db = sqlite3.connect(self.source)
        db.execute(
            "UPDATE tickets_after_baseline SET raw_transaction_ids=? WHERE bovada_reference=?",
            ('["tx-2"]', "ref-later-1"),
        )
        db.commit()
        db.close()
        with self.assertRaisesRegex(ValueError, "overlaps later ticket"):
            self._export()
        self.assertFalse(self.output.exists())

    def test_wrong_market_controls_fail_before_export(self):
        db = sqlite3.connect(self.source)
        db.execute("UPDATE pnl_baseline_pnl_by_sport_market SET itemized_pnl_cents=999")
        db.commit()
        db.close()
        with self.assertRaisesRegex(ValueError, "market control mismatch"):
            self._export()
        self.assertFalse(self.output.exists())

    def test_stale_export_stem_fails_before_export(self):
        with self.assertRaisesRegex(ValueError, "stale or unexpected"):
            self._export(expected_stem="old-export")
        self.assertFalse(self.output.exists())

    def test_bad_source_hash_fails_before_export(self):
        with self.assertRaisesRegex(ValueError, "checksum mismatch"):
            self._export(expected_sha256="0" * 64)
        self.assertFalse(self.output.exists())

    def test_non_integer_cents_fail_before_export(self):
        db = sqlite3.connect(self.source)
        db.execute("UPDATE pnl_baseline_sportsbook_wagers SET stake_cents=1000.5 WHERE wager_id='base-1'")
        db.commit()
        db.close()
        with self.assertRaisesRegex(ValueError, "Invalid integer cents: baseline stake"):
            self._export()
        self.assertFalse(self.output.exists())

    def test_duplicate_settled_reference_fails_before_export(self):
        db = sqlite3.connect(self.source)
        db.execute(
            "UPDATE tickets_after_baseline SET bovada_reference=? WHERE bovada_reference=?",
            ("ref-later-1", "ref-later-2"),
        )
        db.commit()
        db.close()
        with self.assertRaisesRegex(ValueError, "Duplicate or overlapping Bovada reference"):
            self._export()
        self.assertFalse(self.output.exists())


if __name__ == "__main__":
    unittest.main()
