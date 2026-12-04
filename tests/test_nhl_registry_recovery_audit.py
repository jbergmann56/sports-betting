"""Offline tests for the frozen NHL v0.1 registry recovery gate."""

import importlib.util
import tempfile
import unittest
from pathlib import Path


SOURCE = (Path(__file__).resolve().parents[1] /
          "docs/research/reproduction/nhl-2026-12-04/registry_recovery_audit.py")
spec = importlib.util.spec_from_file_location("nhl_registry_recovery_audit", SOURCE)
audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)


class TestNHLRegistryRecoveryAudit(unittest.TestCase):
    def test_reference_mention_is_not_payload(self):
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            reference = root / "nhl.md"
            reference.write_text(
                "Reviewed NHL_PROSPECTIVE_CHALLENGER_REGISTRY.xlsx (Data Dictionary).",
                encoding="utf-8",
            )
            result = audit.audit([root])
            self.assertFalse(result["payload_recovered"])
            self.assertEqual(result["exact_payload_files"], [])
            self.assertEqual(len(result["reference_only_files"]), 1)
            self.assertIn("physical-game/calendar-block keys", result["missing_evidence"])

    def test_exact_payload_is_recoverable_and_hash_pinned(self):
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            payload = root / "NHL_PROSPECTIVE_CHALLENGER_REGISTRY.xlsx"
            payload.write_bytes(b"frozen registry bytes")
            result = audit.audit([root])
            self.assertTrue(result["payload_recovered"])
            self.assertEqual(len(result["exact_payload_files"]), 1)
            self.assertEqual(result["missing_evidence"], [])
            self.assertEqual(result["reference_only_files"], [])


if __name__ == "__main__":
    unittest.main()
