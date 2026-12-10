#!/usr/bin/env python3
"""Read-only archived NCAAFB feature replay and outcome-invariance acceptance checks.

No model fitting, quote refresh, source entry point, scorer or original writer runs.
Requires NumPy and pandas. Inputs remain outside Git. Output must be a new file.
"""
import argparse, tempfile
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--source-dir', required=True)
parser.add_argument('--out')
args=parser.parse_args()
from pathlib import Path
import hashlib,zipfile
src=Path(args.source_dir)
def require(condition, message):
    if not condition: raise ValueError(message)
expected={
 'GAMBLING_DAILY_FEATURE_AUDIT_V6_20261117.zip':'9964339ac83eb3d285faae393b017a640c5d53c86c6adb8799ae3757fb2b08b1',
 'GAMBLING_DAILY_FEATURE_SOURCE_REPRO_20261112.zip':'77d7637777806501e8bf47b62003e7d48864d85bf0a4cd63ee5e23287f2ac46a',
 'GAMBLING_ROLLING_AUTHORITATIVE_QUOTES_AND_SCORES.zip':'d48390447e7450de5b90a76e8071ac668145dcdc6bd5acefbc771ae0bb5144bf'}
for name,digest in expected.items():
    require(hashlib.sha256((src/name).read_bytes()).hexdigest()==digest,'SOURCE_HASH_MISMATCH: '+name)
work=tempfile.TemporaryDirectory()
P=Path(work.name)
with zipfile.ZipFile(src/'GAMBLING_DAILY_FEATURE_AUDIT_V6_20261117.zip') as z:
    for n in ['daily_features/other_sports.py','daily_features/source.py','daily_features/data/ncaafb_2026_fbs_schedule_frozen_week10.csv','daily_features/data/ncaafb_week11_golden.csv']:
        (P/Path(n).name).write_bytes(z.read(n))
with zipfile.ZipFile(src/'GAMBLING_ROLLING_AUTHORITATIVE_QUOTES_AND_SCORES.zip') as z:
    for n in ['NCAAFB_20261117_134423Z_WEEK12_RESEARCH/research_features/schedule_with_archived_finals.csv','NCAAFB_20261117_134423Z_WEEK12_RESEARCH/research_features/features_weeks8_12.csv','NCAAFB_20261117_134423Z_WEEK12_RESEARCH/research_features/weekly_ratings.csv']:
        (P/Path(n).name).write_bytes(z.read(n))
with zipfile.ZipFile(src/'GAMBLING_DAILY_FEATURE_SOURCE_REPRO_20261112.zip') as z:
    n='GAMBLING_DAILY_FEATURE_SOURCE_REPRO_20261112/NCAAFB/nov02_production_feature_rebuild/inputs/evidence/replay.py'
    (P/'original_replay.py').write_bytes(z.read(n))
import ast,json,hashlib,io,zipfile,os
from pathlib import Path
import numpy as np,pandas as pd
fields=['SlopeDiff','PFPA_Total','Z'];h=lambda b:hashlib.sha256(b).hexdigest()
namespace={'np':np,'pd':pd}
mod=ast.parse((P/'other_sports.py').read_text());node=next(n for n in mod.body if isinstance(n,ast.FunctionDef) and n.name=='compute_cfb_features');exec(compile(ast.Module(body=[node],type_ignores=[]),'<recovered compute_cfb_features>','exec'),namespace);compute=namespace['compute_cfb_features']
base=pd.read_csv(P/'ncaafb_2026_fbs_schedule_frozen_week10.csv');s=pd.read_csv(P/'schedule_with_archived_finals.csv');ref=pd.read_csv(P/'features_weeks8_12.csv');gold=pd.read_csv(P/'ncaafb_week11_golden.csv')
def errors(a,b,cols=fields):
 require(set(a.game_id)==set(b.game_id), 'Comparison coverage mismatch')
 c=a[['game_id']+cols].merge(b[['game_id']+cols],on='game_id',suffixes=('_a','_b'),validate='one_to_one');return {'n':len(c),'max_error':{f:float(np.max(abs(c[f+'_a']-c[f+'_b']))) for f in cols}}
a,r=compute(s,12);g,_=compute(base,11)
out={'research_state':'DESCRIPTIVE_FEATURE_IMPLEMENTATION_AUDIT','source_file_hashes':{p.name:h(p.read_bytes()) for p in sorted(P.iterdir()) if p.suffix in ('.py','.csv') and p.name!='check.py'},'baseline_rows':len(base),'baseline_prior_complete':bool(base.loc[base.week<=10,'completed'].all()),'baseline_future_incomplete':bool((~base.loc[base.week>=11,'completed']).all()),'week11_golden':errors(g,gold),'week12_all_features':errors(a,ref),'week12_rows':errors(a[a.week==12],ref[ref.week==12]),'score_invariance':[]}
for wk in range(8,13):
 # Mutate only outcomes, preserving identities and scheduled population. No source file is changed.
 m=s.copy();mask=m.week>=wk;m.loc[mask,'away_points']=97.;m.loc[mask,'home_points']=3.;m.loc[mask,'completed']=True
 b,_=compute(m,12);e=errors(a[a.week<=wk],b[b.week<=wk]);e['perturb_from_week']=wk;e['mutated_rows']=int(mask.sum());out['score_invariance'].append(e)
 # comparison tolerance includes linear algebra roundoff
 require(max(e['max_error'].values())<1e-10, 'Current/future score leakage')
# Positive control: a prior result should affect Week12 features.
m=s.copy();i=m[m.week==11].index[0];m.loc[i,'away_points']+=10.;b,_=compute(m,12);out['prior_score_positive_control']=errors(a[a.week==12],b[b.week==12]);require(max(out['prior_score_positive_control']['max_error'].values())>1e-6, 'Positive control failed')
out['prior_week_schedule_time_order']={}
for wk in range(8,13):
 prior=s[(s.week<wk)&s.completed];cur=s[s.week==wk];latest=pd.to_datetime(prior.start_date,utc=True).max();earliest=pd.to_datetime(cur.start_date,utc=True).min();out['prior_week_schedule_time_order'][str(wk)]={'prior_latest_scheduled_start':latest.isoformat(),'target_earliest_scheduled_start':earliest.isoformat(),'prior_starts_before_targets':bool(latest<earliest)}
# Cross-check frozen baseline bytes against original Week11 build schedule.
with zipfile.ZipFile(src/'GAMBLING_DAILY_FEATURE_SOURCE_REPRO_20261112.zip') as z:
 n='GAMBLING_DAILY_FEATURE_SOURCE_REPRO_20261112/NCAAFB/nov08_week11_rollforward/results/schedule_through_week10.csv';orig=pd.read_csv(io.BytesIO(z.read(n)));cols=['game_id','week','a','h','neutral_site','away_points','home_points','completed','start_date']
 aa=base[cols].sort_values('game_id').reset_index(drop=True);bb=orig[cols].sort_values('game_id').reset_index(drop=True)
 out['original_week11_schedule']={'path':n,'sha256':h(z.read(n)),'rows':len(orig),'all_compared_cells_equal':bool(aa.fillna('<NA>').equals(bb.fillna('<NA>'))),'columns':cols}
 require(out['original_week11_schedule']['all_compared_cells_equal'], 'Baseline identity mismatch')
require(max(out['week11_golden']['max_error'].values())<1e-8, 'Week11 parity')
require(max(out['week12_all_features']['max_error'].values())<1e-8, 'Week12 parity')
out['versions']={'numpy':np.__version__,'pandas':pd.__version__}
require(out['week11_golden']['n']==241, 'Week11 coverage')
require(out['week12_all_features']['n']==307, 'Full feature coverage')
require(out['week12_rows']['n']==66, 'Week12 coverage')
require(all(x['prior_starts_before_targets'] for x in out['prior_week_schedule_time_order'].values()), 'Scheduled week chronology')
if args.out:
    with Path(args.out).open('x') as f: f.write(json.dumps(out,indent=2)+'\n')
print(json.dumps(out,indent=2))

work.cleanup()
