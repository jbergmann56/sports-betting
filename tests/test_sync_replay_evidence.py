"""Reconstruct a pinned run from an outbox snapshot and replay it (gambling.sync.replay_evidence).

Exchange acceptance test 5: both assistants replay the same snapshot and compare hashes. These tests prove the
Claude-side procedure: a snapshot that fails verification is refused, the snapshot file is never written, and the
golden NBA R4 Nov 12 run rebuilt from a snapshot reproduces the archived forecasts (normalized hash equal, raw hashes
differing only in the replay's own run-time files).
"""
from __future__ import annotations

import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from gambling.modeldata.store import open_store
from gambling.sync import exchange as ex
from gambling.sync import replay_evidence as rv
from tests.test_nba_adapter import MODEL_ENV


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


class Normalization(unittest.TestCase):
    def test_runtime_column_removed_and_rest_unchanged(self):
        a = b"x,Frozen_UTC,y\n1,2026-11-12T18:29:08Z,0.5\n"
        b = b"x,Frozen_UTC,y\n1,2026-12-21T04:41:47Z,0.5\n"
        self.assertEqual(rv.normalized_csv_sha256(a, ("Frozen_UTC",)), rv.normalized_csv_sha256(b, ("Frozen_UTC",)))
        self.assertEqual(rv.normalized_csv_sha256(a, ("Frozen_UTC",)), hashlib.sha256(b"x,y\n1,0.5\n").hexdigest())
        self.assertNotEqual(rv.normalized_csv_sha256(a, ()), rv.normalized_csv_sha256(b, ()))

    def test_value_change_outside_runtime_columns_changes_the_hash(self):
        a = b"x,Frozen_UTC\n1,t1\n"
        b = b"x,Frozen_UTC\n2,t1\n"
        self.assertNotEqual(rv.normalized_csv_sha256(a, ("Frozen_UTC",)), rv.normalized_csv_sha256(b, ("Frozen_UTC",)))


class SnapshotGuards(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.root = Path(t.name)
        self.db = self.root / "gambling.sqlite"
        s = open_store(self.db)
        try:
            digest = s.register_source(b"a,b\n1,2\n", "x.csv", "MODEL_INTERNAL", "test", "test")
            s.register_run("TEST_RUN", "REPLAY", [], {}, [], sport="NFL")
            s.pin_input("TEST_RUN", "inputs/x.csv", "INPUT", digest)
        finally:
            s.con.close()
        self.snap = Path(ex.push(self.root / "exchange", self.db)["path"])

    def test_lists_pinned_runs_read_only(self):
        before = sha(self.snap / "gambling.sqlite")
        self.assertEqual(rv.list_runs(self.snap), [{"run_id": "TEST_RUN", "run_kind": "REPLAY", "sport": "NFL", "pins": 1}])
        self.assertEqual(sha(self.snap / "gambling.sqlite"), before)

    def test_unknown_run_and_unsupported_kind_are_refused_without_writing_the_snapshot(self):
        before = sha(self.snap / "gambling.sqlite")
        with self.assertRaises(rv.ReplayError):
            rv.replay_from_snapshot(self.snap, "NOPE", self.root / "w1")
        with self.assertRaises(rv.ReplayError):
            rv.replay_from_snapshot(self.snap, "TEST_RUN", self.root / "w2")
        self.assertEqual(sha(self.snap / "gambling.sqlite"), before)

    def test_tampered_snapshot_is_refused(self):
        (self.snap / "catalog.csv").write_text("tampered\n", encoding="utf-8")
        with self.assertRaises(rv.ReplayError):
            rv.replay_from_snapshot(self.snap, "TEST_RUN", self.root / "w3")


@unittest.skipUnless(MODEL_ENV, "model environment not installed (requirements-models.txt)")
class GoldenNbaFromSnapshot(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from gambling.modeldata.golden import import_golden
        cls.tmp = tempfile.TemporaryDirectory()
        root = Path(cls.tmp.name)
        db = root / "gambling.sqlite"
        s = open_store(db)
        try:
            import_golden(s)
        finally:
            s.con.close()
        cls.snap = Path(ex.push(root / "exchange", db)["path"])
        cls.before = sha(cls.snap / "gambling.sqlite")
        cls.ev = [rv.replay_from_snapshot(cls.snap, "NBA_R4_20261112", root / f"run{n}") for n in (1, 2)]

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_replay_passes_and_pins_verify(self):
        for ev in self.ev:
            self.assertEqual(ev["replay"]["status"], "PASSED")
            self.assertEqual(ev["run"]["release_ids"], ["NBA_R4_V27_20261030"])
            self.assertIn("4a72884d528e0d13796c7da543abfb1a60157823511e58551bb12807d5ba96c9",
                          {p["sha256"] for p in ev["pinned_inputs"]})
            self.assertEqual(ev["authority_changes"], "none")
        self.assertEqual(sha(self.snap / "gambling.sqlite"), self.before)

    def test_normalized_forecasts_equal_the_archived_expected_output(self):
        for ev in self.ev:
            produced = ev["replay"]["produced_files"]["out/forecasts.csv"]["normalized_sha256"]
            self.assertEqual(produced, ev["replay"]["expected_outputs"]["expected/forecasts.csv"]["normalized_sha256"])

    def test_two_replays_differ_only_in_run_time_files(self):
        a, b = (e["replay"]["produced_files"] for e in self.ev)
        self.assertEqual(set(a), set(b))
        self.assertEqual({k for k in a if a[k]["sha256"] != b[k]["sha256"]},
                         {"out/forecasts.csv", "out/OUTPUT_HASHES.json"})
        self.assertEqual(a["out/forecasts.csv"]["normalized_sha256"], b["out/forecasts.csv"]["normalized_sha256"])

    def test_evidence_file_written_and_parity_not_claimed(self):
        ev = json.loads((Path(self.tmp.name) / "run1" / "REPLAY_EVIDENCE.json").read_text(encoding="utf-8"))
        self.assertTrue(ev["parity_claim"].startswith("none"))


if __name__ == "__main__":
    unittest.main()
