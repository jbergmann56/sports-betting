"""Outbox snapshots withhold account-bearing pins for every sport, not only NFL (2026-12-21 regression).

The first real snapshot (outbox 20261221T184117314540Z) carried NBA daily-run context files - account tickets,
look-back cash, the accounts block - because the account check only looked at NFL pins. These tests pin the fix:
every non-golden LIVE/RESEARCH pin of any sport is checked, account-bearing ones are removed from the COPY (the
source database is unchanged), model files stay, and a snapshot with account data left is never published.
"""
from __future__ import annotations

import hashlib
import json
import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path

from gambling.modeldata.store import open_store
from gambling.sync import exchange as ex

NBA_RUN = "NBA_LIVE_20261221T130322Z_2026-12-21"
FILES = {   # stage path -> (bytes, expected to be withheld?)
    "forecasts.csv": (b"Game,Market,Side,Model_P,Full_Kelly,Sizing_Status\nA @ B,ML,A,0.55,0.02,LEGACY_NOT_PORTFOLIO_CERTIFIED\n", False),
    "fullmarket_unavailable.csv": (b"Game,Actual Attributable P&L ($),Adjusted Kelly Status\nA @ B,UNAVAILABLE,SHADOW_ONLY: not certified\n", False),
    "fullmarket.csv": (b"Game,Actual Attributable P&L ($),Actual Wager Count\nA @ B,12.50,3\n", True),
    "betsheet_v1.csv": (b"quote_id,ev,cash_pnl,cash_stake\nBOVADA:1,0.02,-110.00,110.00\n", True),
    "inputs/context/accounts_tickets.csv": (b"placed_utc,risk\n2026-12-20T01:00:00Z,25\n", True),
    "inputs/context/lookback.json": (b'{"cash_retro_pnl": 41.5}', True),
    "inputs/context/registry_roles.json": (b'{"NBA_R4_V27_20261030": {"applied": []}}', False),
    "manifest.json": (b'{"run_id": "x", "run_dir": "C:\\\\Github\\\\Sports-Betting\\\\data\\\\daily\\\\x"}', True),
    "betsheet.xlsx": (b"PK\x03\x04 not a real workbook", True),
    "model.joblib": (bytes(range(256)), False),
}


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


class AllSportAccountPins(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        root = Path(cls.tmp.name)
        cls.db = root / "gambling.sqlite"
        s = open_store(cls.db)
        try:
            s.register_run(NBA_RUN, "LIVE", [], {}, [], sport="NBA")
            for path, (data, _) in FILES.items():
                d = s.register_source(data, path, "MODEL_INTERNAL", f"test {path}", "test")
                s.pin_input(NBA_RUN, path, "INPUT", d)
            s.register_run("NHL_V11_RESEARCH", "RESEARCH", [], {}, [], sport="NHL")
            d = s.register_source(b"ticket_id,cash_pnl\n", "ledgers/actual.csv", "MODEL_INTERNAL", "headers only", "t")
            s.pin_input("NHL_V11_RESEARCH", "ledgers/actual.csv", "INPUT", d)
            s.register_run("NBA_GOLDEN_TEST", "GOLDEN_FIXTURE", [], {}, [], sport="NBA")
            d = s.register_source(b"x,cash_pnl\n1,5\n", "fixture.csv", "MODEL_INTERNAL", "repo fixture", "t")
            s.pin_input("NBA_GOLDEN_TEST", "fixture.csv", "EXPECTED_OUTPUT", d)
        finally:
            s.con.close()
        cls.before = sha(cls.db.read_bytes())
        cls.result = ex.push(root / "exchange", cls.db)
        cls.snap = Path(cls.result["path"])

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def pins(self, run):
        with closing(sqlite3.connect(self.snap.joinpath("gambling.sqlite").resolve().as_uri() + "?mode=ro", uri=True)) as c:
            return {p for (p,) in c.execute("SELECT stage_path FROM md_run_inputs WHERE run_id=?", (run,))}

    def test_account_bearing_nba_pins_are_withheld_and_model_files_kept(self):
        kept = self.pins(NBA_RUN)
        self.assertEqual(kept, {p for p, (_, w) in FILES.items() if not w})
        redacted = {r["stage_path"] for r in self.result["redacted_account_pins"] if r["run_id"] == NBA_RUN}
        self.assertEqual(redacted, {p for p, (_, w) in FILES.items() if w})

    def test_withheld_bytes_are_physically_gone_from_the_copy(self):
        blob = self.snap.joinpath("gambling.sqlite").read_bytes()
        for path, (data, withheld) in FILES.items():
            if withheld:
                self.assertNotIn(data, blob, path)
        with closing(sqlite3.connect(str(self.snap / "gambling.sqlite"))) as c:
            have = {r[0] for r in c.execute("SELECT sha256 FROM md_source_files")}
        self.assertFalse({sha(d) for d, w in FILES.values() if w} & have)

    def test_headers_only_research_ledger_and_golden_fixture_are_left(self):
        self.assertEqual(self.pins("NHL_V11_RESEARCH"), {"ledgers/actual.csv"})
        self.assertEqual(self.pins("NBA_GOLDEN_TEST"), {"fixture.csv"})

    def test_source_database_unchanged_and_snapshot_verifies(self):
        self.assertEqual(sha(self.db.read_bytes()), self.before)
        v = ex.verify_outbox(self.snap)
        self.assertTrue(v["ok"], v["problems"])
        m = json.loads((self.snap / "OUTBOX_MANIFEST.json").read_text(encoding="utf-8"))
        self.assertFalse(m["contains_account_data"])
        self.assertFalse(any("account" in w for w in m["scan_warnings"]))

    def test_findings_function(self):
        self.assertEqual(ex.pin_account_findings("forecasts.csv", FILES["forecasts.csv"][0]), [])
        self.assertTrue(ex.pin_account_findings("fullmarket.csv", FILES["fullmarket.csv"][0]))
        self.assertTrue(ex.pin_account_findings("inputs/context/lookback_tickets.csv", b"anything\n"))


class LeftoverAccountDataIsNotPublished(unittest.TestCase):
    def test_scan_finding_account_data_stops_the_push(self):
        with tempfile.TemporaryDirectory() as t:
            db = Path(t) / "gambling.sqlite"
            open_store(db).con.close()
            orig = ex.scan_database
            ex.scan_database = lambda con: ["md_x.y: 3 JSON values with account data"]
            try:
                with self.assertRaises(ex.ExchangeError):
                    ex.push(Path(t) / "exchange", db)
            finally:
                ex.scan_database = orig
            self.assertFalse(list((Path(t) / "exchange" / "outbox").glob("*")) if (Path(t) / "exchange" / "outbox").exists() else [])


if __name__ == "__main__":
    unittest.main()
