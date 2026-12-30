"""Final evidence invariants and once-counted source/test inventory; no experiments rerun."""
import ast,csv,hashlib,json
from collections import Counter,defaultdict
from pathlib import Path

ROOT=Path('.');E=ROOT/'docs/research/ncaafb/evidence'
def read(name):return json.loads((E/name).read_text())
def main():
    source=Path('close_inventory_inputs.json')
    if source.exists():
        inputs=json.loads(source.read_text())
    else:
        # Reproduce in a checkout of the closing commit without connector payloads.
        inputs=[]
        for s in read('night_close_checks_20261230_0600.json')['verified_prior_slots']:
            report_content=(ROOT/s['report']).read_text()
            test_content=(ROOT/s['test']).read_text()
            assert hashlib.sha256(report_content.encode()).hexdigest()==s['report_sha256']
            assert hashlib.sha256(test_content.encode()).hexdigest()==s['test_sha256']
            inputs.append(dict(slot=s['slot'],sha=s['commit'],report=s['report'],test=s['test'],report_content=report_content,test_content=test_content,expected_tests=len(s['distinct_methods'])))
    inventory=[];methods=set()
    for s in inputs:
        ids=[]
        for node in ast.parse(s['test_content']).body:
            if isinstance(node,ast.ClassDef):
                ids.extend(s['test']+'::'+node.name+'::'+n.name for n in node.body if isinstance(n,ast.FunctionDef) and n.name.startswith('test_'))
        assert len(ids)==s['expected_tests']
        assert s['report_content'].strip() and len(set(ids))==len(ids)
        assert not methods.intersection(ids)
        methods.update(ids)
        inventory.append(dict(slot=s['slot'],commit=s['sha'],report=s['report'],report_sha256=hashlib.sha256(s['report_content'].encode()).hexdigest(),test=s['test'],test_sha256=hashlib.sha256(s['test_content'].encode()).hexdigest(),distinct_methods=ids))
    assert len(inventory)==8 and len(methods)==39
    cohort=E/'single_state_frozen_20261230_0300.csv';digest=hashlib.sha256(cohort.read_bytes()).hexdigest()
    assert digest=='a93b703e77149c9575bf87c147d43102f8a100adcdf033f456639f50e03664e8'
    rows=list(csv.DictReader(cohort.open()));g=defaultdict(list)
    for r in rows:
        p,q,y=map(float,[r['archived_probability'],r['market_no_vig_decisive'],r['repaired_outcome']])
        assert 0<p<1 and 0<q<1 and y in [0,1]
        g[r['game_key']].append(((p-y)**2,(q-y)**2))
    model=sum(sum(v[0] for v in vs)/len(vs) for vs in g.values())/len(g)
    market=sum(sum(v[1] for v in vs)/len(vs) for vs in g.values())/len(g)
    comparison=read('frozen_paired_comparison_20261230_0400.json');week=read('week_block_sensitivity_20261230_0500.json');prep=read('single_state_cohort_20261230_0300.json');coverage=read('late_input_coverage_20261230_0100.json')
    assert len(rows)==1075 and len(g)==963
    assert len({r['forecast_index0'] for r in rows})==1075
    assert sum(n>1 for n in Counter(r['game_key'] for r in rows).values())==112
    assert sum(prep['outcome_tiers'].values())==1075
    assert prep['counts']['single_state_candidates']==1075+15+2+1==1093
    assert coverage['distinct_complete_forecasts']==1093+30==1123
    assert coverage['raw_forecasts']==1123+564==1687
    assert sum(y['original_keys'] for y in week['year_blocks'].values())==963
    assert sum(y['original_week_blocks'] for y in week['year_blocks'].values())==22
    assert abs(sum(y['fixed_key_share'] for y in week['year_blocks'].values())-1)<1e-12
    errors=[abs(model-comparison['equal_key']['model_brier']),abs(market-comparison['equal_key']['market_brier'])]
    for metric in ['brier','logloss']:
        k=metric+'_delta_model_minus_market'
        rebuilt=sum(v['original_keys']/963*v['equal_key'][k] for v in comparison['byyear'].values())
        errors.extend([abs(rebuilt-comparison['equal_key'][k]),abs(week[k]-comparison['equal_key'][k])])
    assert max(errors)<1e-12
    out=dict(night_date='2026-12-29',close_slot_chicago='2026-12-30T06:00:00-06:00',verified_prior_slots=inventory,distinct_unit_methods=39,closing_new_unit_methods=0,failed_missing_unverified_prior_report_slots=[],frozen_cohort_sha256=digest,records=1075,original_keys=963,coverage_conservation_checks_pass=True,numerical_invariance_pass=True,max_absolute_numerical_difference=max(errors),independent_flattened_key_model_brier=model,independent_flattened_key_market_brier=market,performance_experiments_rerun=0,prior_night_tests_counted=0)
    (E/'night_close_checks_20261230_0600.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps({k:v for k,v in out.items() if k!='verified_prior_slots'},indent=2))
if __name__=='__main__':main()
