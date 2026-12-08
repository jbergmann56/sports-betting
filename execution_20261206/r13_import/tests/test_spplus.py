import unittest,sys,tempfile,csv,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from spplus import attach,BASE
class SPPlus(unittest.TestCase):
    def test_pairing(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t);(p/'sources').mkdir();src=p/'sources/test.xlsx';src.write_bytes(b'fixture');f=dict(baseline_id=BASE,week=13,away='A',home='B',kickoff_utc='2026-11-28T19:00:00Z',observed_at_utc='2026-11-27T19:00:00Z',home_win_probability='.6',source_sha256=hashlib.sha256(src.read_bytes()).hexdigest(),forecast_id='fixture',source_url='fixture',timing_status='OBSERVED_PREGAME',pregame_observed='1',home_margin='5',projected_total='50');path=p/'f.csv'
            def save():
                with path.open('w') as o:w=csv.DictWriter(o,fieldnames=list(f));w.writeheader();w.writerow(f)
            save();q=dict(away='A',home='B',tip='2026-11-28 13:00 CT',period='Full game',quote_observed_utc='2026-11-28T18:00:00Z');r=dict(matchup='A @ B',tip=q['tip'],period=q['period'],market='Moneyline',side='Home',odds=-100,ev=.123)
            def run():return attach([r],[q],path,13)[0][0]
            self.assertAlmostEqual(run()['baseline_ev'],.2);self.assertEqual(run()['ev'],.123)
            r['side']='Away';self.assertAlmostEqual(run()['baseline_ev'],-.2)
            r.update(market='Spread',side='Home',line=-3);self.assertEqual(run()['baseline_point_edge'],2);self.assertIsNone(run()['baseline_ev'])
            r.update(market='Total',side='Under',line=53);self.assertEqual(run()['baseline_point_edge'],3)
            q['quote_observed_utc']='';self.assertEqual(run()['baseline_status'],'QUOTE_TIMING_UNVERIFIED')
            q['quote_observed_utc']='2026-11-28T19:00:00Z';self.assertIsNone(run()['baseline_ev'])
            f['pregame_observed']='0';save();self.assertEqual(run()['baseline_status'],'FORECAST_TIMING_UNVERIFIED')
            src.write_bytes(b'corrupt');self.assertRaises(ValueError,run)
    def test_missing(self):
        r=dict(matchup='A @ B',tip='2026-11-28 13:00 CT',period='Full game',market='Moneyline');self.assertEqual(attach([r],[],None,13)[0][0]['baseline_status'],'NO_FORECAST_MATCH')
