"""Offline tests for persisted NHL quote-provenance boundaries."""

import importlib.util
import sqlite3
import tempfile
import unittest
from pathlib import Path


SOURCE = (Path(__file__).resolve().parents[1] /
          "docs/research/reproduction/nhl-2026-12-04/"
          "sqlite_nhl_quote_provenance_audit.py")
spec = importlib.util.spec_from_file_location("nhl_sqlite_quote_provenance_audit", SOURCE)
audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)


class TestNHLSqliteQuoteProvenanceAudit(unittest.TestCase):
    def test_pinned_current_sqlite_boundary_is_not_historical_authority(self):
        artifact = (Path(__file__).resolve().parents[1] /
                    "docs/research/reproduction/nhl-2026-12-04/"
                    "sqlite_nhl_quote_provenance_audit_20261204.json")
        record = __import__("json").loads(artifact.read_text(encoding="utf-8"))
        self.assertEqual(record["offered_pregame_rows"], 354)
        self.assertEqual(record["market_counts"], {"Moneyline": 118, "Spread": 118, "Total": 118})
        self.assertFalse(record["explicit_bookmaker_column_present"])
        self.assertFalse(record["historical_target_seasons_present"])
        self.assertIn("HISTORICAL_TARGET_BLOCKED", record["status"])
        self.assertFalse(record["production_authority_changed"])

    def test_missing_url_raw_response_and_historical_scope_stay_blocked(self):
        with tempfile.TemporaryDirectory() as raw:
            database = Path(raw) / "history.sqlite"
            connection = sqlite3.connect(database)
            connection.execute("""create table market_quotes (
                quote_id text, event_id text, game_key text, quote_cohort_id text,
                quote_captured_utc text, market text, period text, side text,
                quote_status text, source_file text, source_sha256 text, sport text
            )""")
            connection.execute("insert into market_quotes values (?,?,?,?,?,?,?,?,?,?,?,?)",
                               ("q1", "e1", "NHL:BOVADA:e1", "c1", "2026-11-06T00:00:00Z",
                                "Moneyline", "Full game", "Home", "OFFERED_PREGAME", "board.csv", "h1", "NHL"))
            connection.commit(); connection.close()
            result = audit.audit(database)
            self.assertEqual(result["offered_pregame_rows"], 1)
            self.assertFalse(result["explicit_bookmaker_column_present"])
            self.assertIn("source_url", result["missing_required_provenance_schema_fields"])
            self.assertFalse(result["historical_target_seasons_present"])
            self.assertIn("HISTORICAL_TARGET_BLOCKED", result["status"])


if __name__ == "__main__":
    unittest.main()
