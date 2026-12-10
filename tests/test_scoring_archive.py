import csv, hashlib, json, tempfile, unittest, shutil
from pathlib import Path
try:
    from gambling.betsheets.nfl.scoring_archive import register, verify, now, sha, csv_bytes
except ModuleNotFoundError:
    from scoring_archive import register, verify, now, sha, csv_bytes

class ArchiveTests(unittest.TestCase):
    def setUp(self):
        t=tempfile.TemporaryDirectory();self.addCleanup(t.cleanup);self.root=Path(t.name);self.d=self.root/'run';self.d.mkdir();self.store=self.root/'store'
        base=dict(game_key='2026_12_A_B',event_id='A_B',market='Moneyline',side='Away',bet='A ML',tip_ct='2026-11-29 12:00 CT',matchup='A @ B',line='',odds='100')
        self.rows=[dict(base,role=x,model=m,status='CONDITIONAL_EV_ONLY_PUSH_UNAVAILABLE',authorization='NOT_CERTIFIED',conditional_ev=v,ev='',proxy_ev='',tier='Research',segment='synthetic') for x,m,v in [('CHAMPION','C','.01'),('CHALLENGER','H','-.02')]]
        self.report=dict(status='RESEARCH_REPLAY_NOT_CERTIFIED',production_authority=False,wagering_authorized=False,verified_payloads=83,input_hashes={k:'a'*64 for k in ('history','reference','final_observations')},cutoff='2026-11-29T11:00:00-06:00',contracts=1,model_rows=2,blocked_rows=0,scorer_rows=2,positive_records=1,execution_mode='ARCHIVED_REPLAY')
        (self.d/'paste.txt').write_text('synthetic paste');self.report['paste_sha256']=sha((self.d/'paste.txt').read_bytes());(self.d/'pasted_odds.csv').write_bytes(csv_bytes([base]))
        for n in ('betsheet.xlsx','positive_signals.csv','all_contracts.csv'):(self.d/n).write_text('synthetic output, not a real workbook')
        self.save()
    def save(self):
        (self.d/'ledger.csv').write_bytes(csv_bytes(self.rows));self.report['output_hashes']={n:sha((self.d/n).read_bytes()) for n in ('ledger.csv','pasted_odds.csv','betsheet.xlsx','positive_signals.csv','all_contracts.csv')};(self.d/'run_report.json').write_text(json.dumps(self.report))
    def add(self):return register(self.d,self.store)
    def test_register(self):
        r=self.add();m=verify(self.store/r['run_id']);self.assertEqual(m['model_records'],2);self.assertEqual(m['registration_kind'],'RETROSPECTIVE_IMPORT');self.assertFalse(m['prospective_certified']);self.assertIsNone(m['execution_started_utc'])
    def test_idempotence(self):
        r=self.add();p=self.store/r['run_id']/'manifest.json';before=p.read_bytes();self.assertEqual(self.add()['status'],'ALREADY_REGISTERED');self.assertEqual(p.read_bytes(),before)
    def test_distinct_predictions(self):
        r=self.add();p=self.store/r['run_id']/'predictions.csv'
        with p.open() as f: rows=list(csv.DictReader(f))
        self.assertEqual(len({r['prediction_id'] for r in rows}),2);self.assertEqual(rows[0]['tier'],'Research');self.assertEqual(rows[0]['conditional_ev'],'.01')
    def test_changed_run(self):
        a=self.add();self.report['cutoff']='2026-11-29T11:01:00-06:00';self.save();b=self.add();self.assertNotEqual(a['run_id'],b['run_id'])
    def test_tampered_output(self):
        (self.d/'ledger.csv').write_text('bad');self.assertRaisesRegex(ValueError,'Output hash mismatch',self.add)
    def test_missing_output(self):
        (self.d/'betsheet.xlsx').unlink();self.assertRaises(FileNotFoundError,self.add)
    def test_tampered_archive(self):
        r=self.add();(self.store/r['run_id']/'predictions.csv').write_text('bad');self.assertRaisesRegex(ValueError,'Archive checksum mismatch',self.add)
    def test_duplicate(self):
        self.rows[1]=dict(self.rows[0]);self.save();self.assertRaisesRegex(ValueError,'duplicate',self.add)
    def test_quote_mismatch(self):
        self.rows[1]['odds']='120';self.save();self.assertRaisesRegex(ValueError,'Quote/model identity mismatch',self.add)
    def test_failed_run(self):
        self.report['status']='FAILED';self.save();self.assertRaisesRegex(ValueError,'Not a completed',self.add)
    def test_counts(self):
        self.report['positive_records']=0;self.save();self.assertRaisesRegex(ValueError,'Run count mismatch',self.add)
    def test_blocked_ev(self):
        self.rows[0]['status']='BLOCKED_NO_SCORING';self.save();self.assertRaisesRegex(ValueError,'Blocked record contains EV',self.add)
    def test_execution_context(self):
        s=now();r=register(self.d,self.store,execution_started=s,execution_completed=now(),authority_sha256='f'*64);m=verify(self.store/r['run_id']);self.assertEqual(m['registration_kind'],'RUNNER_EXECUTION_LOCAL_CLOCK_UNVERIFIED');self.assertFalse(m['prospective_certified']);self.assertEqual(m['authority_sha256'],'f'*64)
    def test_naive_time(self):
        self.assertRaisesRegex(ValueError,'Offset-aware',register,self.d,self.store,execution_started='2026-01-01T00:00:00',execution_completed=now())
    def test_unsafe_report_path(self):
        self.report['output_hashes']['../x']='a'*64;(self.d/'run_report.json').write_text(json.dumps(self.report));self.assertRaisesRegex(ValueError,'output inventory',self.add)
    def test_raw_paste(self):
        (self.d/'paste.txt').write_text('bad');self.assertRaisesRegex(ValueError,'Paste hash mismatch',self.add)
    def test_archive_extra(self):
        r=self.add();(self.store/r['run_id']/'extra').write_text('bad');self.assertRaisesRegex(ValueError,'Archive inventory mismatch',self.add)
if __name__=='__main__':unittest.main()
