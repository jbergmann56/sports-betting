"""Frozen-feature, full-market NFL research repricer. Requires packaged Phase C models.
Never fetches odds or trains a new model. Supply distinct bookmaker snapshots, by event/market/side.
"""
from __future__ import annotations
import argparse,csv,hashlib,sys,math,json
from pathlib import Path
from collections import defaultdict
ROOT=Path(__file__).resolve().parent
PHASE=ROOT/'phase_source'
sys.path.insert(0,str(PHASE))
from nfl_challenger_phaseb.nfl_phasec_feature_calibration import (LocalEmpiricalLattice,with_rest,historical_projection_rows,load_games,SOURCE_GAMES,probs_for_contract,ev_kelly)

def read(path):
    with open(path,newline='',encoding='utf-8-sig') as f:return list(csv.DictReader(f))

def key(r):return (r['game_key'],r['market'],r['side'])
def parse_quote(path):
    rows=[r for r in read(path) if r.get('model')=='CHAMPION']
    if not rows:raise ValueError('quote CSV requires CHAMPION market rows to deduplicate book listings')
    out={}
    for r in rows:
        k=key(r)
        if k in out:raise ValueError('duplicated quote contract '+str(k))
        if r['market'] not in {'Spread','Moneyline','Total'} or r['side'] not in {'Home','Away','Under','Over'}:raise ValueError('unknown contract type')
        float(r['odds']); float(r['line']) if r['line'] else None
        out[k]=r
    games={r['game_key'] for r in rows}
    for game in games:
        gg=[r for r in rows if r['game_key']==game]
        if len(gg)!=6:raise ValueError('expected 6 contracts per game '+game)
        for market in ('Spread','Moneyline','Total'):
            sides={r['side'] for r in gg if r['market']==market}
            if sides!=({'Over','Under'} if market=='Total' else {'Home','Away'}):raise ValueError('missing sides '+game+' '+market)
        spread={r['side']:float(r['line']) for r in gg if r['market']=='Spread'}
        totals={r['side']:float(r['line']) for r in gg if r['market']=='Total'}
        if abs(spread['Home']+spread['Away'])>1e-9 or abs(totals['Over']-totals['Under'])>1e-9:raise ValueError('inconsistent handicaps '+game)
    return out

def compare(current,previous):
    if previous is None:return 'FIRST_CAPTURE'
    if float(current['line'] or 0)!=float(previous['line'] or 0):return 'NEW_HANDICAP'
    if float(current['odds'])!=float(previous['odds']):return 'NEW_PRICE'
    return 'UNCHANGED'

def rescore(quote_csv,prior_csv,forecast_csv,game_source_csv,output_csv,prior_model_scores=None):
    quotes=parse_quote(quote_csv);prior=parse_quote(prior_csv) if prior_csv else {}
    forecasts=read(forecast_csv)
    old={(r['game_key'],r['market'],r['side'],r['model_version']):r for r in read(prior_model_scores)} if prior_model_scores else {}
    fidx={(r['game_key'],r['model']):r for r in forecasts}
    models=sorted({r['model'] for r in forecasts});games={x[0] for x in quotes}
    for g in games:
        if any((g,m) not in fidx for m in models):raise ValueError('no frozen as-of research forecast for '+g)
    historical=with_rest(historical_projection_rows(load_games(game_source_csv),2025),game_source_csv)
    lattices={m:LocalEmpiricalLattice(historical,m) for m in ('margin','total')}
    allrows=[]
    snapshot_hash=hashlib.sha256(Path(quote_csv).read_bytes()).hexdigest()
    for g in sorted(games):
        for model in models:
            f=fidx[(g,model)]
            pmfs={name:{int(k):float(p) for k,p in zip(lat.keys,lat.calc(float(f['research_home_margin' if name=='margin' else 'research_total'])))} for name,lat in lattices.items()}
            for market,side in (('Spread','Away'),('Spread','Home'),('Moneyline','Away'),('Moneyline','Home'),('Total','Over'),('Total','Under')):
                r=quotes[(g,market,side)];line=float(r['line']) if r['line'] else None;odds=int(float(r['odds']))
                p,q,l=probs_for_contract(pmfs['total' if market=='Total' else 'margin'],market,side,line)
                ev,k=ev_kelly(p,q,l,odds)
                prev=prior.get((g,market,side)); change=compare(r,prev)
                tip=r['tip_ct'];day=r.get('day') or ('Monday' if '2026-11-23' in tip else 'Sunday')
                quote_label=r.get('quote_date_ct') or Path(quote_csv).stem
                cid=f'{g}|{r.get("bookmaker","unknown")}|{market}|{side}|{r["line"] or "NONE"}|{odds}|{quote_label}|{snapshot_hash[:12]}'
                previous_model=old.get((g,market,side,model.replace('PHASE_C','PHASE_D')))
                legacy_tier=previous_model['tier_qualifies'] if previous_model else 'False'
                forecast_fingerprint=hashlib.sha256(json.dumps({k:f.get(k) for k in ('game_key','model','research_home_margin','research_total','home_rest_days','away_rest_days','training_through')},sort_keys=True).encode()).hexdigest()
                allrows.append(dict(bookmaker=r.get('bookmaker',''),forecast_signature=forecast_fingerprint,day=day,kickoff_ct=tip,game_key=g,event_id=r['event_id'],contract_id=cid,
                    matchup=r['matchup'],bet=r['bet'],market=market,side=side,line=r['line'],odds_american=odds,
                    model_version=model.replace('PHASE_C','PHASE_D'),original_tier=r['original_tier'],
                    tier_qualifies=legacy_tier,p_win=p,p_push=q,p_loss=l,ev=ev,full_kelly=k,adjusted_kelly='',
                    research_home_margin=f['research_home_margin'],research_total=f['research_total'],
                    market_home_margin='',market_total='',home_rest_days=f['home_rest_days'],away_rest_days=f['away_rest_days'],
                    contract_change=change,quote_date_ct=quote_label,quote_time_utc=r.get('book_quote_utc') or 'NOT_PUBLISHED_BY_SOURCE',
                    model_training_end='2025',moneyline_probability_basis='INDEPENDENT_MARGIN_PMF_RESEARCH' if market=='Moneyline' else 'EMPIRICAL_DISCRETE_RESEARCH',
                    probability_status='RESEARCH_ONLY_UNVALIDATED_FROZEN_WEEK11_FEATURES',bet_authorized='False',nfelo_required='False',
                    original_version='NFL-v1.1-REV2-CAL-2026-10-24',source_quote_url=r.get('source_url',''),
                    previous_market_anchored_p_win='',snapshot_sha256=snapshot_hash,
                    original_tier_qualifies='PRESERVED_FROM_PREVIOUS_MODEL_RESEARCH__NOT_NEW_AUTHORIZATION' if previous_model else 'UNKNOWN',
                    quote_precision='PROVIDER_MARKET_LAST_UPDATE_UTC' if r.get('book_quote_utc') else 'NOT_PUBLISHED_BY_SOURCE',
                    pregame_eligibility='UNKNOWN__NO_PRECISE_QUOTE_TIME',
                    forecast_asof=r.get('forecast_freeze_utc') or 'UNKNOWN',
                    delta_ev_status='UNAVAILABLE__PRIOR_PREDICTION_ASOF_NOT_ESTABLISHED',
                    portfolio_adjusted_kelly_status='UNAVAILABLE__JOINT_RISK_NOT_MODELED'))
    if len(allrows)!=len(quotes)*len(models):raise AssertionError('model coverage incomplete')
    # Model-specific mirrored market probabilities.
    pairs=defaultdict(list)
    for r in allrows:pairs[(r['game_key'],r['market'],r['model_version'])].append(r)
    for idx,rr in pairs.items():
        if len(rr)!=2 or abs(rr[0]['p_win']-rr[1]['p_loss'])>1e-8 or abs(rr[0]['p_push']-rr[1]['p_push'])>1e-8:raise AssertionError('probability coherence '+str(idx))
    with open(output_csv,'w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(allrows[0]));w.writeheader();w.writerows(allrows)
    return len(quotes),len(allrows),sum(r['ev']>0 for r in allrows),dict((x,sum(r['contract_change']==x for r in allrows)//len(models)) for x in ('FIRST_CAPTURE','NEW_HANDICAP','NEW_PRICE','UNCHANGED'))

if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--quotes',required=True);a.add_argument('--previous');a.add_argument('--forecasts',required=True);a.add_argument('--games',required=True);a.add_argument('--out',required=True)
    a.add_argument('--previous-model-scores')
    args=a.parse_args();print(rescore(args.quotes,args.previous,args.forecasts,args.games,args.out,args.previous_model_scores))
