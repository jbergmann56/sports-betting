"""Data gate (gambling.modeldata.gate): read-only, and each check fails when it should."""
from __future__ import annotations

import contextlib
import io
import json
import sqlite3
import tempfile
import unittest
from pathlib import Path

from gambling.modeldata import __main__ as cli
from gambling.modeldata.gate import file_sha256, run_gate
from gambling.modeldata.store import open_store

BASE = (b"game_key,date,home,away,home_pts,away_pts\n"
        b"g1,2026-11-01,A,B,100,90\n"
        b"g2,2026-11-02,C,D,101,99\n")
DELTA1 = b"game_key,date,home,away,home_pts,away_pts\ng3,2026-11-03,E,F,88,87\n"
DELTA2 = b"game_key,date,home,away,home_pts,away_pts\ng2,2026-11-02,C,D,102,99\ng4,2026-11-04,G,H,95,96\n"


def build(path: Path) -> None:
    """A small NBA growing master: FULL base plus two APPEND versions, all published."""
    s = open_store(path)
    try:
        sha = s.register_source(BASE, "hist.csv", "PUBLIC_MARKET", "unit test", "tester")
        s.ensure_dataset("nba/history", "results", "NBA", "test master")
        v1 = s.import_version("nba/history", "base", sha, "csv", "tester",
                              available_from_utc="2026-11-02T12:00:00+00:00", key_columns=["game_key"])
        s.set_status(v1, "PUBLISHED", "test", "tester")
        s.append_file("nba/history", DELTA1, "d1.csv", "tester", "unit test",
                      available_from_utc="2026-11-03T12:00:00+00:00", label="d1")
        s.append_file("nba/history", DELTA2, "d2.csv", "tester", "unit test",
                      available_from_utc="2026-11-04T12:00:00+00:00", label="d2")
    finally:
        s.con.close()


class GateTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.db = Path(self.tmp.name) / "gambling.sqlite"
        build(self.db)

    def edit(self, sql: str, params=()):
        """Simulate out-of-band damage: the store's append-only triggers are bypassed on purpose."""
        con = sqlite3.connect(self.db)
        try:
            for (name,) in con.execute("SELECT name FROM sqlite_master WHERE type = 'trigger' AND tbl_name LIKE 'md_%'"):
                con.execute(f'DROP TRIGGER "{name}"')
            con.execute(sql, params)
            con.commit()
        finally:
            con.close()

    def checks(self, report):
        out = {c["check"]: c["status"] for c in report["checks"]}
        for d in report["datasets"]:
            out.update({c["check"]: c["status"] for c in d["checks"]})
        return out

    def test_clean_store_passes_and_database_is_not_written(self):
        before = file_sha256(self.db)
        r = run_gate(self.db, sport="NBA")
        self.assertEqual(r["status"], "PASS_WITHOUT_RUN_PINS")
        self.assertEqual(file_sha256(self.db), before)
        self.assertTrue(r["database"]["unchanged"])
        c = self.checks(r)
        for name in ("lossless", "idempotent_reimport", "point_in_time", "source_integrity", "authority_unchanged"):
            self.assertEqual(c[name], "PASS", name)
        self.assertEqual(c["run_pins"], "NOT_STARTED")
        ds = r["datasets"][0]
        self.assertEqual((ds["versions"], ds["rows"], ds["master_records"]), (3, 5, 4))  # g2 superseded once
        self.assertEqual(r["authority_changes"], "none")
        self.assertEqual(r["imported"], 0)

    def test_corrupted_source_bytes_fail_source_integrity(self):
        self.edit("UPDATE md_source_file_chunks SET data = ? WHERE chunk_no = 0 AND sha256 = "
                  "(SELECT source_sha256 FROM md_dataset_versions WHERE version_label = 'base')", (b"tampered",))
        r = run_gate(self.db, sport="NBA")
        self.assertEqual(r["status"], "FAIL")
        self.assertIn("source_integrity", r["failed_checks"])

    def test_altered_row_fails_lossless(self):
        self.edit("UPDATE md_dataset_rows SET row_sha256 = 'x' WHERE row_no = 0 AND version_id = 1")
        r = run_gate(self.db, sport="NBA")
        self.assertIn("lossless", r["failed_checks"])

    def test_version_visible_before_its_time_fails_point_in_time(self):
        # the second append claims availability before the base existed
        self.edit("UPDATE md_dataset_versions SET available_from_utc = '2026-10-01T00:00:00+00:00' "
                  "WHERE version_label = 'd2'")
        r = run_gate(self.db, sport="NBA")
        self.assertIn("point_in_time", r["failed_checks"])

    def test_run_pins_materialize_from_the_database(self):
        s = open_store(self.db, migrate=False)
        try:
            vid, sha = s.fetchone("SELECT version_id, source_sha256 FROM md_dataset_versions "
                                  "WHERE version_label = 'base'")
            s.register_run("nba-test-run", "REPLAY", [], {}, [], sport="NBA")
            s.pin_input("nba-test-run", "inputs/history.csv", "INPUT", sha, vid)
        finally:
            s.con.close()
        r = run_gate(self.db, sport="NBA")
        self.assertEqual(r["status"], "PASS")
        pins = next(c for c in r["checks"] if c["check"] == "run_pins")
        self.assertEqual((pins["runs"], pins["pinned_files"]), (1, 1))

    def test_sport_without_datasets_is_not_started(self):
        self.assertEqual(run_gate(self.db, sport="NHL")["status"], "NOT_STARTED")

    def test_cli_writes_reports_and_never_overwrites(self):
        out = Path(self.tmp.name) / "reports"
        with contextlib.redirect_stdout(io.StringIO()) as buf:
            code = cli.main(["--db", str(self.db), "gate", "--sport", "NBA", "--out", str(out)])
        self.assertEqual(code, 0)
        self.assertIn("PASS_WITHOUT_RUN_PINS", buf.getvalue())
        files = sorted(p.suffix for p in out.iterdir())
        self.assertEqual(files, [".json", ".md"])
        report = json.loads(next(out.glob("*.json")).read_text(encoding="utf-8"))
        self.assertEqual(report["sport"], "NBA")


if __name__ == "__main__":
    unittest.main()
