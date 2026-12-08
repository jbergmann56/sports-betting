"""Research<->application synchronization controls (gambling.sync): read-only, never changes authority."""
import json
import sqlite3
import tempfile
import unittest
from pathlib import Path

from gambling import sync
from gambling.db.migrate import apply_migrations, connect

REPO = Path(__file__).resolve().parent.parent
SHA_A, SHA_B = "a" * 40, "b" * 40
INPUT = [{"name": "board.json", "sha256": "c" * 64}]


def _receipt(**over):
    r = {"decision_ref": "docs/research/decisions/x.md", "sport": "NBA", "release_id": "NBA_R3_20261029",
         "role": "CHALLENGER", "workflow_state": "IMPLEMENTED", "base_sha": SHA_A, "implementation_sha": SHA_B,
         "inputs": INPUT, "parity": {"fixture": "nba_consolidated_20261128", "status": "EXACT"}, "blockers": []}
    r.update(over)
    return r


class SyncTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.db = self.tmp / "gambling.sqlite"
        con = connect(self.db)
        apply_migrations(con)
        con.close()
        self.con = sqlite3.connect(self.db)
        self.con.row_factory = sqlite3.Row

    def tearDown(self):
        self.con.close()

    def test_preflight_reads_database_without_changing_it(self):
        before = self.db.read_bytes()
        report = sync.preflight(REPO, self.db, hash_db=True)
        self.assertEqual(report["registry_source"], "DATABASE")
        self.assertEqual(report["migrations"]["pending"], [])
        self.assertEqual(report["migrations"]["unknown_to_code"], [])
        self.assertTrue(any(r["role"] == "CHAMPION" for r in report["releases"]))
        self.assertEqual(self.db.read_bytes(), before)

    def test_preflight_flags_unknown_migration(self):
        self.con.execute("INSERT INTO schema_migrations VALUES (99,'from_elsewhere','x','2026-12-07')")
        self.con.commit()
        report = sync.preflight(REPO, self.db)
        self.assertEqual(report["migrations"]["unknown_to_code"], ["0099_from_elsewhere"])
        self.assertTrue(any("migrations this code lacks" in p for p in report["problems"]))

    def test_preflight_without_database_uses_code_registry(self):
        report = sync.preflight(REPO, self.tmp / "absent.sqlite")
        self.assertEqual(report["registry_source"], "CODE_MIGRATIONS_ONLY")
        self.assertIsNone(report["data"])

    def test_valid_receipt_never_changes_registry(self):
        status_before = self.con.execute("SELECT COUNT(*) FROM model_release_status").fetchone()[0]
        r = sync.build_receipt(_receipt(), self.con)
        self.assertEqual(r["registry_at_receipt"]["role"], "CHALLENGER")
        self.assertEqual(self.con.execute("SELECT COUNT(*) FROM model_release_status").fetchone()[0], status_before)

    def test_receipt_cannot_promote(self):
        with self.assertRaisesRegex(sync.SyncError, "never changes authority"):
            sync.build_receipt(_receipt(role="CHAMPION", workflow_state="APPROVED_DEPLOYED",
                                        approval_ref="docs/x.md"), self.con)

    def test_deployed_needs_approval_exact_parity_and_no_blockers(self):
        with self.assertRaises(sync.SyncError) as e:
            sync.build_receipt(_receipt(workflow_state="APPROVED_DEPLOYED", parity={"status": "NOT_RUN"},
                                        blockers=["x"]), self.con)
        msg = str(e.exception)
        for needle in ("approval_ref", "parity EXACT", "open blockers"):
            self.assertIn(needle, msg)

    def test_receipt_field_validation(self):
        with self.assertRaisesRegex(sync.SyncError, "40-character"):
            sync.build_receipt(_receipt(implementation_sha="abc"), self.con)
        with self.assertRaisesRegex(sync.SyncError, "SHA-256"):
            sync.build_receipt(_receipt(inputs=[{"name": "x", "sha256": "nope"}]), self.con)
        with self.assertRaisesRegex(sync.SyncError, "registered for NBA"):
            sync.build_receipt(_receipt(sport="NHL"), self.con)

    def test_unregistered_release_only_in_research_states(self):
        with self.assertRaisesRegex(sync.SyncError, "not registered"):
            sync.build_receipt(_receipt(release_id="NBA_EARLY_BLEND"), self.con)
        r = sync.build_receipt(_receipt(release_id="NBA_EARLY_BLEND", workflow_state="RESEARCH",
                                        parity={"status": "NOT_RUN"}), self.con)
        self.assertIsNone(r["registry_at_receipt"])

    def test_receipts_are_append_only_and_reconciled(self):
        repo = self.tmp / "repo"
        r = sync.build_receipt(_receipt(), self.con)
        sync.write_receipt(r, repo)
        with self.assertRaisesRegex(sync.SyncError, "append-only"):
            sync.write_receipt(r, repo)
        deployed = sync.build_receipt(_receipt(release_id="NBA_R4_V27_20261030", role="CHAMPION",
                                               workflow_state="APPROVED_DEPLOYED", approval_ref="docs/x.md"), self.con)
        sync.write_receipt(deployed, repo)
        report = sync.reconcile(repo, self.db)
        rows = {x["release_id"]: x for x in report["releases"]}
        self.assertEqual(rows["NBA_R3_20261029"]["workflow_state"], "IMPLEMENTED")
        self.assertEqual(rows["NBA_R4_V27_20261030"]["workflow_state"], "APPROVED_DEPLOYED")
        self.assertEqual(rows["NFL_REV2_CAL_SLATE_20261208"]["workflow_state"], "NO_RECEIPT")
        self.assertTrue(any("NFL_REV2_CAL_SLATE_20261208: scoring champion has no implementation receipt" == i
                            for i in report["issues"]))
        self.assertFalse(any(i.startswith("NBA_R4") for i in report["issues"]))
        self.assertIn("| NBA | `NBA_R3_20261029` | CHALLENGER", sync.reconcile_markdown(report))

    def test_role_drift_after_deployment_is_reported(self):
        repo = self.tmp / "repo2"
        sync.write_receipt(sync.build_receipt(_receipt(release_id="NBA_R4_V27_20261030", role="CHAMPION",
                                                       workflow_state="APPROVED_DEPLOYED", approval_ref="d.md"), self.con), repo)
        self.con.execute("INSERT INTO model_release_status (release_id, role, scoring_authority, wagering_authorized,"
                         " effective_from_utc, evidence_level, decision_source, recorded_utc) VALUES"
                         " ('NBA_R4_V27_20261030','RETIRED',0,0,'2099-01-01T00:00:00Z','DOCUMENTED','test','2099-01-01')")
        self.con.commit()
        issues = sync.reconcile(repo, self.db)["issues"]
        self.assertTrue(any("registry role is RETIRED" in i for i in issues), issues)

    def test_cli_reconcile_runs_on_code_registry(self):
        from gambling.cli import main
        from gambling.config import Paths
        self.assertIn(main(["sync", "reconcile", "--format", "json", "--db", str(self.tmp / "none.sqlite")],
                           paths=Paths(self.tmp)), (0, 1))


if __name__ == "__main__":
    unittest.main()
