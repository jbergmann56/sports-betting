"""Nightly database snapshot: consistent (backup API), integrity-checked, compressed, hashed, pruned to KEEP."""
import json
import lzma
import sqlite3
import tempfile
import unittest
from contextlib import closing
from datetime import datetime, timedelta, timezone
from pathlib import Path

from gambling.db.backup import MANIFEST, snapshot


class Backup(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.db = self.root / "g.sqlite"
        con = sqlite3.connect(self.db)
        con.execute("CREATE TABLE t (x)")
        con.executemany("INSERT INTO t VALUES (?)", [(i,) for i in range(100)])
        con.commit()
        self.live = con          # stays open, as during a run

    def tearDown(self):
        self.live.close()
        self.tmp.cleanup()

    def test_snapshot_restores_and_records(self):
        res = snapshot({"gambling": self.db, "accounts": self.root / "missing.sqlite"}, self.root / "out")
        self.assertEqual(res["status"], "INCOMPLETE")            # the missing one is reported, not invented
        self.assertEqual(res["files"]["accounts"]["status"], "MISSING")
        f = res["files"]["gambling"]
        self.assertEqual(f["status"], "OK")
        restored = self.root / "restored.sqlite"
        restored.write_bytes(lzma.open(Path(res["dir"]) / f["file"]).read())
        with closing(sqlite3.connect(restored)) as c:
            self.assertEqual(c.execute("SELECT count(*) FROM t").fetchone()[0], 100)
        self.assertEqual(json.loads((Path(res["dir"]) / MANIFEST).read_text())["files"]["gambling"]["xz_sha256"],
                         f["xz_sha256"])

    def test_keeps_newest_only_and_only_its_own(self):
        out = self.root / "out"
        out.mkdir()
        (out / "db_backup_20261207T174056Z").mkdir()        # someone else's folder (no manifest): untouched
        t0 = datetime(2026, 12, 1, 13, tzinfo=timezone.utc)
        for i in range(4):
            res = snapshot({"gambling": self.db}, out, keep=2, now=t0 + timedelta(days=i))
        self.assertEqual(res["pruned"], ["db_backup_20261202T130000Z"])
        self.assertEqual(sorted(p.name for p in out.iterdir()),
                         ["db_backup_20261203T130000Z", "db_backup_20261204T130000Z", "db_backup_20261207T174056Z"])


if __name__ == "__main__":
    unittest.main()
