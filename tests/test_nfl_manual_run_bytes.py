import hashlib
import tempfile
import unittest
from pathlib import Path

from gambling.betsheets.nfl.manual_run import write_utf8_bytes


class ManualRunBytesTests(unittest.TestCase):
    def test_replay_text_hash_is_platform_newline_stable(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "paste.txt"
            text = "Spread\n-3.5\n-110\n"
            write_utf8_bytes(path, text)
            self.assertEqual(path.read_bytes(), text.encode("utf-8"))
            self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), hashlib.sha256(text.encode("utf-8")).hexdigest())


if __name__ == "__main__":
    unittest.main()
