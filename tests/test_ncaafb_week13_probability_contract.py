import copy
import importlib.util
from pathlib import Path
import tempfile
import unittest

spec=importlib.util.spec_from_file_location('w13contract',Path(__file__).parents[1]/'scripts/research/ncaafb_week13_probability_contract.py')
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)


class Week13ContractTests(unittest.TestCase):
    def setUp(self):
        self.q=dict(away='A',home='B',kickoff='2026-11-27T11:00:00-06:00',spread='3.5',aspo='-110',hspo='-110',aml='150',hml='-175',total='66',over='-110',under='-110')
        self.f=dict(EventID='1',Away='A',Home='B')
        self.rows=[]
        for label in m.MODELS:
            market='Moneyline' if label=='Shared W8+ ML' else 'Total' if label=='Existing OU Research' else 'Spread'
            for side in ['Over','Under'] if market=='Total' else ['Away','Home']:
                line,price=m.quote_values(self.q,market,side)
                shadow=label=='Key-aware Shadow v3'
                self.rows.append({'Model':label,'Market':market,'Side':side,'Matchup':'A @ B','Production approved':'NO',
                    'Event ID':'1','Kickoff CT / ISO':'2026-11-27 11:00 AM','Line (Nov25)':line,'Odds (Nov25)':price,
                    'P(win)':(.56 if side=='Away' else .44) if shadow else None,'Conditional P(win)':None,
                    'P(push) — shadow':0 if shadow else None,'P(loss) — shadow':(.44 if side=='Away' else .56) if shadow else None,
                    'Scoring status':'RESEARCH_NONPOSITIVE' if shadow else 'INELIGIBLE','Original tier':'Pass','Reason':'fixture',
                    'Model EV':-.01 if shadow else None,'Conditional EV':None})

    def build(self): return m.build_records(self.rows,[self.q],[self.f],m.HASHES)
    def row(self,label,side='AWAY'): return next(r for r in self.build() if r['model_label']==label and r['selection']==side)

    def test_exact_shadow_copy_with_pass_and_nonpositive_ev(self):
        r=self.row('Key-aware Shadow v3')
        self.assertEqual((r['p_win'],r['p_push'],r['p_loss']),(.56,0,.44))
        self.assertEqual(r['original_tier'],'Pass');self.assertEqual(r['source_model_ev'],-.01)
        self.assertEqual(r['probability_status'],'SUPPORTED');self.assertFalse(r['wager_authorized'])

    def test_selective_missing_not_half_or_pass_probability(self):
        r=self.row('Frozen Continuous v1');self.assertIsNone(r['p_win'])
        self.assertEqual(r['probability_status'],'UNSUPPORTED');self.assertEqual(r['original_tier'],'Pass')

    def test_conditional_totals_not_borrowed_push(self):
        r=next(r for r in self.rows if r['Model']=='Existing OU Research' and r['Side']=='Under')
        r['Conditional P(win)']=.545;r['Scoring status']='PUSH_UNCALIBRATED'
        x=self.row('Existing OU Research','UNDER')
        self.assertEqual(x['p_win_given_decisive'],.545)
        self.assertEqual((x['p_win'],x['p_push'],x['p_loss']),(None,None,None))

    def test_distinct_challenger2_missing(self):
        r=self.row('Challenger 2')
        self.assertIsNone(r['model_release_id']);self.assertIsNone(r['original_tier']);self.assertIsNone(r['source_row'])
        self.assertEqual(r['probability_reason'],'MISSING_RELEASE_ID')

    def test_no_snapshot_quote_never_borrows_archive_price(self):
        for r in self.rows:
            r.update({'Event ID':None,'Line (Nov25)':None,'Odds (Nov25)':None,'P(win)':None,'Scoring status':'NO_SNAPSHOT_QUOTE','Archived odds':-110})
        out=m.build_records(self.rows,[],[],m.HASHES)
        self.assertEqual(len(out),12);self.assertTrue(all(r['american_price'] is None and r['quote_id'] is None for r in out))

    def test_null_ids_do_not_collapse_distinct_games(self):
        for r in self.rows:r.update({'Event ID':None,'Line (Nov25)':None,'Odds (Nov25)':None,'P(win)':None,'Scoring status':'NO_SNAPSHOT_QUOTE'})
        other=copy.deepcopy(self.rows)
        for r in other:r['Matchup']='C @ D'
        out=m.build_records(self.rows+other,[],[],m.HASHES)
        self.assertEqual(len({r['research_game_key'] for r in out}),2)
        self.assertEqual(len({r['probability_record_id'] for r in out}),24)

    def test_unknown_quote_feature_score_timestamps_are_null(self):
        r=self.row('Key-aware Shadow v3')
        self.assertEqual((r['quote_as_of_utc'],r['feature_cutoff_utc'],r['score_as_of_utc']),(None,None,None))

    def test_workbook_start_conflict_is_preserved_not_repaired(self):
        for r in self.rows:r['Kickoff CT / ISO']=46353.708333333336
        r=self.row('Key-aware Shadow v3')
        self.assertIsNone(r['start_time_utc']);self.assertEqual(r['start_time_basis'],'SOURCE_START_CONFLICT_UNRESOLVED')
        self.assertEqual(r['quote_board_start_utc'],'2026-11-27T17:00:00+00:00')
        self.assertEqual(r['workbook_start_as_ct_candidate_utc'],'2026-11-27T23:00:00+00:00')

    def test_feature_event_clock_never_becomes_observation_cutoff(self):
        self.f['KickoffUTC']='2026-11-27T05:00:00.000Z'
        r=self.row('Key-aware Shadow v3')
        self.assertEqual(r['feature_board_start_status'],'CONFLICT')
        self.assertEqual(r['source_feature_kickoff_utc_raw'],self.f['KickoffUTC'])
        self.assertIsNone(r['feature_cutoff_utc'])
        self.f['KickoffUTC']='2026-11-27T17:00:00.000Z'
        self.assertEqual(self.row('Key-aware Shadow v3')['feature_board_start_status'],'AGREES')

    def test_duplicate_and_incomplete_source_rows_rejected(self):
        with self.assertRaisesRegex(ValueError,'DUPLICATE'):m.build_records(self.rows+[self.rows[0]],[self.q],[self.f],m.HASHES)
        with self.assertRaisesRegex(ValueError,'INCOMPLETE'):m.build_records(self.rows[:-1],[self.q],[self.f],m.HASHES)

    def test_price_corruption_rejected(self):
        self.rows[0]['Odds (Nov25)']=-115
        with self.assertRaisesRegex(ValueError,'QUOTE_CONFLICT'):self.build()

    def test_reversed_feature_identity_rejected(self):
        self.f.update(Away='B',Home='A')
        with self.assertRaisesRegex(ValueError,'FEATURE_IDENTITY'):self.build()

    def test_invalid_or_noncomplementary_shadow_rejected(self):
        self.rows[0]['P(push) — shadow']=float('nan')
        with self.assertRaises(ValueError):self.build()
        self.rows[0]['P(push) — shadow']=0
        self.rows[1]['P(win)']=.43;self.rows[1]['P(loss) — shadow']=.57
        with self.assertRaisesRegex(ValueError,'OPPOSITE_VECTOR'):self.build()

    def test_authorized_source_cannot_be_reinterpreted(self):
        self.rows[0]['Production approved']='YES'
        with self.assertRaisesRegex(ValueError,'AUTHORIZATION'):self.build()

    def test_missing_ml_price_stays_unscored(self):
        self.q['aml']=''
        r=next(r for r in self.rows if r['Model']=='Shared W8+ ML' and r['Side']=='Away')
        r.update({'Odds (Nov25)':None,'Scoring status':'UNSCORED'})
        x=self.row('Shared W8+ ML');self.assertEqual(x['probability_reason'],'MISSING_MARKET_SIDE_PRICE')
        self.assertIsNone(x['quote_id'])

    def test_halfpoint_selected_probability_without_gate_expansion(self):
        r=next(r for r in self.rows if r['Model']=='Frozen Continuous v1' and r['Side']=='Home')
        r['P(win)']=.59
        x=self.row('Frozen Continuous v1','HOME');y=self.row('Frozen Continuous v1')
        self.assertEqual((x['p_win'],x['p_push']),(.59,0));self.assertAlmostEqual(x['p_loss'],.41)
        self.assertIsNone(y['p_win'])

    def test_hash_gate_before_workbook_parsing(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d)/m.WORKBOOK).write_text('corrupt')
            with self.assertRaisesRegex(ValueError,'SOURCE_HASH_MISMATCH'):m.project(d)


if __name__=='__main__':unittest.main()
