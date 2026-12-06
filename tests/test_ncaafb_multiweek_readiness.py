import copy
import importlib.util
from pathlib import Path
import tempfile
import unittest

spec=importlib.util.spec_from_file_location('mwreadiness',Path(__file__).parents[1]/'scripts/research/ncaafb_multiweek_readiness.py')
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)


def fixture(gid):
    output=[]
    for family,market in m.MARKETS.items():
        release=next((k for k,v in m.RELEASES.items() if v==family),None)
        for side in ['OVER','UNDER'] if market=='TOTAL' else ['AWAY','HOME']:
            sp=family=='Shadow' or family in ['Champion','Challenger1'] and side=='AWAY'
            output.append(dict(event_id=gid,model_release_id=release,model_label='Challenger 2' if family=='Challenger2' else family,
                market=market,selection=side,line=None if market=='MONEYLINE' else 3.5 if side in ['AWAY','OVER'] else -3.5,
                american_price=-110,p_win=.55 if sp else None,p_push=0 if sp else None,p_loss=.45 if sp else None,
                p_win_given_decisive=None,probability_status='SUPPORTED' if sp else 'UNSUPPORTED',probability_reason='fixture',
                wager_authorized=False,start_time_utc='2026-11-20T00:00:00+00:00',quote_as_of_utc='2026-11-19T00:00:00+00:00',
                score_as_of_utc='2026-11-19T01:00:00+00:00',feature_cutoff_utc=None))
    return output


class ReadinessTests(unittest.TestCase):
    def test_opposite_sides_not_independent_games(self):
        r=m.analyse(fixture('g1'),'test')
        self.assertEqual(r['by_model']['Shadow']['supported_sides'],2)
        self.assertEqual(r['by_model']['Shadow']['supported_games'],1)
        self.assertEqual(r['physical_games'],1)

    def test_common_support_includes_exact_contract(self):
        rows=fixture('g1');r=m.analyse(rows,'test')
        self.assertEqual(r['common_support']['identified_spread_models']['physical_games'],1)
        next(r for r in rows if r['model_release_id']==next(k for k,v in m.RELEASES.items() if v=='Champion') and r['selection']=='AWAY')['american_price']=-115
        self.assertEqual(m.analyse(rows,'test')['common_support']['identified_spread_models']['physical_games'],0)

    def test_missing_challenger2_is_not_an_independent_model(self):
        r=m.analyse(fixture('g1'),'test')
        self.assertEqual(r['common_support']['including_unidentified_challenger2']['physical_games'],0)

    def test_conditional_only_not_added_to_three_way_support(self):
        rows=fixture('g1');rows[-1]['p_win_given_decisive']=.54
        r=m.analyse(rows,'test')
        self.assertEqual(r['conditional_only'],1);self.assertEqual(r['by_model']['SharedTotals']['supported_sides'],0)

    def test_complete_timestamps_do_not_attest_independent_timing(self):
        rows=fixture('g1')
        for r in rows:r['feature_cutoff_utc']='2026-11-18T00:00:00+00:00'
        r=m.analyse(rows,'test')
        self.assertEqual(r['supported_complete_timestamp_metadata'],4)
        self.assertEqual(r['independent_timing_ready_games'],0)

    def test_unknown_and_csv_blank_timestamps_remain_unknown(self):
        rows=fixture('g1')
        for r in rows:r['start_time_utc']=''
        r=m.analyse(rows,'test')
        self.assertEqual(r['supported_timestamp_presence']['start_time_utc'],0)
        self.assertEqual(r['supported_complete_timestamp_metadata'],0)

    def test_null_provider_ids_use_separate_roster_keys(self):
        a,b=fixture(None),fixture(None)
        for r in a:r['research_game_key']='roster:a'
        for r in b:r['research_game_key']='roster:b'
        r=m.analyse(a+b,'test')
        self.assertEqual(r['physical_games'],2);self.assertEqual(r['missing_provider_id_games'],2)

    def test_duplicate_or_missing_model_sides_rejected(self):
        rows=fixture('g1')
        with self.assertRaisesRegex(ValueError,'DUPLICATE'):m.analyse(rows+[rows[0]],'test')
        with self.assertRaisesRegex(ValueError,'INCOMPLETE'):m.analyse(rows[:-1],'test')

    def test_known_cross_week_overlap_requires_review(self):
        with self.assertRaisesRegex(ValueError,'CROSS_WEEK_EVENT_OVERLAP'):m.combine(fixture('g1'),fixture('g1'))
        self.assertEqual(m.combine(fixture('g1'),fixture('g2'))['totals']['roster_game_entries'],2)

    def test_nonfinite_supported_or_unsupported_vector_rejected(self):
        rows=fixture('g1');rows[0]['p_win']=float('nan')
        with self.assertRaises(ValueError):m.analyse(rows,'test')
        rows=fixture('g1');rows[-1]['p_win']=.5
        with self.assertRaisesRegex(ValueError,'UNSUPPORTED_WITH_VECTOR'):m.analyse(rows,'test')

    def test_unknown_release_or_authorization_rejected(self):
        rows=fixture('g1');rows[0]['model_release_id']='invented'
        with self.assertRaisesRegex(ValueError,'UNKNOWN_RELEASE'):m.analyse(rows,'test')
        rows=fixture('g1');rows[0]['wager_authorized']=True
        with self.assertRaisesRegex(ValueError,'AUTHORIZATION'):m.analyse(rows,'test')

    def test_source_hash_before_parse(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'bad';p.write_text('bad json')
            with self.assertRaisesRegex(ValueError,'INPUT_HASH_MISMATCH'):m.run(p,p,d)


if __name__=='__main__':unittest.main()
