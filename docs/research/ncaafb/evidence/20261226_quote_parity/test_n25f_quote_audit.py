import copy,unittest
from decimal import Decimal
from n25f_quote_audit import compare,event_contracts,number

def fixture():
 e={'id':'1','startTime':1793750400000,'competitors':[{'id':'a','name':'Away','home':False},{'id':'h','name':'Home','home':True}],'displayGroups':[{'markets':[]}]}
 specs=[('2W-HCAP',[('A','-3','-110','a'),('H','3','-110','h')]),('2W-12',[('A',None,'-150','a'),('H',None,'130','h')]),('2W-OU',[('O','50','-110',None),('U','50','-110',None)])]
 for i,(key,outs) in enumerate(specs):
  m={'id':str(i),'key':key,'status':'O','period':{'description':'Game','main':True,'live':False},'outcomes':[]}
  for j,(side,line,odds,cid) in enumerate(outs):
   o={'id':str(i*2+j),'type':side,'status':'O','price':{'id':str(i*2+j),'american':odds}}
   if line is not None:o['price']['handicap']=line
   if cid:o['competitorId']=cid
   m['outcomes'].append(o)
  e['displayGroups'][0]['markets'].append(m)
 r={'Away':'Away','Home':'Home','KickoffCT':'2026-11-03 18:00','AwaySpread':'-3','HomeSpread':'3','AwaySpreadOdds':'-110','HomeSpreadOdds':'-110','AwayML':'-150','HomeML':'130','Total':'50','OverOdds':'-110','UnderOdds':'-110'}
 return e,r
class QuoteAuditTests(unittest.TestCase):
 def test_synthetic_exact_and_rank_time_formats(self):
  e,r=fixture();r['Home']='Home (#11)';r['KickoffCT']='2026-11-03T18:00:00-06:00';self.assertEqual(compare(e,r),[])
 def test_changed_price_detected(self):
  e,r=fixture();r['AwayML']='-155';self.assertEqual(compare(e,r)[0]['field'],'AwayML')
 def test_competitor_side_conflict_rejected(self):
  e,_=fixture();e['displayGroups'][0]['markets'][0]['outcomes'][0]['competitorId']='h'
  with self.assertRaisesRegex(ValueError,'competitor-side'):event_contracts(e)
 def test_duplicate_main_rejected(self):
  e,_=fixture();e['displayGroups'][0]['markets'].append(copy.deepcopy(e['displayGroups'][0]['markets'][0]))
  with self.assertRaisesRegex(ValueError,'duplicate'):event_contracts(e)
 def test_missing_ml_preserved(self):
  e,r=fixture();del e['displayGroups'][0]['markets'][1];r['AwayML']=r['HomeML']='';self.assertEqual(compare(e,r),[]);self.assertEqual(len(event_contracts(e)[0]),4)
 def test_filled_missing_ml_flagged(self):
  e,r=fixture();del e['displayGroups'][0]['markets'][1];self.assertEqual(len(compare(e,r)),2)
 def test_wrong_period_not_adopted(self):
  e,r=fixture();e['displayGroups'][0]['markets'][1]['period']['description']='First Half';self.assertEqual(len(compare(e,r)),2)
 def test_even_and_missing_nonfinite(self):
  self.assertEqual(number('EVEN'),Decimal(100))
  for v in ['',None,'NaN','Infinity','x']:
   with self.assertRaises(ValueError):number(v)
if __name__=='__main__':unittest.main()
