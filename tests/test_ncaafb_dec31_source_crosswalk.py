import json,unittest
from copy import deepcopy
from scripts.research.ncaafb_dec31_source_crosswalk import audit,load_inputs
class Dec31SourceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.args=load_inputs()
    def test_exact_source_chain_population_and_new_candidates(self):
        r=audit(*self.args)
        self.assertEqual(r['source_coverage'],{'FINAL':22,'QUARANTINED':1,'PENDING':11})
        self.assertEqual((r['review_games'],r['new_candidate_count'],r['participant_matches']),(31,7,34))
        self.assertEqual((r['prior_final_scores_unchanged'],r['grade_margins_verified']),(15,22))
        self.assertEqual(r['admissions_this_run'],0)
    def test_body_and_review_child_corruption_rejected(self):
        a=list(self.args);a[5]=a[5]+b' '
        with self.assertRaisesRegex(ValueError,'body hash'):audit(*a)
        a=list(self.args);a[1]=a[1]+b' '
        with self.assertRaisesRegex(ValueError,'child hash'):audit(*a)
    def test_frozen_participant_mismatch_rejected(self):
        a=deepcopy(list(self.args));a[6][0]['away_id']='999999'
        with self.assertRaisesRegex(ValueError,'participant mismatch'):audit(*a)
    def test_prior_score_conflict_rejected_and_quarantine_retained(self):
        a=deepcopy(list(self.args));next(r for r in a[7]['dispositions'] if r['state']=='FINAL')['away']+=1
        with self.assertRaisesRegex(ValueError,'prior score conflict'):audit(*a)
        r=audit(*self.args);self.assertEqual([d['espn_id'] for d in r['start_conflicts']],['401874411'])
        self.assertNotIn('401874411',{d['espn_id'] for d in r['new_candidates']})
if __name__=='__main__':unittest.main()
