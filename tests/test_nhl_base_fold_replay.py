"""Portable evidence guards for the optional numerical NHL replay."""
import hashlib
import importlib.util
from pathlib import Path
import tempfile
import unittest

SOURCE = Path(__file__).resolve().parents[1] / "docs/research/reproduction/nhl-2026-12-04/base_fold_replay.py"
spec = importlib.util.spec_from_file_location("nhl_base_fold_replay", SOURCE)
replay = importlib.util.module_from_spec(spec)
spec.loader.exec_module(replay)


class BaseFoldReplayGuards(unittest.TestCase):
    def test_changed_evidence_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "evidence.zip"
            original = b"original evidence"
            path.write_bytes(original)
            digest = hashlib.sha256(original).hexdigest()
            replay.verify_archive(path, digest)
            path.write_bytes(original + b"changed")
            with self.assertRaisesRegex(ValueError, "SHA-256 mismatch"):
                replay.verify_archive(path, digest)

    def test_unverified_archive_fails_before_dependencies_or_archive_execution(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "not-a-zip.zip"
            path.write_bytes(b"unverified bytes")
            with self.assertRaisesRegex(ValueError, "SHA-256 mismatch"):
                replay.run(path)


if __name__ == "__main__":
    unittest.main()

