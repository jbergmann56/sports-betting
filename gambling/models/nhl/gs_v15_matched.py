"""Audit matched historical V15 *clone* means, never label them frozen V15."""
import argparse
import collections
import csv
import io
import math
import zipfile
from pathlib import Path

from scipy.stats import poisson
from . import gs_v14_replay as v14

ROLLOUT='c6fadc43611f616b348b8e03983606901cca043d66277f045c00da50ba978e91'
V13='956ba6277040d78b9b88247c41db17dc80fed8cd80ce852efb7698c90d521f91'
MASTER='ae2b264667e91ea1fc16e2b35ca9f840ff8624750cd6d84bc5f65ee10ae5df12'
JOINT='744d8c91593d95b0f15c5fcbed5a01dd5b4544f09aa9661da2d5be1c10fe4f99'
CLONE='c7cf89895ad3dc02d7a3f3734833ef5b6b3d98b944413b53e8d61b60b32f4b43'
PRIOR='98e1d7c2ae5af7a67505c9ea4cebad14b27aeda49153cf1bcc7f4a8912e72b33'
NAME='V15 prior-season clone (proxy inputs permitted)'

def pinned(data,expected):
    if v14.sha(data)!=expected:raise ValueError('source digest mismatch')
    return data

def read_zip(data,member): 
    with zipfile.ZipFile(io.BytesIO(data)) as z:return z.read(member)

def run(rollout,joint,package,prior,output):
    nested=pinned(read_zip(pinned(Path(rollout).read_bytes(),ROLLOUT),'NHL_DAY0_CHAMPION_AUTHORITY_V13_PACKAGE.zip'),V13)
    master=v14.read_csv(pinned(read_zip(nested,'NHL_DB_DAY0_MARKET_COMPLETE_AUTH_V13.csv'),MASTER))
    clone=v14.read_csv(pinned(read_zip(pinned(Path(joint).read_bytes(),JOINT),'results/HISTORICAL_WALK_FORWARD_RESEARCH.csv'),CLONE))
    hist=v14.read_csv(read_zip(pinned(Path(package).read_bytes(),v14.PACKAGE_SHA),'NHL_GRAND_SALAMI_DAILY_HISTORY_V1.csv'))
    earlier=v14.read_csv(pinned(Path(prior).read_bytes(),PRIOR))
    ids={r['game_id']:r for r in master}
    if len(ids)!=len(master) or len({r['game_id'] for r in clone})!=len(clone):raise ValueError('duplicate game')
    full=collections.defaultdict(set); dates=collections.defaultdict(list); prior_dates=collections.defaultdict(list)
    for r in master:
        if r['is_postseason']=='0':full[r['date']].add(r['game_id'])
    for r in clone:dates[r['date']].append(r)
    for r in earlier:prior_dates[r['date']].append(r)
    result=[]; exclusions=[]
    for ref in hist:
        if ref['phase']!='regular' or int(ref['season_end'])<2023:continue
        day=ref['date'];n=int(ref['games']);s=float(ref['sum_individual_totals']);y=float(ref['actual_goals'])
        rows=dates[day]
        if len(rows)!=n or {r['game_id'] for r in rows}!=full[day]:
            exclusions.append(day);continue
        mm=[ids[r['game_id']] for r in rows]
        if any(r['date']!=day or r['is_postseason']!='0' or r['season_end']!=ref['season_end'] for r in mm):raise ValueError('master identity mismatch')
        if sum(float(r['total_goals']) for r in mm)!=y or sum(float(r['day0_total_line']) for r in mm)!=s:raise ValueError('slate line or final mismatch')
        if any(r['season_end']!=ref['season_end'] or int(r['train_through_season'])>=int(r['season_end']) for r in rows):raise ValueError('chronology mismatch')
        if any(r['total_input_provenance'] not in ('OBSERVED_ARCHIVED','RETROSPECTIVE_DAY0_PROXY') for r in rows):raise ValueError('unknown quote provenance')
        observed=sum(r['total_input_provenance']=='OBSERVED_ARCHIVED' for r in rows)
        means=[float(r['v15_oos_clone_mu']) for r in rows]
        if any(not math.isfinite(m) or m<=0 for m in means):raise ValueError('invalid goal mean')
        mu=sum(means)
        p=(poisson.sf(math.floor(s),mu),poisson.cdf(math.ceil(s)-1,mu),poisson.pmf(int(s),mu) if s%1==0 else 0.)
        outcome=0 if y>s else 1 if y<s else 2
        if len(prior_dates[day])!=4 or any(int(r['games'])!=n or float(r['line'])!=s or float(r['actual'])!=y for r in prior_dates[day]):raise ValueError('earlier evaluation mismatch')
        new=dict(date=day,season=ref['season_end'],model=NAME,games=n,line=s,actual=y,
                 p_over=p[0],p_under=p[1],p_push=p[2],brier=sum((v-(i==outcome))**2 for i,v in enumerate(p)),
                 logloss=-math.log(max(p[outcome],1e-12)),impossible_push=False)
        result.extend(dict(r,observed_games=observed,all_observed=observed==n) for r in prior_dates[day]+[new])
    if len(result)!=2680 or len(exclusions)!=3:raise ValueError('matched coverage mismatch')
    with Path(output).open('x',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(result[0]));w.writeheader();w.writerows(result)
    return result,exclusions

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for key in ('rollout','joint','package','prior','output'):p.add_argument('--'+key,type=Path,required=True)
    a=p.parse_args();_,excluded=run(a.rollout,a.joint,a.package,a.prior,a.output)
    print('Excluded incomplete dates:',', '.join(excluded))

if __name__=='__main__':main()
