"""Descriptive fixed-bin Shadow/market comparison; no fitting or tier optimization."""
import argparse
import ast
import json
import math
import random
from collections import Counter
from datetime import datetime
from pathlib import Path
from ncaafb_week12_probability_contract import digest, index, number, utc, validate_vector, load_sources, SHADOW
from ncaafb_week12_shared_component_outcomes import LEDGER_SHA, percentile
from ncaafb_verification_ledger import normalize

REFERENCE_SHA='44dcb9d6a084068c708c5c52d9de3009b10085502565bbb190b865d2fa706029'
FREEZE_SOURCE_SHA='c791542d878414c6826556208b02b8268e09df106d8f389a34843b463038c189'
BINS=('ABS_LE3','ABS_GT3_LE7','ABS_GT7_LE14','ABS_GT14')


def spread_bin(line):
    a=abs(number(line))
    if not (a*2).is_integer():raise ValueError('UNSUPPORTED_SPREAD_GRID')
    return BINS[0] if a<=3 else BINS[1] if a<=7 else BINS[2] if a<=14 else BINS[3]


def scores(p,outcome):
    validate_vector(p)
    if outcome not in (0,1,2):raise ValueError('INVALID_OUTCOME')
    return dict(brier=sum((v-int(i==outcome))**2 for i,v in enumerate(p)),logloss=-math.log(max(p[outcome],1e-15)))


def market_math(root,manifest):
    # Compile only the checksum-pinned original distribution functions, not any fit or entry point.
    import numpy as np
    from scipy.stats import norm
    path=root/'NCAAFB_WEEK12_COHERENT_SHADOW_V3_FREEZE.py'
    if digest(path.read_bytes())!=FREEZE_SOURCE_SHA:raise ValueError('FREEZE_SOURCE_HASH_MISMATCH')
    params=json.loads((root/manifest['source_params']).read_text())['frozen_key_params']
    ns=dict(np=np,norm=norm,math=math,sd=params['sigma'],k3=params['key_3_multiplier'],k7=params['key_7_multiplier'])
    nodes=[n for n in ast.parse(path.read_text()).body if isinstance(n,ast.FunctionDef) and n.name in {'cover','mass'}]
    if {n.name for n in nodes}!={'cover','mass'}:raise ValueError('MISSING_MATH_DEFINITION')
    exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),ns)
    return ns['cover']


def make_rows(frozen_rows,shadow_rows,manifest,ledger_rows,cover):
    frozen,shadow,ledger=index(frozen_rows,'GameID'),index(shadow_rows,'game_id'),index(ledger_rows,'game_id')
    index(frozen_rows,'EventID')
    if set(frozen)!=set(shadow) or set(frozen)!=set(ledger) or len(frozen)!=manifest['frozen_rows']:raise ValueError('COHORT_MISMATCH')
    if manifest['model_id']!=SHADOW:raise ValueError('MODEL_ID_MISMATCH')
    out=[]
    for gid in sorted(frozen,key=lambda g:(utc(frozen[g]['KickoffCT']),g)):
        f,s,l=frozen[gid],shadow[gid],ledger[gid]
        if (s['event_id'],s['away'],s['home'])!=(f['EventID'],f['Away'],f['Home']):raise ValueError('SOURCE_IDENTITY')
        if s['model_id']!=SHADOW:raise ValueError('MODEL_ID_MISMATCH')
        if l['status']!='PRIMARY_VERIFIED':raise ValueError('UNVERIFIED_OUTCOME')
        if list(map(normalize,l['matchup'].split(' @ ')))!=[normalize(f['Away']),normalize(f['Home'])]:raise ValueError('OUTCOME_IDENTITY')
        if l['game_date']!=datetime.fromisoformat(f['KickoffCT']).date().isoformat():raise ValueError('OUTCOME_DATE')
        line=number(s['away_spread'])
        if line!=number(f['AwaySpread']):raise ValueError('LINE_CONFLICT')
        b=spread_bin(line)
        af,hf=l['away_final'],l['home_final']
        if type(af) is not int or type(hf) is not int:raise ValueError('INVALID_SCORE')
        delta=af-hf+line;y=0 if delta>0 else 2 if delta<0 else 1
        p=[number(s[k]) for k in ['p_away_cover','p_push','p_home_cover']]
        q=list(map(float,cover(line,number(s['market_expected_away_margin']))))
        a,z=scores(p,y),scores(q,y)
        if not line.is_integer() and (p[1]!=0 or q[1]!=0):raise ValueError('HALF_LINE_PUSH_CONFLICT')
        out.append(dict(game_id=gid,canonical_selection='AWAY',away=f['Away'],home=f['Home'],away_line=line,
                        spread_bin=b,line_type='INTEGER' if line.is_integer() else 'HALF_POINT',
                        outcome=['AWAY_COVER','PUSH','HOME_COVER'][y],shadow=p,market=q,shadow_scores=a,market_scores=z,
                        gains_market_minus_shadow={k:z[k]-a[k] for k in a},
                        original_champion_tier=f['ChampionSpreadTier'],original_challenger_tier=f['ChallengerSpreadTier'],
                        original_tier_scope='ARCHIVED_SELECTED_STRATEGY_GAME_METADATA',source_strategy_selected_side=f.get('HigherSlopeSide'),
                        champion_stored_probability=bool(f['ChampionSpreadP_Original']),challenger_stored_probability=bool(f['ChallengerSpreadP_Original']),
                        quote_as_of_utc=s['quote_captured_utc'],score_as_of_utc=s['freeze_created_utc'],feature_cutoff_utc=None,
                        declared_feature_cutoff=f['ResearchFreezeFeatureCutoff'],wager_authorized=False))
    return out


def summarize(rows,label,resamples=20000):
    n=len(rows)
    out=dict(games=n,game_ids=[r['game_id'] for r in rows],outcomes=dict(Counter(r['outcome'] for r in rows)))
    if not rows:return dict(out,status='EMPTY_SEGMENT',market=None,shadow=None,paired_gain=None)
    for model in ('shadow','market'):
        out[model]={k:sum(r[model+'_scores'][k] for r in rows)/n for k in ('brier','logloss')}
    gains={k:[r['gains_market_minus_shadow'][k] for r in rows] for k in ('brier','logloss')}
    out['paired_gain']={k:{'mean':sum(v)/n} for k,v in gains.items()}
    if resamples:
        if resamples<1:raise ValueError('INVALID_RESAMPLES')
        seed=int(digest(label.encode())[:16],16);rng=random.Random(seed);boots={k:[] for k in gains}
        for _ in range(resamples):
            ids=rng.choices(range(n),k=n)
            for k,v in gains.items():boots[k].append(sum(v[i] for i in ids)/n)
        for k in gains:out['paired_gain'][k]['empirical_percentile_95_interval']=[percentile(boots[k],.025),percentile(boots[k],.975)]
        out['bootstrap']={'resamples':resamples,'seed':seed,'unit':'ONE_CANONICAL_PHYSICAL_GAME','scope':'EXPLORATORY_POINTWISE_SINGLE_WEEK_NOT_SIMULTANEOUS'}
    out['observed_push_rate']=sum(r['outcome']=='PUSH' for r in rows)/n
    out['mean_shadow_push']=sum(r['shadow'][1] for r in rows)/n
    out['mean_market_push']=sum(r['market'][1] for r in rows)/n
    out['selective_model_coverage']={k:sum(r[k] for r in rows) for k in ['champion_stored_probability','challenger_stored_probability']}
    out['selective_model_coverage'].update(champion_nonpass=sum(r['original_champion_tier']!='Pass' for r in rows),challenger_nonpass=sum(r['original_challenger_tier']!='Pass' for r in rows))
    return out


def analyze(rows,resamples=20000):
    if len({r['game_id'] for r in rows})!=len(rows):raise ValueError('DUPLICATE_PHYSICAL_GAME')
    return dict(research_state='DESCRIPTIVE_FIXED_BIN_SINGLE_WEEK',canonical_selection='AWAY',full_cohort=summarize(rows,'ALL',0),
                by_absolute_spread={b:summarize([r for r in rows if r['spread_bin']==b],b,resamples) for b in BINS},
                by_line_type={t:summarize([r for r in rows if r['line_type']==t],t,resamples) for t in ['INTEGER','HALF_POINT']},
                cross_cells={b:{t:summarize([r for r in rows if r['spread_bin']==b and r['line_type']==t],b+':'+t,resamples) for t in ['INTEGER','HALF_POINT']} for b in BINS},
                rows=rows,new_verified_prospective_games=0,model_authority_changed=False,actual_cash_pnl=None)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--source-dir',type=Path,required=True);p.add_argument('--verification-ledger',type=Path,required=True)
    p.add_argument('--reference-summary',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
    args=p.parse_args()
    for path,expected in [(args.verification_ledger,LEDGER_SHA),(args.reference_summary,REFERENCE_SHA)]:
        if digest(path.read_bytes())!=expected:raise ValueError('REFERENCE_HASH_MISMATCH')
    frozen,shadow,manifest,hashes=load_sources(args.source_dir)
    rows=make_rows(frozen,shadow,manifest,json.loads(args.verification_ledger.read_text())['rows'],market_math(args.source_dir,manifest))
    result=analyze(rows)
    reference=json.loads(args.reference_summary.read_text())['full_cohort_exploratory']
    if result['full_cohort']['games']!=reference['games'] or result['full_cohort']['outcomes']!=reference['outcomes']:raise ValueError('FULL_COHORT_PARITY')
    for model in ('shadow','market'):
        for metric in ('brier','logloss'):
            if abs(result['full_cohort'][model][metric]-reference[model][metric])>1e-12:raise ValueError('FULL_SCORE_PARITY')
    result.update(model_id=SHADOW,source_hashes=hashes,verification_ledger_sha256=LEDGER_SHA,reference_summary_sha256=REFERENCE_SHA,
                  full_cohort_prior_intervals=reference['paired_gain_market_minus_shadow'],prior_full_score_parity=True)
    with args.out.open('x') as f:f.write(json.dumps(result,indent=2,sort_keys=True,allow_nan=False)+'\n')
    print(json.dumps({k:result[k] for k in ['by_absolute_spread','by_line_type']},indent=2,sort_keys=True))


if __name__=='__main__':main()
