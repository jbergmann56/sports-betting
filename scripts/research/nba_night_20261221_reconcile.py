"""Reconcile verified public research evidence for the December21 night."""
import copy
import hashlib
import json
import math

PINS={
 'DEC14_SOURCE_2200.json':'70b85f6b0c9e09a14acbd08a956bcd1f65eff03a7b5c11f7b1cf2dced2ad7d95',
 'DEC14_PARAMETER_2300.json':'ffc0b005ea4afbbb3bce5df9add7a9f459167e64135fe5f86e1113adbf458fdb',
 'DEC14_HISTORY_0000.json':'d88ae3d53340056c1f0c051f16852a5c4f1ac8119205f76cfa7c1d574b1590f6',
 'DEC14_OUTCOMES_0100.json':'3375c742e2d2b1a41b38cab85f04929b8ab615f710029f41066b60f978a7e7be',
 'DEC14_COMPARISON_0200.json':'7402082c20892438c4108f9b527e44929dd62bb2a1205f496fe013554a82c372',
 'DEC14_SENSITIVITY_0300.json':'de0a33d108c23b248271e64fc9772fa4f1c276873ee2826763bff0ed900b7ff0',
 'BRIDGE_RECHECK_0400.json':'6be5349a7762bc0bd2241ea67d7ece7b3f5e4025d20d2fc9374087e76132c75e',
 'EARLY_SEASON_INVENTORY_0500.json':'ce9d18810cc2d2f0dff47e0014c0ae5a87e0387c07f7e575dfabdab7cec2fc13'}
SLOTS=('2200','2300','0000','0100','0200','0300','0400','0500')


def sha(raw): return hashlib.sha256(raw).hexdigest()


def reconcile(inputs):
    checks=[]
    def require(value,label):
        if not value: raise ValueError(label)
        checks.append(label)
    require(set(inputs['artifacts'])==set(PINS),'exact eight-artifact population')
    data={}
    for name,pin in PINS.items():
        raw=inputs['artifacts'][name].encode()
        require(sha(raw)==pin,'original hash '+name)
        d=json.loads(raw);data[name]=d
        require(d['passed'] is True,'completed audit '+name)
        require(d['new_certified_oos_games']==0,'no OOS admission '+name)
        require(bool(d['tests']),'recorded tests '+name)
    require(set(inputs['checkpoints'])==set(SLOTS),'all eight prior slots present')
    for slot in SLOTS:
        require(len(inputs['checkpoints'][slot])>1000,'substantive checkpoint '+slot)
    require('N21-01' in inputs['plan'] and 'N21-05' in inputs['plan'],'opening plan present')
    require(inputs['policy_blob']=='730b27d89aff1a7b4d5c8f6143f56fd3c1e13f40','canonical reporting policy unchanged')
    require(len(inputs['ci'])==8 and len({r['head'] for r in inputs['ci']})==8,'eight unique prior checkpoint heads')
    for run in inputs['ci']:
        require({c['name'] for c in run['checks']}=={'Research path guard','Verify repository contracts'},'CI pair '+run['head'])
        for c in run['checks']:
            require(c['head_sha']==run['head'] and c['status']=='completed' and c['conclusion']=='success',c['name']+' '+run['head'])
    s,p,h,o,c,z,b,e=[data[n] for n in PINS]
    ids={x['candidate_sha256'] for x in s['candidates']}
    require(len(ids)==s['paired_games']==11,'fixed eleven source identities')
    require(s['slate_offered_quotes_verified']==66,'all selected source quotes linked')
    require(s['history_rows']==h['history_rows']==10594,'history row consistency')
    require(s['history_last']==h['history_last']=='2026-12-13','strict prior history cutoff')
    require(s['recorded_finished_equals_started'] is True,'known finish clock caveat retained')
    require(p['source_manifest_sha256']==h['source_manifest_sha256']==c['source_manifest_sha256']==z['source_manifest_sha256']==PINS['DEC14_SOURCE_2200.json'],'shared source selection pin')
    require(p['forecast_checks']==p['passed_forecast_checks']==66,'66 forecast values reproduced')
    require(p['imputed_feature_uses']==0,'no median imputation')
    require(h['primary_with_frozen_r3_overlay']['checks']==h['primary_with_frozen_r3_overlay']['passed']==616,'616 distinct features reproduced')
    require(all(g['max_absolute_difference']==0 for g in h['primary_with_frozen_r3_overlay']['groups']),'exact feature parity')
    require(h['control_omitting_frozen_r3_overlay']['passed']==605,'11 omitted-overlay control failures')
    require(h['correction_history_rows_changed']==82,'original correction overlay retained')
    require({i['opaque_game_sha256'] for i in o['candidate_manifest']}==ids,'outcome identity equality')
    require(o['eligible_result_joins']==11 and all(i['eligible_for_retrospective_outcome_join'] for i in o['candidate_manifest']),'all eleven final receipts admitted')
    require(c['coverage_manifest_sha256']==z['coverage_manifest_sha256']==PINS['DEC14_OUTCOMES_0100.json'],'shared outcome pin')
    require(c['database_sha256']==o['database_sha256']==z['database_sha256']==b['database_sha256'],'shared private database identity')
    require(c['included_games']==c['candidate_games']==11 and c['excluded_games']==0,'complete paired evaluation')
    require(c['new_retrospective_evaluation_games']==11,'only eleven newly evaluated identities')
    require(z['new_evaluation_games']==b['new_evaluation_games']==e['new_evaluation_games']==0,'later diagnostics add no games')
    require(z['baseline_sha256']==PINS['DEC14_COMPARISON_0200.json'],'sensitivity baseline fingerprint')
    require(z['diagnostics']['full']==c['overall'],'full metric replay exact')
    for m in ('r3','r4'):
        v=c['overall']['models'][m]
        require(all(math.isfinite(x) for x in v.values()),'finite metrics '+m)
    for key in ('total_mae','total_rmse','total_bias'):
        require(c['overall']['models']['r3'][key]==c['overall']['models']['r4'][key],'equal totals '+key)
    loo=z['diagnostics']['leave_one_game_out']
    require(loo['comparisons']==11 and loo['remaining_n']==10,'eleven overlapping deletion subsets')
    for name,expected in [('margin_mae',(8,3)),('margin_rmse',(9,2)),('ml_brier',(11,0)),('ml_logloss',(11,0))]:
        v=loo['metrics'][name]
        require((v['r3_lower'],v['r4_lower'])==expected and v['tied_within_1e_12']==0,'deletion direction '+name)
    require(b['bridge_games']==sum(b['bridge_date_counts'].values())==47,'47 bridge input rows')
    require(b['key_status_counts']=={'matched':14,'missing':33},'bridge keys unchanged')
    require(b['matched_equal_scores']==14 and b['matched_score_conflicts']==0,'metadata content equality')
    require(b['provider_receipt_verified_games']==0 and b['matched_normalized_provenance_issue_counts']=={'missing_provider_team_ids':14},'bridge provenance limitation retained')
    require(e['unique_physical_games']==17 and e['primary_game_captures']==36 and e['primary_repeated_game_captures']==19,'earlier November duplicate accounting')
    require(e['mirrored_game_captures']==10,'native mirror adds no identities')
    require(e['unique_coverage']['team_bins']=={'zero':0,'one_to_nine':0,'exactly_ten':0,'eleven_plus':34},'zero early regime forecast coverage')
    require(e['training_reference_rows_used_as_forecasts']==0,'training rows excluded from saved forecast evidence')
    require(e['archive_sha256']==h['archive_sha256']==p['coefficient_archive_sha256'],'shared original archive pin')
    return {'night_id':'20261221','evidence_class':'PUBLIC_CROSS_ARTIFACT_CLOSING_RECONCILIATION',
            'passed':True,'checks_passed':len(checks),'check_labels':checks,'artifact_sha256':PINS,
            'opening_plan_sha256':sha(inputs['plan'].encode()),
            'checkpoint_sha256':{s:sha(v.encode()) for s,v in inputs['checkpoints'].items()},
            'ci_evidence':inputs['ci'],'canonical_reporting_blob':inputs['policy_blob'],
            'verified_prior_slots':list(SLOTS),'verified_prior_ci_checks':16,
            'new_retrospective_games_this_night':11,'new_forecast_values_reproduced':66,
            'new_distinct_feature_values_reproduced':616,'existing_total_retrospective_games':56,
            'new_certified_oos_games':0,'full_primary_comparison':c['overall'],
            'bridge_status':{'metadata_matches':14,'missing_exact_keys':33,'provider_receipt_verified':0},
            'early_season_saved_forecast_candidates':0,'formal_tasks_newly_completed':0}


def validate(inputs):
    r=reconcile(inputs)
    assert r==reconcile(inputs)
    bad=[]
    x=copy.deepcopy(inputs);x['artifacts']['DEC14_COMPARISON_0200.json']+=' ';bad.append(x)
    x=copy.deepcopy(inputs);del x['checkpoints']['2300'];bad.append(x)
    x=copy.deepcopy(inputs);x['ci'][0]['checks'][0]['conclusion']='failure';bad.append(x)
    for x in bad:
        try: reconcile(x)
        except ValueError: pass
        else: raise AssertionError('Evidence drift accepted')
    r['tests']={'repeatability':True,'negative_evidence_drift_rejections':len(bad)}
    return r
