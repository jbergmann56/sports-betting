"""Reconstruct original W8+ FBS-only slope/PFPA features on supplied schedule.
No inference of missing games, aliases, source observation or final results.
"""
from pathlib import Path
import hashlib
import numpy as np
import pandas as pd
from ..contracts import utc

BASE=Path('recovered_rolling/NCAAFB_20261117_134423Z_WEEK12_RESEARCH/scorer')
def compute(schedule,week,cutoff,source_observed,*,retrospective=False):
    cut=utc(cutoff)
    if utc(source_observed)>cut and not retrospective:raise ValueError('Schedule observed after cutoff')
    if week<8:raise ValueError('W8+ scope only')
    s=pd.read_csv(schedule)
    if not retrospective and 'game_id' in s and s.game_id.astype(str).str.startswith('LOCAL_REVIEW:').any():raise ValueError('Local review IDs require retrospective mode')
    needed={'game_id','week','season','a','h','completed','neutral_site','away_points','home_points','start_date','season_type','away_division','home_division'}
    if not needed<=set(s):raise ValueError('Incomplete schedule schema')
    if s[['game_id','week','a','h']].isna().any().any() or (s.a==s.h).any() or s.season.nunique()!=1 or s.game_id.duplicated().any():raise ValueError('Ambiguous schedule')
    if not ((s.season_type=='regular')&(s.away_division=='fbs')&(s.home_division=='fbs')).all():raise ValueError('Original FBS regular-season scope required')
    prior=s[s.week<week];target=s[s.week==week]
    if set(prior.week)!=set(range(1,week)) or target.empty:raise ValueError('Missing nominal week schedule')
    if not prior.completed.eq(True).all() or prior[['away_points','home_points']].isna().any().any():raise ValueError('Prior week incomplete')
    if (prior[['away_points','home_points']]<0).any().any() or (prior.away_points==prior.home_points).any():raise ValueError('Invalid prior final scores')
    if not (pd.to_datetime(prior.start_date,utc=True,format="ISO8601")<cut).all() or not (pd.to_datetime(target.start_date,utc=True,format="ISO8601")>cut).all() or not target.completed.eq(False).all():raise ValueError('Unsafe nominal-week freeze')
    if prior.neutral_site.isna().any() or not prior.neutral_site.isin([True,False]).all():raise ValueError('Missing neutral site flags')
    teams=sorted(set(s.a)|set(s.h));ix={t:i for i,t in enumerate(teams)};ratings={}
    for w in range(4,week):
        A=[];y=[]
        for r in prior[prior.week<=w].itertuples():
            v=np.zeros(len(teams));v[ix[r.a]]=1;v[ix[r.h]]=-1;A.append(v);y.append(r.away_points-r.home_points+(0 if r.neutral_site else 2.5))
        A.append(np.ones(len(teams)));y.append(0);ratings[w]=np.linalg.lstsq(np.array(A),y,rcond=None)[0]
    out=[]
    for wk in range(8,week+1):
        slopes=np.array([-1.5,-.5,.5,1.5])@np.array([ratings[w] for w in range(wk-4,wk)])/5
        past=prior[prior.week<wk];pf={};pa={};ng={}
        for r in past.itertuples():
            for t,pts,allowed in [(r.a,r.away_points,r.home_points),(r.h,r.home_points,r.away_points)]:
                pf[t]=pf.get(t,0)+pts;pa[t]=pa.get(t,0)+allowed;ng[t]=ng.get(t,0)+1
        for r in s[s.week==wk].itertuples():
            if r.a not in ng or r.h not in ng:raise ValueError('Missing prior team history')
            out.append(dict(game_id=str(r.game_id),week=wk,a=r.a,h=r.h,slope_diff=float(slopes[ix[r.a]]-slopes[ix[r.h]]),pfpa=float((pf[r.a]/ng[r.a]+pa[r.h]/ng[r.h]+pf[r.h]/ng[r.h]+pa[r.a]/ng[r.a])/2)))
    f=pd.DataFrame(out)
    for wk in range(8,week+1):
        sd=f.loc[f.week<=wk,'slope_diff'].std(ddof=1)
        if not np.isfinite(sd) or sd<=0:raise ValueError('Invalid slope standard deviation')
        f.loc[f.week==wk,'z']=f.loc[f.week==wk,'slope_diff']/sd
    return f,{'rows':len(f),'week':week,'source_sha256':hashlib.sha256(Path(schedule).read_bytes()).hexdigest(),'cutoff':cut.isoformat(),'source_observed':utc(source_observed).isoformat(),'retrospective':retrospective,'scope':'RETROSPECTIVE ONLY; later capture, not a pregame freeze' if retrospective else 'Original formula reconstruction; completeness of supplied schedule and source timing not independently authenticated'}

def extend_schedule(schedule,receipts,output,cutoff):
    """Merge source-declared final receipts by exact archived event and team names.
    Changes to scheduled identity or a previously final score require review.
    """
    import json
    s=pd.read_csv(schedule);cut=utc(cutoff);idx={str(r.game_id):i for i,r in s.iterrows()}
    if len(idx)!=len(s) or Path(output).exists():raise ValueError('Duplicate schedule or output exists')
    seen=set();added=0
    for r in json.loads(Path(receipts).read_text()):
        eid=str(r['event_id']);start,obs=utc(r['start_utc']),utc(r['observed_utc'])
        if r['sport'].upper()!='NCAAFB' or r['status']!='FINAL' or r['provider']!='ESPN' or not start<obs<=cut or eid not in idx or eid in seen:raise ValueError('Unsafe or unmatched CFB final receipt')
        seen.add(eid);i=idx[eid];x=s.loc[i];a,h=r['away_points'],r['home_points']
        if (r['away'],r['home'])!=(x.away_team,x.home_team) or not all(type(v) is int and v>=0 for v in (a,h)) or a==h:raise ValueError('Invalid CFB team identity or scores')
        if utc(x.start_date)!=start:raise ValueError('Kickoff correction requires reviewed mapping')
        if x.completed:
            if (a,h)!=(x.away_points,x.home_points):raise ValueError('Conflicting CFB final')
            continue
        s.loc[i,['away_points','home_points','completed']]=[a,h,True];added+=1
    with Path(output).open('x') as f:s.to_csv(f,index=False)
    return {'appended':added,'schedule_sha256':hashlib.sha256(Path(schedule).read_bytes()).hexdigest(),'receipt_sha256':hashlib.sha256(Path(receipts).read_bytes()).hexdigest(),'output_sha256':hashlib.sha256(Path(output).read_bytes()).hexdigest(),'scope':'Exact source-declared ESPN final merge; receipt authentication not independently established'}

if __name__=='__main__':
    import argparse,json
    p=argparse.ArgumentParser();p.add_argument('--schedule',required=True);p.add_argument('--week',required=True,type=int);p.add_argument('--cutoff',required=True);p.add_argument('--source-observed',required=True);p.add_argument('--output',required=True);a=p.parse_args();f,r=compute(a.schedule,a.week,a.cutoff,a.source_observed)
    with Path(a.output).open('x') as o:f.to_csv(o,index=False)
    print(json.dumps(r,indent=2))
