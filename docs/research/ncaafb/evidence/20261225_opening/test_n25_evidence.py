import copy
import csv
from decimal import Decimal
import io
import json
import math
import os
from pathlib import Path
import tempfile
import unittest
import warnings
import zipfile

import n25_package_audit as package
import n25_forward_outcomes as outcomes

ZIP=Path(os.environ.get('N25_PACKAGE','n25_recovery/Sports-Betting/NCAAFB_Plan_B_Research_2026-12-21.zip'))
RECEIPT=Path(os.environ.get('N25_RECEIPT','dec24_receipt.json'))
SOURCES=Path(os.environ.get('N25_SOURCES','dec24_sources.json'))
BOARD=Path(os.environ.get('N25_BOARD','dec24_scoreboard.json'))

@unittest.skipUnless(all(p.exists() for p in (ZIP,RECEIPT,SOURCES,BOARD)), 'requires original saved ZIP and three source files; see research report')
class Evidence(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result=outcomes.evaluate(ZIP,RECEIPT,SOURCES,BOARD)

    def changed_zip(self, change):
        with zipfile.ZipFile(ZIP) as z:
            files=[(i.filename,z.read(i)) for i in z.infolist()]
        files=change(files)
        b=io.BytesIO()
        with warnings.catch_warnings():
            warnings.simplefilter('ignore',UserWarning)
            with zipfile.ZipFile(b,'w') as z:
                for n,v in files: z.writestr(n,v)
        return b.getvalue()

    def reject_zip(self, data, msg):
        with tempfile.NamedTemporaryFile(suffix='.zip') as p:
            p.write(data);p.flush()
            with self.assertRaisesRegex(ValueError,msg): package.audit(p.name)

    def mutate_source(self, change):
        receipt=json.loads(RECEIPT.read_bytes());sources=json.loads(SOURCES.read_bytes());board=json.loads(BOARD.read_bytes())
        change(receipt,sources,board)
        board_bytes=json.dumps(board).encode();sources['espn_bowls.json']['sha256']=outcomes.sha(board_bytes)
        sources_bytes=json.dumps(sources).encode();receipt['files']['sources.json']=outcomes.sha(sources_bytes);receipt['files']['espn_bowls.json']=outcomes.sha(board_bytes)
        with tempfile.TemporaryDirectory() as d:
            paths=[Path(d)/n for n in ('receipt.json','sources.json','board.json')]
            for p,b in zip(paths,(json.dumps(receipt).encode(),sources_bytes,board_bytes)):p.write_bytes(b)
            return outcomes.evaluate(ZIP,*paths)

    def test_package_inventory_and_original_bounds(self):
        r=package.audit(ZIP)
        self.assertEqual(r['archive_sha256'],'723d7bebefb36a530bff28aacda27a7eb09656ed65da8b26fcac863cd95173c5')
        self.assertEqual((r['archive_bytes'],r['members'],r['input_manifest_matches'],r['receipt_bound_members']),(688377,37,21,15))
        self.assertEqual(sum(bool(x['exact_members']) for x in r['runtime_references']),0)
        self.assertEqual(len(r['runtime_references']),11)

    def test_duplicate_zip_rejected(self):
        self.reject_zip(self.changed_zip(lambda f:f+[f[0]]),'duplicate')

    def test_path_traversal_rejected(self):
        self.reject_zip(self.changed_zip(lambda f:f+[('../escape.py',b'')]),'unsafe')

    def test_anchor_corruption_rejected(self):
        self.reject_zip(self.changed_zip(lambda f:[(n,b+b' ' if n=='data/p7/lock.json' else b) for n,b in f]),'anchor')

    def test_manifest_input_corruption_rejected(self):
        self.reject_zip(self.changed_zip(lambda f:[(n,b+b' ' if n=='data/team_context.csv' else b) for n,b in f]),'input mismatch')

    def test_coverage_golden_and_quarantine(self):
        r=self.result
        self.assertEqual(r['disposition_counts'],{'FINAL':8,'PENDING':25,'QUARANTINED_START_CHANGE':1})
        self.assertEqual((r['source_events'],r['canonical_market_records'],r['quote_sides_covered'],r['active_n']),(47,24,48,8))
        q=[x for x in r['dispositions'] if x['state'].startswith('QUARANTINED')]
        self.assertEqual(q[0]['espn_id'],'401874411')
        ids={x['espn_id'] for x in r['canonical_scores']}
        self.assertEqual(ids,{'401874407','401874408','401874409','401874410','401874412','401874413','401915245','401874414'})

    def test_scalar_price_and_scores_oracle(self):
        self.assertAlmostEqual(outcomes.implied(-270),270/370)
        self.assertAlmostEqual(outcomes.implied(230),100/330)
        self.assertEqual(outcomes.binary(.75,1)['brier'],.0625)
        self.assertAlmostEqual(outcomes.binary(.75,1)['log_loss'],-math.log(.75))
        with zipfile.ZipFile(ZIP) as z:
            f=list(csv.DictReader(io.StringIO(z.read('data/p7/forward.csv').decode('utf-8-sig'))))
        truth={x['espn_id']:(x['away'],x['home']) for x in self.result['dispositions'] if x['state']=='FINAL'}
        for market,side in [('Moneyline','Away'),('Spread','Away'),('Total','Over')]:
            sq=[]
            for row in f:
                if row['espn_id'] not in truth or (row['market'],row['side'])!=(market,side):continue
                a,h=truth[row['espn_id']]
                value=Decimal(a-h) if market=='Moneyline' else Decimal(a-h)+Decimal(row['line']) if market=='Spread' else Decimal(a+h)-Decimal(row['line'])
                self.assertNotEqual(value,0)
                p=Decimal(row['cal_p_win'])/(1-Decimal(row['cal_p_push']))
                sq.append((p-int(value>0))**2)
            expected=float(sum(sq)/len(sq))
            actual=next(x for x in self.result['p7_summary'] if (x['market'],x['metric'])==(market,'brier'))['P7']
            self.assertAlmostEqual(expected,actual,places=14)

    def test_body_hash_corruption_rejected(self):
        with tempfile.NamedTemporaryFile() as f:
            f.write(BOARD.read_bytes()+b' ');f.flush()
            with self.assertRaisesRegex(ValueError,'scoreboard hash'):outcomes.evaluate(ZIP,RECEIPT,SOURCES,f.name)

    def test_wrong_participant_rejected(self):
        def change(r,s,b):
            e=next(e for e in b['events'] if e['id']=='401874407')
            e['competitions'][0]['competitors'][0]['team']['id']='999999'
        with self.assertRaisesRegex(ValueError,'participant'):self.mutate_source(change)

    def test_duplicate_source_event_rejected(self):
        with self.assertRaisesRegex(ValueError,'duplicate source'):self.mutate_source(lambda r,s,b:b['events'].append(copy.deepcopy(b['events'][0])))

    def test_premature_final_rejected(self):
        def change(r,s,b):
            s['espn_bowls.json']['observed']='2026-12-20T05:00:00+00:00';r['observed']=s['espn_bowls.json']['observed']
        with self.assertRaisesRegex(ValueError,'premature final'):self.mutate_source(change)

    def test_synthetic_push_retained_separately(self):
        with zipfile.ZipFile(ZIP) as z:
            f=outcomes.rows(z.read('data/p7/forward.csv'))
        row=next(r for r in f if r['espn_id']=='401874407' and r['market']=='Spread' and r['side']=='Away')
        line=float(row['line']);self.assertEqual(line,int(line))
        def change(r,s,b):
            e=next(e for e in b['events'] if e['id']=='401874407');teams={x['homeAway']:x for x in e['competitions'][0]['competitors']}
            teams['home']['score']='20';teams['away']['score']=str(20-int(line))
        result=self.mutate_source(change)
        a=next(x for x in result['p7_summary'] if (x['market'],x['metric'])==('Spread','brier'))
        b=next(x for x in result['p7_summary'] if (x['market'],x['metric'])==('Spread','half_brier3'))
        self.assertEqual((a['n'],a['pushes'],b['n']),(7,1,8))

    def test_exact_deterministic_replay(self):
        self.assertEqual(self.result,outcomes.evaluate(ZIP,RECEIPT,SOURCES,BOARD))

if __name__=='__main__':unittest.main()
