"""Offline tests for NHL PL/OU calibration controls."""

import csv
import importlib.util
import tempfile
import unittest
from pathlib import Path


SOURCE = (Path(__file__).resolve().parents[1] /
          "docs/research/reproduction/nhl-2026-12-04/pl_ou_calibration_audit.py")
spec = importlib.util.spec_from_file_location("nhl_pl_ou_calibration_audit", SOURCE)
audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)


class TestNHLPlOuCalibrationAudit(unittest.TestCase):
    def write(self, path: Path, fields: list[str], rows: list[dict[str, str]]) -> None:
        with path.open("w", newline="", encoding="utf-8") as stream:
            writer = csv.DictWriter(stream, fieldnames=fields)
            writer.writeheader(); writer.writerows(rows)

    def test_pl_outcome_only_rows_do_not_become_quotes(self):
        with tempfile.TemporaryDirectory() as raw:
            path = Path(raw) / "pl.csv"
            self.write(path, [
                "game_id", "phase", "analysis_week", "anchor", "candidate", "target_home_minus_1_5_cover",
                "week_origin",
            ], [
                {"game_id": "1", "phase": "Weeks 1-7", "analysis_week": "1", "anchor": "0.5", "candidate": "0.6", "target_home_minus_1_5_cover": "1", "week_origin": "recorded_source_week"},
            ])
            result = audit._quote_coverage(audit.read(path), "PL")
            self.assertEqual(result["rows_with_price_fields"], 0)
            self.assertEqual(result["quote_eligible_rows"], 0)
            self.assertEqual(result["status"], "OUTCOME_ONLY_NO_PRICE_FIELDS")

    def test_ou_timing_unverified_rows_remain_ineligible(self):
        with tempfile.TemporaryDirectory() as raw:
            path = Path(raw) / "ou.csv"
            self.write(path, [
                "game_id", "phase", "analysis_week", "champion", "candidate", "over_6_5_result",
                "price_available", "quote_provenance_health",
            ], [
                {"game_id": "1", "phase": "Weeks 1-7", "analysis_week": "1", "champion": "0.5", "candidate": "0.6", "over_6_5_result": "1", "price_available": "True", "quote_provenance_health": "Historical quote timing unverified; research only"},
            ])
            result = audit._quote_coverage(audit.read(path), "OU")
            self.assertEqual(result["rows_with_price_fields"], 1)
            self.assertEqual(result["timing_unverified_rows"], 1)
            self.assertEqual(result["quote_eligible_rows"], 0)
            self.assertEqual(result["status"], "PRICE_PRESENT_BUT_TIMING_UNVERIFIED")

    def test_paired_bootstrap_is_deterministic(self):
        rows = [
            {"phase": "Weeks 1-7", "analysis_week": str(i), "benchmark": "0.5", "candidate": "0.5", "target": str(i % 2)}
            for i in range(1, 11)
        ]
        first = audit._bootstrap_difference(rows, "benchmark", "candidate", "target")
        second = audit._bootstrap_difference(rows, "benchmark", "candidate", "target")
        self.assertEqual(first, second)
        self.assertEqual(first["brier_difference_candidate_minus_benchmark"], 0.0)


if __name__ == "__main__":
    unittest.main()
