"""Public-safe synthetic tests for the shared-feed intake boundary."""
import datetime as dt
import unittest
from copy import deepcopy

from gambling.betsheets.nhl import capture_intake as c, pasted_board as p, partial_board as partial

DATE='2026-11-28'
ASOF=dt.datetime.fromisoformat('2026-11-28T20:30:00+00:00')
SCHEDULE={'date_ct':DATE,'full_slate_attested':True,'source':'synthetic fixture',
          'games':[{'away':'MTL','home':'VGK','start_utc':'2026-11-28T21:00:00Z','state':'PRE'},
                   {'away':'BOS','home':'NYR','start_utc':'2026-11-28T22:00:00Z','state':'PRE'}]}

def event(a='Montreal Canadiens',h='Vegas Golden Knights',eid='one',start='2026-11-28T21:08:00Z'):
    return {'sport':'NHL','event_id':eid,'physical_game':True,'away':a,'home':h,'start_utc':start,
            'live':False,'event_status':'O','warnings':[],'last_modified_utc':'2026-11-28T20:28:00Z',
            'provenance':{'snapshot_as_of_utc':'2026-11-28T20:28:00Z','received_utc':'2026-11-28T20:29:00Z',
                          'attempt_id':'test:1','url':'https://example.invalid/feed'},
            'quotes':[{'market':m,'side':s,'line':l,'odds_american':o,'quote_status':'OFFERED_PREGAME','period':'Game'}
                       for m,s,l,o in [('Moneyline','Away',None,-112),('Moneyline','Home',None,-108),
                                      ('Spread','Away',-1.5,235),('Spread','Home',1.5,-285),
                                      ('Total','Over',6.5,-103),('Total','Under',6.5,-117)]]}

def other():return event('Boston Bruins','New York Rangers','two','2026-11-28T22:08:00Z')

class CaptureTests(unittest.TestCase):
    def prepare(self,events,sch=SCHEDULE,asof=ASOF):
        return c.prepare(events,sch,DATE,asof)

    def test_exact_mapping_and_provenance(self):
        raw,r=self.prepare([event(),other(),{'sport':'NHL','physical_game':False,'event_id':'gs'}])
        b,gs=p.parse(raw,DATE,SCHEDULE)
        self.assertEqual(len(b),2);self.assertIsNone(gs)
        self.assertEqual(b[0]['quote_away']['ml_price'],-112)
        self.assertEqual(b[0]['quote_home']['pl_price'],-285)
        self.assertEqual(b[0]['quote_away']['total_line'],6.5)
        self.assertEqual(b[0]['start_utc'],'2026-11-28T21:00:00Z')
        self.assertEqual(r['accepted'][0]['snapshot_as_of_utc'],'2026-11-28T20:28:00Z')
        self.assertEqual(r['special_event_ids'],['gs'])
        self.assertFalse(r['live_certified'])

    def test_suspended_price_preserves_slot_without_fabrication(self):
        e=event();e['quotes'][0]['quote_status']='SUSPENDED'
        raw,r=self.prepare([e,other()])
        b,gs,blocked,_=partial.parse(raw,DATE,SCHEDULE)
        self.assertEqual(len(b),1);self.assertEqual(len(blocked),18)
        self.assertTrue(all(x['american_odds'] is None for x in blocked if x['market']=='ML' and x['selection']=='MTL'))
        self.assertEqual(r['accepted'][0]['quotes'][0]['odds_american'],-112)
        self.assertIsNone(gs)

    def test_stale_or_ambiguous_event_excluded(self):
        for mutate in (lambda e:e['provenance'].update(snapshot_as_of_utc='2026-11-28T20:00:00Z'),
                       lambda e:e.update(warnings=['duplicate market']),
                       lambda e:e['quotes'][0].update(period='1st Period')):
            e=event();mutate(e)
            raw,r=self.prepare([e,other()])
            self.assertEqual(len(r['rejected']),1)
            self.assertEqual(len(partial.parse(raw,DATE,SCHEDULE)[0]),1)

    def test_duplicate_or_started_full_slate_refused(self):
        with self.assertRaisesRegex(ValueError,'duplicate'):self.prepare([event(),event()])
        with self.assertRaisesRegex(ValueError,'first tipoff'):self.prepare([event(),other()],asof=dt.datetime.fromisoformat('2026-11-28T21:00:00+00:00'))
        stale=event();stale['provenance']['snapshot_as_of_utc']='2026-11-28T20:00:00Z'
        with self.assertRaisesRegex(ValueError,'no fresh'):self.prepare([stale])

    def test_partial_slate_scores_remaining_pregame_games(self):
        """Owner decision 2026-12-28: a partial-update schedule excludes started games instead of refusing."""
        sch=deepcopy(SCHEDULE);sch['partial_update']=True;sch['games'][0]['state']='STARTED'
        sch['captured_utc']='2026-11-28T20:29:30Z'
        live=event();live['live']=True
        raw,r=self.prepare([live,other()],sch)
        self.assertEqual((r['slate_mode'],[x['game'] for x in r['accepted']],r['rejected']),('PARTIAL',['BOS @ NYR'],[]))
        self.assertEqual(r['excluded_started'],[{'game':'MTL @ VGK','start_utc':'2026-11-28T21:00:00Z','reason':'OFFICIAL_SCHEDULE_STARTED'}])
        board,spec,blocked,coverage=partial.parse(raw,DATE,sch)
        self.assertEqual(([g['game_id'] for g in board] and len(board),spec),(1,None))
        self.assertEqual({x['status'] for x in coverage},{'BLOCKED_GAME_ALREADY_STARTED','COMPLETE_GAME'})

    def test_partial_slate_scheduled_start_passed_is_excluded(self):
        sch=deepcopy(SCHEDULE);sch['partial_update']=True
        late=other();late['provenance'].update(snapshot_as_of_utc='2026-11-28T21:03:00Z',received_utc='2026-11-28T21:04:00Z')
        raw,r=self.prepare([event(),late],sch,asof=dt.datetime.fromisoformat('2026-11-28T21:05:00+00:00'))
        self.assertEqual(r['excluded_started'][0]['reason'],'SCHEDULED_START_BEFORE_CAPTURE')
        self.assertEqual([x['game'] for x in r['accepted']],['BOS @ NYR'])

    def test_partial_slate_with_every_game_started_is_no_eligible(self):
        sch=deepcopy(SCHEDULE);sch['partial_update']=True
        for g in sch['games']:g['state']='STARTED'
        with self.assertRaises(c.NoEligiblePregameGames):self.prepare([event(),other()],sch)

    def test_full_slate_mode_and_strict_rule_without_partial_update(self):
        raw,r=self.prepare([event(),other()])
        self.assertEqual((r['slate_mode'],r['excluded_started']),('FULL',[]))
        sch=deepcopy(SCHEDULE);sch['games'][0]['state']='STARTED'
        with self.assertRaisesRegex(ValueError,'non-pregame schedule'):self.prepare([other()],sch)

    def test_grand_salami_never_freshly_scored_on_partial_slate(self):
        from unittest import mock
        with mock.patch('gambling.betsheets.nhl.capture_grand_salami.extract',side_effect=AssertionError('called')):
            header,gs=c.grand_salami({'slate_mode':'PARTIAL'},[],None,DATE,ASOF,SCHEDULE,300)
        self.assertEqual((header,gs['status']),(None,'BLOCKED_PARTIAL_SLATE_AFTER_FIRST_PUCK'))

    def test_real_shared_capture_2026_12_27_1630_partial(self):
        """The 12/27 4:30 PM run failed "invalid/non-pregame schedule": PHI @ CHI and NYR @ STL had started."""
        import json
        from pathlib import Path
        fix=Path(__file__).parent/'fixtures'/'nhl_capture_20261227_1630_partial'
        events=json.loads((fix/'board.json').read_text());sch=json.loads((fix/'schedule.json').read_text())
        asof=dt.datetime.fromisoformat(json.loads((fix/'manifest.json').read_text())['finished_utc'])+dt.timedelta(seconds=0.5)
        raw,r=c.prepare(events,sch,'2026-12-27',asof)
        self.assertEqual((r['slate_mode'],len(r['accepted']),r['rejected'],r['missing_games']),('PARTIAL',5,[],[]))
        self.assertEqual([x['game'] for x in r['excluded_started']],['PHI @ CHI','NYR @ STL'])
        board,spec,blocked,coverage=partial.parse(raw,'2026-12-27',sch)
        self.assertEqual((len(board),spec,len(blocked)),(5,None,36))

    def test_event_status_u_is_pregame_other_statuses_refused(self):
        u=event();u['event_status']='U'
        raw,r=self.prepare([u,other()])
        self.assertEqual((len(r['accepted']),r['rejected']),(2,[]))
        for status in ('C','S',None,''):
            e=event();e['event_status']=status
            raw,r=self.prepare([e,other()])
            self.assertEqual([x['reason'] for x in r['rejected']],['non-pregame or ambiguous event'])

    def test_real_shared_capture_2026_12_26(self):
        """The 7:00 AM capture of the first NHL game day after the break: 11 games, all events status 'U'."""
        import json
        from pathlib import Path
        fix=Path(__file__).parent/'fixtures'/'nhl_capture_20261226'
        events=json.loads((fix/'board.json').read_text());sch=json.loads((fix/'schedule.json').read_text())
        self.assertEqual({e['event_status'] for e in events},{'U'})
        asof=dt.datetime.fromisoformat('2026-12-26T13:10:23.500000+00:00')
        raw,r=c.prepare(events,sch,'2026-12-26',asof)
        self.assertEqual((len(r['accepted']),r['rejected'],r['missing_games']),(11,[],[]))
        board,_=p.parse(raw,'2026-12-26',sch)
        self.assertEqual(len(board),11)
    def test_real_shared_capture_2026_12_26_1630_alternate_ladders(self):
        """4:30 PM capture: v2 feeds add alternate ladders and props, so every game has 'duplicate main' warnings."""
        import json
        from pathlib import Path
        fix=Path(__file__).parent/'fixtures'/'nhl_capture_20261226_1630'
        events=json.loads((fix/'board.json').read_text());sch=json.loads((fix/'schedule.json').read_text())
        self.assertTrue(all(e['warnings'] for e in events if e['physical_game']))
        asof=dt.datetime.fromisoformat('2026-12-26T22:31:42.302663+00:00')
        raw,r=c.prepare(events,sch,'2026-12-26',asof,300)
        self.assertEqual((len(r['accepted']),r['rejected'],r['missing_games']),(11,[],[]))
        board,_=p.parse(raw,'2026-12-26',sch)
        tbl=[g for g in board if g['away']=='TBL' and g['home']=='FLA'][0]
        # the Game Lines market (numeric id 555348442, 6.0 at -117/-103), not the alternate ladder
        self.assertEqual((tbl['quote_away']['total_line'],tbl['quote_away']['total_price'],
                          tbl['quote_home']['total_price']),(6.0,-117,-103))

    def test_warning_rules(self):
        e=event(); e['quotes']=[dict(q,market_id='555349521') for q in e['quotes']]
        e['warnings']=['duplicate main Total market G-2W-OU.Total Goals O/U.1191 ignored']
        self.assertEqual(c.blocking_warnings(e),[])
        e['warnings']=['duplicate main Total market 555348443 ignored']           # two real main markets
        self.assertTrue(c.blocking_warnings(e))
        e['warnings']=['home/away competitors not identified']
        self.assertTrue(c.blocking_warnings(e))
        e=event(); e['warnings']=['duplicate main Spread market G-2W-HCAP.Handicap - Asian.1191 ignored']
        self.assertTrue(c.blocking_warnings(e))                                    # kept quotes lack numeric ids
        e=event(); e['warnings']=['duplicate main Total market 555 ignored']
        with self.assertRaises(ValueError):
            c.prepare([e],SCHEDULE,DATE,ASOF)


if __name__=='__main__':unittest.main()
