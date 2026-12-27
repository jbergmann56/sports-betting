"""Stored-feature nearest-distinct-game geometry; no model fitting or scoring."""
import argparse,csv,io,json,math
from pathlib import Path
import numpy as np
from n26_feature_support_audit import checked,deduplicate,finite,quantile


def nearest(query,reference,query_ids,reference_ids,chunk=128):
    q=np.asarray(query,float);r=np.asarray(reference,float)
    if q.ndim!=2 or r.ndim!=2 or q.shape[1]!=2 or r.shape[1]!=2 or not len(r):raise ValueError('Invalid coordinates')
    if len(query_ids)!=len(q) or len(reference_ids)!=len(r) or len(set(reference_ids))!=len(r):raise ValueError('ID mismatch/duplicate reference')
    if not np.isfinite(q).all() or not np.isfinite(r).all():raise ValueError('Nonfinite coordinates')
    result=[];rid=np.asarray(reference_ids,dtype=str)
    for start in range(0,len(q),chunk):
        x=q[start:start+chunk]
        # Min over both orientations of each physical support game.
        ds=np.minimum((x[:,None,0]-r[None,:,0])**2,(x[:,None,0]+r[None,:,0])**2)
        dp=(x[:,None,1]-r[None,:,1])**2
        d2=(ds+dp)/25
        same=np.asarray(query_ids[start:start+chunk],dtype=str)[:,None]==rid[None,:]
        d2[same]=np.inf
        distances=np.sqrt(d2.min(axis=1))
        if not np.isfinite(distances).all():raise ValueError('No distinct reference game')
        result.extend(distances.tolist())
    return result


def summary(d,p95,p99,maximum):
    if not d:raise ValueError('Empty group')
    return dict(n=len(d),min=min(d),median=quantile(d,.5),p90=quantile(d,.9),p95=quantile(d,.95),p99=quantile(d,.99),max=max(d),mean=math.fsum(d)/len(d),
                above_support_p95=sum(x>p95 for x in d),above_support_p99=sum(x>p99 for x in d),above_support_max=sum(x>maximum for x in d))


def audit(model,targets):
    m=json.loads(checked(model,'916c190201ca7d639aaf1ab519c94ead071d2b24283e419aae3a8ec4beb2a461'))
    b=checked(targets,'9e5551b2a5fa31dbf6b328230c2bb3bab8c48dd4bfb7cd1d5d6300cfbcdde672')
    t=deduplicate(list(csv.DictReader(io.StringIO(b.decode('utf-8-sig')))))
    s=m['support'];sx=[[finite(x[3]),finite(x[4])] for x in s];ids=[str(x[2]) for x in s]
    ti=[x['event'] for x in t]
    if set(ids)&set(ti):raise ValueError('Support/target overlap')
    sd=nearest(sx,sx,ids,ids);td=nearest([[x['strength'],x['points']] for x in t],sx,ti,ids)
    p95,p99,maximum=quantile(sd,.95),quantile(sd,.99),max(sd)
    groups={'all':list(range(len(t)))}
    for year in (2024,2025,2026):
        groups[str(year)]=[i for i,x in enumerate(t) if x['year']==year]
        for phase in ('regular','post'):
            g=[i for i in groups[str(year)] if t[i]['phase']==phase]
            if g:groups[f'{year}_{phase}']=g
    for phase in ('regular','post'):groups[phase]=[i for i,x in enumerate(t) if x['phase']==phase]
    tail=sorted(range(len(t)),key=lambda i:(-td[i],t[i]['event']))[:5]
    return dict(night='2026-12-26',item='N26-3c',scope='Retrospective local feature geometry, not density estimate/model support/ESS/eligibility',
                coordinate_scale=[5,5],reflection='strength only, both orientations per physical support game',
                baseline='nearest other physical game, excluding own ID in both orientations',threshold_rule='strict > pooled support leave-one-game-out empirical quantile',
                baseline_summary=summary(sd,p95,p99,maximum),baseline_by_phase={p:summary([sd[i] for i,x in enumerate(s) if ('post' if x[1]==16 else 'regular')==p],p95,p99,maximum) for p in ('regular','post')},
                groups={k:summary([td[i] for i in ix],p95,p99,maximum) for k,ix in groups.items()},
                largest_target_distances=[dict(year=t[i]['year'],event=t[i]['event'],phase=t[i]['phase'],distance=td[i]) for i in tail],
                missing_or_nonfinite_features=0,probabilities_or_weights_computed=False,independent_timing_verified=False)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('model','targets','output'):p.add_argument('--'+k,required=True)
    a=p.parse_args();r=audit(a.model,a.targets);Path(a.output).write_text(json.dumps(r,indent=2)+'\n')
    for key,g in {'support':r['baseline_summary'],**r['groups']}.items():print(key,json.dumps(g))
