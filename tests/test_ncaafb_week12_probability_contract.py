import copy
import importlib.util
import math
from pathlib import Path
import unittest

spec = importlib.util.spec_from_file_location('w12contract', Path(__file__).parents[1] / 'scripts/research/ncaafb_week12_probability_contract.py')
a = importlib.util.module_from_spec(spec)
spec.loader.exec_module(a)


class ContractTests(unittest.TestCase):
    def setUp(self):
        self.f = dict(GameID='g1', EventID='b1', Away='Example Away', Home='Example Home',
                      KickoffCT='2026-11-20T18:00:00-06:00', QuoteCapturedUTC='2026-11-17T13:44:00+00:00',
                      ModelScoredUTC='2026-11-17T13:48:00+00:00', AwaySpread='2.5', HomeSpread='-2.5',
                      AwaySpreadOdds='-110', HomeSpreadOdds='-110', HigherSlopeSide='Away',
                      FrozenSpreadQualifier='1', ChampionSpreadTier='Pass', ChallengerSpreadTier='B provisional',
                      ChampionSpreadP_Original='.49', ChallengerSpreadP_Original='.54',
                      ResearchFreezeFeatureCutoff='Completed Week11 on Nov15; declared only')
        self.s = dict(game_id='g1', event_id='b1', away='Example Away', home='Example Home',
                      model_id=a.SHADOW, freeze_created_utc='2026-11-19T14:49:00+00:00',
                      quote_captured_utc=self.f['QuoteCapturedUTC'], away_spread='2.5', home_spread='-2.5',
                      away_spread_odds='-110', home_spread_odds='-110', p_away_cover='.56', p_push='0',
                      p_home_cover='.44', research_status='NOT_AUTHORIZED_STALE_NOV17_PRICE')
        self.m = dict(frozen_rows=1, model_id=a.SHADOW, freeze_created_utc=self.s['freeze_created_utc'])

    def rows(self):
        return a.build_records([self.f], [self.s], self.m, {'synthetic_fixture': 'fixture'})

    def row(self, model, side='AWAY'):
        return next(r for r in self.rows() if r['model_label'] == model and r['selection'] == side)

    def test_shadow_both_sides_exact_and_no_authorization(self):
        x, y = self.row('Shadow V3'), self.row('Shadow V3', 'HOME')
        self.assertEqual((x['p_win'], x['p_push'], x['p_loss']), (.56, 0, .44))
        self.assertEqual((y['p_win'], y['p_push'], y['p_loss']), (.44, 0, .56))
        self.assertEqual(x['eligibility_status'], 'BLOCKED')
        self.assertTrue(all(not r['wager_authorized'] for r in self.rows()))

    def test_champion_pass_can_have_supported_probability(self):
        r = self.row('Champion V2')
        self.assertEqual(r['probability_status'], 'SUPPORTED')
        self.assertEqual(r['eligibility_status'], 'PASS')
        self.assertEqual(r['p_win'], .49)

    def test_integer_conditional_not_made_three_way(self):
        self.f.update(AwaySpread='3', HomeSpread='-3')
        self.s.update(away_spread='3', home_spread='-3', p_away_cover='.53', p_push='.04', p_home_cover='.43')
        r = self.row('Challenger 1')
        self.assertEqual(r['p_win_given_decisive'], .54)
        self.assertEqual(r['probability_reason'], 'PUSH_PROBABILITY_UNAVAILABLE')
        self.assertTrue(all(r[k] is None for k in ('p_win', 'p_push', 'p_loss')))

    def test_no_complement_outside_selective_domain(self):
        r = self.row('Challenger 1', 'HOME')
        self.assertIsNone(r['p_win'])
        self.assertIsNone(r['original_tier'])
        self.assertEqual(r['original_strategy_tier'], 'B provisional')
        self.assertEqual(r['probability_reason'], 'OUTSIDE_ORIGINAL_SELECTED_DOMAIN')

    def test_missing_challenger2_identity_is_explicit(self):
        r = self.row('Challenger 2')
        self.assertIsNone(r['model_release_id'])
        self.assertEqual(r['probability_reason'], 'MISSING_RELEASE_ARTIFACT')
        self.assertIsNone(r['p_win'])

    def test_unknown_feature_cutoff_and_known_quote_stay_distinct(self):
        r = self.row('Shadow V3')
        self.assertIsNone(r['feature_cutoff_utc'])
        self.assertEqual(r['quote_as_of_utc'], self.f['QuoteCapturedUTC'])
        self.assertIn('declared only', r['declared_feature_cutoff'])
        self.assertNotEqual(r['score_as_of_utc'], r['quote_as_of_utc'])
        self.assertEqual(r['approval_state'], 'UNREVIEWED')

    def test_opposite_side_record_ids_are_unique(self):
        rows = self.rows()
        self.assertEqual(len(rows), 8)
        self.assertEqual(len({r['probability_record_id'] for r in rows}), 8)

    def test_quarter_line_cannot_be_called_no_push(self):
        self.f.update(AwaySpread='2.25', HomeSpread='-2.25')
        self.s.update(away_spread='2.25', home_spread='-2.25')
        with self.assertRaisesRegex(ValueError, 'SPREAD_GRID'):
            self.rows()

    def test_no_settlement_is_inferred(self):
        self.assertTrue(all(r['actual_outcome'] is None and r['settled_at_utc'] is None for r in self.rows()))

    def test_invalid_probability_vectors_rejected(self):
        for p in ('nan', '-.1', '1.2'):
            with self.subTest(p=p):
                self.s['p_away_cover'] = p
                with self.assertRaises(ValueError):
                    self.rows()

    def test_duplicate_and_missing_id_rejected(self):
        with self.assertRaisesRegex(ValueError, 'DUPLICATE'):
            a.build_records([self.f, self.f], [self.s], self.m, {})
        self.f['GameID'] = ''
        with self.assertRaises(ValueError):
            self.rows()

    def test_price_and_identity_conflicts_rejected(self):
        self.s['home_spread_odds'] = '-115'
        with self.assertRaisesRegex(ValueError, 'PRICE_OR_LINE'):
            self.rows()
        self.s['home_spread_odds'] = '-110'
        self.s['away'] = 'Different identity'
        with self.assertRaisesRegex(ValueError, 'IDENTITY'):
            self.rows()

    def test_late_quote_and_naive_time_rejected(self):
        self.f['QuoteCapturedUTC'] = self.s['quote_captured_utc'] = '2026-11-21T13:44:00+00:00'
        with self.assertRaisesRegex(ValueError, 'LATE'):
            self.rows()
        with self.assertRaisesRegex(ValueError, 'NAIVE'):
            a.utc('2026-11-17T13:44:00')

    def test_source_gate_conflict_rejected(self):
        self.f['FrozenSpreadQualifier'] = '0'
        with self.assertRaisesRegex(ValueError, 'GATE'):
            self.rows()


if __name__ == '__main__':
    unittest.main()
