"""Research-only synthetic reproduction; does not import or change production code."""
import hashlib
import sqlite3
import tempfile
import unittest
from pathlib import Path

PAYLOAD = b"quote_id,model_release_id,cash_pnl\nQ1,R,12.5\n"
MARKER = b"12.5"


def fixture(timestamp, redact=True):
    with tempfile.TemporaryDirectory() as directory:
        source = Path(directory) / "source.sqlite"
        copy = Path(directory) / "copy.sqlite"
        with sqlite3.connect(source) as con:
            con.execute("CREATE TABLE payloads (id TEXT PRIMARY KEY, data BLOB)")
            con.execute("CREATE TABLE metadata (created_utc TEXT)")
            con.execute("INSERT INTO payloads VALUES (?, ?)", ("synthetic", PAYLOAD))
            con.execute("INSERT INTO metadata VALUES (?)", (timestamp,))
        con.close()
        before = hashlib.sha256(source.read_bytes()).digest()
        a, b = sqlite3.connect(source), sqlite3.connect(copy)
        try:
            a.backup(b)
            if redact:
                b.execute("DELETE FROM payloads WHERE id='synthetic'")
                b.commit()
                b.execute("VACUUM")
            count = b.execute("SELECT COUNT(*) FROM payloads").fetchone()[0]
            integrity = b.execute("PRAGMA integrity_check").fetchone()[0]
        finally:
            a.close()
            b.close()
        return copy.read_bytes(), count, integrity, before == hashlib.sha256(source.read_bytes()).digest()


class RedactionCollisionTests(unittest.TestCase):
    def test_clean_control(self):
        raw, count, integrity, unchanged = fixture("2026-01-01T00:00:11.000000Z")
        self.assertNotIn(MARKER, raw)
        self.assertNotIn(PAYLOAD, raw)
        self.assertEqual((count, integrity, unchanged), (0, "ok", True))

    def test_timestamp_collision(self):
        raw, count, integrity, unchanged = fixture("2026-01-01T00:00:12.500000Z")
        self.assertIn(MARKER, raw)
        self.assertNotIn(PAYLOAD, raw)
        self.assertEqual((count, integrity, unchanged), (0, "ok", True))

    def test_retained_payload_positive_control(self):
        raw, count, integrity, unchanged = fixture("2026-01-01T00:00:11.000000Z", redact=False)
        self.assertIn(PAYLOAD, raw)
        self.assertEqual((count, integrity, unchanged), (1, "ok", True))


if __name__ == "__main__":
    unittest.main(verbosity=2)
