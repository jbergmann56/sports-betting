import hashlib
import tempfile
import unittest
from pathlib import Path

from gambling.betsheets.nfl.manual_run import ensure_artifact_tool_alias, write_utf8_bytes


class ManualRunBytesTests(unittest.TestCase):
    def test_replay_text_hash_is_platform_newline_stable(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "paste.txt"
            text = "Spread\n-3.5\n-110\n"
            write_utf8_bytes(path, text)
            self.assertEqual(path.read_bytes(), text.encode("utf-8"))
            self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), hashlib.sha256(text.encode("utf-8")).hexdigest())

    def test_artifact_runtime_alias_is_scoped_to_disposable_root(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            alias = ensure_artifact_tool_alias(root)
            if alias:
                self.assertEqual(alias, "artifact_tool_v2")
                self.assertEqual(
                    (root / "artifact_tool.py").read_text(encoding="utf-8"),
                    "from artifact_tool_v2 import SpreadsheetFile, Workbook\n",
                )
            else:
                self.assertFalse((root / "artifact_tool.py").exists())


if __name__ == "__main__":
    unittest.main()
