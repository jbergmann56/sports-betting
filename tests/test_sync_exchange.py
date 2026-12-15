"""Package exchange (gambling.sync.exchange): the revised plan's five exchange acceptance tests, plus guards.

1. A ChatGPT package dropped in the inbox is imported by the importer with a receipt.
2. A Claude package is imported the same way.
3. A duplicate package adds nothing; a conflicting package is quarantined.
4. The outbox snapshot plus catalog rebuilds a pinned run's inputs.
5. Two rebuilds from the same snapshot give identical output hashes (the cross-assistant run itself
   happens outside CI; this proves the snapshot side is deterministic).
"""
from __future__ import annotations

import hashlib
import json
import sqlite3
import tempfile
import unittest
import zipfile
from pathlib import Path

from gambling.modeldata.store import open_store
from gambling.sync import exchange as ex

SCORES = b"game_id,model_p\n1,0.61\n2,0.44\n"


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


class ExchangeTests(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.root = Path(t.name)
        self.db = self.root / "gambling.sqlite"
        open_store(self.db).con.close()
        self.exchange = self.root / "exchange"
        ex.init_exchange(self.exchange)

    def package(self, pid, source="chatgpt", data=SCORES, dataset="nfl/research/exchange-test", label="v1",
                drop_archive=False):
        d = self.exchange / "inbox" / pid
        d.mkdir(parents=True)
        archive = d / "payload.zip"
        with zipfile.ZipFile(archive, "w") as z:
            z.writestr("scores.csv", data)
        manifest = {"format": "modeldata-dataset-sync/1", "package_id": pid, "source_system": source,
                    "created_utc": "2026-12-09T14:00:00+00:00", "release_ids": [],
                    "datasets": [{"sport": "NFL", "dataset": dataset, "domain": "predictions", "label": label,
                                  "description": "synthetic exchange test", "archive": "payload.zip",
                                  "archive_sha256": sha(archive.read_bytes()), "member": "scores.csv",
                                  "sha256": sha(data), "rows": data.count(b"\n") - 1, "columns": 2,
                                  "sensitivity": "MODEL_INTERNAL"}]}
        (d / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
        if drop_archive:
            archive.unlink()
        return d

    def receipt(self, pid):
        return json.loads((self.exchange / "receipts" / f"{pid}.receipt.json").read_text(encoding="utf-8"))

    def counts(self):
        con = sqlite3.connect(self.db)
        try:
            return {t: con.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
                    for t in ("md_source_files", "md_dataset_versions", "md_dataset_rows")}
        finally:
            con.close()

    # 1 + 2
    def test_chatgpt_and_claude_packages_import_with_receipts(self):
        self.package("chatgpt-nfl-20261209", "chatgpt")
        self.package("claude-nfl-20261209", "claude", data=b"game_id,model_p\n3,0.5\n", label="v2")
        dry = ex.pull(self.exchange, self.db, apply=False)
        self.assertEqual(dry["summary"], {"READY": 2})
        self.assertEqual(self.counts()["md_dataset_versions"], 0)  # check-only writes nothing
        self.assertFalse(any((self.exchange / "receipts").iterdir()))
        report = ex.pull(self.exchange, self.db, apply=True)
        self.assertEqual(report["summary"], {"IMPORTED": 2})
        for pid, src in (("chatgpt-nfl-20261209", "chatgpt"), ("claude-nfl-20261209", "claude")):
            r = self.receipt(pid)
            self.assertEqual((r["status"], r["source_system"], r["applied"]), ("IMPORTED", src, True))
            self.assertEqual(r["new"][0]["status"], "STAGED")
            self.assertFalse(r["model_promotion"])
        self.assertEqual(ex.status(self.exchange)["counts"], {"IMPORTED": 2})
        # a second pull skips receipted packages and adds nothing
        before = self.counts()
        again = ex.pull(self.exchange, self.db, apply=True)
        self.assertTrue(all(p.get("skipped") for p in again["packages"]))
        self.assertEqual(self.counts(), before)

    # 3
    def test_duplicate_adds_nothing_and_conflict_is_quarantined(self):
        self.package("chatgpt-first", "chatgpt")
        ex.pull(self.exchange, self.db, apply=True)
        before = self.counts()
        self.package("claude-same-content", "claude")  # identical bytes under another package id
        self.package("chatgpt-changed", "chatgpt", data=b"game_id,model_p\n1,0.99\n2,0.01\n")  # same label, new bytes
        report = ex.pull(self.exchange, self.db, apply=True)
        self.assertEqual(self.receipt("claude-same-content")["status"], "DUPLICATE")
        r = self.receipt("chatgpt-changed")
        self.assertEqual(r["status"], "QUARANTINED")
        self.assertTrue(r["conflicts"])
        self.assertEqual(self.counts(), before)
        # chatgpt-first is skipped (already receipted IMPORTED); the two new packages import nothing
        self.assertEqual(report["summary"], {"IMPORTED": 1, "DUPLICATE": 1, "QUARANTINED": 1})
        self.assertEqual([p["package_id"] for p in report["packages"] if p.get("skipped")], ["chatgpt-first"])

    def test_reused_package_id_with_new_content_is_quarantined(self):
        d = self.package("chatgpt-reuse", "chatgpt", drop_archive=True)
        first = ex.pull(self.exchange, self.db, apply=True)
        self.assertEqual(first["summary"], {"MISSING_DEPENDENCIES": 1})  # retried later, not final
        m = json.loads((d / "manifest.json").read_text(encoding="utf-8"))
        m["notes"] = "edited after drop"
        (d / "manifest.json").write_text(json.dumps(m), encoding="utf-8")
        second = ex.pull(self.exchange, self.db, apply=True)
        self.assertEqual(second["summary"], {"QUARANTINED": 1})
        self.assertTrue((self.exchange / "receipts" / "chatgpt-reuse.receipt.2.json").is_file())  # never overwritten

    def test_missing_files_are_retried_after_they_arrive(self):
        d = self.package("claude-late-file", "claude")
        payload = (d / "payload.zip").read_bytes()
        (d / "payload.zip").unlink()
        self.assertEqual(ex.pull(self.exchange, self.db, apply=True)["summary"], {"MISSING_DEPENDENCIES": 1})
        (d / "payload.zip").write_bytes(payload)
        self.assertEqual(ex.pull(self.exchange, self.db, apply=True)["summary"], {"IMPORTED": 1})

    def test_bad_manifest_is_quarantined(self):
        d = self.exchange / "inbox" / "chatgpt-bad"
        d.mkdir(parents=True)
        (d / "manifest.json").write_text(json.dumps({"format": "modeldata-dataset-sync/1", "package_id": "other"}))
        self.assertEqual(ex.pull(self.exchange, self.db, apply=True)["summary"], {"QUARANTINED": 1})

    # 4 + 5
    def test_outbox_snapshot_rebuilds_a_pinned_run_deterministically(self):
        self.package("chatgpt-run-input", "chatgpt")
        ex.pull(self.exchange, self.db, apply=True)
        s = open_store(self.db, migrate=False)
        try:
            vid, digest = s.fetchone("SELECT version_id, source_sha256 FROM md_dataset_versions")
            s.register_run("nfl-exchange-run", "REPLAY", [], {}, [], sport="NFL")
            s.pin_input("nfl-exchange-run", "inputs/scores.csv", "INPUT", digest, vid)
        finally:
            s.con.close()
        pushed = ex.push(self.exchange, self.db)
        snap = Path(pushed["path"])
        self.assertTrue(ex.verify_outbox(snap)["ok"])
        self.assertFalse(pushed["contains_account_data"])
        hashes = []
        for n in (1, 2):  # two independent rebuilds from the same outbox snapshot
            rebuild = self.root / f"rebuild{n}.sqlite"
            rebuild.write_bytes((snap / "gambling.sqlite").read_bytes())
            r = open_store(rebuild, migrate=False)
            try:
                files = r.materialize_run("nfl-exchange-run", self.root / f"run{n}")
            finally:
                r.con.close()
            hashes.append({p.name: sha(p.read_bytes()) for p in files})
        self.assertEqual(hashes[0], hashes[1])
        self.assertEqual(hashes[0], {"scores.csv": sha(SCORES)})
        self.assertIn(digest, (snap / "catalog.csv").read_text(encoding="utf-8"))
        self.assertEqual(ex.status(self.exchange)["latest_outbox"]["path"], str(snap))

    def test_push_refuses_account_databases_and_tampered_snapshots_fail_verify(self):
        acct = self.root / "accounts.sqlite"
        con = sqlite3.connect(acct)
        con.execute("CREATE TABLE raw_transactions (id TEXT)")
        con.close()
        with self.assertRaises(ex.ExchangeError):
            ex.push(self.exchange, acct)
        snap = Path(ex.push(self.exchange, self.db)["path"])
        with (snap / "catalog.csv").open("a", encoding="utf-8") as fh:
            fh.write("tampered\n")
        self.assertFalse(ex.verify_outbox(snap)["ok"])

    def test_push_redacts_account_pins_in_the_copy_only(self):
        import hashlib
        from gambling.modeldata.store import open_store
        data = b"quote_id,model_release_id,cash_pnl\nQ1,R,12.5\n"
        clean = b"quote_id,model_release_id,p_win\nQ1,R,0.55\n"
        store = open_store(self.db, migrate=False)
        try:
            with store.tx():
                bad = store.register_source(data, "betsheet_v1.csv", "MODEL_INTERNAL", "raw pin", "t")
                good = store.register_source(clean, "features.csv", "MODEL_INTERNAL", "view", "t")
                store.register_run("NFL_LIVE_RAW", "LIVE", [], {}, {}, sport="NFL")
                store.pin_input("NFL_LIVE_RAW", "betsheet_v1.csv", "EXPECTED_OUTPUT", bad)
                store.pin_input("NFL_LIVE_RAW", "features.csv", "EXPECTED_OUTPUT", good)
        finally:
            store.con.close()
        live_before = hashlib.sha256(self.db.read_bytes()).hexdigest()
        pushed = ex.push(self.exchange, self.db)
        self.assertEqual(hashlib.sha256(self.db.read_bytes()).hexdigest(), live_before)     # live untouched
        self.assertEqual([(r["run_id"], r["stage_path"]) for r in pushed["redacted_account_pins"]],
                         [("NFL_LIVE_RAW", "betsheet_v1.csv")])
        snap = Path(pushed["path"]) / "gambling.sqlite"
        self.assertNotIn(b"12.5", snap.read_bytes())                                      # physically gone
        self.assertTrue(ex.verify_outbox(Path(pushed["path"]))["ok"])
        con = sqlite3.connect(str(snap))
        try:
            self.assertEqual(con.execute("SELECT COUNT(*) FROM md_source_files WHERE sha256=?", (bad,)).fetchone()[0],
                             0)
            self.assertEqual(con.execute("SELECT COUNT(*) FROM md_run_inputs WHERE run_id='NFL_LIVE_RAW'").fetchone()[0],
                             1)
            with self.assertRaises(sqlite3.DatabaseError):                         # triggers restored
                con.execute("DELETE FROM md_source_files WHERE sha256=?", (good,))
        finally:
            con.close()

    def test_scan_reports_paths_and_account_values(self):
        con = sqlite3.connect(str(self.db))
        con.execute("CREATE TABLE side_notes (note TEXT)")
        con.execute("INSERT INTO side_notes VALUES (?)", (json.dumps({"x": {"cash_pnl": 12.5}}),))
        con.commit()
        self.assertTrue(any("account data" in p for p in ex.scan_database(con)))
        con.execute("DELETE FROM side_notes")
        con.execute("INSERT INTO side_notes VALUES (?)", (json.dumps({"actual_cash_pnl": ""}),))   # blank is fine
        con.commit()
        self.assertEqual(ex.scan_database(con), [])
        con.execute("INSERT INTO side_notes VALUES ('D:\\private\\x.csv')")
        con.commit()
        con.close()
        pushed = ex.push(self.exchange, self.db)       # personal app: published, with the leftover reported
        self.assertEqual(pushed["whole_database_scan"], "WARNINGS")
        self.assertTrue(any("private path" in w for w in pushed["scan_warnings"]))
        self.assertFalse(ex._filled_account({"actual_cash_pnl": None}))
        self.assertIsNotNone(ex.PRIVATE_PATH.search("C:/Users/x"))
        self.assertIsNone(ex.PRIVATE_PATH.search("https://raw.githubusercontent.com/x"))

    def test_operational_paths_are_reduced_in_the_copy(self):
        snap = self.root / "copy.sqlite"
        con = sqlite3.connect(str(snap))
        con.execute("CREATE TABLE fetch_runs (capture_dir TEXT)")
        con.execute("CREATE TRIGGER fetch_runs_no_update BEFORE UPDATE ON fetch_runs BEGIN SELECT RAISE(ABORT, 'x'); END")
        con.execute("INSERT INTO fetch_runs VALUES ('C:\\Github\\Sports-Betting\\data\\captures\\20261213T1')")
        con.commit()
        con.close()
        self.assertEqual(ex.redact_operational(snap), {"fetch_runs.capture_dir": 1})
        con = sqlite3.connect(str(snap))
        self.assertEqual(con.execute("SELECT capture_dir FROM fetch_runs").fetchone()[0], "20261213T1")
        with self.assertRaises(sqlite3.DatabaseError):
            con.execute("UPDATE fetch_runs SET capture_dir='y'")               # trigger restored
        con.close()
        self.assertEqual(json.loads(ex._clean_manifest(json.dumps(
            {"accounts": {"run_id": 6}, "run_id": "R", "inputs": {"schedule": {"path": "C:\\x", "sha256": "a"}}}))),
            {"inputs": {"schedule": {"sha256": "a"}}, "run_id": "R"})

    def test_package_verify_needs_no_database(self):
        d = self.package("claude-verify-only", "claude")
        self.assertTrue(ex.verify_package(d)["ok"])
        (d / "payload.zip").write_bytes(b"not a zip")
        self.assertFalse(ex.verify_package(d)["ok"])


if __name__ == "__main__":
    unittest.main()
