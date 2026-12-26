import copy
import json
from pathlib import Path
import tempfile
import unittest
import n25_snapshot_audit as a

PACKAGE='n25_recovery/Sports-Betting/NCAAFB_Plan_B_Research_2026-12-21.zip'
BASELINE='n25_outcomes_result.json'
PREFIXES=['late','dec22','dec23','dec24']

class SnapshotAudit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.result=a.audit(PACKAGE,PREFIXES,BASELINE)

    def changed(self, mutate):
        with tempfile.TemporaryDirectory() as d:
            prefixes=[]
            for label in PREFIXES:
                r,s,b=[json.loads(Path(label+'_'+k+'.json').read_bytes()) for k in ('receipt','sources','scoreboard')]
                mutate(label,r,s,b)
                bb=json.dumps(b).encode();s['espn_bowls.json']['sha256']=a.sha(bb)
                sb=json.dumps(s).encode();r['files']['sources.json']=a.sha(sb);r['files']['espn_bowls.json']=a.sha(bb)
                prefix=str(Path(d)/label);prefixes.append(prefix)
                for k,v in [('receipt',json.dumps(r).encode()),('sources',sb),('scoreboard',bb)]:Path(prefix+'_'+k+'.json').write_bytes(v)
            return a.audit(PACKAGE,prefixes,BASELINE)

    def test_unique_counts_and_baseline_preserved(self):
        r=self.result
        self.assertEqual((r['snapshot_count'],r['game_snapshot_records'],r['final_observations_including_quarantine'],r['unique_final_games_including_quarantine']),(4,136,18,9))
        self.assertEqual((r['baseline_admitted_games'],r['baseline_admitted_final_observations'],r['new_admitted_games']),(8,16,0))
        self.assertEqual([s['roster_finals'] for s in r['snapshots']],[2,2,5,9])

    def test_change_window_keeps_quarantine(self):
        c=self.result['start_changes'];self.assertEqual(len(c),1);self.assertEqual(c[0]['espn_id'],'401874411')
        self.assertAlmostEqual(c[0]['change_window_seconds'],86399.546845)
        self.assertLess(a.clock(c[0]['last_original_observed']),a.clock(c[0]['original_start_utc']))
        self.assertGreater(a.clock(c[0]['first_changed_observed']),a.clock(c[0]['original_start_utc']))
        self.assertEqual(c[0]['disposition'],'QUARANTINE_RETAINED')

    def test_conflicting_final_rejected(self):
        def mutate(label,r,s,b):
            if label=='dec24':
                e=next(e for e in b['events'] if e['id']=='401874407');e['competitions'][0]['competitors'][0]['score']='11'
        with self.assertRaisesRegex(ValueError,'final score conflict'):self.changed(mutate)

    def test_final_regression_rejected(self):
        def mutate(label,r,s,b):
            if label=='dec24':
                e=next(e for e in b['events'] if e['id']=='401874407');e['status']['type'].update(completed=False,state='pre',name='STATUS_SCHEDULED')
        with self.assertRaisesRegex(ValueError,'final regressed'):self.changed(mutate)

    def test_participant_drift_rejected(self):
        def mutate(label,r,s,b):
            if label=='dec23':next(e for e in b['events'] if e['id']=='401874411')['competitions'][0]['competitors'][0]['team']['id']='999'
        with self.assertRaisesRegex(ValueError,'participant conflict'):self.changed(mutate)

    def test_competition_time_conflict_rejected(self):
        def mutate(label,r,s,b):
            if label=='dec23':next(e for e in b['events'] if e['id']=='401874411')['competitions'][0]['date']='2026-12-23T02:00Z'
        with self.assertRaisesRegex(ValueError,'competition start conflict'):self.changed(mutate)

    def test_reordered_inputs_deterministic(self):
        self.assertEqual(self.result,a.audit(PACKAGE,list(reversed(PREFIXES)),BASELINE))

    def test_hash_corruption_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            prefix=str(Path(d)/'broken')
            for k in ('receipt','sources','scoreboard'):Path(prefix+'_'+k+'.json').write_bytes(Path('late_'+k+'.json').read_bytes()+(b' ' if k=='scoreboard' else b''))
            with self.assertRaisesRegex(ValueError,'body hash'):a.audit(PACKAGE,[prefix],BASELINE)

if __name__=='__main__':unittest.main()
