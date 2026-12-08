"""NFL Phase B champion-vs-slope signal experiment; RESEARCH ONLY.

Uses fully reconstructed, prior-week SRS/slope features and historical archived NFL
market lines. Trains chronological ridge residual corrections for each target,
with a no-feature market-bias baseline, and tests the resulting forecasts on
future seasons. Reprices saved Week 11 contracts for two diagnostic branches.

Never alters original frozen models, prices, tiers or betting authorization.
Historical archived odds may be closing lines, not verified point-in-time quotes.
"""
from __future__ import annotations
import csv, hashlib, json, math, sys
from collections import defaultdict
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
CORE = HERE.parent/'nfl_full_market_build'
sys.path.insert(0,str(CORE))
from nfl_full_market_v2 import (load_games,load_csv,fl,projections,REPAIR,
    historical_projection_rows,market_forecast_for_game,
    weighted_outcome_distribution,anchor_margin_to_market_moneyline,
    probs_for_contract,ev_kelly,write_csv,CHAMP,SLOPE,MARKET)

RIDGE = 50.0  # fixed *in advance*, not optimized on 2023-25 outcomes
TARGETS = {
    'margin': ('spread_line','mu_margin','slope','actual_margin'),
    'total': ('total_line','mu_total','slope_total','actual_total'),
}
VARIANTS = ('market_only','market_bias_only','champion_residual','slope_residual')
AUDIT_CHAMP='NFL_CHAMPION_RESIDUAL_PHASE_B_DIAGNOSTIC'
AUDIT_SLOPE='NFL_SLOPE_RESIDUAL_PHASE_B_DIAGNOSTIC'


def design(rows, target, variant):
    market,mu,slope,_=TARGETS[target]
    if variant == 'market_bias_only':
        return np.empty((len(rows),0))
    dif=np.array([r[mu]-r[market] for r in rows],float)
    if variant=='champion_residual': return dif[:,None]
    if variant=='slope_residual':
        return np.column_stack([dif,np.array([r[slope] for r in rows],float)])
    if variant=='market_only': return np.empty((len(rows),0))
    raise ValueError('bad variant')


def fit(train, target, variant, ridge=RIDGE):
    if not train:raise ValueError('empty training cohort')
    market,mu,slope,actual=TARGETS[target]
    if any(r.get(actual) is None or r.get(market) is None for r in train):
        raise ValueError('training outcomes/lines missing')
    base=np.array([r[market] for r in train],float)
    outcome=np.array([r[actual] for r in train],float)
    y=outcome-base
    X=design(train,target,variant)
    if variant=='market_only':return {'variant':variant,'intercept':0.,'weights':[],'means':[],'stds':[], 'trained_n':len(train)}
    intercept=float(y.mean())
    if not X.shape[1]:return {'variant':variant,'intercept':intercept,'weights':[],'means':[],'stds':[],'trained_n':len(train)}
    means=X.mean(0);sd=X.std(0);sd[sd<1e-9]=1
    Z=(X-means)/sd
    weights=np.linalg.solve(Z.T@Z+ridge*np.eye(X.shape[1]),Z.T@(y-intercept))
    return {'variant':variant,'intercept':intercept,'weights':weights.tolist(),
        'means':means.tolist(),'stds':sd.tolist(),'trained_n':len(train)}


def forecast(rows,target,fit_obj):
    market=TARGETS[target][0]
    base=np.array([r[market] for r in rows],float)
    if fit_obj['variant']=='market_only':return base
    pred=base+fit_obj['intercept']
    if fit_obj['weights']:
        X=design(rows,target,fit_obj['variant'])
        pred=pred+((X-np.array(fit_obj['means']))/np.array(fit_obj['stds']))@np.array(fit_obj['weights'])
    return pred


def backtest(hist,start_test=2023,end_test=2025):
    details=[]; coefficients=[]
    seen=set()
    for year in range(start_test,end_test+1):
        tr=[r for r in hist if r['season']<year]
        te=[r for r in hist if r['season']==year]
        if not len(tr)>300 or not te:raise ValueError('insufficient training/test set')
        for target in TARGETS:
            outcome=TARGETS[target][3]
            actual=np.array([r[outcome] for r in te],float)
            for variant in VARIANTS:
                f=fit(tr,target,variant)
                preds=forecast(te,target,f)
                coefficients.append({'test_season':year,'target':target,'variant':variant,
                    'train_through':year-1,'n_train':len(tr),'n_test':len(te),
                    'intercept':f['intercept'],
                    'coef_model_disagreement': (float(f['weights'][0]/f['stds'][0]) if f['weights'] else None),
                    'coef_slope': (float(f['weights'][1]/f['stds'][1]) if len(f['weights'])>1 else None),
                    'feature_scaling_note':'ridge=50, in standardized feature units'})
                for i,r in enumerate(te):
                    k=(year,r['game_id'],target,variant)
                    if k in seen:raise AssertionError('duplicate prospective observation')
                    seen.add(k)
                    e=float(preds[i]-actual[i])
                    details.append({'season':year,'week':r['week'],'game_id':r['game_id'],
                        'home':r['home'],'away':r['away'],'target':target,'variant':variant,
                        'prediction':float(preds[i]),'actual':float(actual[i]),
                        'absolute_error':abs(e),'squared_error':e*e,
                        'market_projection':float(r[TARGETS[target][0]]),
                        'original_srs_projection':float(r[TARGETS[target][1]]),
                        'slope_feature':float(r[TARGETS[target][2]]),
                        'train_through':year-1})
    return details,coefficients


def score_summary(details, bootstrap_reps=2500,seed=42):
    rng=np.random.default_rng(seed)
    look=defaultdict(dict)
    for r in details:
        key=(r['season'],r['week'],r['game_id'],r['target'])
        look[key][r['variant']]=r
    if any(len(v)!=len(VARIANTS) for v in look.values()):raise ValueError('Missing variant coverage')
    blocks=defaultdict(list)
    for key,rows in look.items():
        blocks[(key[3],key[0],key[1])].append(rows)
    out=[]
    for target in TARGETS:
        for year in [2023,2024,2025,'ALL']:
            pool=[v for (season,week,game_id,t),v in look.items() if t==target and (year=='ALL' or season==year)]
            if not pool:continue
            blockset=[v for (tar,season,week),v in blocks.items() if tar==target and (year=='ALL' or season==year)]
            for variant in VARIANTS:
                mae=float(np.mean([z[variant]['absolute_error'] for z in pool]))
                rmse=float(np.sqrt(np.mean([z[variant]['squared_error'] for z in pool])))
                # Compare candidate with both raw market and bias-adjusted market.
                ref='market_only' if variant in ('market_only','market_bias_only') else ('market_bias_only' if variant=='champion_residual' else 'champion_residual')
                gain=float(np.mean([z[ref]['absolute_error']-z[variant]['absolute_error'] for z in pool]))
                if variant=='market_only':bounds=[0.,0.]
                else:
                    sums=np.array([sum(z[ref]['absolute_error']-z[variant]['absolute_error'] for z in block) for block in blockset])
                    sizes=np.array([len(block) for block in blockset])
                    indices=rng.integers(0,len(blockset),size=(bootstrap_reps,len(blockset)))
                    draws=sums[indices].sum(axis=1)/sizes[indices].sum(axis=1)
                    bounds=np.quantile(draws,[.025,.975]).tolist()
                out.append({'season':year,'target':target,'variant':variant,'games':len(pool),
                    'mae':mae,'rmse':rmse,'gain_vs':ref,'mae_gain':gain,
                    'gain_ci95_lower':float(bounds[0]),'gain_ci95_upper':float(bounds[1]),
                    'confidence_interval':'season/week block bootstrap; descriptive',
                    'authorization':'RESEARCH_ONLY'})
    return out


def current_2026_diagnostics(hist,games,source_quotes):
    raw=[r for r in projections(games,[2026]) if r['week']==11]
    src=[r for r in load_csv(source_quotes) if r['model']=='CHAMPION']
    if len(src)!=72 or len(raw)<12:raise ValueError('unexpected Week 11 quote/forecast coverage')
    idx={r['game_id']:r for r in raw}
    groups=defaultdict(list)
    for r in src:groups[r['game_key']].append(r)
    fits={target:{v:fit(hist,target,v) for v in VARIANTS} for target in TARGETS}
    output=[];forecasts=[]
    for key,group in sorted(groups.items()):
        feat=idx.get(key)
        if feat is None:raise ValueError(f'missing historical SRS feature {key}')
        m,t,qhome,ref=market_forecast_for_game(group)
        # Current quoted handicap/total must replace the archived schedule's market line.
        # Otherwise research probabilities would be anchored to a stale, differently-timed market.
        feat={**feat,'spread_line':m,'total_line':t}
        for v,name in [('champion_residual',AUDIT_CHAMP),('slope_residual',AUDIT_SLOPE)]:
            margin=float(forecast([feat],'margin',fits['margin'][v])[0]);total=float(forecast([feat],'total',fits['total'][v])[0]);
            # Must be able to derive coherent probabilities for the *current*, exact contract.
            hist_for_distribution=hist
            pm,_=weighted_outcome_distribution(hist_for_distribution,margin,'margin',8.)
            pm=anchor_margin_to_market_moneyline(pm,margin,qhome)
            pt,_=weighted_outcome_distribution(hist_for_distribution,total,'total',10.)
            forecasts.append({'game_key':key,'matchup':group[0]['matchup'],'model':name,
                'srs_home_margin':feat['mu_margin'],'srs_total':feat['mu_total'],
                'slope_margin_feature':feat['slope'],'slope_total_feature':feat['slope_total'],
                'market_home_margin':m,'market_total':t,
                'research_home_margin':margin,'research_total':total,
                'margin_disagreement':margin-m,'total_disagreement':total-t,
                'source_quote':'Nov 22 morning (saved); NOT LIVE'})
            for c in group:
                pw,pp,pl=probs_for_contract(pt if c['market']=='Total' else pm,c['market'],c['side'],fl(c['line']))
                ev,k=ev_kelly(pw,pp,pl,fl(c['odds']))
                output.append({'day':c['day'],'kickoff_ct':c['tip_ct'],'game_key':key,
                    'matchup':c['matchup'],'bet':c['bet'],'market':c['market'],'side':c['side'],
                    'line':fl(c['line']),'american_odds':int(fl(c['odds'])),'model_version':name,
                    'original_tier':c.get('original_tier'),
                    'historical_tier_qualifies':str(c.get('original_tier') in ('A','B+','A+','B','C')),
                    'p_win':pw,'p_push':pp,'p_loss':pl,'ev':ev,'full_kelly':k,
                    'research_margin_center':margin,'research_total_center':total,
                    'market_margin':m,'market_total':t,
                    'status':'DIAGNOSTIC_NOT_VALIDATED','bet_authorized':False,
                    'kelly_usable_for_staking':False,
                    'nfelo_required':False,'source_quote':c.get('source_url',''),
                    'quote_date_ct':c['quote_date_ct'],
                    'training_through':2025,
                    'model_fitting':'chronological standardized ridge residual; includes market as baseline; no 2026 results'})
    for name in [AUDIT_CHAMP,AUDIT_SLOPE]:
        x=[r for r in output if r['model_version']==name]
        if len(x)!=len(src):raise AssertionError(f'missing {name} contract scores')
        if any(not math.isclose(r['p_win']+r['p_loss']+r['p_push'],1,abs_tol=1e-8) for r in x):
            raise AssertionError('Invalid probability simplex')
        for key,g in groups.items():
            xg=[r for r in x if r['game_key']==key]
            for market in ('Spread','Total','Moneyline'):
                sides=[r for r in xg if r['market']==market]
                if len(sides)!=2:raise AssertionError('missing sides')
                if not math.isclose(sides[0]['p_win']+sides[1]['p_win']+sides[0]['p_push'],1,abs_tol=1e-8):
                    raise AssertionError('opposite-side incoherence')
    return output,forecasts,fits


def run(output_dir=None):
    output_dir=Path(output_dir or HERE)
    output_dir.mkdir(exist_ok=True,parents=True)
    games_path=CORE/'nfl_scoring_fix/source/games_snapshot.csv'
    quote_path=CORE/'NFL_WEEK11_ALL_MARKETS_20261122_MORNING_CT.csv'
    games=load_games(games_path)
    historical=historical_projection_rows(games,2025)
    if len(historical)!=1273 or any(r['season']>2025 for r in historical):
        raise AssertionError('historical validation cohort changed or leaked 2026 outcomes')
    details,coeffs=backtest(historical)
    summary=score_summary(details)
    current,projections_2026,fits=current_2026_diagnostics(historical,games,quote_path)
    write_csv(output_dir/'NFL_PHASE_B_WALK_FORWARD_GAME_DETAIL.csv',details)
    write_csv(output_dir/'NFL_PHASE_B_WALK_FORWARD_SUMMARY.csv',summary)
    write_csv(output_dir/'NFL_PHASE_B_TRAINED_COEFFICIENTS.csv',coeffs)
    write_csv(output_dir/'NFL_PHASE_B_2026_FORECAST_COMPARISON.csv',projections_2026)
    write_csv(output_dir/'NFL_PHASE_B_WEEK11_CHALLENGER_ALL_MARKETS_RESEARCH.csv',current)
    fit_summ={t:{v:{'intercept':f['intercept'], 'coeff_market_disagreement':(f['weights'][0]/f['stds'][0] if f['weights'] else None),
                          'coeff_slope':(f['weights'][1]/f['stds'][1] if len(f['weights'])>1 else None)}
                    for v,f in vals.items()} for t,vals in fits.items()}
    meta={'model_status':'research only; never production-authorized','quote_capture':'2026-11-22 morning, frozen and potentially past kickoff',
        'n_historical':len(historical),'n_test_seasons':3,'n_test_games':len({(r['season'],r['game_id']) for r in details}),
        'n_scored_each_model':72,'models':[AUDIT_CHAMP,AUDIT_SLOPE],
        'historical_source_sha256':hashlib.sha256(games_path.read_bytes()).hexdigest(),
        'quote_source_sha256':hashlib.sha256(quote_path.read_bytes()).hexdigest(),
        'coefficients_training_through_2025':fit_summ,
        'notes':['Historical bookmaker lines may be closing prices (point-in-time not confirmed).',
                 '2025 was inspected previously, so results are diagnostic not untouched holdout.',
                 'NFL moneyline tie settlement assumed refund; verify against sportsbook rule.',
                 'NFL independent slope feature currently weak; diagnostic inverse weights do not authorize wagers.',
                 'nfelo external benchmark is never used by the internal score pipeline.']}
    (output_dir/'NFL_PHASE_B_VALIDATION.json').write_text(json.dumps(meta,indent=2))
    print(json.dumps({'n_historical':len(historical),'n_test_details':len(details),
        'n_contract_scores':len(current),'n_forecast_rows':len(projections_2026),
        'coefficients':fit_summ,
        'aggregate':[r for r in summary if r['season']=='ALL']},indent=2))
    return meta

if __name__=='__main__':run()
