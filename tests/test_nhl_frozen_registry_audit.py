"""Offline tests for the read-only NHL registry boundary audit."""

import importlib.util
import sqlite3
import tempfile
import unittest
from pathlib import Path


SOURCE = (Path(__file__).resolve().parents[1] /
          "docs/research/reproduction/nhl-2026-12-04/frozen_registry_audit.py")
spec = importlib.util.spec_from_file_location("nhl_frozen_registry_audit", SOURCE)
audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)


class TestNHLFrozenRegistryAudit(unittest.TestCase):
    def test_role_boundary_and_authorization_are_explicit(self):
        with tempfile.TemporaryDirectory() as raw:
            database = Path(raw) / "history.sqlite"
            connection = sqlite3.connect(database)
            connection.execute(
                "CREATE TABLE model_scores (model_role TEXT, model_version TEXT, tier TEXT, "
                "action_status TEXT, production_authorized INTEGER, sport TEXT, quote_id TEXT)"
            )
            connection.executemany(
                "INSERT INTO model_scores VALUES (?,?,?,?,?,?,?)",
                [
                    ("CHAMPION", "NHL-DAY0", "Lean", "RESEARCH_POSITIVE_EV", 0, "NHL", "q1"),
                    ("CHALLENGER", "NHL-ML", "Pass / Not scored", "UNSCORED", 0, "NHL", None),
                    ("CHAMPION", "NBA", "A", "PASS", 1, "NBA", "q2"),
                ],
            )
            connection.commit()
            connection.close()
            result = audit.audit(database)
            self.assertEqual(result["totals"]["score_rows"], 2)
            self.assertEqual(result["totals"]["quote_linked_rows"], 1)
            self.assertEqual(result["totals"]["production_authorized_rows"], 0)
            self.assertEqual(result["replay_status"], "CURRENT_OPERATIONAL_BOUNDARY_VERIFIED; HISTORICAL_V0_1_REGISTRY_UNAVAILABLE")


if __name__ == "__main__":
    unittest.main()
