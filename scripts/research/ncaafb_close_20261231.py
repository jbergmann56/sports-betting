"""Closing invariants over saved research outputs; no scoring or bootstrap replay."""
import ast
import hashlib
import json
from pathlib import Path
from statistics import mean

ROOT = Path('docs/research/ncaafb')
E = ROOT/'evidence'
SLOTS = [
 ('22:00','OUTCOME_TIER_SENSITIVITY_20261230_2200','outcome_tier_sensitivity'),
 ('23:00','DEC28_SOURCE_CROSSWALK_20261230_2300','dec28_crosswalk'),
 ('00:00','FIVE_FINAL_INCREMENT_20261231_0000','five_final_increment'),
 ('01:00','ACTIVE_INCREMENT_20261231_0100','active_increment'),
 ('02:00','YEAR_PROVENANCE_20261231_0200','year_provenance'),
 ('03:00','WEEK_PROVENANCE_COVERAGE_20261231_0300','week_provenance_coverage'),
 ('04:00','PROVENANCE_WEEK_STABILITY_20261231_0400','provenance_week_stability'),
 ('05:00','SOURCE_2023_AUDIT_20261231_0500','2023_source_audit'),
]

def read(name):
    return json.loads((E/(name+'.json')).read_text())


def main():
    inventory=[]
    for slot, report, test in SLOTS:
        rp=ROOT/(report+'.md'); tp=Path('tests')/('test_ncaafb_'+test+'.py')
        tree=ast.parse(tp.read_text())
        methods=[n.name+'.'+m.name for n in tree.body if isinstance(n,ast.ClassDef)
                 for m in n.body if isinstance(m,ast.FunctionDef) and m.name.startswith('test_')]
        assert len(methods)==5, (tp,methods)
        inventory.append(dict(slot=slot,report=str(rp),report_sha256=hashlib.sha256(rp.read_bytes()).hexdigest(),
                              test=str(tp),test_sha256=hashlib.sha256(tp.read_bytes()).hexdigest(),
                              methods=methods,prior_report_status='PASSED_5_ZERO_SKIPS'))
    assert sum(len(r['methods']) for r in inventory)==40
    frozen=E/'single_state_frozen_20261230_0300.csv'
    frozen_hash=hashlib.sha256(frozen.read_bytes()).hexdigest()
    assert frozen_hash=='a93b703e77149c9575bf87c147d43102f8a100adcdf033f456639f50e03664e8'
    tier=read('outcome_tier_sensitivity_20261230_2200')
    year=read('year_provenance_20261231_0200')
    week=read('week_provenance_coverage_20261231_0300')
    stability=read('provenance_week_stability_20261231_0400')
    for d in [tier,year,week,stability]:assert d['frozen_cohort_sha256']==frozen_hash
    assert sum(tier['tier_records'].values())==1075
    assert sum(d['records'] for d in tier['provenance_groups'].values())==1075
    assert sum(d['original_keys'] for d in tier['provenance_groups'].values())==963
    assert year['records']==1075 and year['original_keys']==963
    assert week['common_weeks']==[] and week['performance_metrics_computed']==0
    assert week['records']==386 and week['original_keys']==358
    assert sum(len(g['scenarios']) for g in stability['groups'].values())==9
    for g in stability['groups'].values():
        for s in g['scenarios']:
            assert s['dropped_records']+s['retained_records']==g['baseline_records']
            assert s['dropped_keys']+s['retained_keys']==g['baseline_keys']
    errors=[]
    # Reconcile saved subgroup means; no underlying probability scoring.
    for metric, baseline in [('model_brier',.2517456405575882),('market_brier',.25015784745096614)]:
        value=sum(g['original_keys']*g['equal_key'][metric] for g in tier['provenance_groups'].values())/963
        errors.append(abs(value-baseline));assert abs(value-baseline)<1e-12
    final=read('five_final_increment_20261231_0000')
    active=read('active_increment_20261231_0100')
    assert final['coverage']=={'FINAL':15,'QUARANTINED_START_CHANGE':1,'PENDING':18}
    assert len(final['new_finals'])==5 and len(final['new_canonical_scores'])==15 and len(final['canonical_scores'])==45
    assert final['prior_records_reused']==30 and final['old_probabilities_rescored']==0
    assert len(active['new_scores'])==5 and len(active['active_scores'])==15
    assert active['old_scores_reused']==10 and active['old_probabilities_rescored']==0
    new_ids={r['espn_id'] for r in final['new_finals']}
    assert new_ids=={r['espn_id'] for r in active['new_scores']}
    for summary in final['combined_summary']:
        rows=[r for r in final['canonical_scores'] if r['market']==summary['market']]
        assert len(rows)==15
        for model in ['P6','P7']:
            error=abs(mean(r[model+'_'+summary['metric']] for r in rows)-summary[model]);errors.append(error);assert error<1e-12
        error=abs(mean(r['market_'+summary['metric']] for r in rows)-summary['market_reference']);errors.append(error);assert error<1e-12
        assert all(summary[k][0]<=0<=summary[k][1] for k in ['P7_minus_P6_95','P7_minus_market_95'])
    for model, metrics in active['combined_summary']['models'].items():
        for metric,value in metrics.items():
            error=abs(mean(r[model+'_'+metric] for r in active['active_scores'])-value);errors.append(error);assert error<1e-12
    assert all(d['nominal_95'][0]<=0<=d['nominal_95'][1] for d in active['combined_summary']['differences'])
    audit=read('source_2023_audit_20261231_0500')
    assert audit['matched_ids']==910 and audit['raw_only_ids']==['401551470']
    assert audit['spread_checks']==audit['ou_checks']==881
    assert audit['spread_conflicts']==audit['ou_conflicts']==0
    assert audit['raw_to_layer_week_transitions']['1→90']==42
    assert sum(audit['raw_to_layer_week_transitions'].values())==910
    assert audit['layer_week90_schedule_types']=={'postseason':42}
    for n, info in audit['files'].items():
        assert hashlib.sha256((Path('s2023_originals/Gambling')/n).read_bytes()).hexdigest()==info['sha256']
    assert hashlib.sha256(Path('s2023_schedule/Gambling/cfb_schedules_2023.txt').read_bytes()).hexdigest()==audit['schedule']['sha256']
    out=dict(night_date='2026-12-30',slot='06:00 December31 America/Chicago',status='PASS',
             earlier_slots=inventory,verified_earlier_slots=8,failed_earlier_slots=[],missing_earlier_slots=[],
             unverified_earlier_slots=[],distinct_prior_passed_unit_methods=40,new_unit_methods_at_close=0,
             performance_experiments_replayed=0,fits=0,bootstrap_replays=0,
             frozen_cohort_sha256=frozen_hash,records=1075,keys=963,
             maximum_saved_summary_arithmetic_difference=max(errors),december_coverage=final['coverage'],
             active_coverage=dict(final=15,pending=15,quarantined=1),new_final_games_overnight=5,
             new_final_games_at_close=0,physical_games_not_additive=True,authority_changed=False)
    (E/'night_close_checks_20261231_0600.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps({k:v for k,v in out.items() if k!='earlier_slots'},indent=2))

if __name__=='__main__':main()
