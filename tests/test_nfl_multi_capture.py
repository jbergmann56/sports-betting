"""Deterministic native capture tests, no network and no model execution."""
import copy
import csv
import hashlib
import json
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from email.utils import format_datetime
from gambling.bovada import FetchConfig, fetch_board, replay_run, RetryPolicy
from gambling.bovada.capture import load_attempts
from gambling.bovada.endpoints import league_variants, event_variants
from gambling.bovada.transport import HttpResponse
from gambling.betsheets.nfl.capture_v1 import convert

BASE = datetime(2026, 11, 18, 14, tzinfo=timezone.utc)
URLS = [e.url for e in league_variants('NFL')]


def event(eid, away, home, incomplete=False):
    names = (away, home)
    e = dict(id=eid, type='GAMEEVENT', description=f'{away} @ {home}',
             link=f'/football/nfl/test-{eid}', startTime=int((BASE+timedelta(days=4)).timestamp()*1000),
             live=False, status='O', competitors=[{'id':eid+'a','name':away,'home':False},{'id':eid+'h','name':home,'home':True}])
    markets=[]
    for k,types,lines in [('2W-12','AH',[None,None]),('2W-HCAP','AH',[3,-3]),('2W-OU','OU',[44.5,44.5])]:
        outcomes=[]
        for idx,t in enumerate(types):
            price={'id':eid+k+t+'p','american':'-110','decimal':'1.91'}
            if lines[idx] is not None:price['handicap']=str(lines[idx])
            outcomes.append({'id':eid+k+t,'type':t,'description':names[idx] if t in 'AH' else ('Over' if t=='O' else 'Under'), 'status':'O','price':price})
        markets.append(dict(id=eid+k,key=k,status='O',period=dict(main=True,live=False,description='Game'),outcomes=outcomes))
    if incomplete:markets[-1]['outcomes'].pop()
    e['displayGroups']=[{'markets':markets}]
    return e


def body(*events):return json.dumps([{'events':events}]).encode()


class ScriptedTransport:
    def __init__(self, script):self.script=list(script);self.calls=[]
    def get(self,url,timeout):
        expected,status,raw,age=self.script.pop(0)
        assert expected==url,(expected,url)
        self.calls.append(url)
        t=BASE+timedelta(seconds=len(self.calls)*5)
        headers={'Date':format_datetime(t,usegmt=True),'Age':str(age)}
        if status==429:headers['Retry-After']='1'
        return HttpResponse(url,status,headers,raw,t-timedelta(seconds=1),t)


class MultiCaptureTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.root=Path(self.tmp.name)
        self.a=event('101','Indianapolis Colts','Houston Texans',True)
        self.b=event('102','Arizona Cardinals','Kansas City Chiefs')
        self.c=event('103','Baltimore Ravens','Carolina Panthers',True)
        self.full=event('101','Indianapolis Colts','Houston Texans')
        self.ref=self.root/'reference.csv'
        with self.ref.open('w',newline='') as f:
            w=csv.writer(f);w.writerow(['week','game_id','gameday','gametime_et','kickoff_independently_verified'])
            for pair in ('IND_HOU','ARI_KC','BAL_CAR'):w.writerow([11,'2026_11_'+pair,'2026-11-22','09:00','true'])

    def run_capture(self,script,**kwargs):
        transport=ScriptedTransport(script); config=FetchConfig(policy=RetryPolicy(max_attempts=2),**kwargs)
        run=fetch_board(['NFL'],self.root/'captures',config=config,transport=transport,sleep=lambda _:None,rand=lambda:.5,clock=lambda:BASE+timedelta(seconds=100))
        self.assertEqual(transport.script,[])
        self.assertEqual(run.quotes_csv(),replay_run(run.run_dir).quotes_csv())
        return run

    def test_retry_stale_union_recovery_and_attribution(self):
        # Newest league variant supersedes earlier A. Stale variant has B at a different price.
        stale=copy.deepcopy(self.b);stale['displayGroups'][0]['markets'][0]['outcomes'][0]['price']['american']='+999'
        second=copy.deepcopy(self.a);second['displayGroups'][0]['markets'][0]['outcomes'][0]['price']['american']='+120'
        ea=event_variants(self.a['link'])[0].url;ec=event_variants(self.c['link'])[0].url
        script=[(URLS[0],429,b'{}',0),(URLS[0],200,body(self.a),0),(URLS[1],200,body(stale),901),(URLS[2],200,body(second,self.b,self.c),0),(URLS[3],200,b'{}',0),(ea,503,b'{}',0),(ea,200,body(self.full),0),(ec,200,body(self.c),0)]
        run=self.run_capture(script); r=run.sports['NFL']; attempts=load_attempts(run.run_dir)
        self.assertEqual([m['outcome'] for m,_ in attempts],['RATE_LIMITED','OK','STALE','OK','EMPTY','HTTP_5XX','OK','OK'])
        self.assertEqual(r.recovered,['101']);self.assertEqual(r.unrecovered,['103'])
        self.assertEqual({k:v['attempt_id'].split(':')[-1] for k,v in r.provenance.items()},{'101':'0007','102':'0004','103':'0004'})
        all_rows,ready,report=convert(run.run_dir,self.ref,2026,11,(BASE+timedelta(seconds=100)).isoformat())
        self.assertEqual((len(all_rows),len(ready)),(18,12)); self.assertEqual(report['blocked_games'],{'103':['NOT_OFFERED']})
        self.assertEqual(len({x['capture_quote_id'] for x in all_rows}),18)
        for row in all_rows:
            m,raw=next((m,b) for m,b in attempts if m['attempt_id']==row['source_attempt_id'])
            self.assertEqual(row['raw_sha256'],hashlib.sha256(raw).hexdigest());self.assertEqual(row['quote_observed_utc'],m['received_utc']); self.assertFalse(row['book_quote_utc'])
        self.assertFalse(any(x['odds']==999 for x in ready))
        self.assertEqual(len([x for x in ready if x['event_id']=='101']),6)

    def test_older_recovery_must_not_replace_newer_league(self):
        ea,eb=[x.url for x in event_variants(self.a['link'])]
        run=self.run_capture([(URLS[0],200,body(self.a),0),(ea,200,body(self.full),30),(eb,200,body(self.full),0)],all_variants=False)
        r=run.sports['NFL'];self.assertEqual(r.provenance['101']['attempt_id'].split(':')[-1],'0003')

    def test_recovery_limit_reports_all_remaining_incomplete(self):
        run=self.run_capture([(URLS[0],200,body(self.a,self.c),0)],all_variants=False,max_recoveries_per_sport=0)
        self.assertEqual(set(run.sports['NFL'].unrecovered),{'101','103'})

    def test_retries_exhausted_no_usable_feed(self):
        run=self.run_capture([(URLS[0],503,b'{}',0),(URLS[0],503,b'{}',0),(URLS[1],200,body(self.full),901),(URLS[2],403,b'{}',0),(URLS[3],200,b'not json',0)])
        self.assertFalse(run.ok);self.assertEqual(run.sports['NFL'].events,[])
        self.assertEqual(len(load_attempts(run.run_dir)),5)
        with self.assertRaisesRegex(ValueError,'Empty NFL capture'):convert(run.run_dir,self.ref,2026,11,(BASE+timedelta(seconds=100)).isoformat())

if __name__=='__main__':unittest.main()
