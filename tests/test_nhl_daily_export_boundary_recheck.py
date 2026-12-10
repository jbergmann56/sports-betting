"""Regression checks for the pinned daily-export boundary recheck."""

import json
import unittest
from pathlib import Path


class TestNHLDailyExportBoundaryRecheck(unittest.TestCase):
    def test_both_exports_are_zero_stake_and_unverified(self):
        artifact = (Path(__file__).resolve().parents[1] /
                    "docs/research/reproduction/nhl-2026-12-04/"
                    "daily_export_boundary_recheck_20261204.json")
        record = json.loads(artifact.read_text(encoding="utf-8"))
        self.assertEqual(len(record["exports"]), 2)
        for export in record["exports"]:
            self.assertEqual(export["authorized_stake_rows"], 0)
            self.assertEqual(export["adjusted_kelly_populated"], 0)
            self.assertTrue(export["quote_statuses"])
        self.assertFalse(record["production_authority_changed"])


if __name__ == "__main__":
    unittest.main()
