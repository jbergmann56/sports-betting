import csv,unittest,tempfile
from pathlib import Path
from copy import deepcopy
from scripts.research.ncaafb_joint_input_coverage import run,analyze,cell,present,FIELDS,compact
P='s2023_originals/Gambling/NCAAFB_2023_RECONSTRUCTED_GAME_MARKET_LAYER.csv'
class JointInputTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows=list(csv.DictReader(Path(P).read_text().splitlines()));cls.r=run(P)
    def test_membership_matches_independent_field_intersections(self):
        for name,g in self.r['population']['groups'].items():
            sets=[{r['Source Game ID'] for r in self.rows if r[f].strip()} for f in g['fields']]
            self.assertEqual(set(g['complete_ids']),set.intersection(*sets))
    def test_masks_partition_and_cross_strata_conserve(self):
        population=set(r['Source Game ID'] for r in self.rows)
        saved=compact(self.r);self.assertEqual({r[0] for r in saved['memberships']},population)
        self.assertEqual(sum(r[3]=='1111' for r in saved['memberships']),809)
        self.assertEqual(sum(r[5]=='11' for r in saved['memberships']),697)
        for c in [self.r['population'],*self.r['notes'].values(),*self.r['divisions'].values(),*self.r['crossed_strata']]:
            for g in c['groups'].values():
                ids=sum(g['masks'].values(),[])
                self.assertEqual(len(ids),c['n']);self.assertEqual(len(set(ids)),c['n'])
                self.assertEqual(g['complete']+g['missing'],c['n'])
            self.assertEqual(sum(map(len,c['joint_patterns'].values())),c['n'])
        for dimension in ['notes','divisions','crossed_strata']:
            cells=self.r[dimension];cells=list(cells.values()) if isinstance(cells,dict) else cells
            self.assertEqual(sum(c['n'] for c in cells),910)
            ids=[i for c in cells for v in c['joint_patterns'].values() for i in v]
            self.assertEqual(set(ids),population);self.assertEqual(len(ids),910)
    def test_zero_is_present_blank_missing_and_nonfinite_rejected(self):
        self.assertTrue(present('0'));self.assertFalse(present('  '))
        for v in ['NaN','inf','bad']:
            with self.assertRaises(ValueError):present(v)
        r={f:'0' for f in FIELDS};r['Source Game ID']='1';r['Home Slope']=''
        c=cell([r]);self.assertEqual(c['groups']['spread4']['complete'],1)
        self.assertEqual(c['groups']['spread6']['masks'],{'111110':['1']})
        self.assertEqual(c['groups']['total2']['complete'],1)
    def test_wrong_bytes_duplicate_and_population_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'bad.csv';p.write_bytes(Path(P).read_bytes()+b'\n')
            with self.assertRaisesRegex(ValueError,'hash'):run(p)
        rows=deepcopy(self.rows);rows[1]['Source Game ID']=rows[0]['Source Game ID']
        with self.assertRaisesRegex(ValueError,'duplicate'):analyze(rows)
        with self.assertRaisesRegex(ValueError,'population'):analyze(self.rows[:-1])
    def test_outcomes_accounts_and_order_do_not_affect_audit(self):
        rows=deepcopy(self.rows)
        for r in rows:
            for field in ['Away Score','Home Score','NET $','Bet $','My Bet']:
                r[field]='REDACTED_UNUSED'
        self.assertEqual(analyze(rows[::-1]),analyze(self.rows))
if __name__=='__main__':unittest.main()
