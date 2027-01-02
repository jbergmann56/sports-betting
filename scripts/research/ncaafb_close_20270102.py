"""Once-counted January 1 closing invariants; no experiment or unit-suite replay."""
import ast,hashlib,json
from collections import Counter
from pathlib import Path
def sha(b):return hashlib.sha256(b).hexdigest()
def main():
 rows=json.loads(Path('jan1_close_reads_private.json').read_text());assert len(rows)==23
 by={r['path']:r['content'] for r in rows};e=[json.loads(r['content']) for r in rows[8:16]]
 methods=[]
 for r in rows[16:]:
  for c in ast.walk(ast.parse(r['content'])):
   if isinstance(c,ast.ClassDef):
    methods += [r['path']+'::'+c.name+'::'+f.name for f in c.body if isinstance(f,ast.FunctionDef) and f.name.startswith('test_')]
 assert len(methods)==len(set(methods))==29
 pins={}
 def pin(path,want):
  b=Path(path).read_bytes();assert sha(b)==want,path;pins[Path(path).name]={'bytes':len(b),'sha256':want}
 for n,h in e[0]['hashes'].items():pin('n01_review/'+n,h)
 for n,v in e[1]['original_hashes'].items():pin('n01_source/'+n,v['sha256'])
 pin('authority1_originals/Gambling/GAMBLING_RECOVERED_AUTHORITIES_EXISTING_MODELS_20261117.zip',e[3]['outer']['sha256'])
 pin('authority1_football.zip',e[3]['football']['sha256'])
 pin('feature2_originals/Gambling/GAMBLING_DAILY_FEATURE_SOURCE_REPRO_20261112.zip',e[4]['package']['sha256'])
 pin(str(next(Path('nov2_3_originals').rglob('*.zip'))),e[5]['original_archive']['sha256'])
 pin(str(next(Path('continuous4_originals').rglob('*.zip'))),e[6]['archive']['sha256'])
 pin(str(next(Path('slope5_originals').rglob('*.zip'))),e[7]['archive']['sha256'])
 assert e[1]['coverage']=={'FINAL':22,'QUARANTINED':1,'PENDING':11}
 assert dict(Counter(x['state'] for x in e[1]['dispositions']))==e[1]['coverage']
 assert e[0]['states']==e[1]['active_review_coverage']=={'FINAL':22,'IDENTITY_OR_START_CHANGED':1,'PENDING':8}
 assert e[1]['prior_final_scores_unchanged']==22 and not e[1]['new_final_ids']
 assert e[4]['football_manifest_verified']==70 and len(e[4]['recovered_dependencies'])==2
 assert e[5]['original_archive']['manifest_matches']==23 and e[5]['byte_identical_members']==20
 diffs=e[5]['compared_outputs'];assert all(v['null_pattern_changes']==v['other_text_changes']==0 for v in diffs.values())
 maxdiff=max(float(v) for f in diffs.values() for v in f['maximum_absolute_numeric_difference'].values());assert maxdiff<=1.7e-13
 assert e[6]['posterior']['rows']==14400 and abs(e[6]['posterior']['weight_sum']-1)<1e-12
 assert len(e[7]['previously_missing_restored'])==len(e[7]['shared_members_byte_identical'])==4
 out={'night':'2027-01-01','slot_date':'2027-01-02','slot':'06:00','earlier_reports_verified':8,'earlier_evidence_verified':8,'test_sources_verified':7,
 'branch_artifacts':{r['path']:sha(r['content'].encode()) for r in rows},'original_source_pins':pins,'unique_test_methods':methods,'distinct_methods_tonight':29,'new_close_unit_methods':0,'previous_night_methods_excluded':38,
 'expected_slots':['22:00','23:00','00:00','01:00','02:00','03:00','04:00','05:00','06:00'],'missing_or_unverified_earlier_slots':[],'failed_report_slots':[],
 'access_failure':'00:00 November12ZIP transfer HTTP401 before bytes; byte recovery succeeded02:00; historical failure retained',
 'p6_p7_coverage':e[1]['coverage'],'active_coverage':e[1]['active_review_coverage'],'new_unique_finals_tonight':0,'new_scores_tonight':0,'fits_tonight':0,'bootstrap_replays_tonight':0,
 'maximum_original_recovery_numeric_difference':maxdiff,'closing_invariants':'PASS','authority_changed':False}
 baselines=json.loads(Path('jan1_close_baselines_verified_private.json').read_text());assert len(baselines)==3 and all(r['unchanged'] and isinstance(r['content'],str) for r in baselines)
 out['baseline_artifacts_unchanged_since_opening']={r['path']:sha(r['content'].encode()) for r in baselines}
 out['root_inventory']={'entries':42,'complete':True,'latest_review':'postseason_w8_review_20261231T140543678179Z','new_pointer_at_close':False}
 out['closing_lookup_note']='Local alias frozen_n30_input.csv is not a branch path (404); canonical single_state_frozen_20261230_0300.csv fetched at opening/current refs and matched.'
 Path('docs/research/ncaafb/evidence/overnight_close_20270102.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({k:v for k,v in out.items() if k not in ['branch_artifacts','original_source_pins','unique_test_methods']},indent=2))
if __name__=='__main__':main()
