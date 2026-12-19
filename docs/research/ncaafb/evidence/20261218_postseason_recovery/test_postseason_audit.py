import csv,hashlib,io,json,shutil,tempfile,unittest
from pathlib import Path
from postseason_audit import audit
class AuditTests(unittest.TestCase):
    def test_published_reference(self):
        r=audit(Path('recovered'))
        self.assertEqual((r['train'],r['holdout']),(274,119))
        self.assertAlmostEqual(r['stats']['all']['win_loss'],.24338963098532124)
        self.assertEqual(r['prospective_admissions'],0)
    def test_corruption(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'data';shutil.copytree('recovered',p)
            (p/'holdout.csv').write_text('changed')
            with self.assertRaisesRegex(ValueError,'changed holdout'):audit(p)
    def test_nonfinite_and_wrong_outcome(self):
        for field,value in [('srs','nan'),('margin','999'),('pred_win','1.2')]:
            with self.subTest(field=field),tempfile.TemporaryDirectory() as d:
                p=Path(d)/'data';shutil.copytree('recovered',p)
                rows=list(csv.DictReader((p/'holdout.csv').read_text().splitlines()))
                rows[0][field]=value
                out=io.StringIO();w=csv.DictWriter(out,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
                raw=out.getvalue().encode();(p/'holdout.csv').write_bytes(raw)
                r=json.loads((p/'research_receipt.json').read_bytes());r['files']['holdout.csv']=hashlib.sha256(raw).hexdigest()
                (p/'research_receipt.json').write_text(json.dumps(r))
                with self.assertRaises(ValueError):audit(p)
if __name__=='__main__':unittest.main()
