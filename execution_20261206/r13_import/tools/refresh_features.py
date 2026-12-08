"""Offline as-of feature refresh using recovered original formulas and source-declared receipts."""
import argparse,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from sports_platform.models.cfb_features import compute,extend_schedule
from sports_platform.contracts import utc
import pandas as pd

def refresh(schedule,week,cutoff,observed,output,retrospective=False):
    f,receipt=compute(schedule,week,cutoff,observed,retrospective=retrospective)
    s=pd.read_csv(schedule,dtype={'game_id':str}); f=f.merge(s[['game_id','away_team','home_team','start_date']],on='game_id',validate='one_to_one'); f=f[f.week==week].copy()
    f['matchup']=f.away_team+' @ '+f.home_team
    f['scope']='RETROSPECTIVE_FEATURES_ONLY' if retrospective else 'SOURCE_DECLARED_AS_OF_NOT_AUTHENTICATED'
    f['source_observed_utc']=utc(observed).isoformat();f['feature_cutoff_utc']=utc(cutoff).isoformat()
    f['provider_crosswalk_missing']=f.game_id.str.startswith('LOCAL_REVIEW:')
    if f.matchup.duplicated().any():raise ValueError('Duplicate matchup')
    with Path(output).open('x') as o:f.to_csv(o,index=False)
    receipt['target_rows']=len(f);return receipt

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--schedule',required=True);p.add_argument('--week',type=int,required=True);p.add_argument('--cutoff',required=True);p.add_argument('--source-observed',required=True);p.add_argument('--output',required=True);p.add_argument('--retrospective',action='store_true');p.add_argument('--final-receipts');p.add_argument('--updated-schedule');a=p.parse_args();schedule=a.schedule
    if a.final_receipts:
        if not a.updated_schedule: p.error('--updated-schedule required with receipts')
        print(json.dumps(extend_schedule(schedule,a.final_receipts,a.updated_schedule,a.cutoff)));schedule=a.updated_schedule
    print(json.dumps(refresh(schedule,a.week,a.cutoff,a.source_observed,a.output,a.retrospective)))
