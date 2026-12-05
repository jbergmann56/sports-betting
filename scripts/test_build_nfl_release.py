import hashlib
import io
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch
import zipfile
import build_nfl_release as b


def zipped(files):
    f = io.BytesIO()
    with zipfile.ZipFile(f, 'w') as z:
        for name, data in files.items():
            z.writestr(name, data)
    return f.getvalue()


class ReleaseTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.repo = self.root / 'repo'
        self.repo.mkdir()
        def git(*args):
            return subprocess.check_output(['git', '-C', str(self.repo), *args], stderr=subprocess.DEVNULL).decode().strip()
        self.git = git
        git('init'); git('config','user.email','test@example.invalid'); git('config','user.name','Test')
        self.source = b'print("fixture")\n'
        (self.repo/'main.py').write_bytes(self.source)
        git('add','.');git('commit','-m','source')
        commit = git('rev-parse','HEAD')
        f = b'frozen fixture'
        base = zipped({'authority.zip':f})
        cp56 = zipped({'ledger.csv':b'a,b\n'})
        files = {'baseline/NFL_MANUAL_RESEARCH_RELEASE_CHECKPOINT50.zip':base,'baseline/NFL_SCORING_ARCHIVE_CHECKPOINT56.zip':cp56}
        recovery = zipped({**files, 'manifest.json':json.dumps({'files':{k:b.digest(v) for k,v in files.items()}})})
        self.recovery = self.root/'recovery.zip'; self.recovery.write_bytes(recovery)
        self.index = {'schema':'NFL_PLAN_A_RELEASE_INDEX_V1','production_authority':False,'wagering_authorized':False,'source_commit':commit,'source_blob_sha1':{'main.py':b.blob(self.source)},'baseline_archives':[{'filename':k.split('/')[-1],'sha256':b.digest(v)} for k,v in files.items()],'frozen_authority':{'archive_member':'authority.zip','sha256':b.digest(f)}}
        self.index_path = self.repo/b.INDEX_PATH; self.index_path.parent.mkdir(parents=True)
        self.pin_index()
        self.output = self.root/'out.zip'
    def pin_index(self):
        raw = json.dumps(self.index).encode(); self.index_path.write_bytes(raw)
        self.git('add','.');self.git('commit','-m','index')
        p=patch.multiple(b,INDEX_REV=self.git('rev-parse','HEAD'),INDEX_BLOB=b.blob(raw),RECOVERY_SHA=b.digest(self.recovery.read_bytes()));p.start();self.addCleanup(p.stop)
    def test_build_and_verify(self):
        result=b.build(self.repo,self.recovery,self.output)
        self.assertEqual(result,b.verify(self.output));self.assertEqual(result['verified_source_files'],1)
        with zipfile.ZipFile(self.output) as z:self.assertEqual(z.read('source/main.py'),self.source)
    def test_worktree_changes_ignored(self):
        (self.repo/'main.py').write_bytes(b'uncommitted')
        b.build(self.repo,self.recovery,self.output)
        with zipfile.ZipFile(self.output) as z:self.assertEqual(z.read('source/main.py'),self.source)
    def test_bad_source_pin(self):
        self.index['source_blob_sha1']['main.py']='0'*40;self.pin_index()
        with self.assertRaisesRegex(ValueError,'Source blob mismatch'):b.build(self.repo,self.recovery,self.output)
        self.assertFalse(self.output.exists())
    def test_bad_recovery(self):
        self.recovery.write_bytes(b'bad')
        with self.assertRaisesRegex(ValueError,'Recovery bundle checksum mismatch'):b.build(self.repo,self.recovery,self.output)
        self.assertFalse(self.output.exists())
    def test_no_overwrite(self):
        self.output.write_bytes(b'existing')
        with self.assertRaisesRegex(ValueError,'Output already exists'):b.build(self.repo,self.recovery,self.output)
        self.assertEqual(self.output.read_bytes(),b'existing')
    def test_modified_payload(self):
        b.build(self.repo,self.recovery,self.output)
        with zipfile.ZipFile(self.output) as z:files={k:z.read(k) for k in z.namelist()}
        files['source/main.py']=b'changed'
        self.output.write_bytes(zipped(files))
        with self.assertRaisesRegex(ValueError,'Payload mismatch'):b.verify(self.output)
    def test_missing_git_object(self):
        self.index['source_commit']='0'*40;self.pin_index()
        with self.assertRaises(subprocess.CalledProcessError):b.build(self.repo,self.recovery,self.output)
        self.assertFalse(self.output.exists())

if __name__=='__main__':unittest.main()
