import math,unittest
from copy import deepcopy
from scripts.research.ncaafb_active_seven_increment import inputs,build
class ActiveSevenTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.args=inputs()
    def test_seven_new_fifteen_old_conservation(self):
        r=build(*self.args)
        self.assertEqual((len(r['new_scores']),len(r['active_scores'])),(7,22))
        self.assertEqual(r['active_scores'][:15],self.args[3]['active_scores'])
        self.assertEqual(r['coverage'],{'final':22,'pending':8,'quarantined':1})
        self.assertEqual((r['new_ml_sides_verified'],r['new_spread_sides_verified']),(14,14))
    def test_later_quote_and_market_anchor_rejected(self):
        eid=self.args[4]['new_finals'][0]['espn_id'];event=next(r['event_id'] for r in self.args[0] if r['espn_id']==eid)
        a=deepcopy(self.args);next(q for q in a[1] if q['event_id']==event)['snapshot_as_of_utc']='2026-12-31T01:06:31+00:00'
        with self.assertRaisesRegex(ValueError,'quote identity/time'):build(*a)
        a=deepcopy(self.args);next(r for r in a[0] if r['espn_id']==eid)['book_win']='0.99'
        with self.assertRaisesRegex(ValueError,'market anchor'):build(*a)
    def test_crosswalk_and_final_start_mismatch_rejected(self):
        eid=self.args[4]['new_finals'][0]['espn_id'];a=deepcopy(self.args)
        next(r for r in a[0] if r['espn_id']==eid)['away_id']='999999'
        with self.assertRaisesRegex(ValueError,'crosswalk'):build(*a)
        a=deepcopy(self.args);a[4]['new_finals'][0]['start_utc']='2027-01-02T00:00:00+00:00'
        with self.assertRaisesRegex(ValueError,'final start'):build(*a)
    def test_missing_probability_and_duplicate_admission_rejected(self):
        a=deepcopy(self.args);eid=a[4]['new_finals'][0]['espn_id'];next(r for r in a[0] if r['espn_id']==eid)['active_win']='nan'
        with self.assertRaisesRegex(ValueError,'invalid probability'):build(*a)
        a=deepcopy(self.args);a[3]['active_scores'][0]['espn_id']=eid
        with self.assertRaisesRegex(ValueError,'duplicate admission'):build(*a)
    def test_new_scores_match_independent_active_oracle(self):
        r=build(*self.args)
        for final in self.args[4]['new_finals']:
            f=next(x for x in self.args[0] if x['espn_id']==final['espn_id']);o=next(x for x in r['new_scores'] if x['espn_id']==final['espn_id'])
            p=float(f['active_win']);y=int(final['away']>final['home']);margin=final['away']-final['home']
            self.assertAlmostEqual(o['active_brier'],(p-y)**2,places=14)
            self.assertAlmostEqual(o['active_log_loss'],-math.log(p if y else 1-p),places=14)
            self.assertAlmostEqual(o['active_absolute_margin_error'],abs(float(f['active_margin'])-margin),places=12)
if __name__=='__main__':unittest.main()
