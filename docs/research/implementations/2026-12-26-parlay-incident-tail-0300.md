# Parlay research — 2026-12-26 03:00 CT checkpoint
Night beginning December 25. Opening plan 4058524aa7c1a1132a3e253439cb92b76218bab3 unchanged. Entry HEAD fa89c367428129074bcf8f14211d4cf9d235b230; PR #95 open draft, 65 commits/67 paths per metadata, #31 closed unmerged. Incoming CI Research path guard and Verify repository contracts both successful. Reviewed Dec 25 plan, Dec 26 02:00 ternary report, Dec 22 incident-match and sequential drawdown reports, and changed path list. New E4 task extends earlier incident match and fixed-pair partial identification to sharp paired expected-shortfall bounds; not a repeat of gross-matched or q-mixture scenarios.

## Method and actual local results
Three abstract distinct games, 27 W/P/L states, all three pair tables fixed uniform 1/9, reference capital 1. Singles: three 1/3 exposures. Mixed: three singles and all three pairs each with 1/9 exposure (prior Dec22 equal-incident structure). Both incident vectors (1/3,1/3,1/3); gross 1 vs 2/3, reserve 0 vs 1/3. Hypothetical multiplier 2 per winning active leg, pushes removed, all-push refunds, any loss loses ticket. No actual offered prices, timestamps, feature cutoffs, game dates, empirical observations or cash P&L. V3 independence is baseline. ES at worst 20% of mass, using fractional boundary mass: min_t [t + E(max(loss-t,0))/.2]. Sharp individual bounds via LP on thresholds and hypograph. For paired difference use the SAME joint law and partition feasible set by active threshold for each portfolio; solve both signed objectives over every feasible region. 7 x 10 threshold pairs, 140 attempted signed solves, 24 feasible signed solves. Solver residual tolerance 1e-8. No fitted correlations. Separate extrema are not confidence intervals or necessarily jointly attainable.

| ES20 per reference capital | Independence | Minimum | Maximum |
|---|---:|---:|---:|
| Singles | .6419753086 | .3333333333 | .7777777778 |
| Incident-matched mixed | .5473251029 | .4197530864 | .5925925926 |
| Paired mixed minus singles | -.0946502058 | -.1851851852 | +.1111111111 |

At minimum paired difference witness, ES singles .7037037037, mixed .5185185185; at maximum paired difference witness, singles .3333333333, mixed .4444444444. Same fixed pair tables, zero expected net return for each portfolio over whole feasible set. Lower ES ranking can reverse purely due to higher-order dependence even though exposure vector and pairwise outcome tables are fixed. Different deployed capital remains explicit; not an equal-gross comparison. No empirical return, portfolio recommendation or production change. 12/12 final local standalone assertions passed. Full repo regression not rerun. Threshold rounding to 12 decimals and feasibility checks with 1e-8 tolerance; sharp numerically for this finite fixture, not general proof of empirical distribution.

## Reproduction
Local Python code below ran using numpy/scipy with HiGHS. No dependency or production changes.
```python
"""Synthetic E4 diagnostic. No observations or actual market prices."""
from itertools import product
import numpy as np
from scipy.optimize import linprog

S=np.array(list(product(range(3), repeat=3))) # W,P,L
A=np.array([np.ones(27)]+[((S[:,i]==a)&(S[:,j]==b)).astype(float) for i,j in [(0,1),(0,2),(1,2)] for a,b in product(range(3),repeat=2)])
b=np.r_[1,np.full(27,1/9)]
p0=np.full(27,1/27)
alpha=.2
TOL=1e-8
# Same full incident vector; mixed fixture from Dec22 scaled 2/3.
single=[((g,),1/3) for g in range(3)]
mix=[((g,),1/9) for g in range(3)]+[(g,1/9) for g in [(0,1),(0,2),(1,2)]]

def payoff(tickets):
    return sum(w*np.where((S[:,legs]==2).any(1),-1,2.**(S[:,legs]==0).sum(1)-1) for legs,w in tickets)
def es(loss,p):
    return min(t+p@np.maximum(loss-t,0)/alpha for t in np.unique(loss))
def lp(c):
    r=linprog(c,A_eq=A,b_eq=b,bounds=(0,None),method='highs')
    assert r.success and np.max(abs(A@r.x-b))<TOL and min(r.x)>-TOL
    return r.x

def es_bounds(loss):
    ts=np.unique(loss.round(12)); H=np.array([np.maximum(loss-t,0)/alpha for t in ts])
    # Minimum of finitely many linear functions: optimize each and select lowest.
    xs=[lp(h) for h in H]; lo=min(xs,key=lambda x:es(loss,x))
    # Maximum of the lower envelope: add hypograph coordinate z.
    r=linprog(np.r_[np.zeros(27),-1],A_ub=np.c_[-H,np.ones(len(ts))],b_ub=ts,A_eq=np.c_[A,np.zeros(len(b))],b_eq=b,bounds=[(0,None)]*27+[(None,None)],method='highs')
    assert r.success and np.max(abs(A@r.x[:27]-b))<TOL and min(r.x[:27])>-TOL
    hi=r.x[:27]; assert abs(es(loss,hi)-r.x[-1])<TOL
    return es(loss,lo),es(loss,hi),lo,hi

def run():
    R=[payoff(t) for t in (single,mix)]; L=[-r for r in R]
    intervals=[es_bounds(l) for l in L]
    # Exact paired difference: partition by which threshold minimizes ES for each policy.
    def pieces(l):
        ts=np.unique(l.round(12)); H=np.array([np.maximum(l-t,0)/alpha for t in ts]); return ts,H
    t0,h0=pieces(L[0]); t1,h1=pieces(L[1]); vals=[]
    for i,j in product(range(len(t0)),range(len(t1))):
        U=np.r_[h0[i]-h0,h1[j]-h1]; v=np.r_[t0-t0[i],t1-t1[j]]
        c=h1[j]-h0[i]
        for sign in [1,-1]:
            r=linprog(sign*c,A_ub=U,b_ub=v,A_eq=A,b_eq=b,bounds=(0,None),method='highs')
            if r.status==2: continue
            assert r.success and max(abs(A@r.x-b))<TOL and min(r.x)>-TOL and max(U@r.x-v)<TOL
            delta=es(L[1],r.x)-es(L[0],r.x)
            assert abs(delta-(t1[j]-t0[i]+c@r.x))<TOL
            vals.append((delta,r.x))
    low=min(vals,key=lambda v:v[0]); high=max(vals,key=lambda v:v[0]); baseline=[es(l,p0) for l in L]
    checks={
      'same incident vector':all(abs(sum(w for legs,w in single if g in legs)-sum(w for legs,w in mix if g in legs))<TOL for g in range(3)),
      'gross and reserve':np.allclose([sum(w for _,w in single),sum(w for _,w in mix)],[1,2/3]),
      'baseline feasible':np.allclose(A@p0,b),
      'zero mean singles':all(abs(R[0]@lp(s*R[0]))<TOL for s in [-1,1]),
      'zero mean mix':all(abs(R[1]@lp(s*R[1]))<TOL for s in [-1,1]),
      'baseline within bounds':all(lo-TOL<=z<=hi+TOL for z,(lo,hi,*_) in zip(baseline,intervals)),
      'baseline delta in bounds':low[0]-TOL<=baseline[1]-baseline[0]<=high[0]+TOL,
      'paired bounds no wider than independent bounds':low[0]>=intervals[1][0]-intervals[0][1]-TOL and high[0]<=intervals[1][1]-intervals[0][0]+TOL,
      'witnesses share fixed pair tables':all(np.allclose(A@p,b) for p in [low[1],high[1]]),
      'paired extrema witnessed':all(abs(d-(es(L[1],p)-es(L[0],p)))<TOL for d,p in [low,high]),
      'ranking reversal':low[0]<-TOL and high[0]>TOL,
      'full reference loss distinction':np.isclose(min(R[0]),-1) and np.isclose(min(R[1]),-2/3),
    }
    print('threshold counts',len(t0),len(t1),'feasible signed solves',len(vals))
    print('ES baseline',baseline,'bounds',[x[:2] for x in intervals])
    print('paired delta baseline',baseline[1]-baseline[0],'range',low[0],high[0])
    for d,p in [low,high]: print('witness delta',d,'ES',[es(l,p) for l in L],'support',[(tuple(s.tolist()),round(float(z),10)) for s,z in zip(S,p) if z>TOL])
    print(checks); assert all(checks.values()); print('PASS',len(checks))
if __name__=='__main__':run()
```

## Evidence and next checkpoint
Fresh Dec26 public search: https://www.bovada.lv/sports/specials/parlay-booster and https://static.bovada.lv/sports/specials/parlay-booster were promotional pages; https://www.bovada.lv/sports/specials/2026-specials special combinations. Excluded under existing rules, including displayed historical unboosted comparison prices without an independent standard-offer receipt. No new qualifying standard offers. Prior inventory 941 candidates, 939 joins, 498 storage corroborated, separate 122 NCAAFB paired rows/61 games; unchanged, not re-audited. No new private locator; inaccessible snapshot files not searched again. Zero new independently authenticated predictions, offers or actual cash observations. E1 partial, E2 partial/blocked, E3 partial, E4 partial advanced, E5 pending. Formal 7/16 unchanged: complete V1,V2,V3,V4.1,V4.2a,V4.2c,V4.2d; partial V4.2b,V4.3,V4.5,V4.6,V4.7,V4.8; blocked V4.4,V4.9; pending V4.10. Night total 69 standalone checks (prior 57 plus 12; earlier checks not rerun), latest CI pending. Next E5: verify integration of new diagnostics with research regression runner and distinguish previously validated evidence from newly run checks; if new original-source access becomes available prioritize E1/E2. No production, champion, sizing or wagering changes; no account data.
