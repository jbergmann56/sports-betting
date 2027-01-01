"""Once-counted close: hash/coverage/saved-score invariants, no experiments rerun."""
import ast,csv,json,hashlib
from pathlib import Path
from collections import Counter

def sha(b):return hashlib.sha256(b).hexdigest()
def main():
    root=Path('close6_verified') if Path('close6_verified').exists() else Path('.')
    outpath=Path('docs/research/ncaafb/evidence/night_close_checks_20270101_0600.json')
    if Path('close6_inventory.json').exists():inventory=json.loads(Path('close6_inventory.json').read_text())
    else:inventory=json.loads(outpath.read_text())['verified_prior_slots']
    e=root/'docs/research/ncaafb/evidence'
    read=lambda f:json.loads((e/f).read_text())
    methods=set();verified=[]
    for x in inventory:
        files={k:(root/x[k]).read_bytes() for k in ['report','test','evidence']}
        ids=[]
        for c in ast.parse(files['test'].decode()).body:
            if isinstance(c,ast.ClassDef):ids.extend(x['test']+'::'+c.name+'::'+m.name for m in c.body if isinstance(m,ast.FunctionDef) and m.name.startswith('test_'))
        assert len(ids)==x['expected_tests'] and not methods.intersection(ids)
        methods.update(ids)
        assert files['report'].decode().startswith('Tonight’s analysis plan')
        hashes={k+'_sha256':sha(v) for k,v in files.items()}
        for k,h in hashes.items():
            if k in x:assert x[k]==h
        verified.append({**{k:x[k] for k in ['slot','commit','report','test','evidence','expected_tests']},**hashes,'distinct_methods':ids})
    assert len(verified)==8 and len({s['slot'] for s in verified})==8 and len(methods)==38
    p=read('seven_final_increment_20270101_0000.json');oldp=read('five_final_increment_20261231_0000.json')
    a=read('active_seven_increment_20270101_0100.json');olda=read('active_increment_20261231_0100.json')
    assert p['canonical_scores'][:45]==oldp['canonical_scores'] and a['active_scores'][:15]==olda['active_scores']
    newids={r['espn_id'] for r in p['new_finals']};assert len(newids)==7
    assert {r['espn_id'] for r in a['new_scores']}==newids
    assert len(p['new_canonical_scores'])==21 and len(p['canonical_scores'])==66
    assert len(a['active_scores'])==22 and len(a['new_scores'])==7
    assert {r['espn_id'] for r in p['canonical_scores']}=={r['espn_id'] for r in a['active_scores']}
    assert p['coverage']=={'FINAL':22,'QUARANTINED_START_CHANGE':1,'PENDING':11}
    assert a['coverage']=={'final':22,'pending':8,'quarantined':1}
    assert p['old_probabilities_rescored']==a['old_probabilities_rescored']==0
    errors=[]
    for s in p['combined_summary']:
        rows=[r for r in p['canonical_scores'] if r['market']==s['market']]
        assert len(rows)==22
        for field,label in [('P6','P6'),('P7','P7'),('market','market_reference')]:
            mean=sum(r[field+'_'+s['metric']] for r in rows)/22;errors.append(abs(mean-s[label]))
    for model,metrics in a['combined_summary']['models'].items():
        for metric,value in metrics.items():errors.append(abs(sum(r[model+'_'+metric] for r in a['active_scores'])/22-value))
    assert max(errors)<1e-12
    cohort=(e/'single_state_frozen_20261230_0300.csv').read_bytes()
    normalized=cohort.replace(b'\r\n',b'\n');original_crlf=normalized.replace(b'\n',b'\r\n')
    assert sha(normalized)=='79bf10163be79170ff4a93a68c89e2248e993c8b26762dca92b26ed65255b02c'
    git_blob=hashlib.sha1(b'blob '+str(len(normalized)).encode()+b'\0'+normalized).hexdigest()
    assert git_blob=='3ae01a35e5907becf662514faa7662684b505cb2'
    assert sha(original_crlf)=='a93b703e77149c9575bf87c147d43102f8a100adcdf033f456639f50e03664e8'
    local_original=Path('docs/research/ncaafb/evidence/single_state_frozen_20261230_0300.csv')
    if local_original.exists():assert local_original.read_bytes().replace(b'\r\n',b'\n')==normalized
    rows=list(csv.DictReader(cohort.decode().splitlines()));assert len(rows)==1075 and len({r['game_key'] for r in rows})==963
    j=read('joint_input_coverage_20270101_0200.json');m=read('master_2023_crosswalk_20270101_0300.json');w=read('ml_workbook_receipts_20270101_0400.json');t=read('validation_tracker_membership_20270101_0500.json');v=read('source_version_parity_20261231_2200.json')
    assert [j['population']['groups'][k]['complete'] for k in ['spread4','spread6','total2']]==[809,0,697]
    assert len(j['memberships'])==910 and len({r[0] for r in j['memberships']})==910
    assert m['comparisons']['reconstructed']['numeric_difference_count']==0
    assert m['comparisons']['authoritative']['numeric_difference_count']==293
    assert m['comparisons']['authoritative']['max_absolute_numeric_difference']=='6E-15'
    assert len(w['sheets'])==6 and not w['archive']['core_properties_present'] and not w['membership_header_markers']
    assert all(w['summary_arithmetic_checks'].values())
    assert t['history_rows']==t['history_unique_ids']==41 and len(t['matched_2023'])==15 and len(t['register_rows'])==4
    assert not any(t['register_timing_coverage'].values()) and not t['duplicate_ids']
    pins=[('n31_originals/Gambling/'+n,z['sha256']) for n,z in v['sources'].items()]
    pins += [('master3_originals/Gambling/'+z['filename'],z['sha256']) for k,z in m['files'].items() if k!='layer']
    pins += [('workbook4_originals/Gambling/'+w['source']['filename'],w['source']['sha256']),('tracker5_originals/'+t['source']['filename'],t['source']['sha256'])]
    source_checks=[]
    for path,pin in pins:
        if Path(path).exists():assert sha(Path(path).read_bytes())==pin;status='PASS'
        else:status='ORIGINAL_NOT_LOCAL'
        source_checks.append({'file':Path(path).name,'sha256':pin,'check':status})
    result={'input_head':'08685db24e805a47ec31c81fda96eee207436498','github_files_read':29,'night_date':'2026-12-31','close_slot_chicago':'2027-01-01T06:00:00-06:00','verified_prior_slots':verified,'distinct_unit_methods':38,'closing_new_unit_methods':0,'prior_night_tests_counted':0,'failed_missing_unverified_prior_report_slots':[],
      'source_checks':source_checks,'unique_added_physical_finals':7,'new_final_ids':sorted(newids),'p6p7_new_canonical_scores':21,'p6p7_old_records_unchanged':45,'active_new_scores':7,'active_old_records_unchanged':15,'p6p7_coverage':p['coverage'],'active_coverage':a['coverage'],
      'saved_score_mean_checks_pass':True,'max_absolute_saved_score_mean_difference':max(errors),'frozen_cohort_original_crlf_sha256':sha(original_crlf),'frozen_cohort_github_lf_sha256':sha(normalized),'frozen_cohort_git_blob_sha1':git_blob,'cohort_serialization_rule':'Git LF bytes equal original CRLF bytes after line-ending conversion only; no value changes','historical_records':1075,'historical_keys':963,'performance_experiments_rerun':0,'bootstrap_draws_at_close':0,'probabilities_rescored_at_close':0,'new_holdout_games_certified':0,'original_execution_verified':False,'authority_changed':False}
    outpath.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k!='verified_prior_slots'},indent=2))
if __name__=='__main__':main()
