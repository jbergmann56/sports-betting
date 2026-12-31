"""All predeclared within-group leave-one-week-out scenarios; no fitting."""
import json,sys
from pathlib import Path
from scripts.research.ncaafb_frozen_paired_comparison import load_cohort,groups,means,PIN

METRICS=['brier_delta_model_minus_market','logloss_delta_model_minus_market']
def scenarios(rows):
    weeks=sorted({r['game_key'].split('|')[1] for r in rows},key=int)
    out=[]
    for w in weeks:
        dropped=[r for r in rows if r['game_key'].split('|')[1]==w]
        kept=[r for r in rows if r['game_key'].split('|')[1]!=w]
        if not kept:raise ValueError('no retained week')
        score=means(groups(kept))[0]
        out.append(dict(omitted_week=w,dropped_records=len(dropped),dropped_keys=len(groups(dropped)),retained_records=len(kept),retained_keys=score['original_keys'],equal_key=score['equal_key']))
    return out
def evaluate(rows,baseline):
    result={}
    for kind in ['stored_original','other_sources']:
        rr=[r for r in rows if r['test_year']=='2024' and ('stored_original' if r['outcome_tier']=='stored_original_scores' else 'other_sources')==kind]
        original=baseline['years']['2024'][kind]
        g=groups(rr);point=means(g)[0]
        if (len(rr),len(g))!=(original['records'],original['original_keys']):raise ValueError('baseline count conflict')
        for m in METRICS:
            if abs(point['equal_key'][m]-original['equal_key'][m])>1e-12:raise ValueError('baseline metric conflict')
        ss=scenarios(rr)
        # All original week labels must appear exactly once, never selected by result.
        if len(ss)!=(3 if kind=='stored_original' else 6):raise ValueError('unexpected week coverage')
        ranges={}
        for m in METRICS:
            values=[r['equal_key'][m] for r in ss];b=original['equal_key'][m]
            ranges[m]=dict(min=min(values),max=max(values),baseline=b,opposite_sign_omissions=[r['omitted_week'] for r in ss if r['equal_key'][m]*b<0])
        result[kind]=dict(baseline_records=len(rr),baseline_keys=len(g),scenarios=ss,ranges=ranges)
    return dict(frozen_cohort_sha256=PIN,year='2024',groups=result,total_scenarios=sum(len(g['scenarios']) for g in result.values()),bootstrap_replicates=0,model_fits=0,interpretation='Within-group omission sensitivity, not confidence intervals, model improvement, source causality or matched-week comparison. All nine omissions retained.')
if __name__=='__main__':
    out=evaluate(load_cohort(sys.argv[1]),json.loads(Path(sys.argv[2]).read_text()))
    Path(sys.argv[3]).write_text(json.dumps(out,indent=2)+'\n')
    for kind,g in out['groups'].items():
        print(kind,json.dumps(g['ranges']))
        for r in g['scenarios']:print(r['omitted_week'],r['dropped_records'],r['dropped_keys'],r['retained_records'],r['retained_keys'],*[r['equal_key'][m] for m in METRICS])
