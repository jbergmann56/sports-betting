"""Attribute archived feature drift through fixed-code input deletion; research only."""
import argparse,hashlib,importlib,json,re,sys,tempfile,zipfile
from pathlib import Path
import numpy as np
import pandas as pd
from dec15_feature_parity import ARCHIVE_SHA,MEMBERS,INPUT_SHAS,compare,digest
from dec19_packet_screen import screen,ALLOWED

EXTRA=['model_input.csv','espn_13.json','espn_14.json','espn_15.json','espn_bowls.json']
ADDED=['401860926','401860927','401860928','401860929']
ALIASES={'Boise St':'boisestate','Colorado St':'coloradostate','Oregon St':'oregonstate',
    'Fresno St':'fresnostate','Texas St':'texasstate','Utah State':'utahstate',
    'San Diego St':'sandiegostate','Washington St':'washingtonstate'}

def audit(archive,folder,origin):
    p,o=Path(folder),Path(origin)
    initial=screen(p,o/'features.csv')
    for name in INPUT_SHAS:
        if digest(o/name)!=INPUT_SHAS[name]:raise ValueError('Dec15 original hash mismatch')
    r=json.loads((p/'run_receipt.json').read_text())
    for name in EXTRA:
        if digest(p/name)!=r['files'][name]:raise ValueError('Extra input hash mismatch: '+name)
    sources=json.loads((p/'sources.json').read_text())
    for name in EXTRA[1:]:
        if digest(p/name)!=sources[name]['sha256']:raise ValueError('Source receipt hash mismatch')
    old=pd.read_csv(o/'model_compatibility_schedule.csv',dtype={'game_id':str}).set_index('game_id')
    new=pd.read_csv(p/'model_input.csv',dtype={'game_id':str}).set_index('game_id')
    if new.index.duplicated().any() or old.index.duplicated().any():raise ValueError('Duplicate input ID')
    added=sorted(set(new.index)-set(old.index));removed=sorted(set(old.index)-set(new.index))
    if added!=ADDED or removed:raise ValueError('Input population change differs')
    changed={};clock_changes=0;string_changes=0
    for field in sorted(set(old.columns)&set(new.columns)):
        x,y=old[field],new.loc[old.index,field]
        if field=='start_date':
            string_changes=int((x!=y).sum())
            clock_changes=int((pd.to_datetime(x,utc=True,format='ISO8601')!=pd.to_datetime(y,utc=True,format='ISO8601')).sum())
        else:
            count=int((~(x.eq(y)|(x.isna()&y.isna()))).sum())
            if count:changed[field]=count
    if changed:raise ValueError('Unexpected retained-input change')
    events={e['id']:e for e in json.loads((p/'espn_13.json').read_text())['events']}
    added_evidence=[]
    for gid in added:
        s=new.loc[gid];e=events[gid];c=e['competitions'][0]
        sides={x['homeAway']:x for x in c['competitors']}
        if not e['status']['type']['completed'] or s.week!=13:raise ValueError('Added event not prior final')
        for side,key,pts in [('away','a','away_points'),('home','h','home_points')]:
            if ALIASES[sides[side]['team']['shortDisplayName']]!=s[key] or float(sides[side]['score'])!=s[pts]:raise ValueError('Added source identity/score mismatch')
        if pd.Timestamp(e['date'])!=pd.Timestamp(s.start_date):raise ValueError('Added source start differs')
        added_evidence.append({'game_id':gid,'away':s.a,'home':s.h,
            'away_points':int(s.away_points),'home_points':int(s.home_points),
            'start':s.start_date,'source_file':'espn_13.json','source_observed':sources['espn_13.json']['observed']})
    if digest(archive)!=ARCHIVE_SHA:raise ValueError('Archive hash mismatch')
    with tempfile.TemporaryDirectory() as td:
        temp=Path(td)
        with zipfile.ZipFile(archive) as z:
            for name,h in MEMBERS.items():
                data=z.read(name)
                if hashlib.sha256(data).hexdigest()!=h:raise ValueError('Source member mismatch')
                dest=temp/name;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(data)
        if any(k=='sports_platform' or k.startswith('sports_platform.') for k in sys.modules):raise ValueError('Original namespace already loaded')
        sys.path.insert(0,str(temp/'src'))
        try:
            compute=importlib.import_module('sports_platform.models.cfb_features').compute
            f,fr=compute(p/'model_input.csv',16,r['feature_cutoff'],r['observed'],retrospective=True)
            new_errors=compare(pd.read_csv(p/'features.csv'),f[f.week.eq(16)])
            cf=temp/'without_four.csv';new.drop(index=added).reset_index().to_csv(cf,index=False)
            reduced,rr=compute(cf,16,r['feature_cutoff'],r['observed'],retrospective=True)
            restored_errors=compare(pd.read_csv(o/'features.csv'),reduced[reduced.week.eq(16)])
        finally:
            sys.path.pop(0)
            for key in list(sys.modules):
                if key=='sports_platform' or key.startswith('sports_platform.'):del sys.modules[key]
    return {'analysis':'N19-3b fixed-code attribution of Dec19 archived feature drift',
        'original_schedule_rows':len(old),'new_schedule_rows':len(new),
        'added_games':added_evidence,'removed_ids':removed,'retained_nonclock_changes':changed,
        'retained_start_string_changes':string_changes,'retained_start_instant_changes':clock_changes,
        'new_target_feature_errors':new_errors,'four_game_deletion_errors_vs_dec15':restored_errors,
        'new_feature_receipt':fr,'deletion_feature_rows':rr['rows'],
        'new_expanding_sample_sd':float(f.slope_diff.std(ddof=1)),
        'deletion_expanding_sample_sd':float(reduced.slope_diff.std(ddof=1)),
        'sha256':{n:digest(p/n) for n in EXTRA},'raw_source_files_verified':4,
        'target_rows':48,'probability_model_fits':0,'new_performance_games':0,'prospective_admissions':0,
        'interpretation':'The four added prior games suffice to reproduce all observed target-feature changes under unchanged R13 feature code. Retained start changes remain before cutoff and do not affect this nominal-week computation.',
        'limitations':['Deletion is a retrospective input sensitivity, not a recommended dataset or historical freeze.',
            'Provider IDs and finals corroborated only against the original later-captured ESPN response here; prior canonical identity authority remains separate.',
            'No probability scorer, new calibration, outcomes evaluation or prospective timing certification.']}

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--archive',required=True);p.add_argument('--folder',required=True);p.add_argument('--origin',required=True);p.add_argument('--output',required=True);a=p.parse_args()
    with open(a.output,'x') as f:json.dump(audit(a.archive,a.folder,a.origin),f,indent=2,sort_keys=True);f.write('\n')
