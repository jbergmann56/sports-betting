import copy,unittest
from pathlib import Path
from unittest.mock import patch
import producer_lineage_audit as a
class ProducerLineage(unittest.TestCase):
    def setUp(self):
        root=Path('historical_inputs');self.rows=a.readcsv(root/'holdout.csv');self.schedules={str(y):a.readcsv(root/f'schedule_{y}.csv') for y in [2023,2024,2025]};self.active={r['id']:r for r in a.readcsv(Path('active_originals/historical.csv'))}
    def test_original_link_and_membership(self):
        r=a.audit();self.assertEqual(sum(r['training']['year_counts'].values()),274);self.assertEqual(r['holdout']['masked_targets'],119);self.assertEqual(r['holdout']['active_team_week_matches'],238);self.assertEqual(r['r1_holdout_input_cells_matching'],714);self.assertTrue(r['r1_parameters_equal_active_r1'])
    def test_duplicate_cohort_rejected(self):
        with self.assertRaisesRegex(ValueError,'Duplicate'):a.cohort(self.rows+[self.rows[0]],self.schedules,self.active)
    def test_target_leak_rejected(self):
        s=copy.deepcopy(self.schedules);next(r for r in s['2023'] if r['week']=='16')['away_points']='10'
        with self.assertRaisesRegex(ValueError,'Unmasked'):a.cohort(self.rows,s,self.active)
    def test_prior_timing_rejected(self):
        s=copy.deepcopy(self.schedules);s['2023'][0]['start_date']='2030-01-01T00:00Z'
        with self.assertRaisesRegex(ValueError,'timing'):a.cohort(self.rows,s,self.active)
    def test_week_tuple_rejected(self):
        active=copy.deepcopy(self.active);active[self.rows[0]['id']]['away_weeks']='1/2/3/4'
        with self.assertRaisesRegex(ValueError,'Played-week'):a.cohort(self.rows,self.schedules,active)
    def test_pin_corruption_rejected(self):
        original=Path.read_bytes
        for name in ['history_receipt.json','bowl_candidates.py']:
            def read(path):
                b=original(path);return b+b' ' if path.name==name else b
            with self.subTest(name=name),patch.object(Path,'read_bytes',read),self.assertRaises(ValueError):a.audit()
if __name__=='__main__':unittest.main()
