import csv,json,os,shutil,tempfile,unittest
from pathlib import Path
from datetime import timedelta
from gambling.betsheets.nfl.capture_v1 import convert,rows,digest,ts
ROOT=Path(os.environ.get("NFL_CAPTURE_FIXTURE_ROOT", ""))
REF=Path(os.environ.get("NFL_CAPTURE_REFERENCE", ""))
CUTOFF='2026-11-17T13:42:53.996078+00:00'
@unittest.skipUnless(os.environ.get("NFL_CAPTURE_FIXTURE_ROOT") and os.environ.get("NFL_CAPTURE_REFERENCE"), "Verified external capture fixture required")
class TestCapture(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)/'capture';shutil.copytree(ROOT/'nov17',self.root)
        self.data=rows(self.root/'quotes.csv')
    def save(self):
        with (self.root/'quotes.csv').open('w',newline='') as f:
            w=csv.DictWriter(f,fieldnames=list(self.data[0]));w.writeheader();w.writerows(self.data)
    def run_capture(self,cutoff=CUTOFF):return convert(self.root,REF,2026,11,cutoff)
    def update_raw(self,fn):
        p=self.root/'raw.body';d=json.loads(p.read_bytes());fn(d);raw=json.dumps(d).encode();p.write_bytes(raw)
        p=self.root/'raw.meta.json';m=json.loads(p.read_text());m.update(body_sha256=digest(raw),body_bytes=len(raw));p.write_text(json.dumps(m))
    def test_full(self):
        a,b,r=self.run_capture();self.assertEqual((len(a),len(b)),(66,66));self.assertFalse(r['production_authority']);self.assertTrue(all(not x['book_quote_utc'] for x in b))
    def test_duplicate(self):
        self.data.append(self.data[0]);self.save()
        with self.assertRaisesRegex(ValueError,'duplicate capture side'):self.run_capture()
    def test_tamper_raw(self):
        with (self.root/'raw.body').open('ab') as f:f.write(b'x')
        with self.assertRaisesRegex(ValueError,'checksum'):self.run_capture()
    def test_price_mismatch(self):
        self.data[0]['odds_american']='-101';self.save()
        with self.assertRaisesRegex(ValueError,'CSV/raw contract mismatch'):self.run_capture()
    def test_missing_side(self):
        eid=self.data[0]['event_id'];self.data.pop(0);self.save();a,b,r=self.run_capture()
        self.assertEqual((len(a),len(b)),(66,60));self.assertIn('MISSING_CAPTURE_SIDE',r['blocked_games'][eid]);self.assertEqual(sum(x['quote_status']=='MISSING_CAPTURE_SIDE' for x in a),1)
    def test_suspended(self):
        q=self.data[0];eid=q['event_id'];q['quote_status']='SUSPENDED';self.save()
        def mutate(d):
            e=next(e for g in d for e in g['events'] if e['id']==eid)
            o=next(o for g in e['displayGroups'] for m in g['markets'] if m['id']==q['market_id'] for o in m['outcomes'] if o['id']==q['outcome_id']);o['status']='S'
        self.update_raw(mutate);a,b,r=self.run_capture();self.assertEqual((len(a),len(b)),(66,60));self.assertIn('SUSPENDED',r['blocked_games'][eid])
    def test_missing_handicap(self):
        q=next(x for x in self.data if x['market']=='Spread');eid=q['event_id'];q['line']='';q['quote_status']='NOT_OFFERED';self.save()
        def mutate(d):
            e=next(e for g in d for e in g['events'] if e['id']==eid)
            o=next(o for g in e['displayGroups'] for m in g['markets'] if m['id']==q['market_id'] for o in m['outcomes'] if o['id']==q['outcome_id']);o['price'].pop('handicap')
        self.update_raw(mutate);a,b,r=self.run_capture();self.assertEqual((len(a),len(b)),(66,60));self.assertIn('NOT_OFFERED',r['blocked_games'][eid])
    def test_stale(self):
        a,b,r=self.run_capture((ts(CUTOFF)+timedelta(seconds=901)).isoformat());self.assertEqual(len(b),0);self.assertTrue(all('STALE_CAPTURE' in x for x in r['blocked_games'].values()))
    def test_future_receipt(self):
        a,b,r=self.run_capture((ts(CUTOFF)-timedelta(seconds=1)).isoformat());self.assertEqual(len(b),0);self.assertTrue(all('INVALID_CAPTURE_CHRONOLOGY' in x for x in r['blocked_games'].values()))
    def test_post_start(self):
        a,b,r=self.run_capture('2026-11-25T00:00:00Z');self.assertEqual(len(b),0);self.assertTrue(all('GAME_STARTED_OR_LIVE' in x for x in r['blocked_games'].values()))
    def test_snapshot_mismatch(self):
        self.data[0]['snapshot_as_of_utc']='2026-11-17T13:00:00Z';self.save()
        with self.assertRaisesRegex(ValueError,'Inconsistent capture identity'):self.run_capture()
    def test_schedule_mismatch(self):
        p=Path(self.tmp.name)/'schedule.csv';data=rows(REF);eid=self.data[0]['event_id'];r=next(x for x in data if x['game_id']=='2026_11_IND_HOU');r['gametime_et']='20:16'
        with p.open('w',newline='') as f:
            w=csv.DictWriter(f,fieldnames=list(data[0]));w.writeheader();w.writerows(data)
        a,b,report=convert(self.root,p,2026,11,CUTOFF);self.assertEqual(len(b),60);self.assertIn('KICKOFF_NOT_VERIFIED_OR_MISMATCH',report['blocked_games'][eid])
if __name__=='__main__':unittest.main()
