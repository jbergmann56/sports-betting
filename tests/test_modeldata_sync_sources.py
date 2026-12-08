import json
import tempfile
import unittest
import zipfile
from pathlib import Path

from gambling.modeldata import open_store
from gambling.modeldata import sync_sources as s


class SyncTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.store = open_store(self.root / "test.sqlite")
        self.addCleanup(self.store.con.close)
        self.data = b"game_id,model_p\n1,0.6\n2,0.4\n"
        self.plan = self.make_plan(self.data)

    def make_plan(self,data):
        p = self.root/"input.zip"
        with zipfile.ZipFile(p,"w") as z:
            z.writestr("scores.csv",data)
        plan = {"format":"modeldata-dataset-sync/1","datasets":[{
            "sport":"NFL","dataset":"nfl/research/test","domain":"predictions",
            "label":"v1","description":"synthetic research","archive":p.name,
            "archive_sha256":s.sha(p.read_bytes()),"member":"scores.csv",
            "sha256":s.sha(data),"rows":2,"columns":2,"sensitivity":"MODEL_INTERNAL"}]}
        path=self.root/"plan.json"
        path.write_text(json.dumps(plan))
        return s.load_plan(path)

    def test_staged_sync_and_idempotence(self):
        self.assertEqual(s.status(self.store,self.plan)[0]["status"],"MISSING")
        payloads,missing,conflicts=s.preflight(self.plan,self.root)
        self.assertFalse(missing or conflicts)
        authority=self.store.fetchall("SELECT * FROM model_release_status ORDER BY status_id")
        first=s.apply(self.store,payloads,"test")
        second=s.apply(self.store,payloads,"test")
        self.assertEqual(len(first["new"]),1)
        self.assertEqual(len(second["duplicates"]),1)
        self.assertEqual(s.status(self.store,self.plan)[0]["status"],"VERIFIED_STAGED")
        self.assertEqual(self.store.fetchall("SELECT * FROM model_release_status ORDER BY status_id"),authority)
        self.assertEqual(self.store.fetchone("SELECT COUNT(*) FROM md_dataset_rows")[0],2)

    def test_missing_and_checksum_conflict(self):
        p=self.root/"input.zip"
        p.write_bytes(b"bad")
        self.assertTrue(s.preflight(self.plan,self.root)[2])
        p.unlink()
        self.assertEqual(s.preflight(self.plan,self.root)[1],["input.zip"])

    def test_account_columns_rejected(self):
        plan=self.make_plan(b"ticket,amount\n1,2\n3,4\n")
        self.assertTrue(s.preflight(plan,self.root)[2])
        self.assertEqual(self.store.fetchone("SELECT COUNT(*) FROM md_source_files")[0],0)

    def test_version_conflict_atomic(self):
        payloads,_,_=s.preflight(self.plan,self.root)
        s.apply(self.store,payloads,"test")
        other=self.make_plan(b"game_id,model_p\n1,0.5\n2,0.5\n")
        candidate,_,_=s.preflight(other,self.root)
        with self.assertRaisesRegex(ValueError,"version conflict"):
            s.apply(self.store,candidate,"test")
        self.assertEqual(self.store.fetchone("SELECT COUNT(*) FROM md_source_files")[0],1)


if __name__=="__main__":
    unittest.main()
