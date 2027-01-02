# Parlay research — December 22 midnight checkpoint
Research night 2026-12-21; opening plan e5cfd4bbc81416621e61a530e71615870d6c6786, incoming HEAD 64b82389bfaab85d7592b911b7b71419db0787ad. PR #31 closed unmerged; #95 open draft/unmerged, 52 commits / 54 paths on entry. Previous CI Verify repository contracts and Research path guard both completed success. E1–E5 plan unchanged.

## E3 / V4.5–6: temporal uncertainty and pilot/holdout separation
Hypothesis: treating serially dependent date-score deltas as independent undercovers even with many observations; longer fixed calendar batches may improve coverage at the cost of wider intervals and fewer independent units. Baseline V3 independence vs same-marginal challenger, primary paired joint log loss challenger minus baseline. This experiment models standardized block-level score differences, not games, probability forecasts, observed prices or cash P&L. No empirical data or feature/quote times accessed. Source methodology checked Dec 21/22: https://bank-of-england.github.io/forecast_evaluation/api/tests.html (paired loss differences and serial correlation adjustment); https://ihelfrich.github.io/time-series/04-forecasting/ (pairing and dependence). Experiment is batch-means t intervals, not a Diebold-Mariano test or bootstrap.

Executed 20,000 stationary Gaussian AR(1) paths per n/rho scenario, mean 0, variance 1, n=20 or 200 equally spaced dates, rho=0,.4,.6, seed 20261222. Six scenarios / 120,000 synthetic paths; same path used across batch widths, not extra independent trials. Nonoverlapping equal-size calendar batches of 1,5,10,20 days where at least 2 batches exist. Nominal 95% two-sided Student t intervals on mean batch scores. Coverage and mean full width below; not empirical calibration. Monte Carlo SE <=0.00354 per coverage cell (binomial approximation). Model dependence and Gaussian assumption are illustrative.

| n | rho | days/batch | batches | coverage | mean full width |
|---:|---:|---:|---:|---:|---:|
|20|0|1|20|.95205|.92451|
|20|0|5|4|.95220|1.30898|
|20|0|10|2|.94855|4.49898|
|20|.4|1|20|.80390|.88922|
|20|.4|5|4|.93385|1.75040|
|20|.4|10|2|.94755|6.38922|
|20|.6|1|20|.67145|.84768|
|20|.6|5|4|.91520|1.97300|
|20|.6|10|2|.94335|7.69982|
|200|0|1|200|.95005|.27857|
|200|0|5|40|.95155|.28398|
|200|0|10|20|.95030|.29216|
|200|0|20|10|.95005|.31069|
|200|.4|1|200|.80250|.27739|
|200|.4|5|40|.92425|.39014|
|200|.4|10|20|.93830|.42345|
|200|.4|20|10|.94585|.46262|
|200|.6|1|200|.67540|.27625|
|200|.6|5|40|.88690|.45692|
|200|.6|10|20|.92415|.52485|
|200|.6|20|10|.93990|.59033|

At n=200 rho=.6, 1-day coverage 67.54% vs 93.99% with 20-day batches; mean interval width .27625 vs .59033 (2.14x). Still below nominal; not a recommendation to use 20-day batches. At n=20 rho=.6, 10-day batching leaves 2 batches and enormous width 7.69982; near-nominal coverage alone is not evidence of useful inference. More correlated records do not fix independence-assumption bias. Real score distributions may be asymmetric/heavy-tailed, irregular, nonstationary; block means t validity not guaranteed. No empirical rho estimate or meaningful raw score effect available.

### Draft prospective evaluation policy increment (not independently anchored)
1. Freeze inclusion rules, exact quote pair/selection identities, score definitions and date/time convention before collecting a separate chronological pilot. Use pilot only to choose a meaningful raw score difference, estimate variability/dependence, assess extreme log losses and evaluate interval methods. No reuse of pilot as holdout.
2. Freeze model/version/feature-cutoff/receipt eligibility, primary estimand (equal eligible slate-date weights), batch origin/length, calendar horizon, pilot-to-holdout gap chosen for shared-game/feature leakage, target precision/power and stopping rule before untouched holdout. No outcome-based model selection on holdout. No tuning after opening holdout.
3. Use fixed Chicago calendar boundaries and keep gaps; missing dates are not zero score and not collapsed into adjacent calendar dates. If a batch has missing dates, do not give every batch equal weight while claiming equal-date estimand. Preserve date counts and use a method validated for irregular coverage; report gaps and abstain if unresolved. Keep all comparisons paired on identical targets. Cross-date legs assigned consistently or excluded by precommitted rule; no independent treatment of shared physical games.
4. Primary inference method and sensitivity lengths fixed from pilot, with a minimum independent-block count and interval-width target set from pilot. No favorable-method selection on holdout. If plausible alternatives change interpretation or precision inadequate, classify inconclusive. A confidence interval excluding zero is not sufficient on its own for economic validation. No empirical fitting with zero eligible rows.

## E1/E2 source check
Targeted library semantic searches for original combined offer receipts/manifest and independent .tsr/.ots tokens returned prior November 10 quote addendum, November 10 bonus research, December 18 retrospective archives/handoff reports and older dependence diagnostic. No new independently anchored original manifest or exact combined offer receipt in returned results. Search not exhaustive; did not rerun earlier connectivity probe. No private contents copied. Unchanged inventory: 941 candidate prediction records, 939 exact joins, 498 storage corroborated, 0 independently authenticated predictions or combined offers. NCAABB V4/V5, NBA R3/R4 prior candidate populations remain excluded from qualified forward evaluation. No new actual P&L.

## Reproduction
Python with NumPy 2.3.5 and SciPy 1.17.0. Executed:
```python
import numpy as np
from scipy.stats import t
R=20000
SEED=20261222
rng=np.random.default_rng(SEED)

def ar1(n,rho):
    x=rng.standard_normal((R,n))
    for j in range(1,n):
        x[:,j]=rho*x[:,j-1]+np.sqrt(1-rho*rho)*x[:,j]
    return x

def interval(x,b):
    r,n=x.shape
    assert n%b==0 and n//b>=2
    z=x.reshape(r,n//b,b).mean(axis=2)
    m=z.mean(axis=1)
    se=z.std(axis=1,ddof=1)/np.sqrt(z.shape[1])
    h=t.ppf(.975,z.shape[1]-1)*se
    return np.mean(np.abs(m)<=h),np.mean(h*2)

print('n rho block count coverage mean_width')
for n in (20,200):
    for rho in (0,.4,.6):
        x=ar1(n,rho)
        for b in (1,5,10,20):
            if n//b<2: continue
            cov,w=interval(x,b)
            print(n,rho,b,n//b,round(cov,5),round(w,5))
from datetime import date
origin=date(2026,12,1)
def block_id(day,width): return (day-origin).days//width
assert [block_id(date(2026,12,d),7) for d in (1,2,8,15)]==[0,0,1,2]
assert block_id(date(2026,12,7),7)==0
assert block_id(date(2026,12,8),7)==1
assert block_id(date(2026,12,15),7)==2
x=np.arange(200.).reshape(1,200)
assert np.isclose(x.mean(),x.reshape(1,20,10).mean(axis=2).mean())
print('5 design assertions passed')
```
Five explicit design assertions passed; 21 simulation cells completed; separate from prior six power checks and unified 158/158 +9/9 (not rerun). No production changes or new wagers.

## Checkpoint
E1 partial, E2 blocked for authentic offers/predictions, E3 advanced design, E4 partial, E5 pending. Formal unchanged 7/16 complete (V1,V2,V3,V4.1,V4.2a,V4.2c,V4.2d); partial V4.2b,V4.3,V4.5–8; blocked V4.4,V4.9; pending V4.10. Next E3 specify pilot/holdout gate and date-weighted uncertainty under missing dates with explicit fixture, or E1/E2 when original evidence available. No independent preregistration yet. Research-only commit/report; latest CI pending verification.
