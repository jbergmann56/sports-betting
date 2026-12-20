import copy,shutil,tempfile,unittest
from pathlib import Path
from forecast_audit import *
class ForecastTests(unittest.TestCase):
 def test_original_chain(self):
  r=audit('newpacket','native19')
  self.assertEqual((r['forecast_rows'],r['native_quotes'],r['supported_games']),(390,234,34))
  self.assertEqual(r['status_counts'],{'SCORED_EV':69,'EVALUATED_NO_PROBABILITY':268,'UNSCORED':53})
  self.assertEqual(r['native_verified_pending_quote_enrichments'],{'line':40,'odds':50,'pending_status':50})
  self.assertEqual(r['prospective_admissions'],0)
 def test_even_price(self):self.assertEqual(american('EVEN'),100.)
 def test_forecast_corruption_rejected(self):
  qs={q['price_id']:q for q in rows('native19/quotes.csv')};ea={e['event_id']:e for e in read('newpacket/event_audit.json')}
  for k,v in [('odds','-999'),('quote_id','missing'),('score_utc','2030-01-01T00:00:00+00:00')]:
   rs=rows('newpacket/all.csv');rs[0][k]=v
   with self.assertRaises(ValueError):validate_forecasts(rs,qs,ea)
 def test_invalid_vector_and_duplicate_rejected(self):
  qs={q['price_id']:q for q in rows('native19/quotes.csv')};ea={e['event_id']:e for e in read('newpacket/event_audit.json')}
  rs=rows('newpacket/all.csv');i=next(i for i,r in enumerate(rs) if r['p_win']);rs[i]['p_win']='nan'
  with self.assertRaises(ValueError):validate_forecasts(rs,qs,ea)
  rs=rows('newpacket/all.csv');rs.append(rs[0])
  with self.assertRaises(ValueError):validate_forecasts(rs,qs,ea)
 def test_native_line_corruption_rejected(self):
  qs=rows('native19/quotes.csv');qs[0]['line']='99'
  with self.assertRaises(ValueError):validate_quotes(qs,read('native19/0002_NCAAFB_coupon_prematch_nolimit.body'))
 def test_pinned_file_corruption_rejected(self):
  for name in ['quotes.csv','manifest.json','0002_NCAAFB_coupon_prematch_nolimit.meta.json','0002_NCAAFB_coupon_prematch_nolimit.body']:
   with tempfile.TemporaryDirectory() as d:
    p=Path(d)/'native';shutil.copytree('native19',p)
    with (p/name).open('a') as f:f.write('changed')
    with self.assertRaises(ValueError):audit('newpacket',p)
if __name__=='__main__':unittest.main()
