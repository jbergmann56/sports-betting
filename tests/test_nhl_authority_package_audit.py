"""Offline tests for the later NHL authority-package coverage audit."""

import csv
import importlib.util
import tempfile
import unittest
from pathlib import Path


SOURCE = (Path(__file__).resolve().parents[1] /
          "docs/research/reproduction/nhl-2026-12-04/authority_package_audit.py")
spec = importlib.util.spec_from_file_location("nhl_authority_package_audit", SOURCE)
audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)


class TestNHLAuthorityPackageAudit(unittest.TestCase):
    def _write(self, directory, name, fields, records):
        path = directory / name
        with path.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=fields)
            writer.writeheader()
            writer.writerows(records)
        return path

    def test_missing_ids_and_direct_provenance_are_explicit(self):
        with tempfile.TemporaryDirectory() as raw:
            directory = Path(raw)
            direct = {
                "ml_direct_match_status": "direct_observation_selected",
                "ml_direct_source_url": "https://example.test",
                "ml_direct_source_page_sha256": "page-hash",
                "ml_direct_observation_id": "obs-1",
                "ml_direct_selected_book": "book-a",
                "ml_direct_sbr_game_id": "123",
                "ml_direct_selected_snapshot_type": "historical_latest_pregame_consistent",
            }
            ml = self._write(directory, "ml.csv", [
                "game_id", "season_label", *audit.DIRECT_FIELDS, "ml_direct_match_status"
            ], [dict(game_id="g1", season_label="2022-23", **direct)])
            target = self._write(directory, "target.csv", ["season", "nhl_game_id", "ml_status"], [
                {"season": "20222023", "nhl_game_id": "g1", "ml_status": "BLOCKED"},
                {"season": "20222023", "nhl_game_id": "g2", "ml_status": "BLOCKED"},
            ])
            result = audit.audit_ml(ml, target)
            season = result["seasons"]["20222023"]
            self.assertEqual(season["direct_provenance_complete_rows"], 1)
            self.assertEqual(season["missing_walk_forward_game_ids"], ["g2"])
            self.assertEqual(season["target_blocked_rows"], ["g2"])

    def test_market_timing_is_not_promoted(self):
        with tempfile.TemporaryDirectory() as raw:
            directory = Path(raw)
            pl = self._write(directory, "pl.csv", ["week_origin"], [{"week_origin": "recorded_source_week"}])
            total = self._write(directory, "total.csv", ["quote_provenance_health", "price_available"], [
                {"quote_provenance_health": "Historical quote timing unverified; research only", "price_available": "True"},
                {"quote_provenance_health": "No usable historical quote", "price_available": "False"},
            ])
            result = audit.audit_market_exports(pl, total)
            self.assertEqual(result["pl_rows_with_recorded_source_week"], 1)
            self.assertEqual(result["total_rows_timing_unverified"], 1)
            self.assertEqual(result["total_rows_with_price"], 1)

    def test_market_slate_coverage_is_season_keyed_and_explicit(self):
        with tempfile.TemporaryDirectory() as raw:
            directory = Path(raw)
            target = self._write(directory, "target.csv", ["season", "nhl_game_id"], [
                {"season": "20222023", "nhl_game_id": "2022020001"},
                {"season": "20232024", "nhl_game_id": "2023020001"},
                {"season": "20242025", "nhl_game_id": "2024020001"},
            ])
            pl = self._write(directory, "pl.csv", ["game_id", "week_origin"], [
                {"game_id": "2024020001", "week_origin": "recorded_source_week"},
            ])
            total = self._write(directory, "total.csv", [
                "game_id", "price_available", "quote_provenance_health",
            ], [
                {
                    "game_id": "2024020001",
                    "price_available": "True",
                    "quote_provenance_health": "Historical quote timing unverified",
                },
            ])
            result = audit.audit_market_exports(pl, total, target)
            self.assertEqual(result["by_season"]["PL"]["20222023"]["coverage_status"], "NO_EXPORT_ROWS")
            self.assertEqual(result["by_season"]["PL"]["20242025"]["export_rows_with_price"], 0)
            self.assertEqual(result["by_season"]["PL"]["20242025"]["export_rows_with_recorded_source_week"], 1)
            self.assertEqual(result["by_season"]["OU"]["20242025"]["coverage_status"], "PRICE_PRESENT_BUT_TIMING_UNVERIFIED")
            self.assertEqual(result["by_season"]["OU"]["20242025"]["export_rows_timing_unverified"], 1)
            self.assertEqual(result["by_season"]["OU"]["20242025"]["quote_eligible_rows"], 0)


if __name__ == "__main__":
    unittest.main()
