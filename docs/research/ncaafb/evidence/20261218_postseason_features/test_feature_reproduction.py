import gzip,json,shutil,tempfile,unittest
from pathlib import Path
from feature_reproduction import audit

ARCHIVE=next(Path('inputs').rglob('*.zip'))

class FeatureTests(unittest.TestCase):
    def test_full_source_reproduction(self):
        with tempfile.TemporaryDirectory() as d:
            result=audit(Path('recovered'),ARCHIVE,Path(d)/'out')
        self.assertEqual((result['rows'],result['training_rows'],result['holdout_rows']),(393,274,119))
        self.assertEqual(len(result['sources']),160)
        self.assertLess(max(max(x['errors'].values()) for x in result['seasons']),1e-10)
        self.assertEqual(result['model_fits'],0)
    def test_source_receipt_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)/'sources';shutil.copytree('recovered',root)
            path=root/'2015_1.json.receipt';path.write_bytes(path.read_bytes()+b' ')
            with self.assertRaisesRegex(ValueError,'changed source receipt'):
                audit(root,ARCHIVE,Path(d)/'out')
    def test_source_bytes_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)/'sources';shutil.copytree('recovered',root)
            path=root/'2015_1.json.gz'
            path.write_bytes(gzip.compress(gzip.decompress(path.read_bytes())+b' '))
            with self.assertRaises(ValueError):audit(root,ARCHIVE,Path(d)/'out')
    def test_wrong_archive_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'wrong.zip';path.write_bytes(b'wrong archive')
            with self.assertRaisesRegex(ValueError,'wrong R13'):
                audit(Path('recovered'),path,Path(d)/'out')
if __name__=='__main__':unittest.main()
