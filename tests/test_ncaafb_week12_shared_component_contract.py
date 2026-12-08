import importlib.util
import json
from pathlib import Path
import sys
import unittest

scripts = Path(__file__).parents[1] / 'scripts/research'
sys.path.insert(0, str(scripts))
try:
    spec = importlib.util.spec_from_file_location('shared_contract', scripts / 'ncaafb_week12_shared_component_contract.py')
    a = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(a)
finally:
    sys.path.pop(0)


def fixture(line='64.5', ml_p='.25'):
    f = dict(GameID='g', EventID='b', Away='Example Away', Home='Example Home',
             KickoffCT='2026-11-20T18:00:00-06:00', QuoteCapturedUTC='2026-11-17T13:44:00+00:00')
    q = dict(EventID='b', Away=f['Away'], Home=f['Home'], CapturedUTC=f['QuoteCapturedUTC'],
             AwayML='300', HomeML='-400', Total=line, OverOdds='-110', UnderOdds='-110')
    sides, strategies = [], []
    for market, (_, component, alias, selections) in a.COMPONENTS.items():
        is_ml = market == 'Moneyline'
        j = dict(GameID='g', EventID='b', Away=f['Away'], Home=f['Home'], KickoffCT=f['KickoffCT'],
                 CapturedUTC=q['CapturedUTC'], Market='ML' if is_ml else 'Total',
                 Selection=f['Away'] if is_ml else 'Under', ChampionP=ml_p if is_ml else str(54/99),
                 ChallengerP=ml_p if is_ml else str(54/99), ChampionTier='A existing' if is_ml else 'Lean',
                 ChallengerTier='A existing' if is_ml else 'Lean', FeatureCutoff='Declared prior week only')
        strategies.append(j)
        for side in selections:
            selected = side == ('Away' if is_ml else 'Under')
            for role, version in [('CHAMPION', component), ('CHALLENGER', alias)]:
                sides.append(dict(event_id='b', market=market, selection_side=side, model_role=role,
                                  model_probability=j['ChampionP'] if selected else '',
                                  tier=j['ChampionTier'] if selected else 'Pass', quoted_line='' if is_ml else line,
                                  quoted_odds=q[side+'ML'] if is_ml else q[side+'Odds'],
                                  quote_captured_utc=q['CapturedUTC'], scored_at_utc='2026-11-17T13:48:00+00:00',
                                  production_authorized='0', source_row_json=json.dumps(j), quote_id=market+side,
                                  action_status='RESEARCH_POSITIVE_EV' if selected else 'PASS', model_version=version,
                                  source_sha256='fixture', model_probability_provenance='Archived research estimate'))
    return [f], sides, strategies, [q], {'captured_utc':q['CapturedUTC']}, {'observed_utc':'2026-11-17T13:47:00+00:00'}, {'DUAL_MODEL_SCORES.csv':'fixture'}


class SharedContractTests(unittest.TestCase):
    def row(self, market='MONEYLINE', selection='AWAY', args=None):
        return next(r for r in a.project(*(args or fixture())) if r['market']==market and r['selection']==selection)

    def test_mirrored_roles_emit_one_component(self):
        rows = a.project(*fixture())
        self.assertEqual(len(rows),4)
        self.assertTrue(all(r['source_roles']==['CHAMPION','CHALLENGER'] for r in rows))
        self.assertEqual(len({r['probability_record_id'] for r in rows}),4)

    def test_selected_ml_is_copied_binary(self):
        r = self.row()
        self.assertEqual((r['p_win'],r['p_push'],r['p_loss']),(.25,0,.75))
        self.assertEqual(r['model_role'],'SHARED_COMPONENT')
        self.assertFalse(r['wager_authorized'])

    def test_opposite_ml_is_not_filled_by_complement(self):
        r = self.row(selection='HOME')
        self.assertEqual(r['probability_status'],'UNSUPPORTED')
        self.assertIsNone(r['p_win'])
        self.assertEqual(r['eligibility_status'],'PASS')

    def test_half_point_totals_preserve_lean(self):
        r = self.row('TOTAL','UNDER')
        self.assertEqual(r['p_win'],54/99)
        self.assertEqual(r['p_push'],0)
        self.assertEqual(r['eligibility_status'],'LEAN')
        self.assertFalse(r['wager_authorized'])

    def test_integer_total_retains_scalar_without_push_invention(self):
        r = self.row('TOTAL','UNDER',fixture(line='64'))
        self.assertEqual(r['archived_probability'],54/99)
        self.assertEqual(r['probability_reason'],'PUSH_PROBABILITY_UNAVAILABLE')
        self.assertTrue(all(r[k] is None for k in ['p_win','p_push','p_loss','p_win_given_decisive']))

    def test_role_disagreement_fails(self):
        args=fixture();args[1][1]['model_probability']='.3'
        with self.assertRaisesRegex(ValueError,'MIRRORED'):a.project(*args)

    def test_price_conflict_fails(self):
        args=fixture();args[3][0]['AwayML']='310'
        with self.assertRaisesRegex(ValueError,'PRICE'):a.project(*args)

    def test_identity_conflict_fails(self):
        args=fixture();args[2][0]['Home']='Different team'
        with self.assertRaisesRegex(ValueError,'IDENTITY'):a.project(*args)

    def test_duplicate_side_role_fails(self):
        args=fixture();args[1].append(args[1][0])
        with self.assertRaisesRegex(ValueError,'DUPLICATE'):a.project(*args)

    def test_partial_role_coverage_fails(self):
        args=fixture();args[1].pop()
        with self.assertRaisesRegex(ValueError,'COVERAGE'):a.project(*args)

    def test_unexpected_source_authorization_fails(self):
        args=fixture()
        for r in args[1]:r['production_authorized']='1'
        with self.assertRaisesRegex(ValueError,'AUTHORIZATION'):a.project(*args)

    def test_timing_and_settlement_unknowns_remain_explicit(self):
        r=self.row()
        self.assertIsNone(r['feature_cutoff_utc'])
        self.assertEqual(r['srs_timing_basis'],'LOCAL_BATCH_CLAIM_NOT_PER_PAGE_CAPTURE')
        self.assertIsNone(r['actual_outcome'])
        self.assertEqual(r['approval_state'],'UNREVIEWED')

    def test_quarter_line_fails(self):
        with self.assertRaisesRegex(ValueError,'TOTAL_LINE'):a.project(*fixture(line='64.25'))

    def test_nonfinite_probability_fails(self):
        with self.assertRaisesRegex(ValueError,'NONFINITE'):a.project(*fixture(ml_p='nan'))


if __name__=='__main__':unittest.main()
