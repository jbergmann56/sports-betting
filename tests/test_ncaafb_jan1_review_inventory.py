import unittest,json
from copy import deepcopy
from scripts.research.ncaafb_jan1_review_inventory import inputs,audit,sha,parse
class NewReviewTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.a=inputs()
 def test_same_roster_and_no_new_finals(self):
  r=audit(*self.a);self.assertEqual((r['games'],r['grades'],r['prior_final_margins_unchanged']),(31,22,22));self.assertEqual(r['new_grade_ids'],[])
 def test_corrupt_child_rejected(self):
  a=list(self.a);a[1]+=b'x'
  with self.assertRaisesRegex(ValueError,'hash'):audit(*a)
 def test_duplicate_and_changed_margin_rejected(self):
  a=deepcopy(list(self.a));a[1]+=a[1].splitlines(keepends=True)[1];a[0]['files']['games.csv']=sha(a[1])
  with self.assertRaisesRegex(ValueError,'duplicate'):audit(*a)
  a=deepcopy(list(self.a));a[2]=a[2].replace(b',35,',b',36,',1);a[0]['files']['grades.csv']=sha(a[2])
  with self.assertRaisesRegex(ValueError,'margin'):audit(*a)
 def test_state_counts_not_trusted(self):
  a=deepcopy(list(self.a));a[0]['states']['FINAL']=99
  with self.assertRaisesRegex(ValueError,'state counts'):audit(*a)
if __name__=='__main__':unittest.main()
