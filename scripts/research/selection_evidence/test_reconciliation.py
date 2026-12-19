"""Synthetic examples only. No accounts, network, or scoring database."""
import unittest
from reconciliation import (freeze, decision, digest, reconcile, native_rows, time_key,
                            unique_cash, account_row)


def ts(second):
    return f'2026-10-07T15:00:{second:02d}Z'


def forecast(**changes):
    r = dict(sport='TEST', game='Green @ Blue', date='2026-10-07', market='Spread',
             side='Away', line=-2.5, quoted_odds=-110, model='A', release_id='A',
             role='CHAMPION', source='s1', run_id='s1', row=1, quote_id='BOVADA:synthetic',
             source_event='E', quote=ts(1), score=ts(2), known_by=ts(3), seal_time=ts(3),
             start=ts(30), ordered_seal=True, proof='intact', seal_sha256='a'*64,
             basis='unconditional', p_input=.55, p_push=0, stored_adjusted=.01,
             authorized=True, action='QUALIFIED', quote_status='OFFERED_PREGAME',
             status='PRODUCTION_QUALIFIED', method='SHADOW')
    return freeze({**r, **changes})


def receipt(**changes):
    t = dict(ticket='T', event_id='E', sport='TEST', game='Green @ Blue', date='2026-10-07',
             market='Spread', side='Away', line=-2.5, odds=-130, placed=ts(10), start=ts(30),
             stake_cents=100, result='Loss', net_cents=-100, settled=ts(50), transaction_id='X')
    return {**t, **changes}


def choose(r, **changes):
    opts = dict(mode='selected', at=ts(5), nonce='example', exposure_cents=0,
                exposure_asof=ts(4), exposure_hash=digest([]))
    return decision(r, **{**opts, **changes})


def link(r, t, anchor=ts(6), **opts):
    d = choose(r, **opts)
    k = digest(d)
    return reconcile([r], [t], [d], {k:anchor}, [(t['ticket'],k)])


class TestEvidence(unittest.TestCase):
    def test_reference_is_not_choice(self):
        cash, links, selected = reconcile([forecast()], [receipt()])
        self.assertEqual((len(cash),len(links),len(selected)), (1,1,0))
        self.assertIsNone(cash[0]['chosen_forecast'])

    def test_reprice(self):
        row = link(forecast(), receipt())[2][0]
        self.assertAlmostEqual(row['ticket_ev'], .55*100/130-.45)
        self.assertEqual((row['sizing_state'],row['sizing_stale'],row['crossing']), ('shadow',True,'lost'))

    def test_conditional_and_refund(self):
        row = link(forecast(basis='conditional', p_push=.1), receipt(result='Push',net_cents=0))[0][0]
        self.assertAlmostEqual(row['ticket_ev'], .9*(.55*100/130-.45))
        self.assertEqual(row['net_cents'],0)

    def test_future_and_wrong_line(self):
        for changes in [dict(line=2.5),dict(side='Home'),dict(event_id='Other'),
                        dict(placed=ts(30)),dict(is_live=True),dict(placed=ts(1))]:
            t = receipt(**changes)
            self.assertFalse(reconcile([forecast()],[t])[1])
            with self.assertRaises(ValueError):
                link(forecast(),t)

    def test_time_precision(self):
        self.assertLess(time_key(ts(1)[:-1]+'.000000001Z'), time_key(ts(1)[:-1]+'.000000002Z'))
        with self.assertRaises(ValueError):
            time_key(ts(1)[:-1])

    def test_late_or_absent_anchor(self):
        for when in [ts(4),ts(10),ts(11)]:
            with self.assertRaises(ValueError):
                link(forecast(),receipt(),when)
        with self.assertRaises(ValueError):
            reconcile([forecast()], [], [choose(forecast())])

    def test_no_paper_cash(self):
        r = forecast()
        d = choose(r,mode='paper')
        self.assertEqual(reconcile([r],[],[d],{digest(d):ts(6)}), ([],[],[]))
        with self.assertRaises(ValueError):
            link(r,receipt(),mode='paper')

    def test_invalid_seal(self):
        bad = forecast(seal_time=ts(1), known_by=ts(2), ordered_seal=False)
        self.assertFalse(reconcile([bad],[receipt()])[0][0]['ordered_proof'])
        with self.assertRaises(ValueError):
            choose(bad)
        with self.assertRaises(ValueError):
            native_rows(b'{}',b'',pinned_hash='untrusted')
        raw = b'{"files":[{"path":"betsheet_v1.csv","bytes":1,"sha256":"bad"}]}'
        with self.assertRaises(ValueError):
            native_rows(raw,b'a',pinned_hash=digest(raw))

    def test_unauthorized_stays_unauthorized(self):
        r = forecast(authorized=False, role='CHALLENGER', status='RESEARCH')
        picked = link(r,receipt(odds=150))[2][0]
        self.assertFalse(picked['authorized'])
        self.assertGreater(picked['ticket_ev'],0)

    def test_newer_run_cannot_change_selection(self):
        r = forecast()
        newer = forecast(source='s2',run_id='s2',known_by=ts(8),seal_time=ts(8),p_input=.45)
        d = choose(r)
        key = digest(d)
        cash, _, picked = reconcile([r,newer],[receipt()],[d],{key:ts(6)},[('T',key)])
        self.assertEqual(cash[0]['run_id'],'s2')
        self.assertEqual(picked[0]['run_id'],'s1')

    def test_ambiguous(self):
        a,b = forecast(),forecast(source='s2',run_id='s2')
        self.assertEqual(reconcile([a,b],[receipt()])[0][0]['classification'],'Ambiguous forecasts')

    def test_reconstruction(self):
        for kind in ['reconstructed','dated export','late seal','DB only']:
            r = forecast(proof=kind)
            with self.assertRaises(ValueError):
                choose(r)
            if kind=='reconstructed':
                self.assertFalse(reconcile([r],[receipt()])[1])

    def test_missing_push(self):
        r = forecast(p_push=None, version='CONDITIONAL_DECISIVE')
        self.assertEqual(reconcile([r],[receipt()])[0][0]['classification'],'Push probability unknown')

    def test_duplicate_and_distinct_tickets(self):
        t = receipt()
        u = receipt(ticket='U',transaction_id='Y')
        rows, links, _ = reconcile([forecast()]*2,[t,t,u])
        self.assertEqual((len(rows),len(links)),(2,2))

    def test_settlement(self):
        t = receipt(result='Open', settled=None, net_cents=None, transaction_id=None)
        self.assertIsNone(unique_cash([t])[0]['net_cents'])
        self.assertEqual(unique_cash([t,receipt(),t]), [receipt()])
        for bad in [receipt(ticket='U'),receipt(odds=150),receipt(result='Win',net_cents=80),
                    receipt(result='Void',net_cents=5),receipt(settled=ts(1))]:
            with self.assertRaises(ValueError):
                unique_cash([receipt(),bad])

    def test_tampering(self):
        r = forecast()
        r['p_win'] = .99
        with self.assertRaises(ValueError):
            reconcile([r],[])
        with self.assertRaises(ValueError):
            reconcile([forecast(),forecast(p_input=.56)],[])
        for changes in [dict(quote=ts(4)),dict(stored_ev=1),dict(p_push=.8),dict(line=None)]:
            with self.assertRaises(ValueError):
                forecast(**changes)

    def test_adjustment_missing_and_zero(self):
        for value,expected in [(None,'unavailable'),(0,'zero')]:
            row = link(forecast(stored_adjusted=value),receipt(odds=-110))[2][0]
            self.assertEqual(row['sizing_state'],expected)
            self.assertFalse(row['sizing_stale'])

    def test_snapshot(self):
        with self.assertRaises(ValueError):
            choose(forecast(), exposure_asof=ts(7))
        picked = link(forecast(),receipt(), exposure_cents=None,exposure_asof=None,exposure_hash=None)[2][0]
        self.assertIsNone(picked['exposure_cents'])

    def test_binding(self):
        r = forecast()
        d = choose(r)
        k = digest(d)
        with self.assertRaises(ValueError):
            reconcile([r],[receipt(),receipt(ticket='U',transaction_id='Y')],[d],
                      {k:ts(6)},[('T',k),('U',k)])

    def test_off_scope(self):
        with self.assertRaises(ValueError):
            account_row({'bet_description':'Parlay'})


def example():
    """Synthetic native column fixture. The independent timestamp is simulated."""
    import csv
    import io
    import json
    row = dict(sport='TEST', start_time_utc=ts(30), away='Green', home='Blue',
               market='Spread', side='Away', line=-2.5, american_odds=-110,
               bookmaker='Bovada', model_release_id='A', release_role='CHAMPION',
               p_win=.55, p_loss=.45, p_push=0, run_id='run1', status='PRODUCTION_QUALIFIED',
               event_id='E', quote_as_of_utc=ts(1), quote_id='Q', score_as_of_utc=ts(2),
               release_wager_authorized=True, action_class='QUALIFIED', quote_status='OFFERED_PREGAME',
               adjusted_kelly_certification='RESEARCH_ONLY', adjusted_kelly_method='SHADOW',
               adjusted_kelly=.01)
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=list(row), lineterminator='\n')
    writer.writeheader()
    writer.writerow(row)
    sheet = buf.getvalue().encode()
    seal = json.dumps(dict(sealed_utc=ts(3),files=[dict(path='betsheet_v1.csv',bytes=len(sheet),
                                                       sha256=digest(sheet))])).encode()
    x = dict(wager_id='T',source_transaction_id='X',status='Settled',sport='TEST',market='Spread',
             direction='Away',matchup='Green @ Blue',selection='Green -2.5',odds_american='-130',
             stake_cents=100,net_pnl_cents=-100,result='Loss',placed_at_utc=ts(10),
             settled_at_utc=ts(50),game_start_utc=ts(30),event_id='E',bet_description='Single')
    return (seal,sheet,digest(seal)),x


class TestSnapshot(unittest.TestCase):
    def test_end_to_end(self):
        from reconciliation import audit_snapshot
        sheet,x = example()
        r = native_rows(*sheet[:2],pinned_hash=sheet[2])[0]
        d = choose(r)
        k = digest(d)
        result = audit_snapshot([sheet],[x,x],[d],{k:ts(6)},[('T',k)])
        self.assertEqual(result['errors'],[])
        self.assertEqual(result['settled_net_cents'],-100)
        self.assertEqual(result['unique_tickets'],1)
        self.assertEqual(result['selections'][0]['decision_id'],k)
        self.assertTrue(result['selections'][0]['sizing_stale'])

    def test_bad_evidence_keeps_cash(self):
        from reconciliation import audit_snapshot
        sheet,x = example()
        bad = (sheet[0],sheet[1]+b' ',sheet[2])
        for result in (audit_snapshot([bad],[x]),audit_snapshot([sheet],[x],bindings=[('T','missing')])):
            self.assertTrue(result['errors'])
            self.assertFalse(result['selections'])
            self.assertEqual(result['settled_net_cents'],-100)
            self.assertEqual(result['tickets'][0]['classification'],'Evidence quarantined')
