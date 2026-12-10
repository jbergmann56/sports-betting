"""NBA data gate: pin sealed slate runs in the store, idempotent, and reproduce a run from the pins alone."""
import json
import shutil
import sqlite3
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

from gambling.db.migrate import apply_migrations, connect
from gambling.modeldata import nba_runs
from gambling.modeldata.store import ModelDataError, open_store
from gambling.models.nba import r4_legacy as r4
from gambling.pipeline.nba_run import run_nba_board
from tests.test_nba_adapter import MODEL_ENV, registry_authority

NOW = datetime(2026, 11, 12, 15, 0, tzinfo=timezone.utc)


@unittest.skipUnless(MODEL_ENV, "model environment not installed (requirements-models.txt)")
class NbaDataGate(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.root = Path(cls.tmp.name)
        run = run_nba_board(r4.CAPTURE_20261112, cls.root / "data", None, now=NOW, authority=registry_authority())
        cls.run_dir = Path(run["run_dir"])
        cls.slate = cls.run_dir / "slates" / "2026-11-12"

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def store(self, name):
        db = self.root / f"{name}.sqlite"
        con = connect(db)
        apply_migrations(con)
        con.close()
        return open_store(db, migrate=False)

    def test_pin_is_complete_idempotent_and_role_split(self):
        s = self.store("pin")
        first = nba_runs.pin_daily_run(s, self.slate)
        self.assertEqual(first["existing_pins"], 0)
        self.assertEqual(first["new_pins"], first["files"])
        again = nba_runs.pin_daily_run(s, self.slate)
        self.assertEqual((again["new_pins"], again["existing_pins"]), (0, first["files"]))
        roles = {p: r for p, r, _, _ in s.run_inputs(first["run_id"])}
        self.assertEqual(roles["manifest.json"], "MANIFEST")
        self.assertEqual(roles["run_archive.json"], "MANIFEST")
        self.assertEqual(roles["features_r4.csv"], "INPUT")
        self.assertEqual(roles["forecasts.csv"], "EXPECTED_OUTPUT")
        self.assertTrue(all(r == "INPUT" for p, r in roles.items() if p.startswith("inputs/")))
        self.assertEqual(s.run_releases(first["run_id"]),
                         sorted({"NBA_R4_V27_20261030", "NBA_R3_20261029", "NBA_V3_FULL_MARKET_20261122"}))
        s.con.close()

    def test_pin_all_pins_only_slate_runs(self):
        s = self.store("all")
        res = nba_runs.pin_all(s, self.root / "data" / "daily" / "NBA")
        self.assertEqual([r["status"] for r in res], ["PINNED"])
        self.assertEqual(nba_runs.pinned_runs(s), [res[0]["run_id"]])
        s.con.close()

    def test_run_is_reproduced_from_the_pins_alone(self):
        s = self.store("prove")
        rid = nba_runs.pin_daily_run(s, self.slate)["run_id"]
        shutil.rmtree(self.root / "gone", ignore_errors=True)   # nothing but the store is used below
        rep = nba_runs.prove_run(s, rid)
        self.assertEqual(rep["result"], "REPRODUCED")
        self.assertEqual(rep["source"], "database pins (md_run_inputs)")
        self.assertEqual(rep["archive"], "INTACT")
        row = s.fetchone("SELECT status FROM md_run_results WHERE run_id=?", (rid,))
        self.assertEqual(row[0], "REPRODUCED")
        s.con.close()

    def test_modified_run_is_refused(self):
        copy = self.root / "tampered"
        shutil.copytree(self.slate, copy)
        with open(copy / "forecasts.csv", "a", encoding="utf-8") as f:
            f.write("x\n")
        s = self.store("tamper")
        with self.assertRaises(ModelDataError):
            nba_runs.pin_daily_run(s, copy)
        self.assertEqual(s.fetchone("SELECT count(*) FROM md_model_runs")[0], 0)
        s.con.close()

    def test_conflicting_bytes_for_a_pinned_path_are_an_error(self):
        s = self.store("conflict")
        info = nba_runs.pin_daily_run(s, self.slate)
        copy = self.root / "conflict_copy"
        shutil.copytree(self.slate, copy)
        (copy / "forecasts.csv").write_text("different\n", encoding="utf-8")
        from gambling.pipeline import run_archive
        run_archive.seal(copy)             # a re-sealed folder with the same run id but other bytes
        with self.assertRaises(ModelDataError):
            nba_runs.pin_daily_run(s, copy)
        self.assertEqual(len(s.run_inputs(info["run_id"])), info["files"])
        s.con.close()

    def test_daily_command_hook_pins_and_a_failure_is_reported_not_raised(self):
        import contextlib
        import io
        from types import SimpleNamespace
        from gambling import cli
        s = self.store("hook")
        db = Path(s.con.execute("PRAGMA database_list").fetchone()[2])
        s.con.close()
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(cli._pin_nba_run(SimpleNamespace(database=db), self.slate), cli.EXIT_OK)
        self.assertIn("pinned NBA_LIVE_", out.getvalue())
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            self.assertEqual(cli._pin_nba_run(SimpleNamespace(database=db), self.root / "missing"), cli.EXIT_CHECK_FAILED)
        self.assertIn("PIN NOT WRITTEN", err.getvalue())

    def test_no_release_role_or_authority_changes(self):
        s = self.store("roles")
        before = s.fetchall("SELECT release_id, model_release_status FROM model_releases ORDER BY release_id") \
            if s.fetchone("SELECT 1 FROM pragma_table_info('model_releases') WHERE name='model_release_status'") else \
            s.fetchall("SELECT * FROM model_releases ORDER BY 1")
        nba_runs.pin_daily_run(s, self.slate)
        after = s.fetchall("SELECT release_id, model_release_status FROM model_releases ORDER BY release_id") \
            if s.fetchone("SELECT 1 FROM pragma_table_info('model_releases') WHERE name='model_release_status'") else \
            s.fetchall("SELECT * FROM model_releases ORDER BY 1")
        self.assertEqual(before, after)
        s.con.close()


if __name__ == "__main__":
    unittest.main()
