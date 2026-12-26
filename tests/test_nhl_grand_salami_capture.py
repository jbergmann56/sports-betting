"""Synthetic raw-feed Grand Salami intake and safety gates."""
import datetime as dt
import json
import unittest
from copy import deepcopy

from gambling.betsheets.nhl import capture_grand_salami as gs, capture_intake as ci, pasted_board as pb, partial_board as part
from test_nhl_capture_intake import DATE, ASOF, SCHEDULE, event, other

def fixture():
    start='2026-11-28T21:08:00+00:00'
    raw={'id':'gs','type':'GAMEEVENT','description':'NHL Grand Salami - 11/28/26 - All games must go official time',
         'startTime':int(dt.datetime.fromisoformat(start).timestamp()*1000),'live':False,'status':'O',
         'competitors':[{'name':'Away Goals','home':False},{'name':'Home Goals','home':True}],
         'displayGroups':[{'markets':[]}]}
    for key,quotes in [('2W-12',[('A',None,'+220'),('H',None,'-270')]),
                       ('2W-HCAP',[('A',4.5,'-110'),('H',-4.5,'-110')]),
                       ('2W-OU',[('O',82.5,'-120'),('U',82.5,'EVEN')])]:
        raw['displayGroups'][0]['markets'].append({'key':key,'id':key,'status':'O','period':{'main':True,'live':False,'description':'Game'},
            'outcomes':[{'type':side,'id':key+side,'status':'O','price':{'american':o,'handicap':l,'id':key+side+'p'}} for side,l,o in quotes]})
    meta={'attempt_id':'test:3','sport':'NHL','outcome':'OK','http_status':200,'snapshot_as_of_utc':'2026-11-28T20:28:00+00:00',
          'received_utc':'2026-11-28T20:29:00+00:00','server_date_utc':'2026-11-28T20:29:00+00:00','cdn_age_seconds':60,
          'url':'https://example.invalid/feed'}
    e={'sport':'NHL','event_id':'gs','physical_game':False,'away':'Away Goals','home':'Home Goals','start_utc':start,
       'provenance':{k:meta[k] for k in ('attempt_id','snapshot_as_of_utc','received_utc','url')}}
    return raw,meta,e

def capture(raw,meta):
    body=json.dumps([{'events':[raw]}]).encode()
    return dict(meta,body_sha256=pb.sha(body)),body

class GrandSalamiCaptureTests(unittest.TestCase):
    def test_exact_six_prices_and_frozen_spec(self):
        raw,m,e=fixture()
        header,r=gs.extract([e],[capture(raw,m)],DATE,ASOF,SCHEDULE)
        self.assertEqual(r['status'],'CAPTURED_COMPLETE_PAIRS_RESEARCH')
        text,_=ci.prepare([event(),other()],SCHEDULE,DATE,ASOF)
        board,spec=pb.parse(header+text,DATE,SCHEDULE)
        self.assertEqual(len(board),2)
        self.assertEqual(spec['game_ids'],[g['game_id'] for g in board])
        self.assertTrue(spec['all_games_official_required'])
        self.assertEqual([(r['market'],r['selection'],r['line'],r['american_odds']) for r in spec['contracts']],
            [('GS Spread','Away Goals',4.5,-110),('GS Spread','Home Goals',-4.5,-110),
             ('GS ML','Away Goals',None,220),('GS ML','Home Goals',None,-270),
             ('GS Total','Over',82.5,-120),('GS Total','Under',82.5,100)])

    def test_real_pregame_status_u_accepted_other_statuses_refused(self):
        self.assertEqual(gs.PREGAME_EVENT_STATUSES, ci.PREGAME_EVENT_STATUSES)
        raw,m,e=fixture(); raw['status']='U'
        _,r=gs.extract([e],[capture(raw,m)],DATE,ASOF,SCHEDULE)
        self.assertEqual(r['status'],'CAPTURED_COMPLETE_PAIRS_RESEARCH')
        for status in ('C','S','I',None):
            raw,m,e=fixture(); raw['status']=status
            h,r=gs.extract([e],[capture(raw,m)],DATE,ASOF,SCHEDULE)
            self.assertIsNone(h); self.assertEqual(r['status'],'BLOCKED_AGGREGATE_EVIDENCE')
        raw,m,e=fixture(); raw['status']='U'; raw['displayGroups'][0]['markets'][0]['status']='S'
        h,r=gs.extract([e],[capture(raw,m)],DATE,ASOF,SCHEDULE)
        self.assertIsNone(h)                                   # a suspended market still blocks the aggregate

    def test_rule_in_notes_with_four_digit_year(self):
        raw,m,e=fixture()
        raw['description']='Away Goals @ Home Goals'; raw['notes']='NHL Grand Salami - 11/28/2026 - All games must go official time'
        _,r=gs.extract([e],[capture(raw,m)],DATE,ASOF,SCHEDULE)
        self.assertEqual(r['status'],'CAPTURED_COMPLETE_PAIRS_RESEARCH')
        for notes in ('NHL Grand Salami - 11/27/2026 - All games must go official time',   # wrong date
                      'NHL Grand Salami - 11/28/2026',                                      # rule missing
                      None):
            raw,m,e=fixture(); raw['description']='Away Goals @ Home Goals'; raw['notes']=notes
            h,r=gs.extract([e],[capture(raw,m)],DATE,ASOF,SCHEDULE)
            self.assertIsNone(h); self.assertEqual(r['reason'],'exact dated official-time rule not established')

    def test_shared_parser_placeholder_roundtrip(self):
        from gambling.bovada.parse import parse_feed
        raw,m,e=fixture()
        meta,body=capture(raw,m)
        selected=parse_feed(json.loads(body),'NHL',ASOF)[0].to_dict()
        self.assertFalse(selected['physical_game'])
        self.assertTrue(all(q['quote_status']=='SPECIAL_NON_GAME' for q in selected['quotes']))
        selected['provenance']=e['provenance']
        header,audit=gs.extract([selected],[(meta,body)],DATE,ASOF,SCHEDULE)
        self.assertIsNotNone(header)
        self.assertEqual(audit['event_id'],'gs')

    def test_incomplete_slate_blocks_all_six_aggregate_rows(self):
        raw,m,e=fixture()
        header,_=gs.extract([e],[capture(raw,m)],DATE,ASOF,SCHEDULE)
        text,_=ci.prepare([event()],SCHEDULE,DATE,ASOF)
        b,spec,blocked,_=part.parse(header+text,DATE,SCHEDULE)
        self.assertEqual(len(b),1)
        self.assertIsNone(spec)
        aggregate=[r for r in blocked if r['market'].startswith('GS ')]
        self.assertEqual(len(aggregate),6)
        self.assertTrue(all(r['scoring_status']=='BLOCKED_GRAND_SALAMI_INCOMPLETE_SLATE' for r in aggregate))
        self.assertTrue(all(r['american_odds'] is not None and not r.get('internal_ev') for r in aggregate))

    def test_exact_rule_pair_and_freshness_required(self):
        mutations=[
            lambda r,m:r.update(description='Away Goals @ Home Goals'),
            lambda r,m:r.update(description=r['description'].replace('11/28/26','11/29/26')),
            lambda r,m:r['displayGroups'][0]['markets'][0].update(status='S'),
            lambda r,m:r['displayGroups'][0]['markets'][1]['outcomes'][1]['price'].update(handicap=-3.5),
            lambda r,m:r['displayGroups'][0]['markets'][2]['outcomes'][1]['price'].update(handicap=83.5),
            lambda r,m:r['displayGroups'][0]['markets'][2]['period'].update(description='1st Period'),
            lambda r,m:r['displayGroups'][0]['markets'].append(deepcopy(r['displayGroups'][0]['markets'][0])),
            lambda r,m:m.update(cdn_age_seconds=None),
            lambda r,m:m.update(cdn_age_seconds=61),
            lambda r,m:r['displayGroups'][0]['markets'].pop(),
        ]
        for mutation in mutations:
            raw,m,e=fixture();mutation(raw,m)
            with self.subTest(raw=raw['description'],mutation=mutation):
                h,reason=gs.extract([e],[capture(raw,m)],DATE,ASOF,SCHEDULE)
                self.assertIsNone(h);self.assertEqual(reason['status'],'BLOCKED_AGGREGATE_EVIDENCE')

    def test_never_fall_back_to_older_attempt(self):
        raw,m,e=fixture()
        prior=capture(raw,dict(m,attempt_id='test:old'))
        raw['description']='Unknown rule'
        current=capture(raw,m)
        header,r=gs.extract([e],[prior,current],DATE,ASOF,SCHEDULE)
        self.assertIsNone(header);self.assertEqual(r['attempt_id'],'test:3')
        self.assertEqual(r['status'],'BLOCKED_AGGREGATE_EVIDENCE')

    def test_tampered_and_duplicate_capture(self):
        raw,m,e=fixture()
        meta,body=capture(raw,m)
        self.assertIsNone(gs.extract([e],[(meta,body+b' ')],DATE,ASOF,SCHEDULE)[0])
        self.assertIsNone(gs.extract([e,e],[(meta,body)],DATE,ASOF,SCHEDULE)[0])
        self.assertIsNone(gs.extract([dict(e,start_utc=None)],[(meta,body)],DATE,ASOF,SCHEDULE)[0])

if __name__=='__main__':unittest.main()
