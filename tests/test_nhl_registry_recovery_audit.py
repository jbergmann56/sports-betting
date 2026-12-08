"""Offline tests for the frozen NHL v0.1 registry recovery gate."""

import hashlib
import io
import importlib.util
import tempfile
import unittest
import zipfile
from unittest.mock import patch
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

    def test_filename_alone_does_not_authenticate_payload(self):
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            payload = root / "nhl_prospective_challenger_registry.csv"
            payload.write_bytes(b"filename match only")
            result = audit.audit([root])
            self.assertFalse(result["payload_recovered"])
            self.assertEqual(result["exact_payload_files"], [])
            self.assertEqual(len(result["unverified_filename_matches"]), 1)

    def test_post_2025_payload_cannot_authenticate_historical_registry(self):
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            payload = root / "NHL_PROSPECTIVE_CHALLENGER_REGISTRY.xlsx"
            payload.touch()
            digest = sorted(audit.POST_2025_SHA256)[0]
            with patch.object(audit, "_sha256", return_value=digest):
                result = audit.audit([root], verified_historical_sha256=digest)
            self.assertFalse(result["payload_recovered"])
            self.assertEqual(result["exact_payload_files"], [])
            self.assertEqual(result["post_2025_registry_files"][0]["release"], audit.POST_2025_RELEASE)

    def test_verified_exact_payload_is_recoverable_and_hash_pinned(self):
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            payload = root / "NHL_PROSPECTIVE_CHALLENGER_REGISTRY.xlsx"
            payload.write_bytes(b"frozen registry bytes")
            digest = hashlib.sha256(b"frozen registry bytes").hexdigest()
            result = audit.audit([root], verified_historical_sha256=digest)
            self.assertTrue(result["payload_recovered"])
            self.assertEqual(len(result["exact_payload_files"]), 1)
            self.assertEqual(result["missing_evidence"], [])
            self.assertEqual(result["reference_only_files"], [])

    def test_exact_registry_nested_in_archive_is_found_but_unverified(self):
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            archive_path = root / "research-package.zip"
            with zipfile.ZipFile(archive_path, "w") as archive:
                archive.writestr(
                    "exports/NHL_PROSPECTIVE_CHALLENGER_REGISTRY.csv",
                    "candidate contents",
                )
            result = audit.audit([root])
        self.assertFalse(result["payload_recovered"])
        self.assertEqual(len(result["unverified_filename_matches"]), 1)
        self.assertIn("research-package.zip!exports/", result["unverified_filename_matches"][0]["path"])
        self.assertEqual(result["archive_containers_scanned"], 1)
        self.assertGreaterEqual(result["archive_members_scanned"], 1)

    def test_registry_like_workbook_sheet_is_a_lead_not_a_frozen_payload(self):
        workbook_bytes = io.BytesIO()
        workbook_xml = (
            '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
            '<sheets><sheet name="NHL Segment Registry" sheetId="1" r:id="rId1" '
            'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"/>'
            '</sheets></workbook>'
        )
        with zipfile.ZipFile(workbook_bytes, "w") as workbook:
            workbook.writestr("xl/workbook.xml", workbook_xml)
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            archive_path = root / "miscellaneous.zip"
            with zipfile.ZipFile(archive_path, "w") as archive:
                archive.writestr("uploads/model_export.xlsx", workbook_bytes.getvalue())
            result = audit.audit([root])
        self.assertFalse(result["payload_recovered"])
        self.assertEqual(len(result["registry_workbooks_with_matching_sheet_names"]), 1)
        candidate = result["registry_workbooks_with_matching_sheet_names"][0]
        self.assertEqual(candidate["registry_like_sheets"], ["NHL Segment Registry"])

    def test_nested_text_reference_does_not_count_as_payload(self):
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            archive_path = root / "notes.zip"
            with zipfile.ZipFile(archive_path, "w") as archive:
                archive.writestr(
                    "docs/references.md",
                    "Reviewed NHL_PROSPECTIVE_CHALLENGER_REGISTRY.xlsx (Data Dictionary).",
                )
            result = audit.audit([root])
        self.assertFalse(result["payload_recovered"])
        self.assertEqual(result["unverified_filename_matches"], [])
        self.assertEqual(len(result["reference_only_files"]), 1)


if __name__ == "__main__":
    unittest.main()
