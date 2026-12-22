"""Migration 0016: NCAABB V4 champion confirmed by the user; history preserved, nothing else changes."""
import tempfile
import unittest
from pathlib import Path

from gambling.db.migrate import apply_migrations, connect

V4 = "NCAABB_V4_PROD_THROUGH2025"


class V4Confirmation(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.con = connect(Path(self.tmp.name) / "g.sqlite")
        apply_migrations(self.con)

    def tearDown(self):
        self.con.close()
        self.tmp.cleanup()

    def rows(self):
        return self.con.execute(
            "SELECT role, scoring_authority, wagering_authorized, effective_from_utc, evidence_level "
            "FROM model_release_status WHERE release_id = ? ORDER BY julianday(effective_from_utc), status_id", (V4,)
        ).fetchall()

    def test_original_inferred_row_is_kept_and_a_confirmed_row_is_added(self):
        first, second = self.rows()
        self.assertEqual(tuple(first), ("CHAMPION", 1, 1, "2026-10-06T05:00:00+00:00", "INFERRED"))
        self.assertEqual(tuple(second), ("CHAMPION", 1, 1, "2026-12-16T00:39:00+00:00", "USER_CONFIRMED"))

    def test_current_status_is_the_confirmed_row_with_unchanged_authority(self):
        row = self.con.execute("SELECT role, scoring_authority, wagering_authorized, evidence_level "
                               "FROM current_release_status WHERE release_id = ?", (V4,)).fetchone()
        self.assertEqual(tuple(row), ("CHAMPION", 1, 1, "USER_CONFIRMED"))

    def test_earlier_quote_times_still_resolve_to_the_inferred_row(self):
        row = self.con.execute(
            "SELECT evidence_level FROM release_status_history WHERE release_id = ? "
            "AND julianday(effective_from_utc) <= julianday('2026-11-06T12:00:00+00:00') "
            "AND (effective_until_utc IS NULL OR julianday(effective_until_utc) > julianday('2026-11-06T12:00:00+00:00'))",
            (V4,)).fetchone()
        self.assertEqual(row[0], "INFERRED")

    def test_no_other_release_changed(self):
        others = dict(self.con.execute(
            "SELECT release_id, COUNT(*) FROM model_release_status WHERE release_id LIKE 'NCAABB%' GROUP BY release_id").fetchall())
        self.assertEqual(others[V4], 2)
        self.assertEqual(others["NCAABB_V5_PROSPECTIVE_SHADOW"], 1)
        shadow = self.con.execute("SELECT role, wagering_authorized FROM current_release_status "
                                  "WHERE release_id = 'NCAABB_V5_PROSPECTIVE_SHADOW'").fetchone()
        self.assertEqual(tuple(shadow), ("SHADOW", 0))


if __name__ == "__main__":
    unittest.main()
