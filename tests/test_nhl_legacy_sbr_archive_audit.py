"""Regression tests for the legacy NHL odds archive provenance boundary."""

import hashlib
import importlib.util
import json
import tempfile
import unittest
import zipfile
from pathlib import Path


SOURCE = (Path(__file__).resolve().parents[1] /
          "docs/research/reproduction/nhl-2026-12-04/"
          "legacy_sbr_archive_provenance_audit.py")
spec = importlib.util.spec_from_file_location("nhl_legacy_sbr_archive_provenance_audit", SOURCE)
audit_module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit_module)


class TestNHLLegacySBRArchiveAudit(unittest.TestCase):
    def _write_archive(self, path: Path, *, wrong_hash: bool = False) -> None:
        odds = json.dumps([
            {"season": 2022, "date": 20221012, "home_close_ml": -120,
             "away_close_ml": 105, "home_close_spread": -1.5,
             "away_close_spread": 1.5, "home_close_spread_odds": 190,
             "away_close_spread_odds": -220, "close_over_under": 6.5,
             "close_over_under_odds": -110},
            {"season": 2022, "date": 20221013, "home_close_ml": -130,
             "away_close_ml": 110, "close_over_under": 6,
             "close_over_under_odds": -105, "quote_captured_utc": "2022-10-12T20:00:00Z",
             "bookmaker": "Bovada", "source_url": "https://example.invalid/odds",
             "raw_bookmaker_response": "{}", "event_id": "event-1",
             "market_side_quote_id": "quote-1", "market": "Moneyline",
             "side": "Home", "price": -130, "line": 0},
        ]).encode()
        manifest_hash = "0" * 64 if wrong_hash else hashlib.sha256(odds).hexdigest()
        manifest = json.dumps({"updated": "2026-10-06", "files": [{
            "path": audit_module.ODDS_MEMBER, "bytes": len(odds), "sha256": manifest_hash,
        }]}).encode()
        with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
            archive.writestr(audit_module.ODDS_MEMBER, odds)
            archive.writestr(audit_module.MANIFEST_MEMBER, manifest)

    def _write_companion(self, path: Path, *, wrong_hash: bool = False) -> None:
        script = b"# pooled model source\n"
        model = json.dumps({
            "script_sha256": hashlib.sha256(script).hexdigest(),
            "fit_seasons": [2021, 2022], "selection_season": 2023,
            "final_parameter_fit_seasons": [2021, 2022, 2023],
            "calibration_season": 2024, "holdout_season": 2025,
        }).encode()
        entries = []
        for name, content in (("nhl_validation/model_nhl.py", script),
                              (audit_module.MODEL_MANIFEST_MEMBER, model)):
            digest = "0" * 64 if wrong_hash and name.endswith("model_nhl.py") else hashlib.sha256(content).hexdigest()
            entries.append({"path": name, "bytes": len(content), "sha256": digest})
        package_manifest = json.dumps({"files": entries}).encode()
        with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
            archive.writestr("nhl_validation/model_nhl.py", script)
            archive.writestr(audit_module.MODEL_MANIFEST_MEMBER, model)
            archive.writestr(audit_module.COMPANION_MANIFEST_MEMBER, package_manifest)

    def test_hash_pinned_members_and_provenance_are_audited_separately(self):
        with tempfile.TemporaryDirectory() as raw:
            path = Path(raw) / "archive.zip"
            self._write_archive(path)
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            result = audit_module.audit(path, expected_archive_sha256=digest)
        self.assertEqual(result["manifest_member_match_count"], 1)
        self.assertEqual(result["manifest_member_mismatches"], [])
        self.assertEqual(result["season_rows"]["2022"]["rows"], 2)
        self.assertEqual(result["season_rows"]["2022"]["moneyline_close_pair"], 2)
        self.assertEqual(result["provenance_field_presence"]["retrieval_timestamp"]["rows_with_value"], 1)
        self.assertEqual(result["provenance_field_presence"]["bookmaker"]["rows_with_value"], 1)
        self.assertEqual(result["provenance_complete_market_side_quote_rows"], 1)
        self.assertTrue(result["historical_quote_cohort_eligible"])
        self.assertFalse(result["historical_v0_1_registry_recovered"])

    def test_member_hash_mismatch_does_not_qualify_source(self):
        with tempfile.TemporaryDirectory() as raw:
            path = Path(raw) / "archive.zip"
            self._write_archive(path, wrong_hash=True)
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            result = audit_module.audit(path, expected_archive_sha256=digest)
        self.assertEqual(result["manifest_member_match_count"], 0)
        self.assertEqual(result["manifest_member_mismatches"][0]["status"], "MISMATCH")
        self.assertFalse(result["historical_quote_cohort_eligible"])

    def test_companion_pooled_model_is_not_a_historical_segment_registry(self):
        with tempfile.TemporaryDirectory() as raw:
            path = Path(raw) / "companion.zip"
            self._write_companion(path)
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            result = audit_module.audit_companion_model(path, expected_archive_sha256=digest)
        self.assertTrue(result["archive_integrity_pass"])
        self.assertTrue(result["model_manifest_script_hash_matches_embedded_script"])
        self.assertEqual(result["fit_seasons"], [2021, 2022])
        self.assertEqual(result["selection_season"], 2023)
        self.assertEqual(result["holdout_season"], 2025)
        self.assertEqual(result["registry_or_segment_member_paths"], [])
        self.assertFalse(result["historical_v0_1_registry_recovered"])
        self.assertFalse(result["model_code_executed"])

    def test_companion_member_hash_mismatch_fails_integrity(self):
        with tempfile.TemporaryDirectory() as raw:
            path = Path(raw) / "companion.zip"
            self._write_companion(path, wrong_hash=True)
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            result = audit_module.audit_companion_model(path, expected_archive_sha256=digest)
        self.assertFalse(result["archive_integrity_pass"])
        self.assertEqual(result["manifest_member_mismatches"][0]["status"], "MISMATCH")


if __name__ == "__main__":
    unittest.main()
