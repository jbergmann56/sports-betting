"""Descriptive stored-feature coverage only; no model imports, fitting or scoring."""
import argparse,csv,hashlib,io,json,math
from collections import defaultdict
from pathlib import Path


def checked(path,pin):
    b=Path(path).read_bytes()
    if hashlib.sha256(b).hexdigest()!=pin:raise ValueError('Input hash mismatch')
    return b


def finite(value):
    if value is None or value=='':raise ValueError('Missing stored feature')
    x=float(value)
    if not math.isfinite(x):raise ValueError('Nonfinite stored feature')
    return x


def quantile(values,q):
    a=sorted(values)
    if not a or not 0<=q<=1:raise ValueError('Invalid quantile')
    pos=(len(a)-1)*q;i=int(pos);j=min(i+1,len(a)-1)
    return a[i]+(a[j]-a[i])*(pos-i)


def stats(a):
    mean=math.fsum(a)/len(a)
    return dict(n=len(a),min=min(a),q25=quantile(a,.25),median=quantile(a,.5),q75=quantile(a,.75),max=max(a),mean=mean,
                population_sd=math.sqrt(math.fsum((x-mean)**2 for x in a)/len(a)))


def deduplicate(rows):
    groups=defaultdict(dict)
    for r in rows:
        key=(int(r['year']),r['event'])
        if r['market'] not in ('Moneyline','Spread','Total') or r['market'] in groups[key]:raise ValueError('Duplicate/unknown market')
        groups[key][r['market']]=(int(r['week']),r['phase'],finite(r['strength']),finite(r['points']))
    result=[]
    for (year,event),g in groups.items():
        if set(g)!= {'Moneyline','Spread','Total'} or len(set(g.values()))!=1:raise ValueError('Missing market or inconsistent feature metadata')
        week,phase,s,p=next(iter(g.values()))
        if phase!=('post' if week==16 else 'regular') or not 8<=week<=16:raise ValueError('Phase/week mismatch')
        result.append(dict(year=year,event=event,week=week,phase=phase,strength=s,points=p))
    return result


def summarize(rows,baseline):
    data={k:stats([r[k] for r in rows]) for k in ('strength','points')}
    strength=[r['strength'] for r in baseline];points=[r['points'] for r in baseline]
    radius=max(abs(x) for x in strength)
    raw=sum(not min(strength)<=r['strength']<=max(strength) for r in rows)
    reflected=sum(abs(r['strength'])>radius for r in rows)
    point_oob=sum(not min(points)<=r['points']<=max(points) for r in rows)
    joint=sum(abs(r['strength'])>radius or not min(points)<=r['points']<=max(points) for r in rows)
    shifts={k:(data[k]['mean']-stats([r[k] for r in baseline])['mean'])/stats([r[k] for r in baseline])['population_sd'] if stats([r[k] for r in baseline])['population_sd'] else None for k in data}
    return dict(n=len(rows),features=data,outside_raw_strength_range=raw,outside_reflected_strength_range=reflected,outside_points_range=point_oob,
                outside_reflected_rectangle=joint,mean_shift_in_baseline_sd=shifts)


def audit(model,targets):
    m=json.loads(checked(model,'916c190201ca7d639aaf1ab519c94ead071d2b24283e419aae3a8ec4beb2a461'))
    raw=checked(targets,'9e5551b2a5fa31dbf6b328230c2bb3bab8c48dd4bfb7cd1d5d6300cfbcdde672')
    rows=list(csv.DictReader(io.StringIO(raw.decode('utf-8-sig'))));target=deduplicate(rows)
    support=[dict(year=r[0],week=r[1],event=r[2],phase='post' if r[1]==16 else 'regular',strength=finite(r[3]),points=finite(r[4])) for r in m['support']]
    if len({r['event'] for r in support})!=len(support):raise ValueError('Duplicate support event')
    overlap=sorted({r['event'] for r in support}&{r['event'] for r in target})
    if overlap:raise ValueError('Support/target event overlap')
    groups={'all':target}
    for y in (2024,2025,2026):
        groups[str(y)]=[r for r in target if r['year']==y]
        for phase in ('regular','post'):
            g=[r for r in groups[str(y)] if r['phase']==phase]
            if g:groups[f'{y}_{phase}']=g
    for phase in ('regular','post'):groups[phase]=[r for r in target if r['phase']==phase]
    return dict(night='2026-12-26',item='N26-3b',scope='Retrospective stored-feature census; no outcomes/probabilities used',
                source_rows=len(rows),target_games=len(target),support_games=len(support),missing_features=0,nonfinite_features=0,overlap_events=0,
                quantile_method='linear interpolation at (n-1)*q',baseline=summarize(support,support),
                baseline_by_phase={p:summarize([r for r in support if r['phase']==p],support) for p in ('regular','post')},
                groups={k:summarize(g,support) for k,g in groups.items()},
                uncertainty='Descriptive finite-file counts; no population inference or predictive certification',
                rectangle_coverage_is_model_support_or_eligibility=False)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('model','targets','output'):p.add_argument('--'+k,required=True)
    a=p.parse_args();r=audit(a.model,a.targets);Path(a.output).write_text(json.dumps(r,indent=2)+'\n')
    for k,g in {'support':r['baseline'],**r['groups']}.items():
        print(k,g['n'], 'S med/range',*[g['features']['strength'][x] for x in ('median','min','max')], 'P med/range',*[g['features']['points'][x] for x in ('median','min','max')],'OOB raw/reflected/points/joint',*[g[x] for x in ('outside_raw_strength_range','outside_reflected_strength_range','outside_points_range','outside_reflected_rectangle')])
