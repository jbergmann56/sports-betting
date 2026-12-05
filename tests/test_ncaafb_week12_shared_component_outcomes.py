import importlib.util
import math
from pathlib import Path
import sys
import unittest

scripts=Path(__file__).parents[1]/'scripts/research'
sys.path.insert(0,str(scripts))
try:
    spec=importlib.util.spec_from_file_location('selected_outcomes',scripts/'ncaafb_week12_shared_component_outcomes.py')
    a=importlib.util.module_from_spec(spec);spec.loader.exec_module(a)
finally:sys.path.pop(0)


def fixture():
    r=dict(event_id='g',market='MONEYLINE',selection='HOME',line=None,probability_status='SUPPORTED',p_win=.7,p_push=0.,
           probability_record_id='home',implied_break_even=.7,model_release_id='synthetic_shared_component',
           original_tier='A existing',eligibility_status='BLOCKED',quote_as_of_utc='2026-11-17T13:44:00+00:00',
           score_as_of_utc='2026-11-17T13:48:00+00:00',feature_cutoff_utc=None,wager_authorized=False,actual_outcome=None)
    other=dict(r,probability_record_id='away',selection='AWAY',probability_status='UNSUPPORTED',p_win=None,p_push=None,implied_break_even=.4)
    f=dict(GameID='g',Away='Example Away',Home='Example Home',KickoffCT='2026-11-21T18:00:00-06:00')
    l=dict(game_id='g',matchup='Example Away @ Example Home',game_date='2026-11-21',status='PRIMARY_VERIFIED',away_final=10,home_final=20,source_url='https://example.edu/boxscore')
    return [r,other],[f],[l]


class OutcomeTests(unittest.TestCase):
    def test_proper_scores_known_values(self):
        s=a.losses(.7,1)
        self.assertAlmostEqual(s['binary_brier'],.09)
        self.assertAlmostEqual(s['log_loss'],-math.log(.7))
        self.assertAlmostEqual(a.losses(.5,0)['binary_brier'],.25)

    def test_exact_small_bootstrap(self):
        s=a.exact_empirical_bootstrap([.1,.3])
        self.assertEqual(s['enumerated_resamples'],4)
        self.assertAlmostEqual(s['mean'],.2)
        self.assertAlmostEqual(s['empirical_percentile_95_interval'][0],.1075)
        self.assertAlmostEqual(s['empirical_percentile_95_interval'][1],.2925)

    def test_hit_rate_reference_intervals(self):
        lo,hi=a.win_rate_interval(2,2)
        self.assertAlmostEqual(lo,math.sqrt(.025))
        self.assertEqual(hi,1.)
        lo,hi=a.win_rate_interval(1,5)
        self.assertAlmostEqual(lo,.00505076337946806)
        self.assertAlmostEqual(hi,.7164179361180896)

    def test_selected_home_win_and_no_vig_pair(self):
        result=a.evaluate(*fixture());r=result['rows'][0]
        self.assertEqual(r['won'],1)
        self.assertAlmostEqual(r['market_no_vig_probability'],.7/1.1)
        self.assertGreater(r['gains_market_minus_model']['binary_brier'],0)
        self.assertGreater(r['gains_market_minus_model']['log_loss'],0)
        self.assertEqual(result['selected_contracts'],1)
        self.assertEqual(result['unsupported_records_excluded'],1)

    def test_unsupported_does_not_become_loss_and_input_untouched(self):
        args=fixture();result=a.evaluate(*args)
        self.assertEqual(result['groups']['MONEYLINE']['games'],1)
        self.assertIsNone(args[0][0]['actual_outcome'])
        self.assertEqual(args[0][1]['probability_status'],'UNSUPPORTED')

    def test_duplicate_physical_contract_rejected(self):
        args=fixture();args[0][1].update(probability_status='SUPPORTED',p_win=.3,p_push=0)
        with self.assertRaisesRegex(ValueError,'PHYSICAL_CONTRACT'):a.evaluate(*args)

    def test_unverified_outcome_rejected(self):
        args=fixture();args[2][0]['status']='UNVERIFIED'
        with self.assertRaisesRegex(ValueError,'UNVERIFIED'):a.evaluate(*args)

    def test_identity_and_date_conflicts_rejected(self):
        args=fixture();args[2][0]['matchup']='Example Home @ Example Away'
        with self.assertRaisesRegex(ValueError,'IDENTITY'):a.evaluate(*args)
        args=fixture();args[2][0]['game_date']='2026-11-22'
        with self.assertRaisesRegex(ValueError,'DATE'):a.evaluate(*args)

    def test_mismatched_quote_pair_rejected(self):
        args=fixture();args[0][1]['quote_as_of_utc']='2026-11-18T13:44:00+00:00'
        with self.assertRaisesRegex(ValueError,'PAIRED_QUOTE'):a.evaluate(*args)

    def test_push_is_not_a_loss(self):
        args=fixture();args[2][0]['away_final']=20
        with self.assertRaisesRegex(ValueError,'TIED'):a.evaluate(*args)
        args=fixture()
        for r in args[0]:r.update(market='TOTAL',line=30.)
        args[0][0]['selection']='UNDER';args[0][1]['selection']='OVER'
        with self.assertRaisesRegex(ValueError,'UNSUPPORTED_PUSH'):a.evaluate(*args)

    def test_unsupported_rows_alone_have_no_metrics(self):
        args=fixture();args[0][0]['probability_status']='UNSUPPORTED'
        r=a.evaluate(*args)
        self.assertEqual(r['groups'],{})
        self.assertEqual(r['selected_contracts'],0)

    def test_invalid_selection_and_resampling_scope(self):
        args=fixture();args[0][0]['selection']='UNDER'
        with self.assertRaisesRegex(ValueError,'INVALID_SELECTION'):a.evaluate(*args)
        with self.assertRaisesRegex(ValueError,'SMALL_COHORT'):a.exact_empirical_bootstrap([.1]*8)
        with self.assertRaises(ValueError):a.losses(float('nan'),1)


if __name__=='__main__':unittest.main()
