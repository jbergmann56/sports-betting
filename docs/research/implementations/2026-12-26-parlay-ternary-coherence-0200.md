# Parlay research — 2026-12-26 02:00 CT checkpoint
Night starting December 25; opening plan 4058524aa7c1a1132a3e253439cb92b76218bab3 unchanged. Entry HEAD 24d1f77f03892030e8e7f36384ef97627bf1f80c; #95 open draft, 64 commits/66 paths; #31 closed unmerged. Entry CI Research path guard and Verify repository contracts both succeeded. Reviewed prior 01:00 checkpoint, proper_score_diagnostics_20261219.mjs and exposure_risk_fixture_20261219.mjs. Prior V3 shared generative mixture is coherent by construction; existing ticket-local diagnostics do not certify arbitrary overlapping pair forecasts.

## E3/E4 ternary compatibility and partial identification
Three distinct abstract games, W/P/L, 27 atoms. Linear program constrains nonnegative atom masses to reproduce all three 3x3 pair tables, plus normalization. Each objective minimized/maximized over the same feasible set. Pair-local validity and shared leg marginal checks alone are baseline. No dates, model predictions, feature cutoffs, quotes or cash: synthetic only. No inferred observed prices. Numerical solver HiGHS (SciPy 1.17.0), witness residual tolerance 1e-8. Scope limited to three categorical legs, not all portfolio sizes.

Case 1: all pair tables uniform 1/9, each leg W/P/L=1/3. Independence gives all win, all push and all lose each 1/27, no loss 8/27. LP bounds: all win, all push and all lose each [0,1/9]; no loss [2/9,1/3]. Under synthetic decimal multiplier 2 per active winning leg, pushes remove leg, any loss loses entire ticket, all push refunds. Equal gross exposure: one unit parlay vs three equal singles. Independent mean 0 for both; possible parlay mean [-1/3,+1/3], singles mean 0 and second moment 2/9 fixed; singles full-loss probability [0,1/9]. Parlay full-loss probability [2/3,7/9] vs independent 19/27. Not incident-exposure matched; no economic comparison with actual offers, no recommendations. These separate extrema need not be jointly attainable. Higher-order dependence not identified even by exact pair tables.

Case 2: AB, BC favor equality; AC favors cyclic shift, each mixed with uniform table by parameter rho in 0,.05,...,1. All 21 pass local validity, 7 feasible, 14 infeasible. Reverse modular distance h(d)=(-d) mod 3 is subadditive; 2(1-rho)>=1+rho requires rho<=1/3. Uniform A and explicit difference table [[2,2,1],[2,0,0],[1,0,1]]/9 certify endpoint, convex interpolation with independence certifies every smaller rho. At rho=.35 all cells positive but global inconsistency. Initial exploratory assumption of threshold .4 (weaker equality-event inequality) failed one assertion and was corrected using exact modular inequality and endpoint witness. Final 13/13 standalone checks passed locally on the Python code below, no full suite rerun. The synthetic grid is not an empirical failure rate.

## Reproduction
Extract fenced Python code to a file and execute with numpy and scipy 1.17.0 installed; no project dependency changes. Local tested code SHA256 08b1e8cec825a9e0807352652fc6d9ad76ae4cf1f4ad86a82e65ddb02fac2fb9.
```python
"""Research only. Synthetic ternary marginal compatibility; requires numpy/scipy."""
from itertools import product
import numpy as np
from scipy.optimize import linprog

STATES = np.array(list(product(range(3), repeat=3))) # W, P, L
PAIRS = ((0, 1), (0, 2), (1, 2))
A = np.array([np.ones(27)] + [((STATES[:,i]==a)&(STATES[:,j]==b)).astype(float) for i,j in PAIRS for a,b in product(range(3),repeat=2)])
TOL = 1e-8

def project(x):
    return (A[1:] @ x).reshape(3,3,3)

def bounds(pairs, objective):
    p = np.asarray(pairs, dtype=float)
    c = np.asarray(objective, dtype=float)
    if p.shape != (3,3,3) or c.shape != (27,) or not np.isfinite(p).all() or not np.isfinite(c).all() or (p<0).any() or not np.allclose(p.sum(axis=(1,2)),1,atol=TOL,rtol=0):
        raise ValueError('invalid input')
    if not all(np.allclose(a,b,atol=TOL,rtol=0) for a,b in [(p[0].sum(1),p[1].sum(1)),(p[0].sum(0),p[2].sum(1)),(p[1].sum(0),p[2].sum(0))]):
        raise ValueError('inconsistent leg marginals')
    b = np.r_[1,p.ravel()]
    out=[]
    for sign in (1,-1):
        r=linprog(sign*c,A_eq=A,b_eq=b,bounds=(0,None),method='highs')
        if r.status==2:
            return None
        if not r.success or np.min(r.x)<-TOL or np.max(np.abs(A@r.x-b))>TOL:
            raise RuntimeError(r.message)
        out.append(float(c@r.x))
    return tuple(out)

def run():
    independent=np.full(27,1/27)
    pairs=project(independent)
    w=(STATES==0).sum(1); loss=(STATES==2).sum(1)
    # Equal gross synthetic stakes, single decimal multiplier 2; not observed offers.
    parlay=np.where(loss>0,-1,2.0**w-1)
    singles=(w-loss)/3
    objectives={'all_win':(w==3).astype(float),'all_push':(STATES==1).all(1).astype(float),'no_loss':(loss==0).astype(float),'parlay_mean':parlay,'singles_mean':singles,'singles_second_moment':singles**2,'singles_total_loss':(loss==3).astype(float)}
    results={k:bounds(pairs,v) for k,v in objectives.items()}
    # AB and BC favor equality, AC favors a cyclic shift. All marginals uniform.
    diag=np.eye(3)/3; shift=np.roll(diag,1,axis=1); u=np.ones((3,3))/9
    grid=[]
    for n in range(21):
        rho=n/20
        p=np.array([(1-rho)*u+rho*d for d in (diag,shift,diag)])
        grid.append(bounds(p,np.zeros(27)) is not None)
    # Reverse modular distance h(d)=(-d)%3 is subadditive.
    # E h(B-A)+E h(C-B) >= E h(C-A) implies 2(1-rho)>=1+rho.
    # Explicit endpoint witness: uniform A and difference table below.
    q=np.array([[2,2,1],[2,0,0],[1,0,1]])/9
    endpoint=np.array([q[(b-a)%3,(c-b)%3]/3 for a,b,c in STATES])
    target=np.array([2*u/3+d/3 for d in (diag,shift,diag)])
    checks={
        'independent projection':np.allclose(pairs,1/9),
        'all-win range':np.allclose(results['all_win'],[0,1/9]),
        'all-push range':np.allclose(results['all_push'],[0,1/9]),
        'singles mean identified':np.allclose(results['singles_mean'],[0,0]),
        'singles second moment identified':np.allclose(results['singles_second_moment'],[2/9,2/9]),
        'singles total loss not identified':np.allclose(results['singles_total_loss'],[0,1/9]),
        'parlay mean not identified':results['parlay_mean'][0]<0<results['parlay_mean'][1],
        'grid matches analytic threshold':grid==[3*n<=20 for n in range(21)],
        'endpoint witness':np.allclose(project(endpoint),target) and np.isclose(endpoint.sum(),1),
        'all no-loss bounds':np.allclose(results['no_loss'],[2/9,1/3]),
        'parlay mean bounds':np.allclose(results['parlay_mean'],[-1/3,1/3]),
        'positive-cell counterexample':not grid[7],
    }
    bad=pairs.copy();bad[0,0,0]+=.1;bad[0,1,0]-=.1
    try: bounds(bad,parlay)
    except ValueError: checks['marginal mismatch rejected']=True
    else: checks['marginal mismatch rejected']=False
    if not all(checks.values()): raise AssertionError(checks)
    print(results, 'grid feasible',sum(grid),'of',len(grid),'checks',len(checks),'/',len(checks))
    print('independent means',float(parlay@independent),float(singles@independent),'no loss',float(objectives['no_loss']@independent))

if __name__=='__main__':run()
```

## Evidence and next action
Fresh Dec26 public sources: https://www.bovada.lv/sports/specials/parlay-booster (promotions), https://www.bovada.lv/sports/specials/2026-specials (specials), https://www.bovada.lv/help/sports-faq/parlay-betting (settlement only). No independently authenticated standard combined offers. No new private artifact locators; no repeat identical private folder search. Prior inventory 941 candidates/939 joins/498 storage corroborated, separate 122 NCAAFB pairs/61 games unchanged. Zero new authenticated predictions, standard offers, or actual cash observations. E1 partial, E2 partial/blocked, E3 partial advanced, E4 partial advanced on gross-matched synthetic identification only, E5 pending. Formal 7/16 unchanged: complete V1,V2,V3,V4.1,V4.2a,V4.2c,V4.2d; partial V4.2b,V4.3,V4.5,V4.6,V4.7,V4.8; blocked V4.4,V4.9; pending V4.10. Night total 57 standalone checks (8+10+13+13+13); earlier tests not rerun or double-counted. Next: E4 check risk-metric identification with fixed shared pair distributions and incident exposure constraints; prioritize original artifacts if access changes. No production, champions, sizing, promotion or wagers; no account data. Latest CI pending.
