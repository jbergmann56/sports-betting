"""Full-market NFL scoring V2 (RESEARCH ONLY).

Separates valuation from tier qualification. Scores both directions of every moneyline,
spread, and total at the exact quoted line/price, regardless of source tier.

The model is *market anchored*: training residual evidence has not established
incremental champion/slope signal beyond the archived spread/total market.
Score distribution is empirical, discrete and conditional on the market forecast;
no rounded-normal distribution is used.

This file does NOT modify the frozen champion or grant wagering authorization.
"""
from __future__ import annotations
import argparse, csv, json, math, sys
from collections import defaultdict
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent
REPAIR = ROOT / 'nfl_scoring_fix'
sys.path.insert(0,str(REPAIR))
from nfl_independent_scoring import load_games,projections,load_csv,fl,profit_per_unit

CHAMP = 'NFL_CHAMPION_FULL_MARKET_CALIBRATED_V2_RESEARCH'
SLOPE = 'NFL_SLOPE_FULL_MARKET_CALIBRATED_V2_RESEARCH'
MARKET = 'NFL_MARKET_ONLY_DISCRETE_BASELINE_V1'


def historical_projection_rows(games, last_train_season):
    rows = projections(games, list(range(2018,last_train_season+1)))
    return [r for r in rows if r['actual_margin'] is not None and r['spread_line'] is not None and r['total_line'] is not None]


def fit_weights(records, model):
    """Fit in sample only for descriptive candidate coefficients; force nonnegative market-disagreement weight.

    Negative slopes cannot be taken as evidence of a betting signal, so clamp to [0, 1].
    The model's margin/total features are still recorded for challenger audit.
    """
    rows=[r for r in records if r['actual_margin'] is not None]
    if len(rows)<250:raise ValueError('At least 250 completed, pregame historical observations required')
    coeffs={}
    for outcome,market_col,mu_col,slope_col in [('margin','spread_line','mu_margin','slope'),('total','total_line','mu_total','slope_total')]:
        y=np.array([r['actual_'+outcome] for r in rows],float)
        market=np.array([r[market_col] for r in rows],float)
        mu=np.array([r[mu_col] for r in rows],float)
        slope=np.array([r[slope_col] for r in rows],float)
        bias=float(np.mean(y-mu))
        beta=0.0
        if model=='slope':
            baseline=(y-mu)-bias
            beta=float(slope@baseline/(slope@slope+2000.0))
        adjusted=mu+bias+beta*slope
        diff=adjusted-market
        raw_alpha=float(((y-market)@diff)/(diff@diff)) if diff@diff>0 else 0.
        coeffs[outcome]={'bias':bias,'slope_coefficient':beta,'raw_market_weight':raw_alpha,
                         'used_market_weight':float(np.clip(raw_alpha,0,1))}
    coeffs['historical_games']=len(rows)
    coeffs['last_training_season']=max(int(r['season']) for r in rows)
    return coeffs


def weighted_outcome_distribution(records,center,field,bw):
    """Empirical integer-outcome PMF. Market-conditioned local kernel *on actual scores* retains key-number spikes.

    A shrinkage contribution from a global unconditional distribution prevents zero support
    at extreme market lines, and ties get an explicit low-frequency prior.
    """
    market_col='spread_line' if field=='margin' else 'total_line'
    ycol='actual_'+field
    data=[r for r in records if r[ycol] is not None and r[market_col] is not None]
    if len(data)<250:raise ValueError('Insufficient calibration data')
    market=np.array([r[market_col] for r in data],float)
    y=np.array([r[ycol] for r in data],float)
    # Both totals and margins are integers in completed NFL games.
    if not np.all(np.abs(y-np.rint(y))<1e-8):raise ValueError('Non-integer final game score')
    y=np.rint(y).astype(int)
    w=np.exp(-.5*((market-center)/bw)**2)
    effective_n=float((w.sum()**2)/(w@w))
    # Unconditional observation prior at most 3% of the mass in a typical local sample.
    sw=w.sum()
    w+=20.0/len(data)
    count=defaultdict(float)
    for k,wt in zip(y,w):count[int(k)]+=float(wt)
    norm=sum(count.values())
    pmf={k:v/norm for k,v in count.items()}
    if field=='margin':
        # NFL final-game draws are rare; smooth only the zero-margin bucket.
        # ~0.38% empirical prior from all 2018-25 games in earlier project audit.
        tie_prior=0.0038
        z=pmf.get(0,0.0)
        tie=(z*norm+40*tie_prior)/(norm+40)
        other=1-z
        if other<=0: raise ValueError('Degenerate margin distribution')
        rescale=(1-tie)/other
        pmf={k:(tie if k==0 else v*rescale) for k,v in pmf.items()}
        if 0 not in pmf:pmf[0]=tie
    # CRITICAL: kernel-smoothed direct outcomes regress strong favorites toward
    # average games, creating spurious underdog EV. Exponentially tilt the *discrete*
    # historical PMF until its expected final margin/total equals the fitted center.
    # This preserves the real football score lattice (including 3/7/10 and ties).
    keys=np.array(sorted(pmf),float)
    base=np.array([pmf[int(k)] for k in keys],float)
    base/=base.sum()
    target=float(np.clip(center, keys.min()+1e-8, keys.max()-1e-8))
    def tilted(lam):
        logs=np.log(np.maximum(base,1e-300))+lam*keys
        probs=np.exp(logs-logs.max());probs/=probs.sum()
        return probs,float(np.dot(keys,probs))
    left,right=-2.,2.
    for i in range(65):
        mid=(left+right)/2
        _,v=tilted(mid)
        if v<target:left=mid
        else:right=mid
    probabilities,adjusted_mean=tilted((left+right)/2)
    if abs(adjusted_mean-target)>1e-6:raise AssertionError('Conditional distribution mean did not recenter')
    pmf={int(k):float(p) for k,p in zip(keys,probabilities)}
    return pmf,effective_n


def american_implied_probability(odds):
    b=profit_per_unit(float(odds))
    return 1./(1.+b)


def moneyline_novig_home(away_odds,home_odds):
    a=american_implied_probability(away_odds)
    h=american_implied_probability(home_odds)
    if h+a<=0:raise ValueError('No usable moneyline market')
    return h/(h+a)


def anchor_margin_to_market_moneyline(pmf, target_mean, home_novig_decisive):
    """Constrain a discrete margin distribution to (a) fitted expected margin and
    (b) bookmaker's no-vig decisive-game home probability. Retains key-number support
    and explicit empirical tie mass. This avoids invented ML underdog EV.
    Neither constraint requires an nfelo forecast.
    """
    tie=pmf.get(0,0.)
    pos={k:v for k,v in pmf.items() if k>0}
    neg={k:v for k,v in pmf.items() if k<0}
    if not pos or not neg or not 0<home_novig_decisive<1:raise ValueError('Moneyline constraints missing')
    def allocate(lam):
        def shifted(group, mass):
            ks=np.array(sorted(group),float)
            w=np.array([group[int(k)] for k in ks],float)
            logw=np.log(np.maximum(w,1e-300))+lam*ks
            probs=np.exp(logw-logw.max());probs*=mass/probs.sum()
            return dict(zip(ks.astype(int),probs))
        p=shifted(pos, (1-tie)*home_novig_decisive)
        p.update(shifted(neg, (1-tie)*(1-home_novig_decisive)))
        p[0]=tie
        mean=sum(k*v for k,v in p.items())
        return p,mean
    low,high=-2.,2.
    lmean=allocate(low)[1];hmean=allocate(high)[1]
    if not lmean<=target_mean<=hmean:
        raise ValueError(f'Infeasible joint spread/moneyline target: {target_mean} not [{lmean},{hmean}]')
    for _ in range(65):
        mid=(low+high)/2
        _,val=allocate(mid)
        if val<target_mean:low=mid
        else:high=mid
    output,mean=allocate((low+high)/2.)
    if abs(mean-target_mean)>1e-6:raise AssertionError('ML constraint violated market mean')
    assert abs(sum(output.values())-1.)<1e-9
    assert abs(sum(v for k,v in output.items() if k>0)/(1-tie)-home_novig_decisive)<1e-9
    return output


def add_historical_moneylines(records, historical_games_path):
    ml={r['game_id']:(fl(r.get('away_moneyline')),fl(r.get('home_moneyline')))
        for r in load_csv(historical_games_path) if r.get('game_type')=='REG'}
    for r in records:
        away,home=ml.get(r['game_id'],(None,None))
        r['archived_away_ml']=away;r['archived_home_ml']=home
    return records

def probs_for_contract(pmf,market,side,line):
    if market=='Moneyline':
        win=sum(v for k,v in pmf.items() if (k>0 if side=='Home' else k<0))
        push=pmf.get(0,0.)
    elif market=='Spread':
        if line is None:raise ValueError('Spread missing handicap')
        # Positive final margin means home won. Away handicap is applied oppositely.
        win=sum(v for k,v in pmf.items() if (k+line>0 if side=='Home' else -k+line>0))
        push=sum(v for k,v in pmf.items() if abs((k+line if side=='Home' else -k+line))<1e-8)
    elif market=='Total':
        if line is None:raise ValueError('Total missing points line')
        win=sum(v for k,v in pmf.items() if (k>line if side=='Over' else k<line))
        push=pmf.get(round(line),0.) if abs(line-round(line))<1e-8 else 0.
    else:raise ValueError('Unsupported market '+str(market))
    win=max(0.,min(1.,win));push=max(0.,min(1.,push));loss=1-win-push
    if min(win,push,loss)<-1e-8:raise ValueError('Invalid probability decomposition')
    return win,push,max(0.,loss)


def ev_kelly(p_win,p_push,p_loss,american_odds):
    b=profit_per_unit(american_odds)
    ev=p_win*b-p_loss
    # Kelly fraction of bankroll wagered for three-way win/push/loss where push refunds stake.
    kelly=max(0.,min(1., ev/(b*(1-p_push)))) if p_push<1. else None
    return float(ev),float(kelly) if kelly is not None else None


def market_forecast_for_game(rows):
    spreads=[r for r in rows if r['market']=='Spread']
    totals=[r for r in rows if r['market']=='Total']
    home=[r for r in spreads if r['side']=='Home']
    away=[r for r in spreads if r['side']=='Away']
    over=[r for r in totals if r['side']=='Over'];under=[r for r in totals if r['side']=='Under']
    if len(home)!=1 or len(away)!=1 or len(over)!=1 or len(under)!=1:
        raise ValueError('Game must include both sides of spread, total, and moneyline')
    hm=-fl(home[0]['line']);am=fl(away[0]['line'])
    ot=fl(over[0]['line']);ut=fl(under[0]['line'])
    if hm is None or am is None or abs(hm-am)>1e-8 or ot is None or ut is None or abs(ot-ut)>1e-8:
        raise ValueError('Opposite contracts lack consistent sportsbook handicaps')
    awayml=[r for r in rows if r['market']=='Moneyline' and r['side']=='Away']
    homeml=[r for r in rows if r['market']=='Moneyline' and r['side']=='Home']
    if len(awayml)!=1 or len(homeml)!=1:raise ValueError('Need both current moneyline prices')
    # Freeze probability basis to the *prior* saved quote when available. Otherwise
    # price changes could move both the modeled probability and EV, hiding true repricing.
    prev_away=fl(awayml[0].get('prior_odds'));prev_home=fl(homeml[0].get('prior_odds'))
    prior_both=prev_away is not None and prev_home is not None
    q=moneyline_novig_home(prev_away,prev_home) if prior_both else moneyline_novig_home(fl(awayml[0]['odds']),fl(homeml[0]['odds']))
    reference='PRIOR_CAPTURE_MONEYLINE_NO_VIG' if prior_both else 'CURRENT_CAPTURE_MONEYLINE_NO_VIG_FALLBACK'
    return hm,ot,q,reference


def score_all_contracts(contracts, current, training_records, optional_nfelo_rows=None, bandwidth_margin=8., bandwidth_total=10.):
    """Records for ALL 72 source contracts x champion & slope & market baseline; nfelo never gates internal scoring."""
    assert contracts, 'Missing source board'
    index={r['game_id']:r for r in current}
    grouped=defaultdict(list)
    for r in contracts:
        if not r.get('game_key') or r['game_key'] not in index:raise ValueError('Missing/rejected game forecast: '+str(r.get('game_key')))
        if fl(r.get('odds')) is None:raise ValueError('Missing sportsbook odds')
        grouped[r['game_key']].append(r)
    fits={'champion':fit_weights(training_records,'champion'), 'slope':fit_weights(training_records,'slope')}
    output=[]
    for key,game_contracts in grouped.items():
        forecast=index[key]
        mkt_m,mkt_t,qhome,ml_ref=market_forecast_for_game(game_contracts)
        if len(game_contracts)!=6:raise ValueError('Expected 6 two-sided contracts per game')
        for model,kind in [(CHAMP,'champion'),(SLOPE,'slope'),(MARKET,'market')]:
            fit=fits.get(kind, None)
            centers={}
            for typ,mkt,mu,slope in [('margin',mkt_m,forecast['mu_margin'],forecast['slope']),
                                      ('total',mkt_t,forecast['mu_total'],forecast['slope_total'])]:
                if kind=='market':alpha=0.; independent=mu
                else:
                    f=fit[typ]
                    independent=mu+f['bias']+f['slope_coefficient']*slope
                    alpha=f['used_market_weight']
                centers[typ]={'center':float(mkt+alpha*(independent-mkt)), 'independent':float(independent), 'alpha':alpha}
            pm,neff_m=weighted_outcome_distribution(training_records,centers['margin']['center'],'margin',bandwidth_margin)
            pm=anchor_margin_to_market_moneyline(pm,centers['margin']['center'],qhome)
            pt,neff_t=weighted_outcome_distribution(training_records,centers['total']['center'],'total',bandwidth_total)
            for c in game_contracts:
                odds=fl(c['odds']);line=fl(c['line']);mar=c['market'];side=c['side']
                pw,pp,pl=probs_for_contract(pt if mar=='Total' else pm,mar,side,line)
                ev,k=ev_kelly(pw,pp,pl,odds)
                old=fl(c.get('prior_line'));new=fl(c.get('line'));oldprice=fl(c.get('prior_odds'))
                change=('NEW_HANDICAP' if mar!='Moneyline' and old is not None and abs(old-new)>1e-8 else
                        'NEW_PRICE' if oldprice is not None and odds!=oldprice else 'UNCHANGED')
                original=c.get('original_tier') or 'Unclassified'
                qualifying=original in ('A','A+','B','B+','C')
                output.append({
                    'day':c['day'],'kickoff_ct':c['tip_ct'],'game_key':key,'event_id':c['event_id'],
                    'matchup':c['matchup'],'bet':c['bet'],'market':mar,'side':side,
                    'handicap':line,'american_odds':int(odds),'model_version':model,
                    'original_champion_version':c['model_version'], 'original_tier':original,
                    'historical_tier_qualifies':qualifying,
                    'bet_authorized':False,'bet_status':'RESEARCH_ONLY_NO_AUTHORIZATION',
                    'p_win':pw,'p_push':pp,'p_loss':pl,'ev':ev,'full_kelly':k,
                    'adjusted_kelly':None,'adjusted_kelly_status':'UNAVAILABLE_NO_EXPOSURE_MODEL',
                    'market_expected_home_margin':mkt_m,'market_expected_total':mkt_t,
                    'market_novig_home_decisive_win_probability':qhome,
                    'moneyline_probability_reference':ml_ref,
                    'independent_forecast_home_margin':float(forecast['mu_margin']),
                    'independent_forecast_total':float(forecast['mu_total']),
                    'calibrated_expected_home_margin':centers['margin']['center'],
                    'calibrated_expected_total':centers['total']['center'],
                    'champion_signal_weight_margin':centers['margin']['alpha'],
                    'champion_signal_weight_total':centers['total']['alpha'],
                    'effective_margin_sample':neff_m,'effective_total_sample':neff_t,
                    'change_status':change,'previous_handicap':old,'previous_odds':oldprice,
                    'contract_id':f"{key}|{mar}|{side}|{new}|{odds}|{c['quote_date_ct']}",
                    'quote_date_ct':c['quote_date_ct'],'quote_time_utc':c['book_quote_utc'],
                    'source_url':c['source_url'],
                    'probability_status':('ML_TIE_SETTLEMENT_UNVERIFIED' if mar=='Moneyline' else 'DISCRETE_RESEARCH_UNVALIDATED'),
                    'probability_basis':'Empirical market-conditioned integer outcome distribution; 2018-2025 pregame-season results; original SRS contribution clamped by historical fit',
                 })
    # Independent tier-and-coverage invariant. Ignore optionally provided nfelo data by design.
    for model in (CHAMP,SLOPE,MARKET):
        z=[r for r in output if r['model_version']==model]
        if len(z)!=len(contracts) or any(r['p_win'] is None or r['ev'] is None or r['full_kelly'] is None for r in z):
            raise AssertionError('Incomplete full-market scoring for '+model)
    return output,fits


def walk_forward(games, historical_games_path, start_test=2023,end_test=2025,bw_m=8.,bw_t=10.):
    raw=historical_projection_rows(games,end_test)
    add_historical_moneylines(raw, historical_games_path)
    result=[]
    for year in range(start_test,end_test+1):
        training=[r for r in raw if r['season']<year]
        testing=[r for r in raw if r['season']==year]
        fits={kind:fit_weights(training,kind) for kind in ('champion','slope')}
        for model,kind in [(CHAMP,'champion'),(SLOPE,'slope'),(MARKET,'market')]:
            for r in testing:
                projections_for={}
                for target,market_col,mu_col,slope_col in [('margin','spread_line','mu_margin','slope'),('total','total_line','mu_total','slope_total')]:
                    alpha=fits[kind][target]['used_market_weight'] if kind!='market' else 0
                    independent=(r[mu_col]+fits[kind][target]['bias']+fits[kind][target]['slope_coefficient']*r[slope_col]) if kind!='market' else r[mu_col]
                    projections_for[target]=r[market_col]+alpha*(independent-r[market_col])
                pm,_=weighted_outcome_distribution(training,projections_for['margin'],'margin',bw_m)
                if r.get('archived_away_ml') is not None and r.get('archived_home_ml') is not None:
                    q=moneyline_novig_home(r['archived_away_ml'],r['archived_home_ml'])
                    pm=anchor_margin_to_market_moneyline(pm,projections_for['margin'],q)
                pt,_=weighted_outcome_distribution(training,projections_for['total'],'total',bw_t)
                # Compare on home winner & over the archived point spread/total; push is a separate 3rd class.
                mline=-r['spread_line'];tline=r['total_line'];am=int(r['actual_margin']);at=int(r['actual_total'])
                sp=probs_for_contract(pm,'Spread','Home',mline);tp=probs_for_contract(pt,'Total','Over',tline)
                sp_y=(1 if am+r['spread_line']>0 else 0, 1 if am+r['spread_line']==0 else 0)
                tp_y=(1 if at>tline else 0,1 if at==tline else 0)
                brier3=lambda probs,y: (probs[0]-y[0])**2+(probs[1]-y[1])**2+(probs[2]-(1-y[0]-y[1]))**2
                result.append({'season':year,'model':model,'game_key':r['game_id'],
                    'margin_ae':abs(projections_for['margin']-r['actual_margin']),
                    'total_ae':abs(projections_for['total']-r['actual_total']),
                    'spread_brier3':brier3(sp,sp_y),'total_brier3':brier3(tp,tp_y),
                    'spread_pwin':sp[0],'spread_ppush':sp[1],'spread_win':sp_y[0],'spread_push':sp_y[1],
                    'total_pwin':tp[0],'total_ppush':tp[1],'total_win':tp_y[0],'total_push':tp_y[1],
                    'alpha_margin':fits[kind]['margin']['used_market_weight'] if kind!='market' else 0,
                    'alpha_total':fits[kind]['total']['used_market_weight'] if kind!='market' else 0,
                    'training_through':year-1})
    return result


def summarize_backtest(rows):
    by=defaultdict(list)
    for r in rows:by[(r['season'],r['model'])].append(r)
    out=[]
    for (yr,model),z in sorted(by.items()):
        out.append({'season':yr,'model':model,'games':len(z),'margin_mae':float(np.mean([x['margin_ae'] for x in z])),
            'total_mae':float(np.mean([x['total_ae'] for x in z])),
            'spread_brier3':float(np.mean([x['spread_brier3'] for x in z])),
            'total_brier3':float(np.mean([x['total_brier3'] for x in z])),
            'alpha_margin':z[0]['alpha_margin'],'alpha_total':z[0]['alpha_total']})
    return out


def write_csv(path,rows):
    if not rows:raise ValueError('no export rows')
    p=Path(path);p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    return p


def run(quote_path=None,games_path=None,outdir=None,do_backtest=True,optional_nfelo=None,season=2026,week=11):
    quote_path=Path(quote_path) if quote_path else ROOT/'NFL_WEEK11_ALL_MARKETS_20261122_MORNING_CT.csv'
    games_path=Path(games_path) if games_path else REPAIR/'source'/'games_snapshot.csv'
    outdir=Path(outdir) if outdir else ROOT/'outputs'
    games=load_games(games_path)
    hist=historical_projection_rows(games,season-1)
    add_historical_moneylines(hist, games_path)
    preceding=[g for g in games if g['season']==season and g['week']==week-1]
    if not preceding or any(g['a_score'] is None or g['h_score'] is None for g in preceding):
        raise ValueError('Prior week results incomplete: refuse unsupported pregame feature reconstruction')
    current=[r for r in projections(games,[season]) if r['week']==week]
    contract_rows=[r for r in load_csv(quote_path) if r['model']=='CHAMPION']
    if not contract_rows or len(contract_rows)%6!=0:
        raise AssertionError(f'Incomplete six-contract quote board: {len(contract_rows)}')
    for c in contract_rows:
        if c['game_key'].split('_')[0:2] != [str(season),f'{week:02d}']:
            raise ValueError('Quote game_key does not match requested season/week')
    scored,fits=score_all_contracts(contract_rows,current,hist,optional_nfelo_rows=optional_nfelo)
    p1=write_csv(outdir/'NFL_FULL_MARKET_ALL_MODELS_V2_20261122.csv',scored)
    p2=write_csv(outdir/'NFL_FULL_MARKET_CHAMPION_V2_20261122.csv',[r for r in scored if r['model_version']==CHAMP])
    p3=write_csv(outdir/'NFL_FULL_MARKET_SLOPE_V2_20261122.csv',[r for r in scored if r['model_version']==SLOPE])
    backtest=walk_forward(games,games_path,end_test=min(season-1,2025)) if do_backtest else []
    summary=summarize_backtest(backtest) if backtest else []
    if backtest:
        write_csv(outdir/'NFL_FULL_MARKET_WALK_FORWARD_DETAIL_V2.csv',backtest)
        write_csv(outdir/'NFL_FULL_MARKET_WALK_FORWARD_SUMMARY_V2.csv',summary)
    audit={
      'inputs':{'quotes':str(quote_path),'historical_games':str(games_path), 'snapshot':'2026-11-22 morning; not live'},
      'model_note':'Tier-agnostic market-anchored RESEARCH; champion source forecasts remain frozen; no wagering permission',
      'fit':fits,'score_count':len(scored),'source_contracts':len(contract_rows),
      'scored_by_model':{model:sum(r['model_version']==model for r in scored) for model in (CHAMP,SLOPE,MARKET)},
      'score_error_count':sum(r['p_win'] is None or r['ev'] is None or r['full_kelly'] is None for r in scored),
      'pass_or_lean_scored':sum(r['model_version']==CHAMP and r['original_tier'] in ('Pass','Lean','Not scored','Unclassified') and r['ev'] is not None for r in scored),
      'positive_ev':{model:sum(r['model_version']==model and r['ev']>0 for r in scored) for model in (CHAMP,SLOPE,MARKET)},
      'historical_validation':summary,'reliability_limitations':['Archived market prices may be closing odds; not verified quote-as-of',
       '2025 previously inspected during debugging; results are diagnostic, not final blind holdout',
       'Ties treated as refundable pending sportsbook settlement-rule verification',
       'Statistical uncertainty from sparse local data; no EV or Kelly production authorization',
       'Positive EV does not imply a qualifying bet; price may be stale']}
    outdir.mkdir(exist_ok=True,parents=True)
    (outdir/'NFL_FULL_MARKET_VALIDATION_V2.json').write_text(json.dumps(audit,indent=2))
    return scored,audit

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--quotes',type=Path)
    p.add_argument('--games',type=Path)
    p.add_argument('--outdir',type=Path)
    p.add_argument('--skip-backtest',action='store_true')
    p.add_argument('--season',type=int,default=2026)
    p.add_argument('--week',type=int,default=11)
    a=p.parse_args();rows,info=run(a.quotes,a.games,a.outdir,not a.skip_backtest,season=a.season,week=a.week)
    print(json.dumps({'rows':len(rows),'per_model':info['scored_by_model'],'alphas':info['fit'],
      'positive_ev':info['positive_ev'],'validation':info['historical_validation']},indent=2)[:10000])
