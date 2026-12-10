"""Offline tests for external-baseline hash consistency controls."""

import importlib.util
import json
import tempfile
import unittest
from pathlib import Path


SOURCE = (Path(__file__).resolve().parents[1] /
          "docs/research/reproduction/nhl-2026-12-04/"
          "external_baseline_provenance_audit.py")
spec = importlib.util.spec_from_file_location("nhl_external_baseline_provenance_audit", SOURCE)
audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)


class TestNHLExternalBaselineProvenanceAudit(unittest.TestCase):
    def test_pinned_variant_record_remains_blocked_for_promotion(self):
        artifact = (Path(__file__).resolve().parents[1] /
                    "docs/research/reproduction/nhl-2026-12-04/"
                    "external_baseline_provenance_audit_20261204.json")
        record = json.loads(artifact.read_text(encoding="utf-8"))
        self.assertTrue(record["receipt_hash_matches_primary_capture"])
        self.assertFalse(record["row_level_hashes_match_primary_capture"])
        self.assertFalse(record["provenance_consistent"])
        self.assertFalse(record["production_authority_changed"])
        self.assertIn("PROVENANCE_VARIANT", record["disposition"])

    def test_receipt_and_row_hash_variants_are_blocked(self):
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            primary = root / "primary.json"
            refresh = root / "refresh.json"
            payload = {"provider": "PuckCast", "slate_date": "2026-12-03", "forecasts": []}
            primary.write_text(json.dumps(payload), encoding="utf-8")
            refresh.write_text(json.dumps({**payload, "forecasts": [{"away": "A", "home": "B"}]}), encoding="utf-8")
            primary_hash = audit.sha256(primary)
            result = audit.audit(primary, primary_hash, [refresh], ["different-hash"])
            self.assertTrue(result["receipt_hash_matches_primary_capture"])
            self.assertFalse(result["row_level_hashes_match_primary_capture"])
            self.assertFalse(result["provenance_consistent"])
            self.assertIn("PROVENANCE_VARIANT", result["disposition"])

    def test_matching_single_capture_is_detectable(self):
        with tempfile.TemporaryDirectory() as raw:
            primary = Path(raw) / "primary.json"
            primary.write_text(json.dumps({"forecasts": []}), encoding="utf-8")
            primary_hash = audit.sha256(primary)
            result = audit.audit(primary, primary_hash, row_source_hashes=[primary_hash])
            self.assertTrue(result["provenance_consistent"])
            self.assertFalse(result["production_authority_changed"])


if __name__ == "__main__":
    unittest.main()
