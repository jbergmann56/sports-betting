"""Descriptive Week12/13 support and timing gates; no outcome or scorer access."""
import argparse
from collections import Counter
import csv
import hashlib
import json
import math
from pathlib import Path

PINS={'week12_spread':'8ff508b57ed7c117c93e91e7bc21fb369ebd0ee64be5400ece22f8e1ebc5c678',
      'week12_shared':'8d825941dc4bdeba678fc181f618566a2db7e3f29beca4caa2f2acb3aa4df8b6',
      'champion.csv':'49d0da7c0c77e3f5f541f4f50d0d748b24948bc173a4db7ba9af154272899d51',
      'challenger1.csv':'43d3876bb7363402a8d8c1a673a8c24c4cbfaae7a75c8b341cf524911234b4b3',
      'challenger2.csv':'8f7454ecca4d785fc9ec1ffe12416c5dd56c02623aa79a81afa4d8b31d806df6',
      'shadow.csv':'55de94234d7b20e73a42e873d334426e8d8596d320d4c6d4132e5275bff796b5',
      'moneyline.csv':'f05cb361d17040d280e2cf9a37c1cf23ce068de8edca942b31850a5abe823dc4',
      'totals.csv':'0f31b725ad115e3693d6264d543a6ad7f9c5a06c071b236ac7abbbafd433c556'}
RELEASES={'NCAAFB-KEYAWARE-COHERENT-SLOPE-MLE-SHADOW-v3-20261119':'Shadow',
 'NCAAFB-W8PLUS-SPREAD-PARTIAL-POOLING-V2-20261028':'Champion',
 'FROZEN-CONTINUOUS-v1-20261023':'Challenger1',
 'EXISTING-W8PLUS-ML-UNCHANGED':'SharedML','EXISTING-OU-RESEARCH-UNCHANGED':'SharedTotals'}
MARKETS={'Shadow':'SPREAD','Champion':'SPREAD','Challenger1':'SPREAD','Challenger2':'SPREAD','SharedML':'MONEYLINE','SharedTotals':'TOTAL'}
TIMES=['start_time_utc','quote_as_of_utc','score_as_of_utc','feature_cutoff_utc']


def is_null(v): return v is None or v==''


def normalise(row,week):
    r=dict(row)
    release=r['model_release_id']
    family='Challenger2' if is_null(release) and r.get('model_label')=='Challenger 2' else RELEASES.get(release)
    if family is None or r['market']!=MARKETS[family]: raise ValueError('UNKNOWN_RELEASE_OR_MARKET')
    game=r.get('research_game_key') or r['event_id']
    if is_null(game): raise ValueError('NULL_PHYSICAL_KEY')
    supported=r['probability_status']=='SUPPORTED'
    if r['probability_status'] not in ['SUPPORTED','UNSUPPORTED']: raise ValueError('INVALID_STATUS')
    for k in ['line','american_price','p_win','p_push','p_loss','p_win_given_decisive']:
        r[k]=None if is_null(r.get(k)) else float(r[k])
        if r[k] is not None and not math.isfinite(r[k]): raise ValueError('NONFINITE_VALUE')
    ps=[r[k] for k in ['p_win','p_push','p_loss']]
    if supported:
        if family=='Challenger2' or any(p is None or not 0<=p<=1 for p in ps) or abs(sum(ps)-1)>1e-10:
            raise ValueError('INVALID_SUPPORTED_VECTOR')
        if r['american_price'] is None or family!='SharedML' and r['line'] is None: raise ValueError('MISSING_CONTRACT')
    elif any(p is not None for p in ps): raise ValueError('UNSUPPORTED_WITH_VECTOR')
    if r.get('wager_authorized') not in [False,'False','false']:
        raise ValueError('UNEXPECTED_AUTHORIZATION')
    if r['p_win_given_decisive'] is not None and not 0<=r['p_win_given_decisive']<=1: raise ValueError('INVALID_CONDITIONAL')
    for t in TIMES: r[t]=None if is_null(r.get(t)) else r[t]
    r.update(week=week,family=family,game_key=str(game),supported=supported,
             conditional_only=not supported and r['p_win_given_decisive'] is not None)
    return r


def contract_key(r):
    return (r['game_key'],r['market'],r['selection'],r['line'],r['american_price'])


def analyse(rows,week):
    rs=[normalise(r,week) for r in rows]
    keys=[(r['game_key'],r['family'],r['selection']) for r in rs]
    if len(set(keys))!=len(keys): raise ValueError('DUPLICATE_MODEL_SIDE')
    games={r['game_key'] for r in rs}
    for game in games:
        g=[r for r in rs if r['game_key']==game]
        for family in MARKETS:
            sides={r['selection'] for r in g if r['family']==family}
            if sides!=({'OVER','UNDER'} if family=='SharedTotals' else {'AWAY','HOME'}): raise ValueError('INCOMPLETE_GAME_GRID')
    by_model={}
    for family in MARKETS:
        subset=[r for r in rs if r['family']==family]; sp=[r for r in subset if r['supported']]
        by_model[family]=dict(records=len(subset),supported_sides=len(sp),supported_games=len({r['game_key'] for r in sp}),
            conditional_only=sum(r['conditional_only'] for r in subset),
            supported_games_list=sorted({r['game_key'] for r in sp}),
            unsupported_reasons=dict(Counter(r['probability_reason'] for r in subset if not r['supported'])))
    sp=[r for r in rs if r['supported']]
    common={}
    for labels,name in [(['Champion','Challenger1','Shadow'],'identified_spread_models'),
                        (['Champion','Challenger1','Shadow','Challenger2'],'including_unidentified_challenger2')]:
        sets=[{contract_key(r) for r in sp if r['family']==label} for label in labels]
        overlap=set.intersection(*sets)
        common[name]=dict(supported_same_side_contracts=len(overlap),physical_games=len({k[0] for k in overlap}),
            contracts=[dict(game_key=k[0],market=k[1],selection=k[2],line=k[3],american_price=k[4]) for k in sorted(overlap)])
    return dict(week=week,physical_games=len(games),records=len(rs),supported_sides=len(sp),
        conditional_only=sum(r['conditional_only'] for r in rs),by_model=by_model,common_support=common,
        supported_timestamp_presence={t:sum(r[t] is not None for r in sp) for t in TIMES},
        supported_complete_timestamp_metadata=sum(all(r[t] is not None for t in TIMES) for r in sp),
        archive_quote_available_games=len({r['game_key'] for r in rs if r['american_price'] is not None}),
        missing_provider_id_games=len({r['game_key'] for r in rs if is_null(r['event_id'])}),
        candidate_coverage_roster=[dict(game_key=g,event_id=next(r['event_id'] or None for r in rs if r['game_key']==g),
            supported_models=sorted({r['family'] for r in sp if r['game_key']==g}),
            available_sides={f:sum(r['supported'] for r in rs if r['game_key']==g and r['family']==f) for f in MARKETS}) for g in sorted(games)],
        independent_timing_ready_games=0,readiness_reason='NO_INDEPENDENT_FEATURE_CUTOFF_EVIDENCE;NOT_A_PERFORMANCE_SAMPLE')


def combine(w12,w13):
    a,b=analyse(w12,'Week12'),analyse(w13,'Week13')
    ida={r['event_id'] for r in w12 if not is_null(r['event_id'])};idb={r['event_id'] for r in w13 if not is_null(r['event_id'])}
    if ida&idb: raise ValueError('CROSS_WEEK_EVENT_OVERLAP_REQUIRES_REVIEW')
    return dict(research_state='DESCRIPTIVE_COVERAGE_AND_READINESS_ONLY',weeks=[a,b],
        totals=dict(roster_game_entries=a['physical_games']+b['physical_games'],records=a['records']+b['records'],
            supported_side_records=a['supported_sides']+b['supported_sides'],
            shadow_supported_games=a['by_model']['Shadow']['supported_games']+b['by_model']['Shadow']['supported_games'],
            independent_timing_ready_games=0,outcomes_joined=0,wager_authorized=0),
        known_provider_ids_cross_week_overlap=[],actual_cash_pnl=None,modeldata_import_receipt=None)


def run(spread,shared,week13dir):
    paths={'week12_spread':Path(spread),'week12_shared':Path(shared)}
    paths.update({n:Path(week13dir)/n for n in PINS if n.endswith('.csv')})
    raw={}
    for name,path in paths.items():
        data=path.read_bytes()
        if hashlib.sha256(data).hexdigest()!=PINS[name]: raise ValueError('INPUT_HASH_MISMATCH: '+name)
        raw[name]=data.decode()
    import io
    w12=[json.loads(line) for name in ['week12_spread','week12_shared'] for line in raw[name].splitlines()]
    w13=[]
    for name in paths:
        if not name.endswith('.csv'): continue
        for r in csv.DictReader(io.StringIO(raw[name])):
            if name=='challenger2.csv': r['model_label']='Challenger 2'
            w13.append(r)
    if (len(w12),len(w13))!=(732,828): raise ValueError('PINNED_COVERAGE_MISMATCH')
    result=combine(w12,w13);result['input_sha256']=PINS
    return result


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--week12-spread',required=True);p.add_argument('--week12-shared',required=True);p.add_argument('--week13-dir',required=True);p.add_argument('--out',required=True)
    args=p.parse_args();r=run(args.week12_spread,args.week12_shared,args.week13_dir)
    with Path(args.out).open('x') as f:f.write(json.dumps(r,indent=2,sort_keys=True,allow_nan=False)+'\n')
