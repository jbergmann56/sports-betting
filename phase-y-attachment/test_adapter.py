#!/usr/bin/env python3
"""Synthetic tests. They do not contain verified live Bovada timestamps."""
import sys,copy,datetime as dt,json,csv
from pathlib import Path
from collections import Counter
sys.path.insert(0,str(Path(__file__).parent))
from the_odds_api_bovada_adapter import (
 TEAM_NAMES,load_registry,normalize,emit_scoring_input,parse_dt)
ROOT=Path(__file__).parent
BASE=ROOT/'frozen_week12_public_board_96_registry.csv'
registry=load_registry(BASE)
old=list(csv.DictReader(BASE.open(newline='',encoding='utf-8')))
ref='2026-11-24T23:55:00Z'
last='2026-11-24T23:54:30Z'

def fake_provider_events():
    by={}
    for r in old:by[(r['game_key'],r['market'],r['side'])]=r
    events=[]
    for fixture in registry.values():
        game=fixture['game_key']
        a,h=fixture['away_team'],fixture['home_team']
        mks=[]
        for m in ('Moneyline','Spread','Total'):
            sides=('Away','Home') if m!='Total' else ('Over','Under')
            outcomes=[]
            for side in sides:
                r=by[(game,m,side)]
                name=(a if side=='Away' else h if side=='Home' else side)
                outcome={'name':name,'price':int(r['odds_american'])}
                if m!='Moneyline':outcome['point']=float(r['handicap'])
                outcomes.append(outcome)
            mks.append({'key':{'Moneyline':'h2h','Spread':'spreads','Total':'totals'}[m],
                        'last_update':last,'outcomes':outcomes})
        events.append({'id':'TEST-EVENT-'+game,'sport_key':'americanfootball_nfl',
                       'away_team':a,'home_team':h,'commence_time':fixture['kickoff_utc'],
                       'bookmakers':[{'key':'draftkings','markets':[]},
                                     {'key':'bovada','title':'Bovada','markets':mks}]})
    return events

def test_all():
    sample=fake_provider_events()
    (ROOT/'TEST_ONLY_SYNTHETIC_API_RESPONSE.json').write_text(json.dumps(sample,indent=2)+'\n')
    now=parse_dt(ref)
    exact,qa,stat=normalize(sample,registry,now=now,source_mode='LIVE_HTTPS')
    assert stat['release_status']=='RESEARCH_CAPTURE_READY_NO_BET_AUTHORIZATION'
    assert len(exact)==96 and stat['quarantined_quotes']==0
    assert all(r['staking_authorization']=='NO' for r in exact)
    assert all(r['timestamp_semantics']=='PROVIDER_LAST_SAW_BOVADA_MARKET_NOT_BOVADA_SIGNED' for r in exact)
    print('01 complete synthetic schema: PASS (96 normalized; NOT live data)')
    assert sorted(set(r['market'] for r in exact))==['Moneyline','Spread','Total']
    assert len(set((r['game_key'],r['market'],r['side']) for r in exact))==96
    print('02 all market/side unique and intact: PASS')
    # Real offline replay MUST always be blocked as a supposed live capture.
    rows,qa,st=normalize(sample,registry,now=now,source_mode='REPLAY_NOT_LIVE')
    assert st['release_status']=='BLOCKED_PARTIAL_OR_UNVERIFIED'
    assert st['quarantined_quotes']==96 and not st['allow_production_model_pnl']
    print('03 explicit replay cannot become live: PASS')
    # Test that a market with no last_update does not inherit sportsbook-level last_update.
    bad=copy.deepcopy(sample);bad[0]['bookmakers'][1]['markets'][0].pop('last_update')
    bad[0]['bookmakers'][1]['last_update']=last
    rows,qa,st=normalize(bad,registry,now=now,source_mode='LIVE_HTTPS')
    assert st['quarantined_quotes']==2 and st['reasons']['NO_PROVIDER_MARKET_LAST_SEEN']==1
    print('04 no market update (even with bookmaker last_update): PASS')
    bad=copy.deepcopy(sample);bad[0]['bookmakers'][1]['markets'][1]['last_update']='2026-11-24T22:00:00Z'
    rows,qa,st=normalize(bad,registry,now=now,source_mode='LIVE_HTTPS')
    assert st['quarantined_quotes']==2 and st['reasons']['STALE_PROVIDER_LAST_SEEN']==1
    print('05 stale market timestamp: PASS')
    bad=copy.deepcopy(sample);bad[0]['bookmakers'][1]['markets'][1]['last_update']='2026-11-25T00:10:00Z'
    rows,qa,st=normalize(bad,registry,now=now,source_mode='LIVE_HTTPS')
    assert st['quarantined_quotes']==2 and st['reasons']['MARKET_TIME_IN_FUTURE']==1
    print('06 future market timestamp: PASS')
    bad=copy.deepcopy(sample);bad[0]['bookmakers'][1]['markets'][1]['outcomes'][1]['point']+=0.5
    rows,qa,st=normalize(bad,registry,now=now,source_mode='LIVE_HTTPS')
    assert len(rows)==94 and st['reasons']['SPREAD_NOT_OPPOSITE']==1
    print('07 reject non-reciprocal spread: PASS')
    bad=copy.deepcopy(sample);bad[0]['bookmakers'][1]['markets'][2]['outcomes'][1]['point']+=0.5
    rows,qa,st=normalize(bad,registry,now=now,source_mode='LIVE_HTTPS')
    assert len(rows)==94 and st['reasons']['TOTAL_LINES_DIFFER']==1
    print('08 reject nonmatching over/under: PASS')
    bad=copy.deepcopy(sample);bad[0]['bookmakers'][1]['markets'][1]['outcomes'][0]['name']='New York Yankees'
    rows,qa,st=normalize(bad,registry,now=now,source_mode='LIVE_HTTPS')
    assert len(rows)==94 and st['reasons']['UNKNOWN_OUTCOME_TEAM']==1
    print('09 reject market different team: PASS')
    bad=copy.deepcopy(sample);bad[0]['bookmakers'][1]['markets'].pop(2)
    rows,qa,st=normalize(bad,registry,now=now,source_mode='LIVE_HTTPS')
    assert len(rows)==94 and st['reasons']['MISSING_MARKET']==1
    print('10 reject missing total: PASS')
    bad=copy.deepcopy(sample);bad[0]['commence_time']='2026-11-26T05:00:00Z'
    rows,qa,st=normalize(bad,registry,now=now,source_mode='LIVE_HTTPS')
    assert st['quarantined_quotes']==6 and st['reasons']['EVENT_ID_OR_KICKOFF_MISMATCH']==3
    print('11 reject mismatched kickoff: PASS')
    bad=copy.deepcopy(sample);bad[0]['bookmakers']=[{'key':'draftkings','markets':bad[0]['bookmakers'][1]['markets']}]
    rows,qa,st=normalize(bad,registry,now=now,source_mode='LIVE_HTTPS')
    assert len(rows)==90 and st['reasons']['NO_UNIQUE_BOVADA']==1
    print('12 reject non-Bovada feed: PASS')
    bad=copy.deepcopy(sample);bad[0]['bookmakers'][1]['markets'][0]['outcomes'][0]['price']=0
    rows,qa,st=normalize(bad,registry,now=now,source_mode='LIVE_HTTPS')
    assert len(rows)==94 and st['reasons']['INVALID_AMERICAN_PRICE']==1
    print('13 reject invalid odds: PASS')
    bad=copy.deepcopy(sample);bad[0]['bookmakers'][1]['markets'][1]['outcomes'][0]['point']=2.25
    rows,qa,st=normalize(bad,registry,now=now,source_mode='LIVE_HTTPS')
    assert len(rows)==94 and st['reasons']['INVALID_POINT']==1
    print('14 reject quarter-point NFL spread: PASS')
    bad=copy.deepcopy(sample);bad[0]['bookmakers'][1]['markets'][0]['outcomes'][0]['price']=-150
    rows,qa,st=normalize(bad,registry,now=now,source_mode='LIVE_HTTPS')
    # Sign of odds can move; this is legal. No implied conversion and no invented threshold.
    assert st['release_status']=='RESEARCH_CAPTURE_READY_NO_BET_AUTHORIZATION'
    print('15 real price changes pass without guessing EV: PASS')
    bad=copy.deepcopy(sample);bad.append(copy.deepcopy(sample[0]))
    rows,qa,st=normalize(bad,registry,now=now,source_mode='LIVE_HTTPS')
    assert st['release_status']=='BLOCKED_PARTIAL_OR_UNVERIFIED' and st['reasons']['DUPLICATE_EVENT']==1
    print('16 reject duplicate events even when 96 valid rows already exist: PASS')
    bad=copy.deepcopy(sample);bad[0]['bookmakers'][1]['markets'].append(copy.deepcopy(bad[0]['bookmakers'][1]['markets'][0]))
    rows,qa,st=normalize(bad,registry,now=now,source_mode='LIVE_HTTPS')
    assert st['release_status']=='BLOCKED_PARTIAL_OR_UNVERIFIED' and st['reasons']['DUPLICATE_MARKET']==1
    print('17 reject duplicate markets even when 96 valid rows already exist: PASS')
    # Accepted research-only feed emits scorer input; offline never does.
    scratch=ROOT/'TEST_ONLY_NORMALIZED_SCORING_INPUT.csv'
    emit_scoring_input(exact,registry,scratch)
    assert len(list(csv.DictReader(scratch.open(newline='',encoding='utf-8'))))==96
    try:
        emit_scoring_input([r for r in rows if r['quote_status']!='ACCEPTED_FOR_RESEARCH'],registry,scratch)
        raise AssertionError('invalid feed entered scorer')
    except ValueError:pass
    print('18 complete-only scorer input gate: PASS')
    return sample
if __name__=='__main__':test_all()
