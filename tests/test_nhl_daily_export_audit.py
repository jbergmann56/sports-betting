"""Offline tests for the external NHL daily export boundary audit."""

import csv
import importlib.util
import sqlite3
import tempfile
import unittest
from pathlib import Path


SOURCE = (Path(__file__).resolve().parents[1] /
          "docs/research/reproduction/nhl-2026-12-04/daily_export_audit.py")
spec = importlib.util.spec_from_file_location("nhl_daily_export_audit", SOURCE)
audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)


FIELDS = [
    "market", "model", "role", "scoring_status", "authorized_stake_usd",
    "adjusted_kelly", "quote_status",
]


class TestNHLDailyExportAudit(unittest.TestCase):
    def write_csv(self, path: Path, stake: str = "0.0") -> None:
        with path.open("w", newline="", encoding="utf-8") as stream:
            writer = csv.DictWriter(stream, fieldnames=FIELDS)
            writer.writeheader()
            writer.writerow({
                "market": "ML", "model": "Day-0 Champion", "role": "CHAMPION",
                "scoring_status": "FROZEN_CHAMPION_PROVISIONAL",
                "authorized_stake_usd": stake, "adjusted_kelly": "",
                "quote_status": "SAVED_INPUT_UNVERIFIED",
            })

    def test_csv_keeps_zero_stake_and_no_adjusted_kelly(self):
        with tempfile.TemporaryDirectory() as raw:
            path = Path(raw) / "provisional.csv"
            self.write_csv(path)
            result = audit.audit_csv(path)
            self.assertEqual(result["rows"], 1)
            self.assertEqual(result["nonzero_authorized_stake_rows"], 0)
            self.assertEqual(result["adjusted_kelly_populated"], 0)
            self.assertFalse(result["production_authority_changed"])

    def test_nonzero_stake_is_explicit_violation(self):
        with tempfile.TemporaryDirectory() as raw:
            path = Path(raw) / "bad.csv"
            self.write_csv(path, "1.0")
            result = audit.audit_csv(path)
            self.assertEqual(result["nonzero_authorized_stake_rows"], 1)
            self.assertTrue(result["production_authority_changed"])

    def test_sqlite_snapshot_is_read_only_and_explicit(self):
        with tempfile.TemporaryDirectory() as raw:
            path = Path(raw) / "nhl.sqlite"
            connection = sqlite3.connect(path)
            connection.execute("CREATE TABLE snapshots (date TEXT, sha TEXT, forecast_json TEXT)")
            connection.execute(
                "INSERT INTO snapshots VALUES (?,?,?)",
                ("2026-12-04", "snapshot-hash", '[{"market":"OU","model":"Day-0 Champion",'
                 '"role":"CHAMPION","scoring_status":"FROZEN_CHAMPION_PROVISIONAL",'
                 '"authorized_stake_usd":"0","adjusted_kelly":"",'
                 '"quote_status":"BOVADA_WEB_NEXT_EVENTS_NOT_BOOK_NATIVE_TIMESTAMPED"}]'),
            )
            connection.commit()
            connection.close()
            result = audit.audit_snapshot(path)
            self.assertEqual(result["rows"], 1)
            self.assertEqual(result["snapshot_date"], "2026-12-04")
            self.assertFalse(result["production_authority_changed"])


if __name__ == "__main__":
    unittest.main()
