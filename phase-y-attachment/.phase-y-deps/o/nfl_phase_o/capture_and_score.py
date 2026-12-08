"""Week 12 second observed Bovada NFL public-page values, checked against 16-game displayed board.
Not API-authenticated; web display may be cached. Uses frozen champion and slope forecasts.
"""
import csv,hashlib,json,math,sys
from collections import defaultdict,Counter
from pathlib import Path
root=Path('/mnt/data/nfl_phase_o')
prior_root=Path('/mnt/data/nfl_phase_n')
OBSERVED='2026-11-24T18:05:49Z'
OBSERVED_CT='2026-11-24 12:05:49 CT'
URL='https://www.bovada.lv/sports/football/nfl'
# Source values read from the displayed official Bovada coupon in the current web retrieval
# away line, away spread odds, home line, home spread odds, away/home ML, total, over/under odds.
board={
'GB_LA':(+2,-110,-2,-110,+112,-132,44,-110,-110),
'CHI_DET':(-2.5,-112,+2.5,-108,-137,+117,55.5,-108,-112),
'PHI_DAL':(+8.5,-110,-8.5,-110,+330,-430,48,-108,-112),
'KC_BUF':(+3,-120,-3,+100,+130,-150,47,-112,-108),
'DEN_PIT':(-3,+100,+3,-120,-155,+132,38,-108,-112),
'ATL_MIN':(+7,-115,-7,-105,+260,-320,42,-110,-110),
'BAL_HOU':(+7,-117,-7,-103,+255,-310,46.5,-108,-112),
'NO_CIN':(+9.5,-105,-9.5,-115,+450,-600,50.5,-108,-112),
'NYG_IND':(-6.5,-112,+6.5,-108,-300,+250,41.5,-110,-110),
'NYJ_MIA':(-3.5,-112,+3.5,-108,-195,+167,41,-108,-112),
'TEN_JAX':(+14.5,-110,-14.5,-110,+700,-1100,47.5,-108,-112),
'NE_LAC':(+1.5,-122,-1.5,+102,-103,-117,35.5,-110,-110),
'SEA_SF':(+3,+100,-3,-120,+153,-178,45,-115,-105),
'WAS_ARI':(-7.5,-110,+7.5,-110,-420,+320,42.5,-103,-117),
'LV_CLE':(+4.5,-108,-4.5,-112,+190,-230,41.5,-105,-115),
'CAR_TB':(+3,-115,-3,-105,+138,-163,43.5,-112,-108),
}
prior=list(csv.DictReader(open(prior_root/'BOVADA_NFL_WEEK12_OFFICIAL_PAGE_OBSERVED_QUOTES_20261124.csv')))
prior_scores=list(csv.DictReader(open(prior_root/'BOVADA_NFL_WEEK12_192_CHAMPION_CHALLENGER_RESEARCH_SCORES.csv')))
prior_idx={(r['game_key'],r['market'],r['side']):r for r in prior}
assert len(prior_idx)==96 and len(board)==16
lines=[]
for pair,(awayline,away_spread,homeline,home_spread,away_ml,home_ml,total,over,under) in board.items():
 assert awayline+homeline==0
 game='2026_12_'+pair
 orig=prior_idx[(game,'Spread','Away')]
 away,home=pair.split('_')
 offers=[('Spread','Away',away+' '+('%+g'%awayline),awayline,away_spread),
         ('Spread','Home',home+' '+('%+g'%homeline),homeline,home_spread),
         ('Moneyline','Away',away+' ML','',away_ml),('Moneyline','Home',home+' ML','',home_ml),
         ('Total','Over','Over %g'%total,total,over),('Total','Under','Under %g'%total,total,under)]
 for market,side,bet,line,odds in offers:
  d=dict(game_key=game,matchup=orig['matchup'],kickoff_utc=orig['kickoff_utc'],kickoff_ct=orig['kickoff_ct'],
         market=market,side=side,bet=bet,handicap=line,odds_american=odds,bookmaker='Bovada',source_page=URL,
         market_quote_time_utc='NOT_PUBLISHED',observed_at_utc=OBSERVED,observed_at_ct=OBSERVED_CT,
         quote_status='OFFICIAL_PUBLIC_PAGE_RETRIEVAL__NO_PER_MARKET_UPDATE',
         original_tier='NOT_ASSIGNED_NEW_WEEK',game_status='FUTURE_AS_DISPLAYED__NO_INDEPENDENT_STATUS_AT_MARKET_LEVEL')
  lines.append(d)
assert len(lines)==96
changed=[]
for r in lines:
 old=prior_idx[(r['game_key'],r['market'],r['side'])]
 status='NEW_HANDICAP' if float(r['handicap'] or 0)!=float(old['handicap'] or 0) else ('NEW_PRICE' if float(r['odds_american'])!=float(old['odds_american']) else 'UNCHANGED')
 r['change_status']=status
 r['prior_handicap']=old['handicap'];r['prior_odds_american']=old['odds_american']
 if status!='UNCHANGED': changed.append(r)
assert Counter(r['change_status'] for r in lines)=={'UNCHANGED':88,'NEW_HANDICAP':4,'NEW_PRICE':4}, Counter(r['change_status'] for r in lines)
assert {(r['game_key'].split('_12_')[1],r['market']) for r in changed}=={('NO_CIN','Spread'),('NO_CIN','Moneyline'),('NYJ_MIA','Moneyline'),('SEA_SF','Total')}

def write(rows,path):
 with open(path,'w',newline='') as f:
  w=csv.DictWriter(f,list(rows[0]));w.writeheader();w.writerows(rows)
quote_file=root/'BOVADA_NFL_WEEK12_SECOND_OBSERVED_QUOTES_20261124.csv'
write(lines,quote_file)
scorer_input=[]
for r in lines:
 scorer_input.append(dict(game_key=r['game_key'],event_id=r['game_key'],matchup=r['matchup'],tip_ct=r['kickoff_ct'],bet=r['bet'],market=r['market'],side=r['side'],line=str(r['handicap']),odds=str(r['odds_american']),model='CHAMPION',original_tier=r['original_tier'],bookmaker='Bovada',book_quote_utc='',quote_date_ct=OBSERVED_CT,forecast_freeze_utc='2026-11-24T13:23:00Z',source_url=URL,day=r['kickoff_ct'][:10]))
input_file=root/'NORMALIZED_SECOND_SNAPSHOT.csv';write(scorer_input,input_file)
sys.path.insert(0,str(root/'phaseg/dependencies'))
from score_snapshot import rescore
output_file=root/'BOVADA_WEEK12_SECOND_192_MODEL_SCORES.csv'
print('Scorer',rescore(str(input_file),str(prior_root/'BOVADA_NORMALIZED_SCORING_INPUT.csv'),str(root/'dependencies/forecasts.csv'),str(root/'dependencies/NFL_2026_HISTORY_WEEK11_ALL_FINALS_STAGED.csv'),str(output_file),str(prior_root/'BOVADA_NFL_WEEK12_192_CHAMPION_CHALLENGER_RESEARCH_SCORES.csv')))
# Reuse frozen model forecasts and historic paper segment returns. Do not re-use a failed new model for bet authorization.
scored=list(csv.DictReader(open(output_file)))
previous={(r['game_key'],r['market'],r['side'],r['model_version']):r for r in prior_scores}
assert len(previous)==192 and len(scored)==192
history=list(csv.DictReader(open(root/'dependencies/NFL_WEEK11_ALL_144_RESEARCH_SETTLEMENT_20261124.csv')))
assert len(history)==144
segments=defaultdict(lambda:{'n':0,'pnl':0.0,'wins':0,'losses':0,'pushes':0})
for r in history:
 model='Champion' if 'CHAMPION' in r['model_version'] else 'Slope challenger'
 segment=r['market']+(' | EV+' if float(r['ev'])>0 else ' | EV-nonpositive')
 s=segments[(model,segment)];s['n']+=1;s['pnl']+=float(r['paper_flat_stake_pnl']);s['wins']+=int(r['settlement']=='WIN');s['losses']+=int(r['settlement']=='LOSS');s['pushes']+=int(r['settlement']=='PUSH')
 movements=[]
 forcheck=defaultdict(list)
for r in scored:
 old=previous[(r['game_key'],r['market'],r['side'],r['model_version'])]
 assert r['forecast_signature']==old['forecast_signature'],(r['game_key'],r['model_version'])
 x=prior_idx[(r['game_key'],r['market'],r['side'])]
 status=r['contract_change']
 current_ev=float(r['ev']);old_ev=float(old['ev']);delta=current_ev-old_ev
 classification=('NEW_POSITIVE_EV' if old_ev<=0 and current_ev>0 else 'LOST_POSITIVE_EV' if old_ev>0 and current_ev<=0 else 'STILL_POSITIVE_EV' if current_ev>0 else 'STILL_NONPOSITIVE')
 mdl='Champion' if 'CHAMPION' in r['model_version'] else 'Slope challenger'
 seg=r['market']+(' | EV+' if current_ev>0 else ' | EV-nonpositive')
 s=segments[(mdl,seg)]
 r.update(model_name=mdl,segment=seg,segment_total_pnl=s['pnl'],segment_pnl_per_bet=s['pnl']/s['n'],segment_settled_bets=s['n'],
  current_paper_pnl='',current_actual_pnl='',historical_pnl_basis='WEEK11_MODEL_MARKET_EV_SIGN_1_UNIT_PAPER_ALL_SIDES_NOT_REAL',
  bookmaker='Bovada',source_quote_url=URL,quote_time_utc='NOT_PUBLISHED_BY_BOVADA',observed_at_utc=OBSERVED,
  quote_origin='BOVADA_OFFICIAL_PUBLIC_PAGE_RETRIEVAL__POSSIBLE_CACHE',authorization_reason='Unvalidated research model and no market-level update timestamp',
  quote_precision='NO_MARKET_LEVEL_UPDATE_TIME',pregame_eligibility='NOT_CERTIFIED__WEB_PAGE_DISPLAY_ONLY',probability_status='RESEARCH_ONLY_UNVALIDATED',
  new_positive_ev_status=classification,delta_ev_status='COMPARABLE_SAME_BOOK_SAME_FORECAST',
  previous_bovada_odds=old['odds_american'],previous_bovada_handicap=old['line'],previous_bovada_ev=old_ev,
  delta_ev=delta,prior_snapshot_observed_ct=x['observed_at_ct'],prior_forecast_signature=old['forecast_signature'],
  model_version=r['model_version'])
 assert r['bet_authorized']=='False'
 forcheck[(r['game_key'],r['market'],r['model_version'])].append(r)
 movements.append(r)
for k,rows in forcheck.items():
 assert len(rows)==2 and math.isclose(float(rows[0]['p_win']),float(rows[1]['p_loss']),abs_tol=1e-8)
for r in scored:
 odds=float(r['odds_american']);p=float(r['p_win']);push=float(r['p_push']);loss=float(r['p_loss']);b=odds/100 if odds>0 else 100/abs(odds)
 assert math.isclose(p+push+loss,1,abs_tol=1e-9)
 assert math.isclose(p*b-loss,float(r['ev']),abs_tol=1e-10)
 if r['contract_change']=='UNCHANGED':
  assert abs(float(r['delta_ev']))<1e-10,(r['game_key'],r['market'],r['side'],r['delta_ev'])
write(scored,output_file)
print('CHANGES',Counter(r['contract_change'] for r in scored))
print('CROSSINGS',Counter(r['new_positive_ev_status'] for r in scored))
for r in scored:
 if r['new_positive_ev_status'] in ('NEW_POSITIVE_EV','LOST_POSITIVE_EV'):
  print('CROSS',r['game_key'],r['bet'],r['model_name'],round(float(r['previous_bovada_ev'])*100,2),'=>',round(float(r['ev'])*100,2))
summary={'observed_at_utc':OBSERVED,'source':URL,'source_type':'public Bovada NFL odds page, web cache unverified','book_last_update':'unavailable',
 'games':16,'contracts':96,'model_scores':192,'positive_model_rows':sum(float(r['ev'])>0 for r in scored),
 'changed_contracts':sum(r['change_status']!='UNCHANGED' for r in lines),'changed_handicap_contracts':sum(r['change_status']=='NEW_HANDICAP' for r in lines),
 'changed_price_contracts':sum(r['change_status']=='NEW_PRICE' for r in lines),
 'model_crossings':dict(Counter(r['new_positive_ev_status'] for r in scored)),
 'original_champion_changed':False,'nfelo_required':False,'research_only':True,
 'baseline_observation':'2026-11-24T14:04:25Z','forecast_asof':'2026-11-24T13:23:00Z',
 'baseline_quotes_sha256':hashlib.sha256((prior_root/'BOVADA_NFL_WEEK12_OFFICIAL_PAGE_OBSERVED_QUOTES_20261124.csv').read_bytes()).hexdigest(),
 'second_quotes_sha256':hashlib.sha256(quote_file.read_bytes()).hexdigest(),
 'repro_note':'Research odds reprice uses same model historical sample and frozen forecasts. No live market update timestamps verified.'}
(root/'PHASE_O_STATUS.json').write_text(json.dumps(summary,indent=2))
print('SUMMARY',json.dumps(summary,indent=2))
