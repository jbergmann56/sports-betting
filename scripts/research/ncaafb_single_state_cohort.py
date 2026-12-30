"""Freeze a matched retrospective cohort; deliberately compute no error metrics."""
import ast,csv,hashlib,io,json,sys
from collections import Counter,defaultdict
from pathlib import Path
from zipfile import ZipFile
from scripts.research.ncaafb_slope_lineage import read_rows
from scripts.research.ncaafb_label_sensitivity import validate_probability
from scripts.research.ncaafb_october_score_links import parse,match
from scripts.research.ncaafb_repaired_label_coverage import index,resolve,number
from scripts.research.ncaafb_score_provenance import bind_overlay,overlay_score
from scripts.research.ncaafb_remaining_forecasts import normalize,select_event

def quote_and_grade(r,source,pair):
    if pair is None:return 'unlinked_outcome',None
    margin=(pair[0]-pair[1]+float(r['Away Line']))*(1 if r['side']=='Away' else -1)
    if margin==0:return 'push',None
    state=validate_probability(r,source)
    if state!='supported_scalar':return state,None
    pairs={(number(s['Away Line Odds']),number(s['Home Line Odds'])) for s in source}
    if len(pairs)!=1:return 'ambiguous_two_side_prices',None
    away,home=pairs.pop()
    if any(x is None or abs(x)<100 for x in [away,home]):return 'invalid_two_side_prices',None
    selected,other=(away,home) if r['side']=='Away' else (home,away)
    def implied(o):return -o/(100-o) if o<0 else 100/(100+o)
    q=implied(selected);opp=implied(other)
    return 'eligible',dict(selected_price=selected,opponent_price=other,
        archived_probability=float(r['prob']),market_no_vig_decisive=q/(q+opp),repaired_outcome=int(margin>0))

def outcome_resolver(root,hashes):
    def data(p):
        b=p.read_bytes();hashes[p.name]=hashlib.sha256(b).hexdigest();return b
    base=root/'recovered/Gambling';old=parse(data(base/'NCAAFB_DB_CLEAN_2025_SCORES_UPDATED.csv'));final=parse(data(base/'NCAAFB_DB_MASTER_FINAL_AUDITED_2026.csv'))
    with ZipFile(io.BytesIO(data(root/'overlay/NCAAFB_HISTORICAL_FIXTURE_RECONCILIATION_20261118.zip'))) as z:
        links=bind_overlay(parse(z.read('inputs/02-NCAAFB_DB_CLEAN-3-.csv')),old,parse(z.read('output/SOURCE_ROW_FINAL_SCORE_CROSSWALK.csv')))
        b=z.read('sources/sdv2024.csv');pins=json.loads(z.read('output/SOURCE_HASHES.json'))
        if hashlib.sha256(b).hexdigest()!=pins['sources/sdv2024.csv']:raise ValueError('saved pool pin mismatch')
        pool=parse(b);tree=ast.parse(z.read('reconcile.py').decode());aliases=next(ast.literal_eval(n.value) for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='ALIASES' for t in n.targets))
    with ZipFile(io.BytesIO(data(root/'overlay/Gambling/NCAAFB_LATE_SEASON_CALIBRATION_RECONCILIATION_20261023.zip'))) as z:
        table,audit,features=[parse(z.read(n)) for n in ['recovered_2024_scores_sources.csv','game_grade_audit.csv','source_features.csv']]
    oi,fi=index(old),index(final);pi=defaultdict(list)
    for s in pool:pi[(s['season'],normalize(s['away_team'],aliases),normalize(s['home_team'],aliases))].append(s)
    def resolve_outcome(r):
        source=[s for s in oi[r['game_key']] if number(s['Away Line'])==number(r['Away Line'])]
        _,pair=resolve(oi,r);tier='stored_original_scores'
        if pair is None:_,pair=resolve(fi,r);tier='later_master'
        if pair is None:_,pair=overlay_score(old,r,links);tier='fixture_overlay'
        if pair is None:_,pair=match(r,table,audit,features);tier='October_audit'
        if pair is None and r['game_key']=='2024|15|UTSA|Army' and float(r['Away Line'])==7:pair=(24.,29.);tier='primary_original_line_prior_verified'
        if pair is None:
            _,pair=select_event(pi[(r['test_year'],normalize(r['Away'],aliases),normalize(r['Home'],aliases))],{s['Date'] for s in source});tier='saved_event_pool'
        return pair,tier
    return resolve_outcome

def run(root):
    hashes={};resolver=outcome_resolver(root,hashes)
    fp=root/'recovered/Gambling/FINAL_LATE_PROSPECTIVE_AUDIT.csv';sp=root/'n29_clean/Gambling/NCAAFB_DB_CLEAN.csv';lp=root/'docs/research/ncaafb/evidence/late_input_candidates_20261230_0100.csv'
    forecasts,source,ledger=map(read_rows,[fp,sp,lp])
    for p in [fp,sp,lp]:hashes[p.name]=hashlib.sha256(p.read_bytes()).hexdigest()
    counts=Counter();tiers=Counter();eligible=[];excluded=[]
    for c in ledger:
        if c['status']!='ONE_STORED_STATE':counts['raw_ambiguous_excluded']+=1;continue
        counts['single_state_candidates']+=1;r=forecasts[int(c['forecast_index0'])]
        if any(c[k]!=r[v] for k,v in [('game_key','game_key'),('side','side'),('archived_probability','prob'),('team_line','Team line')]):raise ValueError('original forecast index binding mismatch')
        candidates=[source[int(i)] for i in c['source_indexes0'].split('|')]
        for s in candidates:
            if '|'.join(s[k] for k in ['year','week','Away','Home'])!=r['game_key'] or number(s['Away Line'])!=number(r['Away Line']):raise ValueError('source index identity mismatch')
        pair,tier=resolver(r);state,values=quote_and_grade(r,candidates,pair);counts[state]+=1
        if state!='eligible':excluded.append(dict(forecast_index0=c['forecast_index0'],game_key=r['game_key'],status=state));continue
        tiers[tier]+=1
        eligible.append(dict(forecast_index0=c['forecast_index0'],game_key=r['game_key'],test_year=r['test_year'],side=r['side'],team_line=r['Team line'],source_indexes0=c['source_indexes0'],outcome_tier=tier,**values))
    keys=Counter(r['game_key'] for r in eligible)
    summary=dict(counts=dict(counts),eligible_original_keys=len(keys),keys_with_multiple_forecasts=sum(n>1 for n in keys.values()),max_forecasts_per_key=max(keys.values(),default=0),byyear=dict(Counter(r['test_year'] for r in eligible)),outcome_tiers=dict(tiers),source_sha256=hashes,excluded=excluded,performance_computed=False,executed_fit_or_pregame_timing_certified=False,
        next_method='Fixed archived p versus same-source two-side no-vig decisive comparator. Equal original-key weighting primary; record weighting sensitivity. Preserve pushes outside binary cohort; no tuning.')
    return summary,eligible

if __name__=='__main__':
    root=Path(sys.argv[1]);s,rows=run(root)
    with Path(sys.argv[3]).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    s['frozen_cohort_sha256']=hashlib.sha256(Path(sys.argv[3]).read_bytes()).hexdigest()
    Path(sys.argv[2]).write_text(json.dumps(s,indent=2)+'\n');print(json.dumps(s,indent=2))
