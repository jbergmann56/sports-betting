"""Regression tests: run from v2 root using unittest discover -s tests -v."""
import importlib.util
import json
import math
import os
from pathlib import Path
import sys
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import parlay_settlement_replay_v2 as r

class UnitTests(unittest.TestCase):
 def test_graded_single_wager_spreads_and_refund(self):
  self.assertEqual('W',r.grade_leg(('Example','spread','home',-7.5,'-110'),50,60))
  self.assertEqual('L',r.grade_leg(('Example','spread','home',-7.5,'-110'),50,57))
  self.assertEqual('P',r.grade_leg(('Example','spread','home',-7.0,'-110'),50,57))
  self.assertEqual('W',r.grade_leg(('Example','ML','away',None,'+120'),51,50))
 def test_parlay_partial_push(self):
  self.assertEqual(('WIN',2.2),r.grade_parlay(['W','P'],[2.2,1.9]))
  self.assertEqual(('PUSH',1.0),r.grade_parlay(['P','P'],[1.9,1.9]))
  self.assertEqual(('LOSS',0),r.grade_parlay(['P','L'],[1.9,1.9]))
  self.assertEqual(('WIN',3.8),r.grade_parlay(['W','P','W'],[2.0,1.7,1.9]))
 def test_full_archive_replay(self):
  archive=os.environ.get('AUTHORITY_ZIP')
  if not archive: self.skipTest('Set AUTHORITY_ZIP to the immutable authoritative ZIP')
  overlay,report=r.replay(archive,ROOT/'NOV10_SETTLEMENT_EVIDENCE.json')
  self.assertEqual(41,len(overlay))
  self.assertEqual(6,report['ticket_outcomes_by_type']['single']['count'])
  self.assertEqual(35,report['ticket_outcomes_by_type']['parlay']['count'])
  self.assertEqual(35,report['ticket_outcomes_by_type']['parlay']['losses'])
  self.assertEqual(1,report['ticket_outcomes_by_type']['single']['wins'])
  self.assertAlmostEqual(0.11174666942395982, report['probability_experiment']['probability_all_35_hypothetical_parlays_lose'],9)
  self.assertAlmostEqual(0.1255689096416758,report['probability_experiment']['probability_at_most_one_singles_win'],9)
  policies={x['source_policy']:x for x in report['precommitted_theoretical_portfolios']}
  self.assertAlmostEqual(-214.048333,policies['singles_growth_optimal']['realized_shadow_profit_usd'],5)
  self.assertAlmostEqual(-202.043476,policies['singles_plus_parlays_growth_optimal']['realized_shadow_profit_usd'],5)
  self.assertAlmostEqual(-11.790831,report['matched_total_stake_comparison']['mixed_minus_singles_shadow_profit_usd'],5)
  self.assertEqual(0,sum(x['grade']=='PUSH' for x in overlay))
  self.assertTrue(all(x['scope']=='SHADOW_BACKTEST_NOT_ACTUAL_WAGERS' for x in overlay))

if __name__=='__main__':unittest.main()
