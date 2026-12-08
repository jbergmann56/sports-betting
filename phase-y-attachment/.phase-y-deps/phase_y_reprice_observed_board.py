#!/usr/bin/env python3
"""Phase Y: isolate a *public-page* Bovada observation and research rescore.

This program does not access a sportsbook API, confirm independent market timestamps,
certify model features, set original tiers, grant staking authorization or place wagers.
The odds below are transcribed from the public-page text retrieved on 2026-11-24.
To repeat with another page, substitute newly observed values and an explicit source manifest.
"""
from __future__ import annotations
from collections import Counter, defaultdict
from datetime import datetime,timezone
from pathlib import Path
from csv import DictReader,DictWriter
import json,hashlib,sys,math

HERE=Path(__file__).resolve().parent
UP=HERE/'nfl_phase_o'
SOURCE=UP/'BOVADA_NFL_WEEK12_SECOND_OBSERVED_QUOTES_20261124.csv'
SOURCE_SCORE=UP/'BOVADA_WEEK12_SECOND_192_MODEL_SCORES.csv'
SRC_URL='https://www.bovada.lv/sports/football/nfl'
OFFICIAL_URL='https://www.nfl.com/schedules/2026/by-week/week-12'

# Data order: away spread line, away spread odds, home spread line, home spread odds,
# away ML, home ML, total pts, over odds, under odds.
# All values are solely the externally displayed public web page and are NOT verified
# against directly timestamped sportsbook market events or API records.
BOARD={
'GB_LA': (+2.5,-112,-2.5,-108,+117,-137,43.5,-115,-105),
'CHI_DET':(-2.5,-112,+2.5,-108,-137,+117,55.5,-108,-112),
'PHI_DAL':(+8.5,-110,-8.5,-110,+330,-430,48,-110,-110),
'KC_BUF':(+2.5,+100,-2.5,-120,+127,-147,47,-112,-108),
'DEN_PIT':(-3,+100,+3,-120,-155,+132,37,-112,-108),
'ATL_MIN':(+7,-115,-7,-105,+260,-320,41.5,-112,-108),
'BAL_HOU':(+7,-117,-7,-103,+255,-310,47,-112,-108),
'NO_CIN':(+10,-115,-10,-105,+410,-550,50.5,-112,-108),
'NYG_IND':(-6.5,-112,+6.5,-108,-300,+250,41.5,-110,-110),
'NYJ_MIA':(-3.5,-112,+3.5,-108,-195,+167,41,-108,-112),
'TEN_JAX':(+14.5,-110,-14.5,-110,+700,-1100,48,-105,-115),
'NE_LAC':(+1,-117,-1,-103,-108,-112,35,-115,-105),
'SEA_SF':(+3,+100,-3,-120,+153,-178,45,-115,-105),
'WAS_ARI':(-7,-108,+7,-112,-350,+275,41.5,-108,-112),
'LV_CLE':(+4.5,-110,-4.5,-110,+190,-230,41,-110,-110),
'CAR_TB':(+3,-112,-3,-108,+140,-165,43.5,-110,-110),
}

def read_csv(path):
    with path.open(newline='',encoding='utf-8-sig') as f:return list(DictReader(f))
def write_csv(path,records):
    assert records
    with path.open('w',newline='',encoding='utf-8') as f:
        w=DictWriter(f,list(records[0]));w.writeheader();w.writerows(records)
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def build():
    # No claim that compiled_at is the market tick time: it is just the local processing timestamp.
    compiled_at=datetime.now(timezone.utc).isoformat(timespec='milliseconds').replace('+00:00','Z')
    old=read_csv(SOURCE)
    oid={(r['game_key'],r['market'],r['side']):r for r in old}
    assert len(old)==96 and len(oid)==96 and len(BOARD)==16
    assert {'2026_12_'+x for x in BOARD}=={r['game_key'] for r in old}
    values=[];norm=[];changes=[]
    for pair in BOARD:
        a,ap,h,hp,am,hm,t,op,un=BOARD[pair]
        assert a+h==0 and t>0 and a%0.5==0 and h%0.5==0 and t%0.5==0
        assert all(x!=0 and abs(x)>=100 for x in (ap,hp,am,hm,op,un))
        game='2026_12_'+pair
        proto=oid[(game,'Spread','Away')]
        away,home=pair.split('_')
        for market,side,label,line,price in [
            ('Spread','Away',away+' '+('%+g'%a),a,ap),
            ('Spread','Home',home+' '+('%+g'%h),h,hp),
            ('Moneyline','Away',away+' ML','',am),
            ('Moneyline','Home',home+' ML','',hm),
            ('Total','Over','Over %g'%t,t,op),
            ('Total','Under','Under %g'%t,t,un),
        ]:
            orig=oid[(game,market,side)]
            changed_line=(line!='' and float(line)!=float(orig['handicap']))
            changed_odds=int(price)!=int(orig['odds_american'])
            status=('MOVED_HANDICAP' if changed_line else 'PRICE_ONLY' if changed_odds else 'UNCHANGED')
            row={
               'game_key':game,'matchup':proto['matchup'],'kickoff_utc':proto['kickoff_utc'],
               'kickoff_ct':proto['kickoff_ct'],'market':market,'side':side,
               'bet':label,'handicap':line,'odds_american':int(price),
               'bookmaker':'Bovada','source_page':SRC_URL,
               'market_quote_time_utc':'NOT_PUBLISHED',
               'observed_at_utc':compiled_at,
               'observation_accuracy':'ASSISTANT_WEB_PAGE_RETRIEVAL__NOT_SOURCE_MARKET_TICK',
               'quote_status':'WEB_PUBLIC_PAGE_POSSIBLE_CACHE__NO_MARKET_UPDATE_VERIFICATION',
               'original_tier':'NOT_ASSIGNED_NEW_WEEK',
               'game_status':'OFFICIAL_SCHEDULE_CONFIRMED__LIVE_STATUS_NOT_AUTHENTICATED',
               'change_status':status,
               'prior_handicap':orig['handicap'],'prior_odds_american':orig['odds_american'],
            }
            values.append(row)
            norm.append({
                'game_key':game,'event_id':game,'matchup':proto['matchup'],
                'tip_ct':proto['kickoff_ct'],'bet':label,'market':market,'side':side,
                'line':str(line),'odds':str(price),'model':'CHAMPION',
                'original_tier':'NOT_ASSIGNED_NEW_WEEK','bookmaker':'Bovada',
                'book_quote_utc':'','quote_date_ct':'Web observation '+compiled_at,
                'forecast_freeze_utc':'2026-11-24T13:23:00Z',
                'source_url':SRC_URL,'day':proto['kickoff_ct'][:10]})
            if status!='UNCHANGED':changes.append(row)
    assert len(values)==len(norm)==96
    assert len({(x['game_key'],x['market'],x['side']) for x in values})==96
    quote=HERE/'NFL_PHASE_Y_PUBLIC_BOARD_96_UNVERIFIED_20261124.csv'
    scorer=HERE/'NFL_PHASE_Y_SCORING_INPUT_96_20261124.csv'
    scored=HERE/'NFL_PHASE_Y_MODEL_RESEARCH_192_20261124.csv'
    write_csv(quote,values);write_csv(scorer,norm)
    sys.path.insert(0,str(UP/'phaseg'/'dependencies'))
    from score_snapshot import rescore
    nquotes,nscored,npos,status=rescore(
         str(scorer),str(UP/'NORMALIZED_SECOND_SNAPSHOT.csv'),
         str(UP/'dependencies'/'forecasts.csv'),
         str(UP/'dependencies'/'NFL_2026_HISTORY_WEEK11_ALL_FINALS_STAGED.csv'),
         str(scored),str(SOURCE_SCORE))
    assert nquotes==96 and nscored==192
    scores=read_csv(scored)
    prior=read_csv(SOURCE_SCORE)
    old_scores={(x['game_key'],x['market'],x['side'],x['model_version']):x for x in prior}
    events={(x['game_key'],x['market'],x['side']):x for x in values}
    assert len(old_scores)==192
    enriched=[]
    for x in scores:
        row=events[(x['game_key'],x['market'],x['side'])]
        p=old_scores[(x['game_key'],x['market'],x['side'],x['model_version'])]
        assert x['forecast_signature']==p['forecast_signature'], 'Upstream features shifted'
        pp=float(x['p_win']);pq=float(x['p_push']);pl=float(x['p_loss']);odd=int(x['odds_american']); mult=odd/100 if odd>0 else 100/abs(odd)
        assert abs(pp+pq+pl-1)<1e-9
        assert abs(pp*mult-pl-float(x['ev']))<1e-9
        oldev=float(p['ev']);newev=float(x['ev'])
        assert row['change_status']=='MOVED_HANDICAP' or (abs(pp-float(p['p_win']))<1e-9 and abs(pq-float(p['p_push']))<1e-9), 'Same handicap probabilities changed'
        if row['change_status']=='UNCHANGED':assert abs(newev-oldev)<1e-9
        crossing=('BECAME_POSITIVE' if oldev<=0 and newev>0 else 'LOST_POSITIVE' if oldev>0 and newev<=0 else 'REMAINED_POSITIVE' if newev>0 else 'REMAINED_NONPOSITIVE')
        x.update({
            'model_name':'Champion' if 'CHAMPION' in x['model_version'] else 'Slope challenger',
            'research_status':'NEW_REPRICE__FROZEN_WEEK11_FEATURES__NOT_PRODUCTION',
            'source_observation_utc':compiled_at,
            'source_type':'WEB_PUBLIC_PAGE_POSSIBLE_CACHE',
            'bookmaker_market_last_update_utc':'NOT_PUBLISHED',
            'authorization':'NO','original_tier':'NOT_ASSIGNED_NEW_WEEK',
            'current_research_ev':newev,'previous_research_ev':oldev,'research_ev_delta':newev-oldev,
            'research_ev_crossing':crossing,
            'prior_odds_american':p['odds_american'],'prior_line':p['line'],
            'quote_change_class':row['change_status'],
            'historical_actual_pnl_usd':'',
            'current_version_actual_pnl_usd':'',
            'no_bet_status':'BLOCKED_NO_INDEPENDENT_PROVIDER_TIMESTAMP_OR_PRODUCTION_MODEL_CERTIFICATION',
        })
        enriched.append(x)
    write_csv(scored,enriched)
    cc=Counter(x['change_status'] for x in values)
    cross=Counter(x['research_ev_crossing'] for x in enriched)
    models=Counter(x['model_name'] for x in enriched)
    bymarket=Counter(x['market'] for x in values)
    assert bymarket=={'Moneyline':32,'Spread':32,'Total':32}
    assert models=={'Champion':96,'Slope challenger':96}
    old_keys={(p['game_key'],p['market'],p['side'],p['model_version']) for p in prior}
    assert old_keys=={(x['game_key'],x['market'],x['side'],x['model_version']) for x in enriched}
    manifest={
        'snapshot_id':'NFL_PHASE_Y_WEB_OBS_20261124_'+sha(quote)[:12],
        'phase':'Y','quote_source':SRC_URL,'official_schedule_source':OFFICIAL_URL,
        'compilation_utc':compiled_at,
        'capture_integrity':'ASSISTANT_RETRIEVED_PUBLIC_PAGE__NO_BOOKMAKER_MARKET_UPDATE_ATTESTATION',
        'model_asof_source':'2026-11-24T13:23:00Z',
        'model_state':'PHASE_D_RESEARCH_ONLY_UNVALIDATED_FEATURES',
        'derived_from_frozen_week11_forecasts':True,
        'updated_features_ingested':False,
        'new_model_code_execution_sha256':sha(UP/'dependencies'/'score_snapshot.py'),
        'source_phase_o_forecast_sha256':sha(UP/'dependencies'/'forecasts.csv'),
        'source_phase_o_historical_games_sha256':sha(UP/'dependencies'/'NFL_2026_HISTORY_WEEK11_ALL_FINALS_STAGED.csv'),
        'model_original_code_hash_certified':False,
        'source_model_signature_consistent':True,
        'quote_observation_market_tick_verified':False,
        'source_may_be_cached':True,
        'original_tiers_assigned':0,
        'staking_authorized_rows':0,
        'account_history_tickets':82,'account_history_actual_pnl_usd':-592.06,
        'new_bovada_actual_tickets_imported':0,
        'matchups':16,'unique_contracts':96,'model_rows':192,
        'positive_research_rows':sum(float(x['ev'])>0 for x in enriched),
        'positive_research_contracts':len({(x['game_key'],x['market'],x['side']) for x in enriched if float(x['ev'])>0}),
        'positive_by_model':dict(Counter(x['model_name'] for x in enriched if float(x['ev'])>0)),
        'quote_change_types':dict(cc),'ev_crossings':dict(cross),
        'source_web_board_sha256':sha(quote),'normalized_scoring_input_sha256':sha(scorer),
        'scored_research_csv_sha256':sha(scored),'prior_phase_o_score_sha256':sha(SOURCE_SCORE),
        'limits':['Public listing not a verified live market tick','Market-level last update unavailable',
                  'Forecast uses archived frozen Week11 feature estimates','Research EV not approved for staking',
                  'No new actual wager settlement'],
        }
    (HERE/'NFL_PHASE_Y_MARKET_OBSERVATION_MANIFEST_20261124.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:manifest[k] for k in ('matchups','unique_contracts','model_rows','positive_research_rows','positive_by_model','quote_change_types','ev_crossings')},indent=2))
    print('CHANGES',[(x['game_key'],x['market'],x['side'],x['change_status']) for x in changes])
    return manifest

if __name__=='__main__':build()
