import importlib.util
import shutil
import sqlite3
import tempfile
import unittest
from pathlib import Path

from gambling.db.migrate import apply_migrations, connect
from gambling.modeldata import nhl_runs
from gambling.modeldata.store import open_store

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("modeldata_delta", ROOT / "scripts" / "modeldata_delta.py")
delta = importlib.util.module_from_spec(spec)
spec.loader.exec_module(delta)


class ModeldataDelta(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.before = self.root / "before.sqlite"
        con = connect(self.before)
        apply_migrations(con)
        con.close()
        self.live = self.root / "live.sqlite"
        shutil.copy(self.before, self.live)
        self.after = self.root / "after.sqlite"
        shutil.copy(self.before, self.after)
        run = self.root / "run"
        (run / "native/run/scored").mkdir(parents=True)
        (run / "native/run/scored/all_scored.csv").write_text("game,market,p_win,authorized_stake_usd\nA @ B,ML,0.5,0\n")
        (run / "native/daily_receipt.json").write_text('{"status": "COMPLETE_OFFLINE_RESEARCH"}')
        s = open_store(self.after, migrate=False)
        self.rid = nhl_runs.pin_run(s, run, "2026-12-14", "test")["run_id"]
        from gambling.modeldata import nhl_results
        self.ds = nhl_results.register_official(
            s, b"2026-10-13,2026020092,2,OFF,2026-10-13T22:30:00Z,BUF,MTL,3,4,SO\n",
            b"2026-10-13,200,1,cf5c,2026-12-23T05:14:39.087Z,16\n")
        s.con.close()

    def tearDown(self):
        self.tmp.cleanup()

    def count(self, db, table):
        with sqlite3.connect(db) as c:
            return c.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]

    def test_export_apply_idempotent_and_verifiable(self):
        r = delta.export(self.before, self.after, self.root / "d.sqlite")
        self.assertEqual(r["rows"]["md_model_runs"], 1)
        a1 = delta.apply(self.root / "d.sqlite", self.live, self.root / "bk")
        self.assertEqual(a1["quick_check"], "ok")
        self.assertTrue(Path(a1["backup"]).is_file())
        for t, _ in delta.TABLES:
            self.assertEqual(self.count(self.live, t), self.count(self.after, t), t)
        s = open_store(self.live, migrate=False)
        self.assertEqual(nhl_runs.verify_run(s, self.rid)["result"], "MATCH")
        self.assertEqual(s.status(self.ds["version_id"]), "STAGED")
        self.assertEqual(r["rows"]["md_dataset_rows"], 1)
        s.con.close()
        a2 = delta.apply(self.root / "d.sqlite", self.live, None)
        self.assertEqual(sum(a2["inserted"].values()), 0)
        self.assertEqual(sum(a2["identical"].values()), sum(r["rows"].values()))

    def test_export_refuses_changed_existing_rows(self):
        with sqlite3.connect(self.before) as c:
            c.execute("INSERT INTO md_run_releases SELECT run_id, release_id FROM md_run_releases WHERE 0")
        s = open_store(self.before, migrate=False)
        s.register_source(b"x", "x.txt", "MODEL_INTERNAL", "before only", "t")
        s.con.close()
        with self.assertRaisesRegex(delta.DeltaError, "changed or removed"):
            delta.export(self.before, self.after, self.root / "d.sqlite")

    def test_apply_refuses_conflict_and_hot_journal(self):
        delta.export(self.before, self.after, self.root / "d.sqlite")
        with sqlite3.connect(self.root / "d.sqlite") as c:
            c.execute("UPDATE md_model_runs SET notes = 'tampered'")
        delta.apply(self.root / "d.sqlite", self.live, None)  # first apply inserts the tampered row
        delta.export(self.before, self.after, self.root / "d2.sqlite")
        with self.assertRaisesRegex(delta.DeltaError, "differs"):
            delta.apply(self.root / "d2.sqlite", self.live, None)
        Path(str(self.live) + "-journal").write_bytes(b"")
        with self.assertRaisesRegex(delta.DeltaError, "journal"):
            delta.apply(self.root / "d2.sqlite", self.live, None)

    def test_dataset_version_id_taken_in_live_refuses(self):
        delta.export(self.before, self.after, self.root / "d.sqlite")
        s = open_store(self.live, migrate=False)
        from gambling.modeldata import nhl_results
        nhl_results.register_official(s, b"2026-10-17,2026020126,2,OFF,2026-10-17T23:00:00Z,BUF,MTL,3,4,OT\n",
                                      b"2026-10-17,200,1,77c2,2026-12-23T05:14:39.917Z,14\n")
        s.con.close()
        with self.assertRaisesRegex(delta.DeltaError, "differs"):
            delta.apply(self.root / "d.sqlite", self.live, None)


if __name__ == "__main__":
    unittest.main()
