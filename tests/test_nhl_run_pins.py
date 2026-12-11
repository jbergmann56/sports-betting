"""NHL data gate: V11 challenger registration and archived run pins (account files stay out)."""
import json
import tempfile
import unittest
from pathlib import Path

from gambling.db.migrate import apply_migrations, connect
from gambling.modeldata import nhl_runs
from gambling.modeldata.store import ModelDataError, open_store


def make_run(root: Path) -> Path:
    files = {"dec05.txt": "board paste", "paste_intake/board.json": "{}", "native/state_snapshot/nhl.sqlite": "state",
             "native/run/asof/paper.csv": "paper", "native/run/scored/all_scored.csv": "scored",
             "native/daily_receipt.json": "{}", "native/execution.log": "log",
             "native/state_snapshot/actual.sqlite": "ACCOUNT", "native/run/asof/actual.csv": "ACCOUNT",
             "native/run/scored/actual_ledger.csv": "ACCOUNT",
             "native/run/scored/all_scored_with_pnl.csv": "a,b\n1,2",
             "native/run/scored/positive_with_pnl.csv": "a,b\n1,2",
             "native/run/scored/innocent_name.csv": "game,actual_net_usd\nx,5",
             "native/run/other.sqlite": "x"}
    for rel, text in files.items():
        p = root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text)
    db = root / "native/state_snapshot/nhl.sqlite"
    db.unlink()
    import sqlite3
    con = sqlite3.connect(db)
    con.execute("CREATE TABLE games(date TEXT)")
    con.commit()
    con.close()
    return root


class NhlRunPins(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        db = self.root / "g.sqlite"
        con = connect(db)
        apply_migrations(con)
        con.close()
        self.store = open_store(db, migrate=False)
        self.run = make_run(self.root / "run")

    def tearDown(self):
        self.store.con.close()
        self.tmp.cleanup()

    def test_release_is_challenger_without_authority(self):
        row = self.store.fetchone("SELECT role, scoring_authority, wagering_authorized FROM model_release_status "
                                  "WHERE release_id = ?", (nhl_runs.RELEASE_ID,))
        self.assertEqual(tuple(row), ("CHALLENGER", 0, 0))
        self.assertEqual(self.store.fetchone("SELECT COUNT(*) FROM model_release_status WHERE release_id = ?",
                                             (nhl_runs.RELEASE_ID,))[0], 1)

    def test_pin_excludes_account_files_and_is_idempotent(self):
        res = nhl_runs.pin_run(self.store, self.run, "2026-12-05")
        self.assertEqual((res["excluded"], res["new_pins"], res["existing_pins"]), (7, 8, 0))
        paths = {p for p, *_ in self.store.run_inputs(res["run_id"])}
        self.assertFalse(any("actual" in p for p in paths))
        self.assertIn(nhl_runs.MANIFEST_NAME, paths)
        again = nhl_runs.pin_run(self.store, self.run, "2026-12-05")
        self.assertEqual((again["run_id"], again["new_pins"], again["existing_pins"]),
                         (res["run_id"], 0, 8))
        self.assertIsNone(self.store.fetchone("SELECT 1 FROM md_source_files WHERE original_name LIKE '%actual%'"))
        (kind, sport) = tuple(self.store.fetchone("SELECT run_kind, sport FROM md_model_runs WHERE run_id = ?",
                                                  (res["run_id"],)))
        self.assertEqual((kind, sport), ("RESEARCH", "NHL"))
        self.assertEqual(self.store.run_releases(res["run_id"]), [nhl_runs.RELEASE_ID])

    def test_roles(self):
        self.assertEqual(nhl_runs.role_for("native/state_snapshot/nhl.sqlite"), "INPUT")
        self.assertEqual(nhl_runs.role_for("paste_intake/board.json"), "INPUT")
        self.assertEqual(nhl_runs.role_for("dec05.txt"), "INPUT")
        self.assertEqual(nhl_runs.role_for("native/run/scored/all_scored.csv"), "EXPECTED_OUTPUT")
        self.assertEqual(nhl_runs.role_for("native/daily_receipt.json"), "MANIFEST")

    def test_changed_bytes_make_a_new_run_not_an_overwrite(self):
        first = nhl_runs.pin_run(self.store, self.run, "2026-12-05")
        (self.run / "native/run/scored/all_scored.csv").write_text("changed")
        second = nhl_runs.pin_run(self.store, self.run, "2026-12-05")
        self.assertNotEqual(first["run_id"], second["run_id"])
        self.assertEqual(len(nhl_runs.pinned_runs(self.store)), 2)

    def test_verify_from_pins_and_manifest_lists_excluded_names_only(self):
        res = nhl_runs.pin_run(self.store, self.run, "2026-12-05")
        self.assertEqual(nhl_runs.verify_run(self.store, res["run_id"])["result"], "MATCH")
        sha = [s for p, _, s, _ in self.store.run_inputs(res["run_id"]) if p == nhl_runs.MANIFEST_NAME][0]
        import tempfile as t
        with t.TemporaryDirectory() as d:
            out = self.store.materialize_source(sha, Path(d) / "m.json")
            manifest = json.loads(Path(out).read_text())
        self.assertEqual(len(manifest["excluded_account_files"]), 7)
        self.assertNotIn("ACCOUNT", json.dumps(manifest))
        self.assertTrue(all({"path", "reason"} == set(e) for e in manifest["excluded_account_files"]))

    def test_account_guard_by_name_header_and_sqlite_tables(self):
        r = nhl_runs.dry_run(self.run, "2026-12-05")
        out = {e["path"]: e["reason"] for e in r["excluded"]}
        self.assertIn("name contains 'pnl'", out["native/run/scored/all_scored_with_pnl.csv"])
        self.assertIn("account column", out["native/run/scored/innocent_name.csv"])
        self.assertIn("SQLite file other than nhl.sqlite", out["native/run/other.sqlite"])
        self.assertNotIn("native/run/scored/all_scored.csv", out)
        import sqlite3
        db = self.run / "native/state_snapshot/nhl.sqlite"
        db.unlink()
        con = sqlite3.connect(db)
        con.execute("CREATE TABLE games(date TEXT)")
        con.execute("CREATE TABLE actual_bets(x TEXT)")
        con.commit()
        con.close()
        r = nhl_runs.dry_run(self.run, "2026-12-05")
        self.assertTrue(any(e["path"].endswith("state_snapshot/nhl.sqlite") and "outside the V11 state schema" in e["reason"]
                            for e in r["excluded"]))
        db.unlink()
        con = sqlite3.connect(db)
        con.execute("CREATE TABLE games(date TEXT)")
        con.commit()
        con.close()
        r = nhl_runs.dry_run(self.run, "2026-12-05")
        self.assertIn("native/state_snapshot/nhl.sqlite", [p["path"] for p in r["pinned"]])

    def test_refusals(self):
        with self.assertRaises(ModelDataError):
            nhl_runs.pin_run(self.store, self.root / "missing", "2026-12-05")
        with self.assertRaises(ModelDataError):
            nhl_runs.pin_run(self.store, self.run, "12/05/2026")
        empty = self.root / "empty"
        empty.mkdir()
        (empty / "actual.csv").write_text("ACCOUNT")
        with self.assertRaises(ModelDataError):
            nhl_runs.pin_run(self.store, empty, "2026-12-05")


if __name__ == "__main__":
    unittest.main()
