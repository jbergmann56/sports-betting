"""Read-only original input scope audit. No fitting or forecast reconstruction."""
import argparse,csv,hashlib,json
from pathlib import Path

def checked(path,pin):
 b=Path(path).read_bytes()
 if hashlib.sha256(b).hexdigest()!=pin:raise ValueError('Hash mismatch')
 return b

def binding(receipt,params,param_sha):
 if receipt['files']['parameters.json']!=param_sha or receipt['model_sha256']!=param_sha:raise ValueError('Parameter binding differs')
 if params['version']!='NCAAFB_BOWLS_SRS_PFPA_20261218_R1' or params['production']!='NO' or params['rows']!=274:raise ValueError('Wrong model scope')
 return dict(version=params['version'],training_rows=params['rows'],holdout_rows=receipt['holdout']['n'],is_p7_tuple_export=False)

def holdout_scope(rows):
 if len({r['id'] for r in rows})!=len(rows):raise ValueError('Duplicate holdout ID')
 y=[r for r in rows if r['year']=='2023']
 return dict(total_rows=len(rows),year2023_rows=len(y),columns=list(rows[0]),target_p7_2023_rows=415,
             dedicated_p7_seven_field_tuple_export=False,missing_target_rows_if_only_these_ids_used=415-len(y))

def audit(receipt,params,holdout,source_receipt,review):
 r=json.loads(checked(receipt,'5d1f6df9ed21e282c7f95b28acfe560adb426ad3a2d1936c471e60a8e26fff03'))
 pin='c24438cbf5e3bc4e5eee7f15e53016cc8a5abf42dd551a53fb2dd0f54766981e'
 p=json.loads(checked(params,pin));h=checked(holdout,r['files']['holdout.csv'])
 s=json.loads(checked(source_receipt,'e492f73a6cbe237f36eecb6cb5fd3b888fd8841f7c3a5f852b86ee3a1abc8bb9'))
 v=json.loads(checked(review,'d450f654f22592b5e44c93fc2cf28705645836d30650ec86cf8f67d4c0f8a0cb'))
 return dict(night='2026-12-27',item='N27-1',model_scope=binding(r,p,pin),holdout_scope=holdout_scope(list(csv.DictReader(h.decode('utf-8-sig').splitlines()))),
             research_finished=r['finished'],receipt_source_count=len(r['sources']),receipt_file_count=len(r['files']),
             sampled2023_source_observed=s['observed'],sampled2023_source_url=s['url'],sampled2023_source_body_sha256=s['sha256'],sampled_source_pin_matches_research=r['sources']['2023_8.json.receipt']=='e492f73a6cbe237f36eecb6cb5fd3b888fd8841f7c3a5f852b86ee3a1abc8bb9',
             newer_review=dict(version=v['version'],checked=v['checked'],reported_verified=v['verified'],reported_states=v['states'],latest_source=v['sources'][-1],
                               cohort_adopted=False,source_body_recovered=False),
             p7_tuple_export_recovered=False,features_regenerated=False,new_performance_computed=False)
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__)
 for k in ('receipt','params','holdout','source-receipt','review','output'):p.add_argument('--'+k,required=True)
 a=p.parse_args();r=audit(a.receipt,a.params,a.holdout,a.source_receipt,a.review);Path(a.output).write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
