"""NFL Phase C: pregame rest feature ablation + paired walk-forward contract calibration.

Research only. Reuses Phase B frozen data and market-conditioned discrete scoring.
Never updates authoritative champion or sportsbook quote ledger. nflverse game
starter IDs and actual weather are deliberately NOT used as pregame covariates.
"""
from __future__ import annotations
import csv, json, hashlib, math, sys
from collections import defaultdict
from pathlib import Path
import numpy as np

HERE=Path(__file__).resolve().parent
CORE=HERE.parent/'nfl_full_market_build'
sys.path.insert(0,str(CORE))
sys.path.insert(0,str(HERE))
from nfl_full_market_v2 import load_games,load_csv,projections,historical_projection_rows,market_forecast_for_game,anchor_margin_to_market_moneyline,probs_for_contract,ev_kelly,fl,write_csv,moneyline_novig_home
from nfl_challenger_signal_audit import TARGETS, AUDIT_CHAMP, AUDIT_SLOPE
RIDGE=50.0
VARIANTS=['market_only','market_bias_only','champion_residual','slope_residual','champion_plus_rest','slope_plus_rest']
PHASEC_CHAMP='NFL_CHAMPION_REST_PHASE_C_RESEARCH'
PHASEC_SLOPE='NFL_SLOPE_REST_PHASE_C_RESEARCH'


def with_rest(records,game_source):
    raw={r['game_id']:r for r in load_csv(game_source) if r['game_type']=='REG'}
    out=[]
    for r in records:
        z=raw.get(r['game_id'])
        if z is None:raise ValueError('missing historical source game '+r['game_id'])
        hr,ar=fl(z.get('home_rest')),fl(z.get('away_rest'))
        if hr is None or ar is None or not 1<=hr<=20 or not 1<=ar<=20:
            raise ValueError('Missing or impossible known rest days for game '+r['game_id'])
        # Only rest-day values (pregame known) are allowed. Never use final-game QB IDs,
        # realized weather, score or any features derived from current game result.
        out.append({**r,'home_rest_days':hr,'away_rest_days':ar,
          'rest_diff_weeks':float(np.clip((hr-ar)/7.,-1.5,1.5)),
          'short_rest_diff':int(hr<=5)-int(ar<=5),
          'short_rest_count':int(hr<=5)+int(ar<=5),
          'rest_sum_weeks':float(np.clip((hr+ar-14)/7.,-1.5,2.))})
    return out


def design(rows,target,variant):
    market,mu,slope,_=TARGETS[target]
    if variant in ('market_only','market_bias_only'):return np.empty((len(rows),0))
    disagreement=np.array([r[mu]-r[market] for r in rows],float)
    x=[disagreement]
    if variant in ('slope_residual','slope_plus_rest'):x.append(np.array([r[slope] for r in rows],float))
    if variant in ('champion_plus_rest','slope_plus_rest'):
        if target=='margin':
            x.extend([np.array([r['rest_diff_weeks'] for r in rows],float),np.array([r['short_rest_diff'] for r in rows],float)])
        else:
            x.extend([np.array([r['short_rest_count'] for r in rows],float),np.array([r['rest_sum_weeks'] for r in rows],float)])
    if variant not in VARIANTS:raise ValueError('unknown variant '+variant)
    return np.column_stack(x)


def fit(rows,target,variant):
    if len(rows)<300:raise ValueError('Insufficient earlier-season observations')
    market,_,_,actual=TARGETS[target]
    y=np.array([r[actual]-r[market] for r in rows],float)
    if variant=='market_only':return {'variant':variant,'intercept':0.0,'weights':[],'means':[],'stds':[],'trained_n':len(rows)}
    intercept=float(y.mean())
    X=design(rows,target,variant)
    if X.shape[1]==0:return {'variant':variant,'intercept':intercept,'weights':[],'means':[],'stds':[],'trained_n':len(rows)}
    means=X.mean(0);sd=X.std(0);sd[sd<1e-9]=1.
    Z=(X-means)/sd
    w=np.linalg.solve(Z.T@Z+RIDGE*np.eye(Z.shape[1]),Z.T@(y-intercept))
    return {'variant':variant,'intercept':intercept,'weights':w.tolist(),'means':means.tolist(),'stds':sd.tolist(),'trained_n':len(rows)}


def predict(rows,target,f):
    market=TARGETS[target][0]
    out=np.array([r[market] for r in rows],float)+f['intercept']
    if f['weights']:
        X=design(rows,target,f['variant'])
        out=out+((X-np.array(f['means']))/np.array(f['stds']))@np.array(f['weights'])
    return out


class LocalEmpiricalLattice:
    """Vectorized version of the frozen V2 empirical score PMF.
    Trained only on earlier seasons. Exponential tilt preserves the modeled mean.
    We do not moneyline-anchor this object in the calibration test because doing so
    makes ML candidate forecasts have identical probabilities by construction.
    """
    def __init__(self,train,target):
        self.target=target
        market,_,_,actual=TARGETS[target]
        self.m=np.array([r[market] for r in train],float)
        y=np.rint(np.array([r[actual] for r in train],float)).astype(int)
        self.keys=np.arange(min(y.min(),-1),max(y.max(),1)+1) if target=='margin' else np.arange(y.min(),y.max()+1)
        self.idx=y-self.keys[0]
        self.bw=8. if target=='margin' else 10.
        self.n=len(y)
        self.tie_idx= -int(self.keys[0]) if target=='margin' else None
        self.global_freq=np.bincount(self.idx,minlength=len(self.keys))
    def calc(self,center):
        w=np.exp(-.5*((self.m-center)/self.bw)**2)+(20./self.n)
        counts=np.bincount(self.idx,weights=w,minlength=len(self.keys))
        base=counts/counts.sum()
        if self.target=='margin':
            idx=self.tie_idx
            z=base[idx]
            # Match Phase B/V2's rare-tie smoothing.
            tie=(z*counts.sum()+40*.0038)/(counts.sum()+40)
            base*= (1-tie)/max(1-z,1e-12)
            base[idx]=tie
        base/=base.sum()
        keys=self.keys.astype(float)
        target=float(np.clip(center,keys.min()+1e-8,keys.max()-1e-8))
        left,right=-2.,2.
        # Always 50 iterations; vectorized per iteration. Mirrors Phase B logic.
        for _ in range(50):
            mid=(left+right)*.5
            logw=np.log(np.maximum(base,1e-300))+mid*keys
            logits=np.exp(logw-np.max(logw));logits/=logits.sum()
            if np.dot(keys,logits)<target:left=mid
            else:right=mid
        mid=(left+right)*.5
        logw=np.log(np.maximum(base,1e-300))+mid*keys
        p=np.exp(logw-np.max(logw));p/=p.sum()
        if abs(float(np.dot(keys,p))-target)>1e-5:raise AssertionError('Probability mass did not align to forecast center')
        return p
    def contract(self,p,line):
        k=self.keys
        win=float(p[k>line].sum())
        push=float(p[np.isclose(k,line)].sum())
        return win,push,float(1-win-push)
    def decisive_home(self,p):
        pos=float(p[self.keys>0].sum());neg=float(p[self.keys<0].sum())
        return pos/max(1e-10,pos+neg),float(p[self.keys==0].sum())


def record_scores(rows,year,all_detail=True):
    train=[r for r in rows if r['season']<year]
    test=[r for r in rows if r['season']==year]
    if len(train)<300 or not test:raise ValueError('Invalid train/test chronology')
    detail=[];coefficients=[]
    for target in ('margin','total'):
        lattice=LocalEmpiricalLattice(train,target)
        mcol,_,_,actualcol=TARGETS[target]
        for variant in VARIANTS:
            f=fit(train,target,variant)
            preds=predict(test,target,f)
            coefficients.append({'test_season':year,'train_through':year-1,'target':target,'variant':variant,
             'n_train':len(train),'n_test':len(test),'intercept':f['intercept'],
             'standardized_weights':json.dumps(f['weights']),'feature_means':json.dumps(f['means']),
             'feature_stds':json.dumps(f['stds'])})
            for r,mu in zip(test,preds):
                actual=float(r[actualcol]);line=float(r[mcol]);p=lattice.calc(float(mu))
                win,push,loss=lattice.contract(p,line)
                label='win' if actual>line else ('push' if abs(actual-line)<1e-8 else 'loss')
                y=np.array([label=='win',label=='push',label=='loss'],dtype=float)
                pp=np.array([win,push,loss],float)
                logloss=-math.log(max(1e-12,pp[int(np.argmax(y))]))
                d_brier=float(np.sum((pp-y)**2))
                brier_dec=(win/max(1e-12,win+loss)-(1. if label=='win' else 0.))**2 if label!='push' else None
                home_dec,tie=lattice.decisive_home(p) if target=='margin' else (None,None)
                actual_home_dec=1. if actual>0 else (0. if actual<0 else None)
                ml_brier=(home_dec-actual_home_dec)**2 if (target=='margin' and actual_home_dec is not None) else None
                detail.append({'season':year,'week':r['week'],'game_id':r['game_id'],'home':r['home'],'away':r['away'],
                 'target':target,'variant':variant,'n_train':len(train),'market_line':line,'forecast_center':float(mu),
                 'actual_result':actual,'margin_total_mae':abs(float(mu)-actual),'home_rest_days':r['home_rest_days'],
                 'away_rest_days':r['away_rest_days'],'rest_diff_weeks':r['rest_diff_weeks'],
                 'win_label_at_market_side':label,'p_win_at_market_side':win,'p_push':push,'p_loss':loss,
                 'brier_multiclass':d_brier,'logloss_multiclass':logloss,'brier_decisive_only':brier_dec,
                 'home_decisive_win_probability':home_dec,'predicted_tie_probability':tie,
                 'brier_home_decisive':ml_brier,'archived_market_ml_home_no_vig':r.get('q_home_archive'),
                 'archive_quote_timestamp_verified':False,'production_authorized':False})
    return detail,coefficients


def summaries(detail,reps=1200,seed=72):
    rng=np.random.default_rng(seed)
    out=[]
    indexed=defaultdict(dict)
    for r in detail:indexed[(r['season'],r['week'],r['game_id'],r['target'])][r['variant']]=r
    if any(len(v)!=len(VARIANTS) for v in indexed.values()):raise AssertionError('Incomplete challenger ablation grid')
    refs={'market_only':'market_only','market_bias_only':'market_only','champion_residual':'market_bias_only',
      'slope_residual':'champion_residual','champion_plus_rest':'champion_residual',
      'slope_plus_rest':'slope_residual'}
    for target in ('margin','total'):
        for year in ['ALL',2023,2024,2025]:
            pool=[v for (season,week,game_id,t),v in indexed.items() if t==target and (year=='ALL' or season==year)]
            byblock=defaultdict(list)
            for (season,week,gid,t),v in indexed.items():
                if t==target and (year=='ALL' or season==year):byblock[(season,week)].append(v)
            for variant in VARIANTS:
                ref=refs[variant]
                metric_pairs=[('margin_total_mae','mae'),('brier_multiclass','brier'),('logloss_multiclass','logloss')]
                row={'season':year,'target':target,'variant':variant,'reference_variant':ref,'games':len(pool),
                    'pushes_observed':sum(v[variant]['win_label_at_market_side']=='push' for v in pool),
                    'pushes_expected':sum(v[variant]['p_push'] for v in pool),
                    'actual_push_rate':float(np.mean([v[variant]['win_label_at_market_side']=='push' for v in pool])),
                    'mean_predicted_push_prob':float(np.mean([v[variant]['p_push'] for v in pool])),
                    'decisive_brier':float(np.mean([v[variant]['brier_decisive_only'] for v in pool if v[variant]['brier_decisive_only'] is not None])),
                    'authorization':'RESEARCH_ONLY'}
                for key,name in metric_pairs:
                    vals=np.array([v[variant][key] for v in pool],float)
                    ref_vals=np.array([v[ref][key] for v in pool],float)
                    row[name]=float(vals.mean())
                    row[name+'_gain_vs_ref']=float((ref_vals-vals).mean())
                    if variant==ref:
                        row[name+'_gain_ci95_lower']=row[name+'_gain_ci95_upper']=0.0
                    else:
                        blocks=list(byblock.values())
                        gains=np.array([sum(v[ref][key]-v[variant][key] for v in block) for block in blocks])
                        sizes=np.array([len(block) for block in blocks])
                        indices=rng.integers(0,len(blocks),size=(reps,len(blocks)))
                        draws=gains[indices].sum(axis=1)/sizes[indices].sum(axis=1)
                        lo,hi=np.quantile(draws,[.025,.975])
                        row[name+'_gain_ci95_lower']=float(lo);row[name+'_gain_ci95_upper']=float(hi)
                if target=='margin':
                    valid=[v[variant] for v in pool if v[variant]['brier_home_decisive'] is not None]
                    row['decisive_ml_brier']=float(np.mean([x['brier_home_decisive'] for x in valid]))
                    row['average_predicted_tie_probability']=float(np.mean([v[variant]['predicted_tie_probability'] for v in pool]))
                    row['observed_tie_rate']=float(np.mean([v[variant]['actual_result']==0 for v in pool]))
                    mlmarket=[v[variant] for v in pool if v[variant]['brier_home_decisive'] is not None and v[variant]['archived_market_ml_home_no_vig'] is not None]
                    row['market_ml_brier']=float(np.mean([(x['archived_market_ml_home_no_vig']-(1 if x['actual_result']>0 else 0))**2 for x in mlmarket])) if mlmarket else None
                    row['market_ml_games']=len(mlmarket)
                out.append(row)
    return out


def score_new_week11(allhist,allgames,quote_path):
    raw=with_rest([r for r in projections(allgames,[2026]) if r['week']==11], SOURCE_GAMES)
    idx={r['game_id']:r for r in raw}
    quotes=[r for r in load_csv(quote_path) if r['model']=='CHAMPION']
    if len(quotes)!=72 or len(idx)!=13:raise AssertionError('Frozen Week11 quote/model coverage changed')
    groups=defaultdict(list)
    for r in quotes:groups[r['game_key']].append(r)
    fits={t:{v:fit(allhist,t,v) for v in ['champion_plus_rest','slope_plus_rest']} for t in ('margin','total')}
    lattices={t:LocalEmpiricalLattice(allhist,t) for t in ('margin','total')}
    scores=[];forecasts=[]
    for game_key,contracts in sorted(groups.items()):
        if len(contracts)!=6:raise AssertionError('Incomplete 6-market paired quote')
        game=idx[game_key]
        center_m,center_t,qhome,ref=market_forecast_for_game(contracts)
        game={**game,'spread_line':center_m,'total_line':center_t}
        for model,v in [(PHASEC_CHAMP,'champion_plus_rest'),(PHASEC_SLOPE,'slope_plus_rest')]:
            mu_m=float(predict([game],'margin',fits['margin'][v])[0])
            mu_t=float(predict([game],'total',fits['total'][v])[0])
            margins=lattices['margin'].calc(mu_m)
            totals=lattices['total'].calc(mu_t)
            # Current Phase B/V2 production-layer behavior constrains ML probabilities
            # to book no-vig price; this is DIAGNOSTIC and cannot establish ML alpha.
            margin_pmf={int(k):float(p) for k,p in zip(lattices['margin'].keys,margins)}
            ml_pmf=anchor_margin_to_market_moneyline(margin_pmf,mu_m,qhome)
            total_pmf={int(k):float(p) for k,p in zip(lattices['total'].keys,totals)}
            forecasts.append({'game_key':game_key,'matchup':contracts[0]['matchup'],'model':model,
             'market_home_margin':center_m,'market_total':center_t,
             'research_home_margin':mu_m,'research_total':mu_t,
             'home_rest_days':game['home_rest_days'],'away_rest_days':game['away_rest_days'],
             'srs_home_margin':game['mu_margin'],'slope_margin_feature':game['slope'],
             'training_through':'2025','status':'RESEARCH_ONLY'})
            for c in contracts:
                market=c['market'];line=fl(c['line']);side=c['side'];odds=fl(c['odds'])
                pmf=total_pmf if market=='Total' else (ml_pmf if market=='Moneyline' else margin_pmf)
                pw,pp,pl=probs_for_contract(pmf,market,side,line)
                ev,k=ev_kelly(pw,pp,pl,odds)
                old=fl(c.get('prior_line'));prior_odds=fl(c.get('prior_odds'))
                change='NEW_HANDICAP' if market!='Moneyline' and old is not None and old!=line else ('NEW_PRICE' if prior_odds is not None and prior_odds!=odds else 'UNCHANGED')
                scores.append({'day':c['day'],'kickoff_ct':c['tip_ct'],'game_key':game_key,'event_id':c['event_id'],
                 'contract_id':f"{game_key}|{market}|{side}|{line}|{int(odds)}|{c['quote_date_ct']}",'matchup':c['matchup'],
                 'bet':c['bet'],'market':market,'side':side,'line':line,'odds_american':int(odds),
                 'model_version':model,'original_tier':c['original_tier'],'tier_qualifies':str(c['original_tier'] in ('A','A+','B','B+','C')),
                 'p_win':pw,'p_push':pp,'p_loss':pl,'ev':ev,'full_kelly':k,'adjusted_kelly':None,
                 'research_home_margin':mu_m,'research_total':mu_t,'market_home_margin':center_m,'market_total':center_t,
                 'home_rest_days':game['home_rest_days'],'away_rest_days':game['away_rest_days'],
                 'contract_change':change,'quote_date_ct':c['quote_date_ct'],
                 'quote_time_utc':c.get('book_quote_utc',''),'model_training_end':'2025',
                 'moneyline_probability_basis':('MARKET_ANCHORED_NOT_INDEPENDENT' if market=='Moneyline' else 'NOT_APPLICABLE'),
                 'probability_status':'RESEARCH_ONLY_UNVALIDATED','bet_authorized':False,
                 'nfelo_required':False,'original_version':c.get('model_version',''),
                 'source_quote_url':c['source_url']})
    for model in (PHASEC_CHAMP,PHASEC_SLOPE):
        r=[z for z in scores if z['model_version']==model]
        if len(r)!=72:raise AssertionError('Incomplete full-market per model: '+model)
        for game_key in groups:
            for market in ('Spread','Total','Moneyline'):
                pair=[z for z in r if z['game_key']==game_key and z['market']==market]
                if len(pair)!=2 or abs(pair[0]['p_win']+pair[1]['p_win']+pair[0]['p_push']-1)>1e-8:
                    raise AssertionError('Opposing markets inconsistent')
    return scores,forecasts,fits


def run(outdir=None):
    outdir=Path(outdir or HERE)
    outdir.mkdir(parents=True,exist_ok=True)
    games_path=SOURCE_GAMES
    games=load_games(games_path)
    hist=with_rest(historical_projection_rows(games,2025),games_path)
    if len(hist)!=1273 or max(r['season'] for r in hist)!=2025:raise AssertionError('Historical snapshot mutated')
    raw_source={r['game_id']:r for r in load_csv(games_path) if r['game_type']=='REG'}
    for r in hist:
        z=raw_source[r['game_id']]
        if fl(z.get('home_moneyline')) is not None and fl(z.get('away_moneyline')) is not None:
            try:r['q_home_archive']=moneyline_novig_home(fl(z['away_moneyline']),fl(z['home_moneyline']))
            except ValueError:r['q_home_archive']=None
        else:r['q_home_archive']=None
    details=[];coefs=[]
    for y in (2023,2024,2025):
        d,c=record_scores(hist,y)
        details.extend(d);coefs.extend(c)
    summary=summaries(details)
    contracts,forecasts,fits=score_new_week11(hist,games,QUOTE_PATH)
    write_csv(outdir/'NFL_PHASE_C_WALK_FORWARD_PROBABILITY_DETAIL.csv',details)
    write_csv(outdir/'NFL_PHASE_C_WALK_FORWARD_PROBABILITY_SUMMARY.csv',summary)
    write_csv(outdir/'NFL_PHASE_C_TRAINED_COEFFICIENTS.csv',coefs)
    write_csv(outdir/'NFL_PHASE_C_WEEK11_FULL_MARKET_RESEARCH.csv',contracts)
    write_csv(outdir/'NFL_PHASE_C_WEEK11_FORECASTS.csv',forecasts)
    decisions=[]
    for target in ('margin','total'):
        for candidate,ref in [('champion_plus_rest','champion_residual'),('slope_plus_rest','slope_residual')]:
            c=next(z for z in summary if z['season']=='ALL' and z['target']==target and z['variant']==candidate)
            decisions.append({'target':target,'candidate':candidate,'reference':ref,
             'mae_gain':c['mae_gain_vs_ref'],'brier_gain':c['brier_gain_vs_ref'],'logloss_gain':c['logloss_gain_vs_ref'],
             'brier_ci95':[c['brier_gain_ci95_lower'],c['brier_gain_ci95_upper']],
             'recommended_promotion':False})
    meta={'phase':'C','status':'RESEARCH_ONLY','training_range':'2018-2025','walk_forward_train_through':'prior season',
      'test_seasons':[2023,2024,2025],'walkforward_unique_games':len({r['game_id'] for r in details}),
      'walkforward_rows':len(details),'saved_quote_contracts':72,
      'research_contract_rows':len(contracts),'all_market_per_model':72,
      'nfelo_required':False,'original_frozen_champion_modified':False,
      'rest_pre_game_known':True,'starter_ids_not_used':True,'actual_weather_not_used':True,
      'epa_data_available':False,'historical_quote_capture_verified':False,'2025_is_pristine_holdout':False,
      'game_snapshot_sha256':hashlib.sha256(games_path.read_bytes()).hexdigest(),
      'quote_snapshot_sha256':hashlib.sha256(QUOTE_PATH.read_bytes()).hexdigest(),
      'feature_ablation_decisions':decisions,
      'limitations':['Historical book spreads, totals, moneyline may represent closing lines, not pregame point-in-time captures.',
        'All historical QB IDs identify who actually started; cannot safely treat as advance availability data.',
        'EPA and opponent-adjusted per-play efficiency are not present in the saved input.',
        'Moneyline probabilities in the Week11 V2 repricer are anchored to sportsbook no-vig: no independent ML advantage can be measured.',
        'Push probability is modeled from integer-score historical outcomes and needs point-in-time validation.',
        'All EV/Kelly are research diagnostics, not authorized stakes.',
        'Saved Sunday-morning November 22 quotes are not a live wagering board.']}
    (outdir/'NFL_PHASE_C_VALIDATION.json').write_text(json.dumps(meta,indent=2))
    return meta,summary

SOURCE_GAMES=CORE/'nfl_scoring_fix/source/games_snapshot.csv'
QUOTE_PATH=CORE/'NFL_WEEK11_ALL_MARKETS_20261122_MORNING_CT.csv'

if __name__=='__main__':
    m,s=run()
    print(json.dumps({'meta':{k:m[k] for k in ['walkforward_unique_games','walkforward_rows','research_contract_rows','feature_ablation_decisions']},
      'aggregate':[r for r in s if r['season']=='ALL']},indent=2))
