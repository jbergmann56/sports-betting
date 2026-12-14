"""NHL overnight rehearsal: works on a copy, never writes the live database, reports morning commands."""
import hashlib
import json
import sqlite3
import tempfile
import unittest
from pathlib import Path

from gambling.db.migrate import apply_migrations, connect
from gambling.modeldata import nhl_overnight, nhl_runs


class NhlOvernight(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        root = self.root = Path(self.tmp.name)
        self.live = root / "gambling.sqlite"
        con = connect(self.live)
        apply_migrations(con)
        con.close()
        run = root / "outputs" / "NHL-Dec05" / "final05"
        for rel, text in {"native/daily_receipt.json": json.dumps({"date": "2026-12-05"}),
                          "native/run/scored/all_scored.csv": "game,p\nA@B,0.5\n",
                          "native/run/scored/all_scored_with_pnl.csv": "game,actual_pnl_usd\nA@B,-9\n",
                          "native/state_snapshot/actual.sqlite": "ACCOUNT",
                          "paste_intake/board.json": "{}"}.items():
            (run / rel).parent.mkdir(parents=True, exist_ok=True)
            (run / rel).write_text(text)
        db = run / "native/state_snapshot/nhl.sqlite"
        c = sqlite3.connect(db)
        c.execute("CREATE TABLE games(date TEXT)")
        c.commit()
        c.close()
        self.run_dir = run

    def tearDown(self):
        self.tmp.cleanup()

    def test_discover_reads_date_from_receipt(self):
        self.assertEqual(nhl_overnight.discover_runs(self.root / "outputs"), [(self.run_dir, "2026-12-05")])

    def test_rehearsal_never_writes_live_and_pins_on_the_copy(self):
        before = hashlib.sha256(self.live.read_bytes()).hexdigest()
        out = self.root / "logs"
        rc = nhl_overnight.main(["--db", str(self.live), "--repo", str(self.root), "--runs-root",
                                 str(self.root / "outputs"), "--out", str(out)])
        self.assertEqual(hashlib.sha256(self.live.read_bytes()).hexdigest(), before)
        stamp = next(out.iterdir())
        report = json.loads((stamp / "report.json").read_text())
        self.assertFalse(report["live_written"])
        run = report["steps"]["pin_runs"]["runs"][0]
        self.assertEqual((run["status"], run["verify"]), ("PASS", "MATCH"))
        self.assertEqual(len(run["excluded"]), 2)
        self.assertIn("gate", report["steps"])
        self.assertIn("reconcile", report["steps"])
        self.assertTrue(any("pin" in c and "2026-12-05" in c for c in report["morning_apply"]))
        self.assertTrue((stamp / "report.md").read_text().startswith("# NHL overnight rehearsal"))
        con = sqlite3.connect(stamp / "rehearsal.sqlite")
        self.assertEqual(con.execute("SELECT COUNT(*) FROM md_model_runs WHERE run_id LIKE 'NHL_V11_RESEARCH_%'")
                         .fetchone()[0], 1)
        con.close()
        con = sqlite3.connect(self.live)
        self.assertEqual(con.execute("SELECT COUNT(*) FROM md_model_runs").fetchone()[0], 0)
        con.close()
        self.assertIn(rc, (0, 1))

    def test_missing_live_db_fails_with_a_report(self):
        out = self.root / "logs2"
        rc = nhl_overnight.main(["--db", str(self.root / "nope.sqlite"), "--out", str(out)])
        self.assertEqual(rc, 1)
        self.assertIn("FAILED", next(out.iterdir()).joinpath("report.md").read_text())


if __name__ == "__main__":
    unittest.main()
