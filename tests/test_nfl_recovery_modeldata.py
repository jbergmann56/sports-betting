"""Integration tests against the actual shared modeldata Store, using synthetic R2-shaped evidence."""
import io
import json
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch

from gambling.modeldata import open_store, ModelDataError
from gambling.modeldata import nfl_recovery as n

def fixture():
    files = {
        "inputs/history.csv": b"game_id,season,week\n1,2026,10\n",
        "inputs/quotes.csv": b"game_key,bet,line\nW12,A +3.5,3.5\n",
        "inputs/week11_quotes.csv": b"game_key,bet,line\nW11,B +1.5,1.5\n",
        "inputs/research_push_proxy.csv": b"proxy\n0.01\n",
        "expected/summary.json": b'{"week":12}',
        "expected/week11_summary.json": b'{"week":11}',
    }
    files.update({f"frozen/test_{i}.txt": f"test source {i}".encode() for i in range(17)})
    manifest = {"status": "PROVISIONAL_NOT_CERTIFIED", "production_authority": False,
                "files": {k: {"sha256": n.digest(v), "bytes": len(v)} for k,v in files.items()}}
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w") as z:
        for k,v in files.items():
            z.writestr(k,v)
        z.writestr("README.md","Synthetic test evidence")
        z.writestr("manifest.json",json.dumps(manifest))
    return out.getvalue()

class NFLRecoveryTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.store = open_store(self.root / "gambling.sqlite")
        self.addCleanup(self.store.con.close)
        self.raw = fixture()
        self.archive = self.root / n.ARCHIVE
        self.archive.write_bytes(self.raw)
        patcher = patch.object(n, "SHA256", n.digest(self.raw))
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_staging_and_duplicate_reconciliation(self):
        before = self.store.fetchall("SELECT * FROM model_release_status")
        first = n.stage(self.store, self.archive)
        self.assertEqual((first["files_found"], first["new_sources"], first["new_versions"],
                          first["new_runs"], first["new_pins"]), (26,26,3,2,47))
        second = n.stage(self.store, self.archive)
        self.assertEqual((second["new_sources"], second["duplicates_skipped"], second["new_versions"],
                          second["new_runs"], second["new_pins"], second["existing_pins"]), (0,26,0,0,0,47))
        self.assertEqual(self.store.fetchall("SELECT * FROM model_release_status"), before)
        self.assertEqual(self.store.fetchall("SELECT DISTINCT status FROM md_dataset_version_status"), [("STAGED",)])
        self.assertEqual(self.store.fetchall("SELECT DISTINCT run_kind FROM md_model_runs"), [("RESEARCH",)])

    def test_materialize_both_slates(self):
        n.stage(self.store, self.archive)
        for week, run_id in n.RUNS.items():
            dest = self.root / str(week)
            self.store.materialize_run(run_id,dest)
            self.assertEqual((dest / n.ARCHIVE).read_bytes(),self.raw)
            for path, (_, sha) in n.pins_for(week,n.verified_members(self.raw)).items():
                self.assertEqual(n.digest((dest/path).read_bytes()),sha)
        self.assertFalse((self.root/"11"/"inputs/quotes.csv").exists())
        self.assertFalse((self.root/"12"/"inputs/week11_quotes.csv").exists())

    def test_bad_checksum_has_no_writes(self):
        self.archive.write_bytes(self.raw+b"x")
        with self.assertRaisesRegex(ModelDataError,"checksum mismatch"):
            n.stage(self.store,self.archive)
        self.assertEqual(self.store.fetchone("SELECT COUNT(*) FROM md_source_files"),(0,))

    def test_conflict_rolls_back(self):
        run_id=n.RUNS[11]
        self.store.register_run(run_id,"RESEARCH",n.RELEASES,{},{"wrong":True},sport="NFL")
        with self.assertRaisesRegex(ModelDataError,"Conflicting run metadata"):
            n.stage(self.store,self.archive)
        self.assertEqual(self.store.fetchone("SELECT COUNT(*) FROM md_source_files"),(0,))
        self.assertEqual(self.store.fetchone("SELECT COUNT(*) FROM md_dataset_versions"),(0,))
