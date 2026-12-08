"""Append reviewed schedule rows to a new immutable snapshot; never infer identities.
New rows require an explicit source-declared schedule file, not a final-score feed.
"""
import argparse,json,hashlib
from pathlib import Path
import pandas as pd
from refresh_features import utc

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def append_schedule(base,extension,output,cutoff,observed):
    if utc(observed)>utc(cutoff):raise ValueError('Extension observed after cutoff')
    a,b=[pd.read_csv(p,dtype={'game_id':str}) for p in (base,extension)]
    if set(a)!=set(b):raise ValueError('Extension schema mismatch')
    b=b[a.columns]; ids={};teams={};matches={}
    def identity(r):return (int(r.season),int(r.week),str(r.a),str(r.h),utc(r.start_date))
    def teamcheck(r):
        for side,key in [('away','a'),('home','h')]:
            if pd.isna(r[side+'_id']) or pd.isna(r[key]):raise ValueError('Missing team identity')
            t=int(r[side+'_id']);k=r[key]
            if k in teams and teams[k]!=t:raise ValueError('Conflicting team identity')
            teams[k]=t
    for _,r in a.iterrows():
        if r.game_id in ids:raise ValueError('Duplicate base event')
        ids[r.game_id]=r;matches[identity(r)[:4]]=r.game_id
        if not r.game_id.startswith('LOCAL_REVIEW:'):teamcheck(r)
    added=[]; skipped=0;seen=set()
    for _,r in b.iterrows():
        eid=r.game_id
        if eid in seen:raise ValueError('Duplicate extension event')
        seen.add(eid)
        if not isinstance(eid,str) or not eid.isdecimal() or int(eid)<=0:raise ValueError('Uncertified new event identifier')
        if r.season!=a.season.iloc[0] or r.season_type!='regular' or r.away_division!='fbs' or r.home_division!='fbs':raise ValueError('Outside season scope')
        if eid in ids:
            old=ids[eid]
            if not r.fillna('').equals(old.fillna('')):raise ValueError('Existing event correction requires review: '+eid)
            skipped+=1;continue
        if identity(r)[:4] in matches:raise ValueError('Possible duplicate or unresolved identity: '+eid)
        if r.completed!=False or pd.notna(r.away_points) or pd.notna(r.home_points) or utc(r.start_date)<=utc(cutoff):raise ValueError('New event must be future scheduled; finals use separate reconciliation')
        if r.neutral_site not in (True,False) or r.a==r.h:raise ValueError('Invalid scheduled identity')
        teamcheck(r);matches[identity(r)[:4]]=eid;added.append(r.to_dict())
    result=pd.concat([a,pd.DataFrame(added,columns=a.columns)],ignore_index=True) if added else a
    with Path(output).open('x') as f:result.to_csv(f,index=False)
    return dict(base_rows=len(a),added=len(added),duplicates_skipped=skipped,output_rows=len(result),base_sha256=sha(base),extension_sha256=sha(extension),output_sha256=sha(output),observed=utc(observed).isoformat(),cutoff=utc(cutoff).isoformat(),scope='Source-declared reviewed schedule; provider identity and completeness not independently authenticated')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('base','extension','output','cutoff','observed'):p.add_argument('--'+k,required=True)
    a=p.parse_args();print(json.dumps(append_schedule(a.base,a.extension,a.output,a.cutoff,a.observed),indent=2))
