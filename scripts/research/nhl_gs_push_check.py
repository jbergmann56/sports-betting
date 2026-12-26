"""Study integer exposure on paired thresholds. No price or account data used."""
import contextlib
import io
import json
import math
from pathlib import Path
from statistics import mean
from scipy.stats import poisson
with contextlib.redirect_stdout(io.StringIO()):
    import nhl_push_audit as p
assert p.report==json.loads(Path('push.json').read_bytes())
b=Path('matched_dates.csv').read_bytes()
assert p.sha(b)=='33b86b7ced7a279e000a1efd4f5f56a3fcfcb8c2ee4dbe9c6735b3d0ded10923'
rows=p.read(b)
assert len(rows)==len({r['date'] for r in rows})==78
ids=set()
for r in rows:
    games=r['game_ids'].split('|')
    assert int(r['games'])==len(games) and not ids.intersection(games)
    ids.update(games)
    assert r['price_eligibility']=='BLOCKED' and r['review']=='descriptive_only'
    assert all(p.master[i]['date']==r['date'] and p.master[i]['game_type']=='R' for i in games)
    assert sum(float(p.master[i]['total_goals']) for i in games)==float(r['actual_goals'])
assert len(ids)==581
out=dict(sample_sha256=p.sha(b),audit_sha256=p.sha(Path('push.json').read_bytes()),
         start=min(r['date'] for r in rows),end=max(r['date'] for r in rows),games=len(ids))
for key in ['stored_total','game_line_sum']:
    target=[]
    for r in rows:
        line=float(r[key])
        mu=float(r['game_line_sum'])
        mass=math.exp(-mu+line*math.log(mu)-math.lgamma(line+1)) if line.is_integer() else 0
        assert abs(mass-poisson.pmf(line,mu))<1e-12
        tie=int(float(r['actual_goals'])==line)
        if line.is_integer():
            target.append((tie,mass))
        else:
            assert not tie and not mass
    n=len(target)
    k=sum(t for t,m in target)
    out[key]=dict(integer=n,half=len(rows)-n,equalities=k,expected_count=sum(m for t,m in target),
                  observed=k/n,nominal_wilson=p.wilson(k,n),mean_mass=mean(m for t,m in target),
                  brier=mean((t-m)**2 for t,m in target))
out['both_integer']=sum(all(float(r[k]).is_integer() for k in ['stored_total','game_line_sum']) for r in rows)
# Synthetic identity checks for refund, illegal half-line pushes and both sides.
for line in [5.,6.,7.,5.5,6.5,7.5]:
    values=p.expected(line,6.25,2.32,6.17)
    assert all((0<t<1 if line.is_integer() else t==0) for t in values)
    for t in values:
        for odds,b in [(120,1.2),(-125,.8)]:
            p.check((1-t)*.55,t,odds,(1-t)*(.55*b-.45))
for args in [(.4,.1,100,0),(.95,.1,100,1)]:
    try:
        p.check(*args)
    except AssertionError:
        continue
    raise RuntimeError('failed negative check')
print(json.dumps(out,sort_keys=True,indent=2))
