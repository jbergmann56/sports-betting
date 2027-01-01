import unittest
from copy import deepcopy
from scripts.research.ncaafb_seven_final_increment import inputs,build,IDS
class SevenFinalTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.args=inputs()
    def test_increment_and_saved_records_conserve(self):
        r=build(*self.args)
        self.assertEqual(r['coverage'],{'FINAL':22,'QUARANTINED_START_CHANGE':1,'PENDING':11})
        self.assertEqual((len(r['new_canonical_scores']),len(r['canonical_scores'])),(21,66))
        self.assertEqual(r['canonical_scores'][:45],self.args[2]['canonical_scores'])
        self.assertEqual(r['old_probabilities_rescored'],0)
    def test_later_quote_or_bad_clock_rejected(self):
        for key,value in [('quote_as_of_utc','2026-12-31T01:06:31+00:00'),('candidate_score_utc','2027-01-02T00:00:00+00:00')]:
            a=deepcopy(self.args);next(r for r in a[0] if r['espn_id'] in IDS)[key]=value
            with self.assertRaises(ValueError):build(*a)
    def test_missing_probability_and_mirrored_line_rejected(self):
        a=deepcopy(self.args);next(r for r in a[0] if r['espn_id'] in IDS)['cal_p_win']=''
        with self.assertRaises(ValueError):build(*a)
        a=deepcopy(self.args);r=next(r for r in a[0] if r['espn_id'] in IDS and r['market']=='Spread');r['line']=str(float(r['line'])+.5)
        with self.assertRaisesRegex(ValueError,'spread symmetry'):build(*a)
    def test_duplicate_admission_rejected(self):
        a=deepcopy(self.args);old_id=a[2]['canonical_scores'][0]['espn_id'];new_id=sorted(IDS)[0]
        for r in a[2]['canonical_scores']:
            if r['espn_id']==old_id:r['espn_id']=new_id
        with self.assertRaisesRegex(ValueError,'duplicate admission'):build(*a)
    def test_new_moneyline_scores_match_direct_oracle(self):
        result=build(*self.args);f=self.args[0]
        for final in result['new_finals']:
            source=next(r for r in f if r['espn_id']==final['espn_id'] and r['market']=='Moneyline' and r['side']=='Away')
            p=float(source['cal_p_win'])/(1-float(source['cal_p_push']));y=int(final['away']>final['home'])
            scored=next(r for r in result['new_canonical_scores'] if r['espn_id']==final['espn_id'] and r['market']=='Moneyline')
            self.assertAlmostEqual(scored['P7_brier'],(p-y)**2,places=14)
if __name__=='__main__':unittest.main()
