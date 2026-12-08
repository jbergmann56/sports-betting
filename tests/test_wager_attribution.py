import copy, json, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
try:
    from . import scoring_archive as sa
    from .wager_attribution import audit, export, csv_out, WAGER_FIELDS, LINK_FIELDS
except ImportError:
    import scoring_archive as sa
    from wager_attribution import audit, export, csv_out, WAGER_FIELDS, LINK_FIELDS

class AttributionTests(unittest.TestCase):
    def setUp(self):
        t=tempfile.TemporaryDirectory();self.addCleanup(t.cleanup);self.root=Path(t.name);d=self.root/'run';d.mkdir();self.store=self.root/'store'
        q=dict(game_key='2026_12_A_B',event_id='A_B',market='Moneyline',side='Away',bet='A ML',tip_ct='2026-11-29 12:00 CT',matchup='A @ B',line='',odds='100')
        rows=[dict(q,role=x,model=m,status='CONDITIONAL_EV_ONLY_PUSH_UNAVAILABLE',authorization='NOT_CERTIFIED',conditional_ev=v,ev='',proxy_ev='',tier='A',segment='synthetic') for x,m,v in [('CHAMPION','C','.01'),('CHALLENGER','H','-.02')]]
        raw=b'synthetic paste'; (d/'paste.txt').write_bytes(raw);(d/'raw_paste.txt').write_bytes(raw)
        pf=dict(raw_paste_sha256=sa.sha(raw),normalized_paste_sha256=sa.sha(raw),cutoff='2026-11-29T10:00:00-06:00',paste_received='2026-11-29T09:59:00-06:00')
        (d/'preflight.json').write_bytes(sa.canonical(pf));(d/'ledger.csv').write_bytes(sa.csv_bytes(rows));(d/'pasted_odds.csv').write_bytes(sa.csv_bytes([q]))
        for n in ('betsheet.xlsx','positive_signals.csv','all_contracts.csv'):(d/n).write_text('synthetic')
        self.report=dict(status='RESEARCH_REPLAY_NOT_CERTIFIED',production_authority=False,wagering_authorized=False,verified_payloads=83,input_hashes={k:'a'*64 for k in ('history','reference','final_observations')},cutoff=pf['cutoff'],contracts=1,model_rows=2,blocked_rows=0,scorer_rows=2,positive_records=1,execution_mode='OPERATIONAL_PREFLIGHT_REQUIRED',paste_sha256=sa.sha(raw),preflight=pf,preflight_sha256=sa.sha((d/'preflight.json').read_bytes()),output_hashes={n:sa.sha((d/n).read_bytes()) for n in sa.REQUIRED})
        (d/'run_report.json').write_bytes(sa.canonical(self.report));self.d=d
        with patch.object(sa,'now',return_value='2026-11-29T16:02:00+00:00'):
            self.rid=sa.register(d,self.store,execution_started='2026-11-29T16:00:00+00:00',execution_completed='2026-11-29T16:01:00+00:00')['run_id']
        self.pid=sa.load_csv((self.store/self.rid/'predictions.csv').read_bytes())[0]['prediction_id']
        self.w=dict(ticket_id='SYNTHETIC-1',game_key=q['game_key'],market=q['market'],side=q['side'],bet=q['bet'],line='',odds='100',placed_utc='2026-11-29T16:04:00Z',currency='USD',stake='10.00',settlement='WIN',settled_utc='2026-11-29T21:00:00Z',net_pnl='10.00')
        self.l=dict(ticket_id=self.w['ticket_id'],run_id=self.rid,prediction_id=self.pid,decision_utc='2026-11-29T16:03:00Z',evidence_ref='synthetic-test-only')
    def check(self,status,reason=None,w=None,l=None):
        rows,summary,report=audit([self.w if w is None else w],[self.l if l is None else l],self.store)
        self.assertEqual(rows[0]['attribution_status'],status);self.assertFalse(report['independently_certified_attribution']);self.assertFalse(report['auto_cash_pnl_update'])
        if reason:self.assertIn(reason,rows[0]['reason'])
        return summary
    def test_link(self):
        s=self.check('EXPLICIT_LINK_LOCAL_CLOCK_UNVERIFIED');self.assertEqual((s[0]['model'],s[0]['cash_pnl_usd'],s[0]['settled_tickets']),('C','10.00',1))
    def test_unlinked(self):
        r,s,_=audit([self.w],[],self.store);self.assertEqual(r[0]['attribution_status'],'UNLINKED');self.assertEqual(s,[])
    def test_price(self):self.check('REJECTED_LINK','Exact contract mismatch',w=dict(self.w,odds='200',net_pnl='20.00'))
    def test_side(self):self.check('REJECTED_LINK','Exact contract mismatch',w=dict(self.w,side='Home',bet='B ML'))
    def test_line(self):self.check('REJECTED_LINK','Exact contract mismatch',w=dict(self.w,line='1'))
    def test_no_evidence(self):self.check('REJECTED_LINK','Missing explicit evidence',l=dict(self.l,evidence_ref=''))
    def test_bad_pid(self):self.check('REJECTED_LINK','Prediction not found',l=dict(self.l,prediction_id='0'*64))
    def test_bad_run(self):self.check('REJECTED_LINK','Invalid archive identifier',l=dict(self.l,run_id='../x'))
    def test_late_decision(self):self.check('REJECTED_LINK','chronology',l=dict(self.l,decision_utc='2026-11-29T16:05:00Z'))
    def test_early_decision(self):self.check('REJECTED_LINK','chronology',l=dict(self.l,decision_utc='2026-11-29T16:00:00Z'))
    def test_postkickoff(self):self.check('REJECTED_LINK','chronology',w=dict(self.w,placed_utc='2026-11-29T18:00:00Z'))
    def test_payout(self):
        with self.assertRaisesRegex(ValueError,'P&L mismatch'):audit([dict(self.w,net_pnl='11.00')],[self.l],self.store)
    def test_refund(self):
        s=self.check('EXPLICIT_LINK_LOCAL_CLOCK_UNVERIFIED',w=dict(self.w,settlement='PUSH',net_pnl='0.00'));self.assertEqual(s[0]['cash_pnl_usd'],'0.00')
    def test_open(self):
        s=self.check('EXPLICIT_LINK_LOCAL_CLOCK_UNVERIFIED',w=dict(self.w,settlement='OPEN',settled_utc='',net_pnl=''));self.assertIsNone(s[0]['cash_pnl_usd']);self.assertEqual(s[0]['settled_tickets'],0)
    def test_duplicate_wager(self):
        with self.assertRaisesRegex(ValueError,'Duplicate'):audit([self.w,self.w],[self.l],self.store)
    def test_duplicate_link(self):
        with self.assertRaisesRegex(ValueError,'Duplicate'):audit([self.w],[self.l,self.l],self.store)
    def test_unknown_ticket(self):
        with self.assertRaisesRegex(ValueError,'unknown ticket'):audit([self.w],[dict(self.l,ticket_id='unknown')],self.store)
    def test_tamper(self):
        (self.store/self.rid/'predictions.csv').write_text('bad');self.check('REJECTED_LINK','Archive checksum mismatch')
    def test_retrospective(self):
        other=self.root/'imported';r=sa.register(self.d,other);self.store=other;self.l.update(run_id=r['run_id'],prediction_id=sa.load_csv((other/r['run_id']/'predictions.csv').read_bytes())[0]['prediction_id']);self.check('REJECTED_LINK','Retrospective')
    def test_export(self):
        w=self.root/'w.csv';l=self.root/'l.csv';w.write_bytes(csv_out([self.w],WAGER_FIELDS));l.write_bytes(csv_out([self.l],LINK_FIELDS));a=export(w,l,self.store,self.root/'a');b=export(w,l,self.store,self.root/'b');self.assertEqual(a,b)
if __name__=='__main__':unittest.main()
