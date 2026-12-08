"""Migration 0010: NBA R3 artifact recovery + V3 full-market registration, append-only, no authority change."""
import sqlite3
import tempfile
import unittest
from pathlib import Path

from gambling.db.migrate import apply_migrations, connect
from gambling.db.models import current_releases, release_detail, verify_artifacts
from gambling.models.nba import fullmarket as fm

R4, R3, V3 = fm.RELEASE_ID["R4"], fm.RELEASE_ID["R3"], fm.V3_RELEASE_ID


def _db(directory, upto=None):
    con = connect(Path(directory) / "g.sqlite")
    if upto is None:
        apply_migrations(con)
    else:   # migrations up to and including ``upto`` only
        src = Path(__file__).resolve().parents[1] / "gambling" / "db" / "migrations"
        sub = Path(directory) / "mig"
        sub.mkdir()
        for p in sorted(src.glob("*.sql")):
            if int(p.name[:4]) <= upto:
                (sub / p.name).write_bytes(p.read_bytes())
        apply_migrations(con, sub)
    return con


class Migration0010(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.con = _db(self.tmp.name)
        self.addCleanup(self.con.close)

    def test_r3_artifacts_registered_and_verified(self):
        res = {r["release_id"]: r for r in verify_artifacts(self.con)["releases"]}
        self.assertEqual(res[R3]["status"], "VERIFIED")
        self.assertEqual(len(res[R3]["files"]), 10)
        self.assertEqual(res[R3]["artifact_status"], "COMPLETE")
        self.assertEqual(res[V3]["status"], "VERIFIED")
        pin = self.con.execute("SELECT sha256 FROM model_release_artifacts WHERE release_id = ? AND location = ?",
                               (R3, "legacy_models/nba_r3/RELEASE_HASHES.json")).fetchone()[0]
        self.assertEqual(pin, fm.PINNED_MANIFEST["R3"])
        pin4 = self.con.execute("SELECT sha256 FROM model_release_artifacts WHERE release_id = ? AND location = ?",
                                (R4, "legacy_models/nba_r4/RELEASE_HASHES.json")).fetchone()[0]
        self.assertEqual(pin4, fm.PINNED_MANIFEST["R4"])

    def test_registered_status_kept_effective_status_complete(self):
        reg = self.con.execute("SELECT artifact_status FROM model_releases WHERE release_id = ?", (R3,)).fetchone()[0]
        self.assertEqual(reg, "ARTIFACTS_MISSING")          # original row untouched
        cur = {r["release_id"]: r for r in current_releases(self.con, "NBA")}
        self.assertEqual(cur[R3]["artifact_status"], "COMPLETE")
        self.assertEqual(release_detail(self.con, R3)["artifact_status_history"][0]["artifact_status"], "COMPLETE")

    def test_authority_unchanged_for_r4_and_r3_v3_shadow(self):
        with tempfile.TemporaryDirectory() as d:
            before = _db(d, upto=9)
            q = ("SELECT release_id, role, scoring_authority, wagering_authorized, effective_from_utc, decision_source "
                 "FROM model_release_status WHERE release_id IN (?, ?) ORDER BY status_id")
            old = before.execute(q, (R4, R3)).fetchall()
            before.close()
        self.assertEqual([tuple(r) for r in self.con.execute(q, (R4, R3)).fetchall()], [tuple(r) for r in old])
        cur = {r["release_id"]: r for r in current_releases(self.con, "NBA")}
        self.assertEqual((cur[R4]["role"], cur[R4]["wagering_authorized"]), ("CHAMPION", 1))
        self.assertEqual((cur[R3]["role"], cur[R3]["scoring_authority"], cur[R3]["wagering_authorized"]),
                         ("CHALLENGER", 0, 0))
        self.assertEqual((cur[V3]["role"], cur[V3]["scoring_authority"], cur[V3]["wagering_authorized"]),
                         ("SHADOW", 0, 0))

    def test_artifact_status_history_is_append_only(self):
        for sql in ("UPDATE model_release_artifact_status SET artifact_status = 'PARTIAL'",
                    "DELETE FROM model_release_artifact_status",
                    "UPDATE model_releases SET artifact_status = 'COMPLETE' WHERE release_id = 'NBA_R3_20261029'"):
            with self.subTest(sql=sql), self.assertRaises(sqlite3.DatabaseError):
                self.con.execute(sql)


if __name__ == "__main__":
    unittest.main()
