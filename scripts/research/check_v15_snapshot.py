"""Independent arithmetic checks. Run beside v15_snapshot_replay.py with private pins."""
import contextlib
import io
import math
from scipy.stats import poisson

with contextlib.redirect_stdout(io.StringIO()):
    import v15_snapshot_replay as r

assert [d['games'] for d in r.report['runs']]==[4,11,13,4]
assert [d['integer_lines'] for d in r.report['runs']]==[2,4,5,3]
count=0
def verify(mu,line):
    p = poisson.pmf(line,mu) if line.is_integer() else 0
    u = poisson.cdf(math.ceil(line)-1,mu)
    o = poisson.sf(math.floor(line),mu)
    r.diff(r.probs(mu,line)['Over'],[o,p,u])
    r.diff(r.probs(mu,line)['Under'],[u,p,o])

for run,snap in zip(r.report['runs'],r.snapshots):
    for mu,_,line in snap.values():
        verify(mu,line)
        count+=1
    if 'GS' in run:
        verify(run['v15'],run['GS']['line'])
        count+=1
assert count==35
for fn,args in [(r.index,([{'i':1},{'i':1}],'i')),(r.diff,([0.1],[0.2])),
                (r.predict,([float('nan')]*12,))]:
    try:
        fn(*args)
    except AssertionError:
        continue
    raise RuntimeError('negative control failed')
assert sum(d['games'] for d in r.report['runs'])==32
assert all(d['numeric_sides']['OU']['V15 Conditional Count']==2*d['games'] for d in r.report['runs'])
assert abs(sum(r.attr.values())+r.new-12.62729924952998)<1e-10
print('35 two-sided scipy checks and 3 negative controls passed')
