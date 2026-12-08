"""NFL research repricer: runs champion/slope without nfelo, new contract per line/price.

Sources: immutable 2026-11-18 frozen forecast capture, historical schedule/results
from same authoritative project ZIP, Sunday 2026-11-22 saved Bovada board.
The repaired models are NOT production-authorized. Nothing is fitted on Week 11 outcomes.
"""
from __future__ import annotations
import csv, json, math, hashlib
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path
from statistics import NormalDist
import numpy as np

ROOT=Path(__file__).resolve().parent
SOURCE=ROOT/'source'
NORM=NormalDist()
MODEL_CHAMP='NFL_CHAMPION_REPLAY_FIXED_INPUT_RESEARCH_V1'
MODEL_SLOPE='NFL_SLOPE_REPAIRED_RESEARCH_V1'


def load_csv(path):
    with open(path, newline='') as f:return list(csv.DictReader(f))

def fl(s):
    if s in ('', None, 'NA', 'nan'):return None
    try:return float(s)
    except (ValueError, TypeError):return None

def valid_result(g):
    return g['game_type']=='REG' and fl(g['away_score']) is not None and fl(g['home_score']) is not None

def load_games(path):
    rows=[]
    names={'OAK':'LV','SD':'LAC','STL':'LA'}
    for r in load_csv(path):
        if r['game_type']!='REG':continue
        rr={'game_id':r['game_id'],'season':int(r['season']),'week':int(r['week']),'gameday':r['gameday'],
          'away':names.get(r['away_team'],r['away_team']), 'home':names.get(r['home_team'],r['home_team']),
          'a_score':fl(r['away_score']),'h_score':fl(r['home_score']),'spread_line':fl(r['spread_line']),
          'total_line':fl(r['total_line'])}
        rows.append(rr)
    return rows

def ratings(games):
    """Least-squares SRS: identical basic specification to frozen core.build_ratings."""
    teams=sorted({g['away'] for g in games}|{g['home'] for g in games})
    if not teams:return {}
    ix={t:i for i,t in enumerate(teams)}
    x=np.zeros((len(games)+1,len(teams)));y=np.zeros(len(games)+1)
    off=defaultdict(list)
    for k,g in enumerate(games):
        a,h=ix[g['away']],ix[g['home']]
        x[k,a]=1;x[k,h]=-1
        y[k]=g['a_score']-g['h_score']
        off[g['away']].append(g['a_score']);off[g['home']].append(g['h_score'])
    x[-1,:]=1
    v=np.linalg.lstsq(x,y,rcond=None)[0]
    return {t:{'srs':float(v[i]),'off':float(np.mean(off[t]))} for t,i in ix.items()}

def season_snapshots(games, season, maxweek=18):
    # Selection uses only completed games with nominal week <= through; no fixed ASOF fallback.
    gs=[g for g in games if g['season']==season and g['a_score'] is not None and g['h_score'] is not None]
    result={}
    for w in range(1,maxweek+1):result[w]=ratings([g for g in gs if g['week']<=w])
    return result

def projections(games, seasons):
    outputs=[]
    for season in seasons:
        sched=[g for g in games if g['season']==season]
        snaps=season_snapshots(games,season,17)
        for g in sched:
            if g['week']<8 or g['week']>18:continue
            features=snaps.get(g['week']-1,{})
            a,h=features.get(g['away']),features.get(g['home'])
            if a is None or h is None:continue
            mu_margin=h['srs']-a['srs']+1.5
            mu_total=h['off']+a['off']
            slo_a,slo_h=snaps.get(g['week']-4,{}).get(g['away']),snaps.get(g['week']-4,{}).get(g['home'])
            if slo_a is None or slo_h is None: continue
            slope=(h['srs']-slo_h['srs'])-(a['srs']-slo_a['srs'])
            slope_total=(h['off']-slo_h['off'])+(a['off']-slo_a['off'])
            outputs.append({**g,'mu_margin':mu_margin,'mu_total':mu_total,'slope':slope,
                'slope_total':slope_total,'actual_margin':g['h_score']-g['a_score'] if g['h_score'] is not None and g['a_score'] is not None else None,
                'actual_total':g['h_score']+g['a_score'] if g['h_score'] is not None and g['a_score'] is not None else None})
    return outputs


def fit_distributions(records):
    """Calibrate from completed pre-2026 games only. Ridge slope is separate research model."""
    d=[r for r in records if r['actual_margin'] is not None]
    if len(d)<300:raise ValueError('Need adequate historical pregame residuals')
    margin_e=np.array([r['actual_margin']-r['mu_margin'] for r in d]);
    total_e=np.array([r['actual_total']-r['mu_total'] for r in d]);
    xm=np.array([r['slope'] for r in d]);xt=np.array([r['slope_total'] for r in d])
    ridge=2000.0
    bm=float(xm@ (margin_e-margin_e.mean())/(xm@xm+ridge))
    bt=float(xt@ (total_e-total_e.mean())/(xt@xt+ridge))
    res_m=margin_e-bm*xm;res_t=total_e-bt*xt
    return {'n_games':len(d), 'champion':{'margin_bias':float(margin_e.mean()),'margin_sd':float(margin_e.std(ddof=1)),
          'total_bias':float(total_e.mean()),'total_sd':float(total_e.std(ddof=1))},
          'slope':{'margin_bias':float(res_m.mean()),'margin_sd':float(res_m.std(ddof=1)),
          'total_bias':float(res_t.mean()),'total_sd':float(res_t.std(ddof=1)),'beta_margin_slope':bm,'beta_total_slope':bt}}

def prob_from_discrete_normal(mu,sd,market,side,line=None):
    """Normal margin/total approximation rounded to the NFL's integer score lattice.
    Push is an explicit one-integer probability mass, even on moved integer lines.
    NFL two-way moneyline tie assumed refund; confirm sportsbook rule when placing.
    """
    if not np.isfinite(mu) or not np.isfinite(sd) or sd<=0:return None
    def cdf(v):return NORM.cdf((v-mu)/sd)
    if market=='Moneyline':
        p0=max(0.,cdf(.5)-cdf(-.5))
        pw=1-cdf(.5) if side=='Home' else cdf(-.5)
        return pw,p0
    if market=='Spread':
        if line is None:return None
        # Score is home_minus_away, home bet wins iff score > -home_handicap.
        threshold= (-line if side=='Home' else line)
        on_integer=abs(threshold-round(threshold))<1e-8
        pp=max(0.,cdf(threshold+.5)-cdf(threshold-.5)) if on_integer else 0.0
        if side=='Home':
            pw=1-cdf(threshold+.5) if on_integer else 1-cdf(threshold)
        else:
            pw=cdf(threshold-.5) if on_integer else cdf(threshold)
        return pw,pp
    if market=='Total':
        threshold=line
        if threshold is None:return None
        isinteger=abs(threshold-round(threshold))<1e-8
        pp=max(0.,cdf(threshold+.5)-cdf(threshold-.5)) if isinteger else 0.0
        if side=='Over':pw=1-cdf(threshold+.5) if isinteger else 1-cdf(threshold)
        else:pw=cdf(threshold-.5) if isinteger else cdf(threshold)
        return pw,pp
    raise ValueError('Unknown market')

def profit_per_unit(odds):
    if odds is None or -100<odds<100:raise ValueError('Invalid American odds')
    return odds/100. if odds>0 else 100./abs(odds)

def calc_ev_kelly(p_win,p_push,odds):
    p_loss=max(0.,1-p_win-p_push)
    b=profit_per_unit(odds)
    ev=p_win*b-p_loss
    return ev,max(0.,ev/(b*(1-p_push))) if p_push<1 else None

def original_champion_tier(matchup,market,side,line,mu_m,mu_t,odds,other_odds, week=11):
    """Rev1 tier-selection formula; only selected side may retain tier. Not production authorization."""
    if market=='Spread':
        # Current sportsbook home projected margin = -home handicap, i.e. away spread.
        md=mu_m-(line if side=='Away' else -line)
        chosen='Home' if md>0 else 'Away'
        tier='A' if 5<=abs(md)<7 else 'Lean' if abs(md)>=4 else 'Pass'
        return tier if side==chosen else 'Pass'
    if market=='Total':
        edge=line-mu_t
        tier=('A' if week<=7 else 'B+') if 4<=edge<12 else 'Lean' if abs(edge)>=4 else 'Pass'
        selected='Under' if edge>=0 else 'Over'
        return tier if side==selected else 'Pass'
    if market=='Moneyline':
        # Reverse original contrarian underdog selection: large disagreement and medium odds.
        if odds<=0:return 'Pass'
        # home margin from market no-vig odds: use sign & slope on favourite market spread elsewhere
        return 'Unclassified'  # don't invent the original rule here without independent market projection
    return 'Pass'

def evaluate_2025(records, fit,model='champion'):
    d=[r for r in records if r['season']==2025 and r['actual_margin'] is not None]
    params=fit[model]; corrected_m=lambda r:r['mu_margin']+params['margin_bias'] + (params.get('beta_margin_slope',0)*r['slope'])
    corrected_t=lambda r:r['mu_total']+params['total_bias'] +(params.get('beta_total_slope',0)*r['slope_total'])
    briers=[]; totalerrs=[];errs=[]
    for r in d:
        mm=corrected_m(r); tt=corrected_t(r)
        errs.append(abs(mm-r['actual_margin']));totalerrs.append(abs(tt-r['actual_total']))
        p,_=prob_from_discrete_normal(mm,params['margin_sd'],'Moneyline','Home')
        p0=prob_from_discrete_normal(mm,params['margin_sd'],'Moneyline','Home')[1]
        # conditional decisive-game Brier for consistent two-outcome metric
        if r['actual_margin']!=0:
            p_dec=p/(1-p0);briers.append((p_dec-(1 if r['actual_margin']>0 else 0))**2)
    return {'games':len(d),'margin_mae':float(np.mean(errs)), 'total_mae':float(np.mean(totalerrs)),
      'decisive_home_win_brier':float(np.mean(briers))}

def score_sheet(contracts,forecasts, params, nfelo_rows=None):
    """Independently score champion and slope for every valid quote, regardless of nfelo availability.
    Moneyline/spread/total model rows all generated. One record per contract × model × quote.
    """
    fidx={r['game_id']:r for r in forecasts}
    nfelo_idx={(r['game_key'],r['market'],r['side']):r for r in (nfelo_rows or [])}
    rows=[]
    for src in contracts:
        f=fidx.get(src['game_key'])
        if f is None:
            continue
        odds=fl(src['odds']);line=fl(src['line'])
        if odds is None:continue
        for model,pk in [(MODEL_CHAMP,'champion'),(MODEL_SLOPE,'slope')]:
            pp=params[pk]
            margin=f['mu_margin']+pp['margin_bias']+pp.get('beta_margin_slope',0)*f['slope']
            total=f['mu_total']+pp['total_bias']+pp.get('beta_total_slope',0)*f['slope_total']
            scores=prob_from_discrete_normal(margin if src['market']!='Total' else total,
                pp['margin_sd'] if src['market']!='Total' else pp['total_sd'],src['market'],src['side'],line)
            if scores is None: continue
            pw,push=scores
            ev,kelly=calc_ev_kelly(pw,push,odds)
            prev_line=fl(src['prior_line']);prev_odds=fl(src['prior_odds'])
            was_moved=(src['market']!='Moneyline' and prev_line is not None and prev_line!=line)
            price_change= prev_odds is not None and prev_odds!=odds
            change='NEW_CONTRACT_LINE' if was_moved else 'NEW_CONTRACT_PRICE' if price_change else 'UNCHANGED_CONTRACT'
            tier=original_champion_tier(f['game_id'],src['market'],src['side'],line,margin,total,odds,None)
            rows.append({
               'day':src['day'],'kickoff_ct':src['tip_ct'],'game_key':src['game_key'],'event_id':src['event_id'],
               'matchup':src['matchup'],'bet':src['bet'],'market':src['market'],'side':src['side'],
               'line':line,'odds_american':int(odds),'model':model,'model_role':'RESEARCH_INPUT_REPAIR',
               'historical_original_tier':src['original_tier'] if pk=='champion' else 'Original slope unscored',
               'recomputed_research_tier':tier,'model_home_margin':margin,'model_total':total,
               'p_win':pw,'p_push':push,'p_loss':1-pw-push,'ev':ev,'full_kelly':kelly,
               'adjusted_kelly':None,'status':'RESEARCH_ONLY_NOT_AUTHORIZED',
               'change_status':change,'prior_line':prev_line,'prior_odds':prev_odds,
               'original_model_version':src['model_version'],'forecast_basis':'Recomputed pregame thru 2026 Week 10',
               'probability_basis':f"Empirical historical residual moments {params['n_games']} games; discrete-normal approximation",
               'source_url':src['source_url'],'quote_date_ct':src['quote_date_ct'],
               'contract_id':f"{src['game_key']}|{src['market']}|{src['side']}|{line}|{odds}|{src['quote_date_ct']}",
               'valid_ev_for_bets':False,
            })
        # nfelo optional, not required for champion or repaired slope. Keep its original available rows as baseline only.
        nf=nfelo_idx.get((src['game_key'],src['market'],src['side']))
        if nf is not None:
            # Caller passes a row from the frozen baseline only. Do not shift probability to new spread.
            if src['market']!='Spread' and src['market']!='Moneyline':continue
            if src['market']=='Spread' and fl(nf.get('line'))!=line:continue
            pw=fl(nf.get('p_win'));push=fl(nf.get('p_push'))
            if pw is None:continue
            if push is None:push=0.0
            ev,k=calc_ev_kelly(pw,push,odds)
            rows.append({'day':src['day'],'kickoff_ct':src['tip_ct'],'game_key':src['game_key'],'event_id':src['event_id'],
               'matchup':src['matchup'],'bet':src['bet'],'market':src['market'],'side':src['side'],
               'line':line,'odds_american':int(odds),'model':'nfelo baseline','model_role':'EXTERNAL_BENCHMARK',
               'historical_original_tier':'Untiered','recomputed_research_tier':'Untiered',
               'model_home_margin':None,'model_total':None,'p_win':pw,'p_push':push,'p_loss':1-pw-push,
               'ev':ev,'full_kelly':k,'adjusted_kelly':None,'status':'RESEARCH_EXTERNAL_BENCHMARK',
               'change_status':'BASELINE_EXACT_CONTRACT' if src['market']=='Spread' else 'BASELINE_ML_DIAGNOSTIC',
               'prior_line':fl(src['prior_line']),'prior_odds':fl(src['prior_odds']),
               'original_model_version':'NFELO_EXTERNAL_BASELINE_V1', 'forecast_basis':'nfelo frozen pregame',
               'probability_basis':'Published baseline; ML tie treatment unspecified','source_url':src['source_url'],
               'quote_date_ct':src['quote_date_ct'], 'contract_id':f"{src['game_key']}|{src['market']}|{src['side']}|{line}|{odds}|{src['quote_date_ct']}",
               'valid_ev_for_bets':False})
    return rows


def prepare_sunday():
    games=load_games(SOURCE/'games_snapshot.csv')
    allhist=projections(games, list(range(2018,2026)))
    train=[r for r in allhist if r['season']<=2024 and r['actual_margin'] is not None]
    test=[r for r in allhist if r['season']==2025]
    valfit=fit_distributions(train)
    val={k:evaluate_2025(test,valfit,k) for k in ('champion','slope')}
    full=fit_distributions([r for r in allhist if r['actual_margin'] is not None])
    current=projections(games,[2026])
    wk11=[r for r in current if r['week']==11]
    # All 13 pregame forecasts must be present; keep settled IND out of Sunday quote board.
    assert len(wk11)==13,(len(wk11),[r['game_id'] for r in wk11])
    contracts=[r for r in load_csv(ROOT.parent/'NFL_WEEK11_ALL_MARKETS_20261122_MORNING_CT.csv') if r['model']=='CHAMPION']
    assert len(contracts)==72,len(contracts)
    output=score_sheet(contracts,wk11,full)
    assert len(output)==len(contracts)*2, (len(output),len(contracts))
    return output,{'training':{'season_start':2018,'season_end':2025,**full},
       'validation':{'fit_seasons':'2018-2024','heldout_season':2025,'metrics':val},
       'holdout':{'2026_week11_frozen_originals':'preserved unchanged','nfelo_required':False,
       'new_spread_quote_action':'independent new contract evaluated at own handicap',
       'correlation_note':'independent quote valuation does not imply independent game outcomes'},
       '2026_wk11_forecast_count':len(wk11)}


def write_outputs(rows,metadata):
    ROOT.mkdir(parents=True,exist_ok=True)
    p=ROOT/'NFL_WEEK11_REPAIRED_INDEPENDENT_MODEL_SCORES_20261122.csv'
    keys=list(rows[0]);
    with p.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=keys);w.writeheader();w.writerows(rows)
    ps=ROOT/'NFL_REPAIR_VALIDATION_20261122.json'
    ps.write_text(json.dumps(metadata,indent=2))
    return p,ps

if __name__=='__main__':
    result,summary=prepare_sunday();p,j=write_outputs(result,summary)
    print('OUTPUT',p,'n',len(result));print(json.dumps(summary,indent=2)[:3000])
    for r in result:
        if r['ev']>0.05:print(r['day'],r['bet'],r['model'],round(r['ev']*100,2),'tier',r['recomputed_research_tier'])
