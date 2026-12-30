"""Compare safe stored fields for ambiguous candidates; no scoring or timing inference."""
import hashlib,json,sys
from pathlib import Path
from collections import Counter
from scripts.research.ncaafb_slope_lineage import read_rows,finite

SAFE=['Date','Time','Away Line','Away Line Odds','Home Line Odds','Away Odds','Home Odds','Away SRS','Home SRS','Spread Diff','Away Slope','Home Slope']
def compare(rows):
    differences={k:[r.get(k,'') for r in rows] for k in SAFE if len({r.get(k,'') for r in rows})>1}
    # Algebraic equality diagnostic on declared differences; not a generated feature bundle.
    tuples=[]
    for r in rows:
        a,h=finite(r['Away SRS']),finite(r['Home SRS'])
        tuples.append([finite(r['Away Line']),finite(r['Spread Diff']),a-h,
            finite(r['Away Slope'])-finite(r['Home Slope']),int(a==-30),int(h==-30)])
    equivalent=all(all(abs(a-b)<=1e-9 for a,b in zip(tuples[0],t)) for t in tuples[1:])
    return dict(differing_safe_fields=differences,
        all_date_time_blank=all(not r.get('Date','').strip() and not r.get('Time','').strip() for r in rows),
        spread_prices_same=all(len({r.get(k,'') for r in rows})==1 for k in ['Away Line Odds','Home Line Odds']),
        moneyline_prices_same=all(len({r.get(k,'') for r in rows})==1 for k in ['Away Odds','Home Odds']),
        declared_difference_tuple_equivalent=equivalent,independent_capture_time_established=False,
        original_probability_binding_established=False)

def run(source,candidates):
    s=read_rows(source);a=[r for r in read_rows(candidates) if r['status']=='MULTIPLE_STORED_STATES']
    grouped={}
    for r in a:
        ix=tuple(map(int,r['source_indexes0'].split('|')))
        if any(i<0 or i>=len(s) for i in ix):raise ValueError('source index out of range')
        k=(r['game_key'],ix)
        if k not in grouped:grouped[k]=dict(game_key=r['game_key'],source_indexes0=list(ix),forecast_indexes0=[],**compare([s[i] for i in ix]))
        grouped[k]['forecast_indexes0'].append(int(r['forecast_index0']))
    groups=list(grouped.values())
    return dict(source_sha256=hashlib.sha256(Path(source).read_bytes()).hexdigest(),
        candidate_ledger_sha256=hashlib.sha256(Path(candidates).read_bytes()).hexdigest(),
        ambiguous_forecasts=len(a),candidate_groups=len(groups),
        all_blank_date_time_groups=sum(g['all_date_time_blank'] for g in groups),
        same_spread_price_groups=sum(g['spread_prices_same'] for g in groups),
        differing_moneyline_price_groups=sum(not g['moneyline_prices_same'] for g in groups),
        equivalent_declared_tuple_groups=sum(g['declared_difference_tuple_equivalent'] for g in groups),
        equivalent_declared_tuple_forecasts=sum(len(g['forecast_indexes0']) for g in groups if g['declared_difference_tuple_equivalent']),
        distinct_declared_tuple_forecasts=sum(len(g['forecast_indexes0']) for g in groups if not g['declared_difference_tuple_equivalent']),
        interpretation='Equivalence is conditional on the retrieved difference-only specification, not an original runtime receipt.',groups=groups)

if __name__=='__main__':
    r=run(*sys.argv[1:3]);Path(sys.argv[3]).write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({k:v for k,v in r.items() if k!='groups'},indent=2))
