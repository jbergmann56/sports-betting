import itertools,shutil,tempfile,unittest
from pathlib import Path
from four_game_attribution import *
A=Path('inputs/Sports-Betting/NCAAFB_R13_MODEL_ONLY_GITHUB_IMPORT.zip')
class AttributionTests(unittest.TestCase):
 def test_additive_sources(self):
  w=np.array([1.,-2.,3.,0.]);v=[5+sum(w[i] for i in range(4) if m&(1<<i)) for m in range(16)]
  np.testing.assert_allclose(shapley(v),w,atol=1e-14)
 def test_symmetric_interaction_and_dummy(self):
  v=[float(bool(m&1) and bool(m&2)) for m in range(16)]
  np.testing.assert_allclose(shapley(v),[.5,.5,0,0],atol=1e-14)
 def test_independent_permutation_definition(self):
  v=np.array([m*m/10 for m in range(16)]);s=np.zeros(4)
  for order in itertools.permutations(range(4)):
   mask=0
   for i in order:s[i]+=v[mask|(1<<i)]-v[mask];mask|=1<<i
  np.testing.assert_allclose(shapley(v),s/24,atol=1e-13)
 def test_invalid_subset_population(self):
  for v in [[0]*15,[float('nan')]*16]:
   with self.assertRaises(ValueError):shapley(v)
 def test_original_all_subsets_and_efficiency(self):
  r=audit(A,'originals');self.assertEqual((r['physical_games'],r['counterfactual_game_vectors']),(34,544))
  for s in r['subset_counts']:
   self.assertEqual(s['schedule_rows'],819+s['mask'].bit_count());self.assertEqual(s['feature_rows'],431+s['mask'].bit_count())
  self.assertLess(r['max_shapley_efficiency_error'],1e-12)
  self.assertLess(r['current_saved_max_error'],1e-10)
  self.assertAlmostEqual(r['overall_max_absolute_change_pp'],.5728454954136708)
 def test_input_corruption(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/'orig';shutil.copytree('originals',p)
   with (p/'model_input.csv').open('a') as f:f.write('changed')
   with self.assertRaisesRegex(ValueError,'Input hash mismatch'):audit(A,p)
if __name__=='__main__':unittest.main()
