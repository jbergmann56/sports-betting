import json,unittest
from pathlib import Path
from copy import deepcopy
from scripts.research.ncaafb_provenance_week_stability import evaluate,scenarios,METRICS
from scripts.research.ncaafb_frozen_paired_comparison import load_cohort

class StabilityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows=load_cohort('docs/research/ncaafb/evidence/single_state_frozen_20261230_0300.csv')
        cls.baseline=json.loads(Path('docs/research/ncaafb/evidence/year_provenance_20261231_0200.json').read_text())
    def test_all_nine_omissions_retained(self):
        r=evaluate(self.rows,self.baseline);self.assertEqual(r['total_scenarios'],9)
        self.assertEqual([x['omitted_week'] for x in r['groups']['other_sources']['scenarios']],['13','14','15','90','91','92'])
    def test_every_omission_conserves_group_records_and_keys(self):
        for g in evaluate(self.rows,self.baseline)['groups'].values():
            for r in g['scenarios']:
                self.assertEqual(r['dropped_records']+r['retained_records'],g['baseline_records'])
                self.assertEqual(r['dropped_keys']+r['retained_keys'],g['baseline_keys'])
    def test_baseline_conflict_rejected(self):
        b=deepcopy(self.baseline);b['years']['2024']['stored_original']['equal_key'][METRICS[0]]+=.001
        with self.assertRaisesRegex(ValueError,'baseline metric conflict'):evaluate(self.rows,b)
    def test_single_week_cannot_be_omitted(self):
        rows=[r for r in self.rows if r['test_year']=='2024' and r['game_key'].split('|')[1]=='10']
        with self.assertRaisesRegex(ValueError,'no retained week'):scenarios(rows)
    def test_key_loss_oracle_and_sign_changes(self):
        result=evaluate(self.rows,self.baseline)
        self.assertEqual(result['groups']['stored_original']['ranges'][METRICS[0]]['opposite_sign_omissions'],['11','12'])
        self.assertEqual(result['groups']['other_sources']['ranges'][METRICS[0]]['opposite_sign_omissions'],[])
        s=result['groups']['stored_original']['scenarios'][0];keys={}
        for r in self.rows:
            if r['test_year']=='2024' and r['outcome_tier']=='stored_original_scores' and r['game_key'].split('|')[1]!='10':
                p,q,y=[float(r[k]) for k in ['archived_probability','market_no_vig_decisive','repaired_outcome']]
                keys.setdefault(r['game_key'],[]).append((p-y)**2-(q-y)**2)
        oracle=sum(sum(v)/len(v) for v in keys.values())/len(keys)
        self.assertAlmostEqual(oracle,s['equal_key'][METRICS[0]],places=12)

if __name__=='__main__':unittest.main()
