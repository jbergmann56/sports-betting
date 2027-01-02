# Parlay research — December 21, 2026 23:00 checkpoint
Night beginning December 21; E1–E5 opening plan e5cfd4bbc81416621e61a530e71615870d6c6786 unchanged. Read opening report at a38264a82f735c050f6447b34d9d899efe5a04df. Incoming PR #95 open draft/unmerged (51 commits, 53 changed paths, all research); original #31 closed unmerged. Opening CI both completed success (Research path guard, Verify repository contracts).
 
## E1/E2 — source recovery
Library semantic searches for externally timestamped manifests/RFC3161 or OTS tokens, original NBA native ledger/receipts, and contemporaneous combined receipts returned the previously audited NBA authority workbook, November 22 and 23 forward reports, project settings and November 10 parlay addendum; no original independently timestamped receipt recovered in this search. Default-branch GitHub searches for RFC3161, timestamp receipt, NBA_LIVE_LEDGER.sqlite returned zero matches. This is not an exhaustive search of all historical revisions or private storage. No new empirical source bytes examined and no repeat of the opening DNS probe. Public RFC 3161 https://www.rfc-editor.org/info/rfc3161/ and current Bovada rules https://www.bovada.lv/help/sports-faq/parlay-betting checked December 21; rules are not a contemporaneous combined offer. E1 remains partial, E2 blocked for authenticated offers. Provider trust and network-enabled external token receipt outstanding.
 
## E3 / V4.5–6 — paired score design sensitivity
Hypothesis: the prior illustrative 20-date-block floor is not a justified sample-size target for joint-score comparison. Baseline V3 independence; comparison is a dependence challenger with identical marginal W/P/L forecasts, no empirical fit. Read prior proper-score and duplicate-block diagnostics (2026-12-19 01:00 and 2026-12-20 01:00) and evidence sufficiency report (2026-12-19 03:00). Prior 20-block threshold is only a guard. Compute two-sided paired t-test design power on independent Gaussian block mean deltas, alpha .05, target .80; standardized absolute mean difference d = |mean delta| / SD of block deltas. Use noncentral t exact under these idealized assumptions. Illustrative lag-1 AR(1) variance inflation (1+rho)/(1-rho), asymptotic, not exact power under dependence. No empirical outcomes, model probabilities, feature times or prices accessed. Reference https://www.statsmodels.org/stable/generated/statsmodels.stats.power.TTestPower.solve_power.html .
 
| d | Independent blocks for 80% | Power at 20 | Approx. blocks rho=.2 | Approx. blocks rho=.4 |
|---|---:|---:|---:|---:|
| .10 | 787 | .070941 | 1181 | 1837 |
| .20 | 199 | .135956 | 299 | 465 |
| .30 | 90 | .247089 | 135 | 210 |
| .50 | 34 | .564504 | 51 | 80 |
 
These are planning sensitivities, not new sample observations, actual cash P&L, final stopping thresholds or claims of edge. Neither d nor rho is estimated. Adjacent blocks need not satisfy AR(1); sparse dates, season boundaries, overlapping games and heavy-tailed score differences require empirical design review. With zero qualified blocks power for actual data is unknown. Do not use candidate prediction counts as independent sample size.
 
## E3 proposed pre-outcome policy (draft, not independently anchored)
Separate predictive and price-dependent economic evaluation. Before collecting evaluation outcomes, version and independently bind the policy and frozen release/cutoff/receipt manifest. Use canonical distinct-game contract sets, exact paired quote IDs with earliest eligible matched receipt (ties reject ambiguous matches), fixed side convention for broad calibration, deduplicate unordered repeated combinations, no post-outcome filtering. Maintain separate market/sport/leg-count strata; primary proposed score is paired joint log loss (challenger minus independence, same marginals); Brier and marginal reliability secondary. Use one prespecified slate-date/temporal-block estimand rather than ticket-weighted replication. Abstain on insufficient data or unresolved serial dependence; choose meaningful raw score effect and estimate variance/dependence in a separate earlier pilot, freeze block length, horizon and stopping rule before untouched holdout; no repeated significance peeking. Zero realized probability must not be silently clipped after the fact. No combined-price-derived return metric unless authentic exact offer and settlement terms are available. E4 retains equal gross and incident-exposure comparisons as distinct estimands, not interchangeable. No automatic promotion or authorization. Draft choices require later review and independent timestamp; no claim of fully preregistered validation.
 
## Reproduction
Executed Python 3.13.5 / SciPy 1.17.0 locally; six assertions passed (four threshold boundaries, decreasing required n with d, null rejection probability). New design checks separate from the previously completed 158/158 unified and 9/9 orchestration inventory, which were not rerun.
```python
import math
from scipy.stats import nct,t
from scipy import __version__
from sys import version

def power(n,d):
    c=t.ppf(.975,n-1)
    nc=d*math.sqrt(n)
    return nct.cdf(-c,n-1,nc)+nct.sf(c,n-1,nc)
rows=[]
for d in [.1,.2,.3,.5]:
    n=next(n for n in range(3,3000) if power(n,d)>=.8)
    rows.append((d,n,power(20,d),power(n-1,d),power(n,d),math.ceil(n*1.5),math.ceil(n*7/3)))
for d,n,p20,p_prev,p_hit,n02,n04 in rows:
    assert p_prev < .8 <= p_hit
    print(f'{d:.1f} {n} {p20:.6f} {p_prev:.6f} {p_hit:.6f} {n02} {n04}')
assert all(a[1]>b[1] for a,b in zip(rows,rows[1:]))
assert abs(power(20,0)-.05)<1e-12
print('6 assertions passed; scipy',__version__,'python',version.split()[0])
```
 
## Checkpoint and next task
Inventory unchanged from prior close: Nov25/26 NCAABB V4 Through2025/V5 Prospective Shadow and Nov22–23 NBA R4/R3: 941 candidate predictions, 939 exact quote joins, 498 storage chronology corroborated, zero independently authenticated predictions/combined offers. Feature and quote cutoffs not newly verified; 59 summed games not pooled independent sample. No new empirical calibration, dependence estimate or cash P&L. E1 partial; E2 evidence search did not recover qualified source; E3 advanced design only; E4 partial; E5 pending. Formal status 7/16 complete: V1,V2,V3,V4.1,V4.2a,V4.2c,V4.2d; partial V4.2b,V4.3,V4.5–8; blocked V4.4,V4.9; pending V4.10. Next: E3 specify independent pilot/holdout separation and calendar block sensitivity/uncertainty criteria, or E1/E2 if new original receipt available. No production edits, personal data, model promotion or wagers. This report is a single research-only commit containing the executed reproduction code; latest CI not yet checked.
