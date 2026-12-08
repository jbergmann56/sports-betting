"""Offline tests for later ML V3 manifest provenance auditing."""

import hashlib
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path


SOURCE = (Path(__file__).resolve().parents[1] /
          "docs/research/reproduction/nhl-2026-12-04/ml_manifest_audit.py")
spec = importlib.util.spec_from_file_location("nhl_ml_manifest_audit", SOURCE)
audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)


class TestNHLMLManifestAudit(unittest.TestCase):
    def test_missing_raw_and_script_hashes_are_explicit(self):
        with tempfile.TemporaryDirectory() as raw:
            directory = Path(raw)
            (directory / "NHL_ML_MODEL_V3_MANIFEST.json").write_text(json.dumps({
                "master_sha256": "master", "raw_sha256": "raw", "script_sha256": "script",
            }), encoding="utf-8")
            (directory / "ledger.csv").write_text("x\n", encoding="utf-8")
            result = audit.audit(directory)
            self.assertEqual(result["raw_hash_matches"], [])
            self.assertEqual(result["script_hash_matches"], [])
            self.assertEqual(result["source_members"], [])
            self.assertFalse(result["offline_source_recovered"])
            self.assertFalse(result["production_authority_changed"])

    def test_matching_hashes_and_source_member_are_recoverable(self):
        with tempfile.TemporaryDirectory() as raw:
            directory = Path(raw)
            raw_file = directory / "raw.bin"
            script_file = directory / "reproduce.py"
            raw_file.write_bytes(b"raw")
            script_file.write_bytes(b"script")
            (directory / "NHL_ML_MODEL_V3_MANIFEST.json").write_text(json.dumps({
                "master_sha256": "master",
                "raw_sha256": hashlib.sha256(b"raw").hexdigest(),
                "script_sha256": hashlib.sha256(b"script").hexdigest(),
            }), encoding="utf-8")
            result = audit.audit(directory)
            self.assertEqual(result["raw_hash_matches"], ["raw.bin"])
            self.assertEqual(result["script_hash_matches"], ["reproduce.py"])
            self.assertTrue(result["offline_source_recovered"])


if __name__ == "__main__":
    unittest.main()
