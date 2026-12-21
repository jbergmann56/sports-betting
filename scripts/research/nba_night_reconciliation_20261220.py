"""Cross-artifact verification of the December20 NBA research night.

Accepts GitHub-retrieved text and compare metadata. No private source access.
"""
import hashlib
import json
import math

ROOT='docs/research/nba/night-20261220/'
SLOTS=('2200','2300','0000','0100','0200','0300','0400','0500')
ARTIFACTS={
 '2200':('EARLY_SEASON_2200.json','nba_early_season_boundary_check.py'),
 '2300':('SOURCE_FOLD_AUDIT_2300.json','nba_source_fold_summary_audit.py'),
 '0000':('NOVEMBER_COHORT_0000.json','nba_november_cohort_audit.py'),
 '0100':('NOVEMBER_PARAMETER_0100.json','nba_november_parameter_replay.py'),
 '0200':('NOVEMBER_HISTORY_0200.json','nba_november_history_features.py'),
 '0300':('NOVEMBER_OUTCOME_0300.json','nba_november_outcome_coverage.py'),
 '0400':('NOVEMBER_RETROSPECTIVE_0400.json','nba_november_retrospective.py'),
 '0500':('NOVEMBER_INFLUENCE_0500.json','nba_november_influence.py')}


def digest(text): return hashlib.sha256(text.encode()).hexdigest()


def audit(contents,compare):
    checks=[]
    def require(condition,label):
        if not condition: raise ValueError(label)
        checks.append(label)
    paths={f['filename'] for f in compare['files']}
    require(paths==set(contents),'All changed files retrieved exactly')
    require(len(paths)==33 and compare['total_commits']==33,'Preclose change count')
    require(all(p.startswith(('docs/research/','scripts/research/')) for p in paths),'Research-only scope')
    require(compare['commits'][0]['sha']=='0d7399dc5d674cf7b0034c55abe696cc158a8994','Plan recorded in first commit')
    require(ROOT+'PLAN.md' in contents,'Opening plan present')
    data={}
    for slot,(artifact,script) in ARTIFACTS.items():
        report=contents[ROOT+'CHECKPOINT_'+slot+'.md']
        require(bool(report.strip()),'Checkpoint '+slot+' present')
        source=contents['scripts/research/'+script];raw=contents[ROOT+artifact]
        require(digest(source) in report,'Script hash linked '+slot)
        require(digest(raw) in report,'Aggregate hash linked '+slot)
        data[slot]=json.loads(raw)
    early,source,cohort,param,history,outcome,perf,influence=(data[s] for s in SLOTS)
    require(early['feature_checks']==432 and early['passed'],'Opening synthetic feature coverage')
    require(early['initial_hypothesis_test']['supported'] is False and early['initial_hypothesis_test']['mismatched_model_feature_values']==11,'Rejected reset hypothesis preserved')
    require(source['summary_checks']['metric_rows']==30 and source['summary_checks']['reported_game_count']==6276,'Historical summary population distinct')
    require(source['original_fit_selection_timestamp_recovered'] is False,'Original fit provenance remains unresolved')
    require(cohort['paired_game_capture_observations']==36 and cohort['repeated_game_captures_removed']==19 and cohort['unique_selected_games']==17,'November deduplication identity')
    require(cohort['selected_date_counts']=={'2026-11-22':7,'2026-11-23':10},'Fixed two-date population')
    candidates=cohort['selected_game_manifest'];keys={c['opaque_game_sha256'] for c in candidates}
    require(len(candidates)==len(keys)==17,'Unique candidate identities')
    require(cohort['minimum_prior_team_games']==14 and cohort['maximum_prior_team_games']==18,'Early-season coverage limits retained')
    manifest_sha=digest(contents[ROOT+'NOVEMBER_COHORT_0000.json'])
    for slot,field in [('0100','selection_manifest_sha256'),('0200','manifest_sha256'),('0300','selection_manifest_sha256'),('0400','selection_manifest_sha256'),('0500','selection_manifest_sha256')]:
        require(data[slot][field]==manifest_sha,'Same cohort manifest '+slot)
    require(len({v['archive_sha256'] for v in (cohort,param,history,outcome,perf,influence)})==1,'Same original archive throughout')
    require(len({v['database_sha256'] for v in (outcome,perf,influence)})==1,'Same outcome database throughout')
    require(param['forecast_checks']==param['passed_checks']==102 and param['imputed_feature_uses']==0,'Parameter replay coverage')
    require(history['primary_with_frozen_r3_overlay']['checks']==history['primary_with_frozen_r3_overlay']['passed']==952,'Primary feature reconstruction coverage')
    require(history['control_omitting_frozen_r3_overlay']['passed']==935,'Incomplete-overlay control preserved')
    require(history['control_omitting_frozen_r3_overlay']['mismatches']['r3']['elo_diff_home']['failures']==17,'Control differences localized to Elo')
    require(outcome['passed'] is False and outcome['eligible_result_joins']==16,'Strict 03:00 failed gate preserved')
    require({c['opaque_game_sha256'] for c in outcome['candidate_manifest']}==keys,'No outcome-based cohort replacement')
    require(perf['included_games']==17 and perf['excluded_games']==0 and perf['strict_exact_name_joins']==16 and perf['preregistered_result_only_identity_joins']==1,'Explicit final result coverage')
    exception=outcome['unadmitted_identity_exception_diagnostics'][0];mapping=perf['identity_mapping']
    require(exception['opaque_game_sha256']==mapping['candidate_sha256'] and exception['proposed_espn_event_id']==mapping['event_id'] and mapping['feature_history_changed'] is False,'Event-bound mapping preserves frozen history')
    require(outcome['verified_original_receipts']==perf['verified_original_receipts'] and len(perf['verified_original_receipts'])==2,'Same original official receipts')
    require(influence['baseline_0400_sha256']==digest(contents[ROOT+'NOVEMBER_RETROSPECTIVE_0400.json']),'Influence baseline fingerprint')
    require(influence['diagnostics']['full']==perf['overall'],'Influence baseline metrics identical')
    require(influence['diagnostics']['leave_one_game_out']['comparisons']==17 and influence['diagnostics']['leave_one_date_out']['comparisons']==2,'All preregistered deletions included')
    require(all(v['new_certified_oos_games']==0 for v in (cohort,param,history,outcome,perf,influence)),'No fabricated OOS admission')
    require(influence['new_evaluation_games']==0,'Sensitivity adds no independent games')
    for model in ('r3','r4'):
        for field in ('margin_mae','total_mae','ml_brier','ml_logloss','margin_rmse','total_rmse'):
            if field.endswith('rmse'):
                weighted=math.sqrt(sum(v['n']*v['models'][model][field]**2 for v in perf['by_date'].values())/17)
            else:
                weighted=sum(v['n']*v['models'][model][field] for v in perf['by_date'].values())/17
            require(abs(weighted-perf['overall']['models'][model][field])<1e-12,'Date weighted '+model+' '+field)
    return {'validation_class':'PUBLIC_NIGHT_ARTIFACT_RECONCILIATION','night_id':'20261220',
            'verified_preclose_checkpoints':list(SLOTS),'verified_preclose_slots':8,
            'preclose_commits':33,'preclose_changed_files':33,'checks_passed':len(checks),'checks':checks,
            'new_november_evaluated_games_this_night':17,'earlier_december_evaluated_games':28,
            'unique_selected_game_identities_across_separate_cohorts':45,'pooled_performance_computed':False,
            'new_primary_november_feature_checks':952,'new_primary_november_forecast_checks':102,
            'earlier_december_feature_checks':1568,'earlier_december_forecast_checks':168,
            'formal_tasks_completed_by_this_audit':0,'certified_untouched_oos_games':0,
            'preserved_strict_failed_gate':'03:00 exact-name outcome gate16/17; explicit mapping at04:00',
            'content_sha256':{p:digest(c) for p,c in sorted(contents.items())},'passed':True}


def validate(contents,compare):
    result=audit(contents,compare)
    if result!=audit(contents,compare): raise AssertionError('Reconciliation repeatability failed')
    bad=dict(contents);p=ROOT+'NOVEMBER_INFLUENCE_0500.json';v=json.loads(bad[p]);v['candidate_games']=18
    bad[p]=json.dumps(v)
    try: audit(bad,compare)
    except ValueError: pass
    else: raise AssertionError('Altered aggregate accepted')
    bad=dict(contents);del bad[ROOT+'CHECKPOINT_0300.md']
    try: audit(bad,compare)
    except ValueError: pass
    else: raise AssertionError('Missing failed checkpoint accepted')
    result['tests']={'repeatability':True,'altered_aggregate_rejected':True,'missing_checkpoint_rejected':True}
    return result
