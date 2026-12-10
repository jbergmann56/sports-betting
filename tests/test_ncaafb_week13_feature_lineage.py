import copy
import importlib.util
import math
from pathlib import Path
import tempfile
import unittest

spec=importlib.util.spec_from_file_location('featurelineage',Path(__file__).parents[1]/'scripts/research/ncaafb_week13_feature_lineage.py')
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)


class FeatureLineageTests(unittest.TestCase):
    def setUp(self):
        self.history=[{'SlopeDiff':str(v)} for v in [0,1,2]]
        self.old=[dict(game_id=str(i),away=a,home=b,a=a.lower(),h=b.lower(),slope_diff=str(i),pfpa_total='50',away_2026_rating_w12='1.2',home_2026_rating_w12='2.3') for i,a,b in [(1,'A','B'),(2,'C','D')]]
        self.full=[dict(Matchup=a+' @ '+b,Away=a,Home=b,SlopeDiff=str(i),Z=str(i/math.sqrt(1.1)),**{'Archived Week13 GameID':str(i) if i==1 else ''}) for i,a,b in [(1,'A','B'),(2,'C','D'),(3,'E','F')]]
        # sample SD([0,1,2,1,2])=sqrt(.7); sample SD([0,1,2,1,2,3])=sqrt(1.1)
        self.new=[dict(EventID=str(i),AwayCanonical=a.lower(),HomeCanonical=b.lower(),SlopeDiff_Rebuilt=str(i),Z_Rebuilt=str(i/math.sqrt(.7)),SlopeReferenceStdThroughW13=str(math.sqrt(.7))) for i,a,b in [(1,'A','B'),(2,'C','D')]]
        self.desc=[dict(EventID=str(i),AwayPFAvg='10',AwayPAAvg='20',HomePFavg='30',HomePAAvg='40') for i in [1,2]]

    def result(self):return m.compare(self.old,self.full,self.new,self.desc,self.history)

    def test_raw_values_and_canonical_ids_preserved(self):
        r=self.result();self.assertEqual(r['max_abs_raw_slope_delta'],0)
        self.assertEqual(r['coverage']['new65_ids'],2)

    def test_ddof_and_distinct_reference_populations(self):
        n=self.result()['normalization']
        self.assertAlmostEqual(n['sigma_307_plus65'],math.sqrt(.7))
        self.assertAlmostEqual(n['sigma_307_plus69_from_rounded_roster'],math.sqrt(1.1))
        self.assertEqual((n['historical_plus65_n'],n['historical_plus69_n'],n['ddof']),(5,6,1))

    def test_population_difference_changes_z_without_changing_slope(self):
        r=self.result()
        self.assertAlmostEqual(r['rows'][0]['new_z_minus_old_population_candidate'],1/math.sqrt(.7)-1/math.sqrt(1.1))
        self.assertEqual(r['max_abs_raw_slope_delta'],0)

    def test_blank_legacy_id_is_not_rewritten(self):
        r=self.result();row=r['rows'][1]
        self.assertIsNone(row['old_full69_archived_id_raw'])
        self.assertEqual(row['event_id'],'2')
        self.assertEqual(r['coverage']['full_roster_blank_ids_joined_to_existing_raw65'],1)

    def test_outside_roster_stays_outside_existing_id_set(self):
        r=self.result();self.assertEqual(r['coverage']['outside_raw65_roster_games'],1)
        self.assertEqual(r['omitted_from65_population'][0]['matchup'],'E @ F')

    def test_rounded_means_are_not_claimed_exact_copy(self):
        self.desc[0]['AwayPFAvg']='10.0001'
        self.assertAlmostEqual(self.result()['rows'][0]['pfpa_rounding_delta'],.00005)

    def test_ratings_and_unknown_cutoff_not_fabricated(self):
        r=self.result()['rows'][0]
        self.assertEqual(r['old_away_rating'],1.2);self.assertIsNone(r['new_away_rating'])
        self.assertIsNone(r['feature_cutoff_utc']);self.assertFalse(r['wager_authorized'])

    def test_missing_id_set_rejected(self):
        self.desc.pop()
        with self.assertRaisesRegex(ValueError,'ID_SET'):self.result()

    def test_duplicate_input_or_roster_pair_rejected(self):
        self.old.append(copy.deepcopy(self.old[0]))
        with self.assertRaisesRegex(ValueError,'DUPLICATE'):self.result()
        self.old.pop();self.full.append(copy.deepcopy(self.full[0]))
        with self.assertRaisesRegex(ValueError,'DUPLICATE_FULL'):self.result()

    def test_reversed_identity_or_conflicting_legacy_id_rejected(self):
        self.new[0]['AwayCanonical']='b'
        with self.assertRaisesRegex(ValueError,'CANONICAL_IDENTITY'):self.result()
        self.new[0]['AwayCanonical']='a';self.full[0]['Archived Week13 GameID']='wrong'
        with self.assertRaisesRegex(ValueError,'ID_CONFLICT'):self.result()

    def test_nonfinite_or_zero_stored_scale_rejected(self):
        self.new[0]['SlopeDiff_Rebuilt']='nan'
        with self.assertRaisesRegex(ValueError,'NONFINITE'):self.result()
        self.new[0]['SlopeDiff_Rebuilt']='1';self.new[0]['SlopeReferenceStdThroughW13']='0'
        with self.assertRaisesRegex(ValueError,'STORED_SCALE'):self.result()

    def test_hash_gate_before_zip_open(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d)/m.RUN).write_text('not zip')
            with self.assertRaisesRegex(ValueError,'SOURCE_HASH_MISMATCH'):m.audit(d)


if __name__=='__main__':unittest.main()
