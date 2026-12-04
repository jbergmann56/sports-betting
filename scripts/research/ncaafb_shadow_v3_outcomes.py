"""Research-only evaluation with separate primary-verified and secondary cohorts."""
import argparse
import ast
import csv
import hashlib
import json
import math
import re
from collections import Counter
from pathlib import Path
import numpy as np
from scipy.optimize import brentq
from scipy.stats import norm

ap=argparse.ArgumentParser(description=__doc__)
ap.add_argument('--source-dir',type=Path,required=True)
ap.add_argument('--settlements',type=Path,required=True)
ap.add_argument('--audit',type=Path,required=True)
args=ap.parse_args()
root=args.source_dir
def read(p):
    with p.open(newline='') as f: return list(csv.DictReader(f))
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
manifest=json.loads((root/'NCAAFB_WEEK12_COHERENT_SHADOW_V3_FREEZE_MANIFEST.json').read_text())
for key,hkey in [('source_frozen_v2','source_frozen_v2_sha256'),('source_historical_features','source_historical_features_sha256'),('source_params','source_params_sha256'),('output_file','output_sha256')]:
    if sha(root/manifest[key])!=manifest[hkey]: raise ValueError('Source hash mismatch')
def index(rows,key):
    d={r[key]:r for r in rows}
    if len(d)!=len(rows) or '' in d: raise ValueError('Duplicate or empty ID')
    return d
frozen=index(read(root/manifest['source_frozen_v2']),'GameID')
shadow=index(read(root/manifest['output_file']),'game_id')
settled=index(read(args.settlements),'GameID')
audit=index(read(args.audit),'game_id')
if set(shadow)!=set(frozen) or set(shadow)!=set(settled) or not set(shadow)<=set(audit):
    raise ValueError('Cohort identity mismatch')
original=root/'NCAAFB_WEEK12_COHERENT_SHADOW_V3_FREEZE.py'
if sha(original)!='c791542d878414c6826556208b02b8268e09df106d8f389a34843b463038c189':
    raise ValueError('Original function source mismatch')
params=json.loads((root/manifest['source_params']).read_text())['frozen_key_params']
ns=dict(np=np,norm=norm,math=math,brentq=brentq,centers={},sd=params['sigma'],k3=params['key_3_multiplier'],k7=params['key_7_multiplier'])
definitions=[n for n in ast.parse(original.read_text()).body if isinstance(n,ast.FunctionDef) and n.name in {'mass','cover','center','implied','profit'}]
exec(compile(ast.Module(body=definitions,type_ignores=[]),str(original),'exec'),ns)
# Exact scores independently read from official school box scores in this run.
primary={'401856869':(17,48,'https://cyclones.com/sports/football/stats/2026/ucf/boxscore/18602'),
         '401856754':(13,27,'https://utsports.com/sports/football/stats/2026/lsu/boxscore/29985')}
aliases={'Central Florida':'UCF','Middle Tennessee State':'Middle Tennessee',
 'Sam Houston State':'Sam Houston','Appalachian State':'App State','UL Lafayette':'Louisiana',
 'Connecticut':'UConn','Southern Mississippi':'Southern Miss','San Jose State':'San José State',
 'Miami Florida':'Miami','Miami (FL)':'Miami','Hawaii':"Hawai'i",'ULM':'UL Monroe','FIU':'Florida International'}
def normalize(name):
    name=re.sub(r'\s*\(#\d+\)','',name).strip()
    return aliases.get(name,name)
if tuple(normalize(frozen['401856754'][k]) for k in ['Away','Home'])!=('LSU','Tennessee'):
    raise ValueError('Primary game identity mismatch')

def losses(p,outcome):
    if not np.all(np.isfinite(p)) or np.min(p)<0 or abs(sum(p)-1)>1e-10:
        raise ValueError('Invalid probability vector')
    y=np.eye(3)[outcome]
    return dict(brier=float(sum((p-y)**2)),logloss=-math.log(max(float(p[outcome]),1e-15)))

records=[]
for gid,s in shadow.items():
    f,z,a=frozen[gid],settled[gid],audit[gid]
    if (s['event_id'],s['away'],s['home'])!=(f['EventID'],f['Away'],f['Home']): raise ValueError('Source identity conflict')
    if z['EventID']!=s['event_id'] or z['Matchup']!=s['away']+' @ '+s['home']: raise ValueError('Settlement identity conflict')
    if tuple(normalize(a['archive_'+side]) for side in ['away','home'])!=tuple(normalize(s[side]) for side in ['away','home']): raise ValueError('Audit identity conflict')
    if tuple(normalize(a[side+'_team_source']) for side in ['away','home'])!=tuple(normalize(s[side]) for side in ['away','home']): raise ValueError('Audit source identity conflict')
    af,hf=int(z['AwayFinal']),int(z['HomeFinal'])
    if (af,hf)!=(int(a['away_final']),int(a['home_final'])): raise ValueError('Score conflict')
    if gid in primary and (af,hf)!=primary[gid][:2]: raise ValueError('Primary score conflict')
    line=float(s['away_spread'])
    contract=af-hf+line
    outcome=0 if contract>0 else 2 if contract<0 else 1
    market=ns['cover'](line,float(s['market_expected_away_margin']))
    sp=np.array([float(s[k]) for k in ['p_away_cover','p_push','p_home_cover']])
    ml,sl=losses(market,outcome),losses(sp,outcome)
    if abs(sl['logloss']-float(z['ShadowThreeWayLogLoss']))>1e-7: raise ValueError('Saved Shadow metric mismatch')
    if abs(ml['logloss']-float(z['MarketThreeWayLogLoss']))>1e-7: raise ValueError('Saved market metric mismatch')
    r=dict(game_id=gid,primary_verified=gid in primary,outcome=['AWAY_COVER','PUSH','HOME_COVER'][outcome],
           market=ml,shadow=sl,positive_shadow_side=s['shadow_positive_side'],
           champion_tier=f['ChampionSpreadTier'],challenger_tier=f['ChallengerSpreadTier'])
    if f['ChallengerSpreadTier']!='Pass':
        if outcome==1: raise ValueError('Conditional paired scoring needs a decisive result')
        away=f['HigherSlopeSide']=='Away'
        y=int(outcome==(0 if away else 2))
        ps=sp[0 if away else 2]/(sp[0]+sp[2])
        pm=market[0 if away else 2]/(market[0]+market[2])
        values={'market':pm,'shadow':ps,'champion_stored_probability':float(f['ChampionSpreadP_Original']),
                'challenger':float(f['ChallengerSpreadP_Original'])}
        r['paired']={k:dict(p=p,won=y,brier=(p-y)**2,logloss=-(y*math.log(p)+(1-y)*math.log(1-p))) for k,p in values.items()}
    if r['positive_shadow_side']!='None':
        r['positive_side_result']='PUSH' if outcome==1 else 'WIN' if outcome==(0 if s['shadow_positive_side']=='Away' else 2) else 'LOSS'
    records.append(r)

def summarize(rows):
    out=dict(games=len(rows),outcomes=dict(Counter(r['outcome'] for r in rows)))
    if not rows: return out
    for model in ['market','shadow']:
        out[model]={m:float(np.mean([r[model][m] for r in rows])) for m in ['brier','logloss']}
    out['paired_gain_market_minus_shadow']={}
    for m in ['brier','logloss']:
        d=np.array([r['market'][m]-r['shadow'][m] for r in rows])
        rng=np.random.default_rng(20261204)
        means=d[rng.integers(0,len(d),size=(20000,len(d)))].mean(axis=1)
        out['paired_gain_market_minus_shadow'][m]=dict(mean=float(d.mean()),bootstrap_percentile_95ci=np.quantile(means,[.025,.975]).tolist())
    out['positive_shadow_side_results']=dict(Counter(r['positive_side_result'] for r in rows if 'positive_side_result' in r))
    return out
paired=[r for r in records if 'paired' in r]
summary=dict(model_id=manifest['model_id'],source_hashes={p.name:sha(p) for p in [args.settlements,args.audit]},
    matched_games=len(records),score_conflicts=0,primary_verified_games=sum(r['primary_verified'] for r in records),
    secondary_only_games=sum(not r['primary_verified'] for r in records),
    full_cohort_exploratory=summarize(records),primary_verified_cohort=summarize([r for r in records if r['primary_verified']]),
    original_challenger_paired_games=len(paired),
    conditional_paired_metrics={model:{m:float(np.mean([r['paired'][model][m] for r in paired])) for m in ['brier','logloss']} for model in ['market','shadow','champion_stored_probability','challenger']},
    primary_sources={k:v[2] for k,v in primary.items()},
    limitations=['59 finals supported by concordant secondary archives; not independently primary-verified',
      'Bootstrap samples one row per game; single-week game correlations not estimated',
      'Training feature/quote chronology unverified; positive sides are research selections',
      'Champion stored probabilities do not imply non-Pass eligibility; Champion qualified zero games'],
    actual_cash_pnl=None,model_authority_changed=False)
print(json.dumps(summary,indent=2))
