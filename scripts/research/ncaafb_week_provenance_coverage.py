"""Coverage-only inventory before any common-week performance comparison."""
import json,sys,hashlib
from pathlib import Path
from collections import Counter,defaultdict
from scripts.research.ncaafb_frozen_paired_comparison import load_cohort,PIN

def inventory(rows):
    rr=[r for r in rows if r['test_year']=='2024']
    cells=defaultdict(lambda:defaultdict(list));keygroups={};seen=set()
    for r in rr:
        if r['forecast_index0'] in seen:raise ValueError('duplicate forecast index')
        seen.add(r['forecast_index0'])
        parts=r['game_key'].split('|')
        if len(parts)!=4 or parts[0]!='2024':raise ValueError('invalid original key')
        week=parts[1];kind='stored_original' if r['outcome_tier']=='stored_original_scores' else 'other_sources'
        if r['game_key'] in keygroups and keygroups[r['game_key']]!=(week,kind):raise ValueError('inconsistent key placement')
        keygroups[r['game_key']]=(week,kind);cells[week][kind].append(r)
    def stats(x):
        counts=Counter(r['game_key'] for r in x)
        return dict(records=len(x),original_keys=len(counts),two_forecast_keys=sum(v==2 for v in counts.values()),max_forecasts_per_key=max(counts.values(),default=0),outcome_tiers=dict(Counter(r['outcome_tier'] for r in x)))
    weeks={}
    for week in sorted(cells,key=int):
        weeks[week]={k:stats(cells[week].get(k,[])) for k in ['stored_original','other_sources']}
    common=[w for w,v in weeks.items() if all(v[k]['original_keys'] for k in v)]
    only_original=[w for w,v in weeks.items() if v['stored_original']['original_keys'] and not v['other_sources']['original_keys']]
    only_other=[w for w,v in weeks.items() if v['other_sources']['original_keys'] and not v['stored_original']['original_keys']]
    totals={kind:stats([r for r in rr if ('stored_original' if r['outcome_tier']=='stored_original_scores' else 'other_sources')==kind]) for kind in ['stored_original','other_sources']}
    overlap={kind:stats([r for r in rr if r['game_key'].split('|')[1] in common and ('stored_original' if r['outcome_tier']=='stored_original_scores' else 'other_sources')==kind]) for kind in totals}
    pooled={w:sum(v['original_keys'] for v in weeks[w].values()) for w in common}
    denom=sum(pooled.values())
    return dict(year='2024',records=len(rr),original_keys=len(keygroups),weeks=weeks,common_weeks=common,original_only_weeks=only_original,other_only_weeks=only_other,group_totals=totals,common_week_coverage=overlap,common_week_pooled_key_counts=pooled,preperformance_common_week_weights={w:n/denom for w,n in pooled.items()} if denom else {},performance_metrics_computed=0,interpretation='Stored week labels only; not certified calendar alignment, fit membership or causal comparability. All unmatched weeks retained.')

if __name__=='__main__':
    out=inventory(load_cohort(sys.argv[1]))
    if (out['records'],out['original_keys'])!=(386,358):raise ValueError('2024 cohort mismatch')
    out['frozen_cohort_sha256']=PIN
    Path(sys.argv[2]).write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps(out,indent=2))
