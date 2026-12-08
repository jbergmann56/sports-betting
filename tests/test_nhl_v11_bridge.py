"""Public-safe tests: synthetic archive and in-memory store; no personal records."""
import hashlib
import io
import json
import tempfile
import unittest
import zipfile
from contextlib import contextmanager
from pathlib import Path
from unittest.mock import patch

from gambling.betsheets.nhl import v11_bridge as v11


class FakeStore:
    def __init__(self):
        self.sources = {}

    @contextmanager
    def tx(self):
        old = self.sources.copy()
        try:
            yield
        except BaseException:
            self.sources = old
            raise

    def fetchone(self, sql, params):
        return (params[0],) if params[0] in self.sources else None

    def register_source(self, data, name, sensitivity, provenance, actor):
        digest = v11.sha(data)
        self.sources[digest] = data
        return digest

    def read_source(self, digest):
        return self.sources[digest]


class TestV11Bridge(unittest.TestCase):
    def archive(self, root, *, tamper_member=False):
        members = {name: name.encode() for name in v11.MODEL_FILES}
        members.update({"fixture/%03d" % n: str(n).encode() for n in range(153)})
        manifest = json.dumps({"sha256": {n: v11.sha(b) for n, b in members.items()}}).encode()
        if tamper_member:
            members["fixture/000"] = b"wrong"
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w") as z:
            for n, b in members.items():
                z.writestr(v11.PACKAGE + "/" + n, b)
            z.writestr(v11.PACKAGE + "/AUTHORITY_MANIFEST.json", manifest)
        path = root / "synthetic.zip"
        path.write_bytes(buf.getvalue())
        return path, v11.sha(buf.getvalue()), v11.sha(manifest)

    def test_verified_manifest(self):
        with tempfile.TemporaryDirectory() as d:
            path, archive_sha, manifest_sha = self.archive(Path(d))
            with patch.object(v11, "ZIP_SHA", archive_sha), patch.object(v11, "MANIFEST_SHA", manifest_sha):
                self.assertEqual(len(v11.verified_members(path)), 162)

    def test_archive_digest_mismatch(self):
        with tempfile.TemporaryDirectory() as d:
            path, _, _ = self.archive(Path(d))
            with self.assertRaisesRegex(ValueError, "archive SHA"):
                v11.verified_members(path)

    def test_member_digest_mismatch(self):
        with tempfile.TemporaryDirectory() as d:
            path, archive_sha, manifest_sha = self.archive(Path(d), tamper_member=True)
            with patch.object(v11, "ZIP_SHA", archive_sha), patch.object(v11, "MANIFEST_SHA", manifest_sha):
                with self.assertRaisesRegex(ValueError, "member SHA"):
                    v11.verified_members(path)

    def test_registration_idempotent_and_private_boundary(self):
        store = FakeStore()
        members = {name: name.encode() for name in v11.MODEL_FILES}
        members["ledgers/actual.csv"] = b"not for registration"
        members["state/actual.sqlite"] = b"not for registration"
        members["source_archives/archive.zip"] = b"not for registration"
        first = v11.register_models(store, members, "test")
        second = v11.register_models(store, members, "test")
        self.assertEqual(len(first["new"]), 8)
        self.assertEqual(len(second["duplicates"]), 8)
        self.assertEqual(len(store.sources), 8)
        self.assertFalse(first["model_promotion"])

    def test_resolve_models_from_shared_store(self):
        store = FakeStore()
        members = {name: name.encode() for name in v11.MODEL_FILES}
        v11.register_models(store, members, "test")
        self.assertEqual(v11.resolve_models(store, members), members)
        store.sources[v11.sha(members[v11.MODEL_FILES[0]])] = b"corrupt"
        with self.assertRaisesRegex(ValueError, "shared modeldata mismatch"):
            v11.resolve_models(store, members)

    def test_real_migrated_store_roundtrip(self):
        from gambling.modeldata import open_store
        with tempfile.TemporaryDirectory() as d:
            store = open_store(Path(d) / "gambling.sqlite")
            try:
                releases_before = store.fetchall("SELECT * FROM model_releases ORDER BY release_id")
                statuses_before = store.fetchall("SELECT * FROM model_release_status ORDER BY status_id")
                members = {name: (name.encode() + b"x" * 1100000
                           if i == 0 else name.encode()) for i, name in enumerate(v11.MODEL_FILES)}
                members["ledgers/actual.csv"] = b"synthetic forbidden account evidence"
                first = v11.register_models(store, members, "synthetic-test")
                second = v11.register_models(store, members, "synthetic-test")
                self.assertEqual(len(first["new"]), 8)
                self.assertEqual(len(second["duplicates"]), 8)
                self.assertEqual(v11.resolve_models(store, members), members)
                self.assertEqual(store.fetchone("SELECT COUNT(*) FROM md_source_files")[0], 8)
                self.assertEqual(store.fetchone("SELECT SUM(chunk_count) FROM md_source_files")[0], 9)
                self.assertEqual(store.fetchall("SELECT * FROM model_releases ORDER BY release_id"), releases_before)
                self.assertEqual(store.fetchall("SELECT * FROM model_release_status ORDER BY status_id"), statuses_before)
                self.assertEqual(store.fetchone("PRAGMA integrity_check")[0], "ok")
            finally:
                store.con.close()

    def test_failed_import_is_atomic(self):
        store = FakeStore()
        members = {name: name.encode() for name in v11.MODEL_FILES[:-1]}
        with self.assertRaises(KeyError):
            v11.register_models(store, members, "test")
        self.assertEqual(store.sources, {})

    def test_distinct_databases(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "same.sqlite"
            with self.assertRaisesRegex(ValueError, "separate"):
                v11.run_daily({}, date="2026-11-23", board=p, source="test",
                              nhl_db=p, accounts_db=p, output=Path(d) / "out")


if __name__ == "__main__":
    unittest.main()
