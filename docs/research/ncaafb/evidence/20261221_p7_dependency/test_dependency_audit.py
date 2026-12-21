import json,shutil,tempfile,unittest
from pathlib import Path
from dependency_audit import audit,eqnum
class DependencyTests(unittest.TestCase):
 def test_original_bindings(self):
  r=audit();self.assertEqual((r['forward_contracts_matched'],r['forward_events'],r['native_bodies_checked']),(204,34,6));self.assertEqual(r['support_rows'],2851);self.assertFalse(r['prospective_admissions'])
 def test_even_representation(self):
  self.assertTrue(eqnum('100.0','EVEN'));self.assertFalse(eqnum('101','EVEN'));self.assertTrue(eqnum('',''))
 def test_earlier_receipt_cannot_replace_locked_receipt(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/'src';shutil.copytree('dependencies',p);shutil.copyfile(p/'p6_receipt.json',p/'p6verified_receipt.json')
   with self.assertRaisesRegex(ValueError,'receipt binding'):audit(p)
 def test_dependency_corruption(self):
  for name in ['p6verified_model.json','parent/features.csv','parent/model_input.csv','capture/quotes.csv','capture/0001_NCAAFB_coupon_prematch.body']:
   with self.subTest(name=name),tempfile.TemporaryDirectory() as d:
    p=Path(d)/'src';shutil.copytree('dependencies',p)
    with (p/name).open('a') as f:f.write('corrupt')
    with self.assertRaises(ValueError):audit(p)
 def test_inconsistent_native_clock(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/'src';shutil.copytree('dependencies',p);m=p/'capture/0001_NCAAFB_coupon_prematch.meta.json';j=json.loads(m.read_text());j['response_headers']['Age']='0';m.write_text(json.dumps(j))
   with self.assertRaisesRegex(ValueError,'Date/Age'):audit(p)
 def test_release_label_not_execution_identity(self):
  r=audit();self.assertTrue(r['old_and_verified_model_bytes_equal']);self.assertFalse(r['earlier_receipt_matches_lock']);self.assertEqual(len(r['changed_input_code_names']),3);self.assertFalse(r['training_construction_verified'])
if __name__=='__main__':unittest.main()
