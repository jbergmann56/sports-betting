import csv
import json
import sqlite3
import tempfile
import unittest
from pathlib import Path

from refresh_cash import export


class RefreshCashTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.source = self.root / "accounts.sqlite"
        self.out = self.root / "private"
        db = sqlite3.connect(self.source)
        db.executescript("""
            CREATE TABLE metadata(key TEXT, json_value TEXT);
            CREATE TABLE sportsbook_wagers(wager_id TEXT,sport TEXT,status TEXT,market TEXT,
                net_pnl_cents INTEGER,stake_cents INTEGER,settled_date_chicago TEXT);
            CREATE TABLE pnl_by_sport_market(sport TEXT,market TEXT,bets INTEGER,
                stake_cents INTEGER,pnl_cents INTEGER);
            CREATE TABLE pnl_by_sport(sport TEXT,bets INTEGER,stake_cents INTEGER,pnl_cents INTEGER);
            INSERT INTO metadata VALUES('updated_as_of_utc_2026_12_01','"2026-12-02T02:03:58Z"');
            INSERT INTO sportsbook_wagers VALUES('w1','NCAABB','Settled','Spread',90,100,'2026-12-01');
            INSERT INTO sportsbook_wagers VALUES('w2','NCAABB','Void','Spread',0,40,'2026-12-01');
            INSERT INTO pnl_by_sport_market VALUES('NCAABB','Spread',2,140,90);
            INSERT INTO pnl_by_sport VALUES('NCAABB',2,140,90);
        """)
        db.close()

    def test_void_is_excluded_and_model_cohorts_are_empty(self):
        manifest = export(self.source, self.out)
        self.assertEqual(manifest["settled_totals"], {"bets": 1, "pnl_cents": 90, "risk_cents": 100})
        self.assertEqual(manifest["excluded_void_bets"], 1)
        self.assertEqual(manifest["attribution_scope"], "market_only")
        with (self.out / "ledger.csv").open(newline="") as file:
            self.assertEqual([r["wager_id"] for r in csv.DictReader(file)], ["w1"])
        with (self.out / "exact_segments.csv").open(newline="") as file:
            self.assertEqual(list(csv.DictReader(file)), [])
        self.assertEqual(json.loads((self.out / "cash_manifest.json").read_text()), manifest)

    def test_summary_disagreement_fails_before_writing(self):
        db = sqlite3.connect(self.source)
        db.execute("UPDATE pnl_by_sport_market SET stake_cents=139")
        db.commit()
        db.close()
        with self.assertRaisesRegex(ValueError, "accounts summary mismatch"):
            export(self.source, self.out)
        self.assertFalse(self.out.exists())

    def test_refuses_to_mix_with_existing_export(self):
        export(self.source, self.out)
        with self.assertRaisesRegex(ValueError, "must be empty"):
            export(self.source, self.out)


if __name__ == "__main__":
    unittest.main()

