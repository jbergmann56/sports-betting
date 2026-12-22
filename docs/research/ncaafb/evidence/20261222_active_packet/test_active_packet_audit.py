import copy,json,unittest
from pathlib import Path
from unittest.mock import patch
import active_packet_audit as a

class ActivePacketAudit(unittest.TestCase):
    def setUp(self):
        p=Path('active_originals');self.args=[json.loads((p/'receipt.json').read_bytes()),json.loads((p/'parameters.json').read_bytes())]+[a.readcsv(p/n) for n in ['forward.csv','excluded.csv','quote_evidence.csv','historical.csv','december.csv']]+[a.readcsv(Path('new_sources/phase7/forward.csv'))]
    def test_originals_counts_and_gate_separation(self):
        r=a.audit();self.assertEqual((r['matching_payloads'],r['forward_games'],r['excluded_games'],r['quote_rows']),(7,31,4,210));self.assertEqual(r['forward_gate_counts'],{'BELOW_Z':31});self.assertEqual(r['stored_binary_win_scalars'],93);self.assertEqual(r['quote_rows_after_p7_seal'],210)
    def test_corrupt_payload_rejected(self):
        original=Path.read_bytes
        def read(path):
            b=original(path);return b+b' ' if str(path)=='active_originals/parameters.json' else b
        with patch.object(Path,'read_bytes',read),self.assertRaisesRegex(ValueError,'Payload pin'):a.audit()
    def test_identity_and_population_faults(self):
        for fault in ['participant','duplicate','overlap']:
            x=copy.deepcopy(self.args)
            if fault=='participant':x[2][0]['away_id']='wrong'
            elif fault=='duplicate':x[2].append(x[2][0])
            else:x[3][0]['espn_id']=x[2][0]['espn_id']
            with self.subTest(fault=fault),self.assertRaises(ValueError):a.analyze(*x)
    def test_quote_chronology_and_price_faults(self):
        for key,value in [('received_utc','2026-12-21T20:00:00+00:00'),('odds_american','-150'),('live','1')]:
            x=copy.deepcopy(self.args);x[4][0][key]=value
            with self.subTest(key=key),self.assertRaises(ValueError):a.analyze(*x)
    def test_historical_chronology_fault(self):
        x=copy.deepcopy(self.args);x[5][0]['cutoff']='2028-01-01T00:00:00+00:00'
        with self.assertRaisesRegex(ValueError,'Historical cutoff'):a.analyze(*x)
    def test_timezone_equivalence_and_probability_missing(self):
        x=copy.deepcopy(self.args);x[2][0]['start_utc']='2026-12-21T10:00:00-06:00';self.assertEqual(a.analyze(*x)['forward_games'],31)
        x[2][0]['active_win']='nan'
        with self.assertRaisesRegex(ValueError,'Invalid stored'):a.analyze(*x)
    def test_native_ids_and_price_mutations(self):
        root=Path('active_originals');q=a.readcsv(root/'quote_evidence.csv')
        self.assertEqual(a.native_audit(root,q)['matched_quotes'],210)
        for key,value in [('price_id','wrong'),('odds_american','-150')]:
            rows=copy.deepcopy(q);rows[0][key]=value
            with self.subTest(key=key),self.assertRaises(ValueError):a.native_audit(root,rows)
    def test_native_date_age_mutation(self):
        original=Path.read_bytes
        def read(path):
            b=original(path)
            if path.name=='0001.meta.json':
                x=json.loads(b);x['response_headers']['Age']='0';return json.dumps(x).encode()
            return b
        with patch.object(Path,'read_bytes',read),self.assertRaisesRegex(ValueError,'header clock'):
            a.native_audit(Path('active_originals'),self.args[4])
if __name__=='__main__':unittest.main()
