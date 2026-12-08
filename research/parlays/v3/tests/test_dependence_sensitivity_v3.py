"""Research-only exact W/P/L probability and payoff validation (no archive required)."""
import json
import math
from pathlib import Path
import sys
import unittest
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import dependence_sensitivity_v3 as m

FIXTURE=json.loads((ROOT/'NOV10_DEPENDENCE_FIXTURE.json').read_text())

class ParlayDependenceTests(unittest.TestCase):
 def test_couplings_preserve_marginals(self):
  for mechanism in ('independent','common_rank'):
   dist=list(m.state_distribution(FIXTURE,mechanism))
   self.assertAlmostEqual(1,sum(p for _,p in dist),10)
   self.assertLessEqual(len(dist),729)
   for i,leg in enumerate(FIXTURE['legs']):
    self.assertAlmostEqual(leg['p_win'],sum(p for s,p in dist if s[i]=='W'),10)
    self.assertAlmostEqual(leg['p_push'],sum(p for s,p in dist if s[i]=='P'),10)
    self.assertAlmostEqual(1-leg['p_win']-leg['p_push'],sum(p for s,p in dist if s[i]=='L'),10)
 def test_frozen_independent_regression(self):
  a=m.scenario_metrics(FIXTURE,'independent')
  self.assertAlmostEqual(0.11174666942395982,a['ticket_outcomes']['p_all_35_loss'],10)
  self.assertAlmostEqual(0.1255689096416758,a['ticket_outcomes']['p_at_most_one_single_win'],10)
  self.assertAlmostEqual(0.009513036,a['portfolios']['singles']['expected_log_growth'],7)
  self.assertAlmostEqual(0.009586863,a['portfolios']['mixed']['expected_log_growth'],7)
 def test_common_rank_extreme_and_mixture(self):
  a=m.weighted_independent_common_rank(FIXTURE)
  q0,q10,q25,q50,q100=a['weights']
  self.assertEqual([0,0.1,0.25,0.5,1.0],[x['common_rank_mixture_weight_not_correlation'] for x in a['weights']])
  self.assertAlmostEqual(0.44955456,q100['p_all_35_parlays_loss'],10)
  self.assertAlmostEqual((q0['p_all_35_parlays_loss']+q100['p_all_35_parlays_loss'])/2,q50['p_all_35_parlays_loss'],10)
  self.assertGreater(q100['portfolios']['mixed']['std_dev_net_return_fraction'],q0['portfolios']['mixed']['std_dev_net_return_fraction'])
 def test_push_handling_and_exposure_validation(self):
  self.assertEqual(1,m.gross_factor(('P','P'),(1.9,1.9)))
  self.assertEqual(2.2,m.gross_factor(('P','W'),(1.9,2.2)))
  self.assertEqual(0,m.gross_factor(('W','L'),(2.2,1.9)))
  self.assertEqual(41,len(m.ticket_defs(FIXTURE)))
  self.assertTrue(FIXTURE['fixture_status'].startswith('RESEARCH_ONLY'))

if __name__=='__main__': unittest.main()
