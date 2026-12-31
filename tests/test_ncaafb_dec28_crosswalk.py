import unittest
from copy import deepcopy
from scripts.research.ncaafb_dec28_crosswalk import audit

class CrosswalkTests(unittest.TestCase):
    def setUp(self):
        self.f=[dict(espn_id='1',matchup='A @ B',start_utc='2026-12-21T16:00:00+00:00',away_id='2',home_id='3')]
        self.e=dict(id='1',competitions=[dict(date='2026-12-21T16:00Z',status=dict(type=dict(completed=True)),competitors=[dict(homeAway='away',team=dict(id='2'),score='7'),dict(homeAway='home',team=dict(id='3'),score='10')])])
    def run_audit(self,e=None,observed='2026-12-28T13:30:04+00:00'):
        return audit(self.f,dict(events=[e or self.e]),[],observed)
    def test_final_is_not_admission(self):
        r=self.run_audit();self.assertEqual(r['states'],{'SOURCE_FINAL_REQUIRES_CONTRACT_VALIDATION':1});self.assertEqual(r['admissions'],0)
    def test_changed_start_quarantines(self):
        e=deepcopy(self.e);e['competitions'][0]['date']='2026-12-21T16:10Z'
        self.assertIn('QUARANTINED_IDENTITY_OR_START',self.run_audit(e)['states'])
    def test_reversed_participants_quarantines(self):
        e=deepcopy(self.e);e['competitions'][0]['competitors'][0]['team']['id']='3'
        self.assertIn('QUARANTINED_IDENTITY_OR_START',self.run_audit(e)['states'])
    def test_duplicate_source_rejected(self):
        with self.assertRaisesRegex(ValueError,'duplicate identity'):audit(self.f,dict(events=[self.e,self.e]),[],'2026-12-28T00:00:00+00:00')
    def test_premature_final_rejected(self):
        with self.assertRaisesRegex(ValueError,'premature final'):self.run_audit(observed='2026-12-20T00:00:00+00:00')

if __name__=='__main__':unittest.main()
