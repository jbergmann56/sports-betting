import csv,json,hashlib,tempfile,unittest
from pathlib import Path
from cash_cohorts import load

class CashTests(unittest.TestCase):
 def setUp(self):
  self.temp=tempfile.TemporaryDirectory();self.root=Path(self.temp.name)
  self.ledger=[dict(wager_id='a',sport='NCAABB',status='Settled',market='Spread',net_pnl_cents='90',stake_cents='100',settled_date_chicago='2026-12-01')]
  self.cohorts=[dict(sport='NCAABB',market='spread',match_basis='parent',direction='',model_or_role='',tier='',bets='1',pnl_cents='90',risk_cents='100')]
  self.manifest={'schema_version':1,'sport':'NCAABB','as_of_date':'2026-12-01','covered_markets':['spread'],'settled_totals':{'bets':1,'pnl_cents':90,'risk_cents':100},'sources':{}}
  self.write()
 def tearDown(self):self.temp.cleanup()
 def write(self):
  for key,rows,fields in [('ledger',self.ledger,list(self.ledger[0])),('cohorts',self.cohorts,list(self.cohorts[0])),('exact_segments',getattr(self,'exact',[]),['model_version','market','segment','bets','pnl_cents','risk_cents'])]:
   p=self.root/(key+'.csv')
   with p.open('w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
   self.manifest['sources'][key]={'path':p.name,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
  (self.root/'cash_manifest.json').write_text(json.dumps(self.manifest))
 def test_new_date(self):
  basis,row=load(self.root)({'Market':'Spread','Model':'V4','Side':'Away','Original tier':'B','Exact structural segment':'unknown'})
  self.assertEqual(int(row['pnl_cents']),90);self.assertTrue(basis.startswith('Market only'))
 def test_checksum(self):
  with (self.root/'ledger.csv').open('a') as f:f.write('\n')
  with self.assertRaisesRegex(ValueError,'checksum'):load(self.root)
 def test_duplicate(self):
  self.ledger.append(self.ledger[0].copy());self.write()
  with self.assertRaisesRegex(ValueError,'Duplicate'):load(self.root)
 def test_cutoff(self):
  self.manifest['as_of_date']='2026-11-30';self.write()
  with self.assertRaisesRegex(ValueError,'cutoff'):load(self.root)
 def test_totals(self):
  self.manifest['settled_totals']['pnl_cents']=91;self.write()
  with self.assertRaisesRegex(ValueError,'control totals'):load(self.root)
 def test_parent(self):
  self.cohorts[0]['pnl_cents']='91';self.write()
  with self.assertRaisesRegex(ValueError,'market reconciliation'):load(self.root)
 def test_duplicate_exact_segment(self):
  row=dict(model_version='NCAABB_V4_THROUGH2025',market='spread',segment='s',bets='1',pnl_cents='90',risk_cents='100')
  self.exact=[row,row.copy()];self.write()
  with self.assertRaisesRegex(ValueError,'Duplicate exact segment'):load(self.root)
 def test_duplicate_original_cohort(self):
  row=dict(self.cohorts[0],match_basis='original_exact',model_or_role='NCAABB_V4_THROUGH2025',direction='away',tier='B')
  self.cohorts.extend([row,row.copy()]);self.write()
  with self.assertRaisesRegex(ValueError,'Duplicate original cohort'):load(self.root)
 def test_duplicate_role_cohort(self):
  row=dict(self.cohorts[0],match_basis='current_role_tier',model_or_role='Champion',direction='away',tier='B')
  self.cohorts.extend([row,row.copy()]);self.write()
  with self.assertRaisesRegex(ValueError,'Duplicate role cohort'):load(self.root)
 def test_external_path(self):
  with tempfile.TemporaryDirectory() as other:
   p=Path(other)/'ledger.csv';p.write_bytes((self.root/'ledger.csv').read_bytes())
   self.manifest['sources']['ledger']['path']=str(p)
   (self.root/'cash_manifest.json').write_text(json.dumps(self.manifest))
   with self.assertRaisesRegex(ValueError,'outside data root'):load(self.root)
 def test_unknown_model(self):
  self.cohorts.append(dict(self.cohorts[0],match_basis='current_role_tier',model_or_role='',direction='away',tier='B',pnl_cents='10'));self.write()
  basis,row=load(self.root)({'Market':'Spread','Model':'unknown','Side':'Away','Original tier':'B','Exact structural segment':'unknown'})
  self.assertTrue(basis.startswith('Market only'));self.assertEqual(int(row['pnl_cents']),90)
if __name__=='__main__':unittest.main()

