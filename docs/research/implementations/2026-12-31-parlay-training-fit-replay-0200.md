# December 31 02:00 CT — E1 historical inputs and calibration-fit reproduction

Night Dec 30–31; opening plan d7b153cf783e181b9ca93dde99f6d57885460e84 unchanged. Entry PR95 open draft, 121 commits / 123 files, head f54cfda486c3482e9f3fd610138810949dcd8c17; PR31 closed unmerged. Entry workflows Verify repository contracts and Research path guard both completed success. No separate midnight checkpoint identified in prior report. No production or wager change.

## E1: new results

Hypothesis: original pinned historical data reproduce the frozen Phase 6 model and Phase 7 calibration membership and coefficients. Locate source by original Phase 6 decision's documented private directory data/daily/NCAAFB/research_20261218/validation, rather than global filename searches (which returned zero). Directory contained 15 entries, 12 pinned inputs. All 12 provider SHA-256 checksums and independent SHA-256 hashes of downloaded bytes match scripts/research/ncaafb_p6_inputs.json at 7dabb0272f330e7fff002ee0e3e5b16df661a35b. SHA-256 known-answer abc passed. Total 784831 bytes, 7766 schedule rows, 393 separate postseason outcomes. Private bytes not committed.

| Season | Schedule | Regular target | Postseason target | Total |
|---|---:|---:|---:|---:|
|2015|764|361|40|401|
|2016|759|359|40|399|
|2017|775|370|39|409|
|2018|771|370|38|408|
|2019|772|394|39|433|
|2021|769|364|37|401|
|2022|775|359|41|400|
|2023|791|374|41|415|
|2024|790|404|39|443|
|2025|800|409|39|448|

Train 2851 (2577 regular, 274 first postseason); calibration/test 1306 (1187 regular,119 first postseason). 4157 distinct targets; 0 overlap, 0 unmatched postseason outcomes, 0 prior-validity or three-game team-history failures. 51763 repeated prior-game uses checked, not independent events. 2020 excluded. Weekly 8–16 targets; prior weeks and 24h after scheduled kickoff gate, future postseason scores masked. Original model explicitly retrospective; 2023–25 previously studied and used for calibration, not untouched prospective test. No new observations.

Independent NumPy 2.3.5 / SciPy 1.17.0 replay (OPENBLAS_NUM_THREADS=1) produced P6 model JSON 132430 bytes, exact SHA-256 916c190201ca7d639aaf1ab519c94ead071d2b24283e419aae3a8ec4beb2a461, matching archived Phase 7 lock. Frozen lock hash verified; calibration file matches lock. Reconstructed P7 training row JSON hashes matched all three frozen vintages; all 15 rounded coefficients identical. L-BFGS-B each converged in 11 iterations; objective difference vs frozen coefficients 0.0 each.

| Target year | Fit years | Games | Membership hash match | Max absolute rounded beta difference |
|---|---|---:|---|---:|
|2024|2023|415|yes|0|
|2025|2023–24|858|yes|0|
|2026|2023–25|1306|yes|0|

Numerical training reproducibility established for these sealed artifacts; original exact Python execution bytes (3 files) and independent historical source availability remain unverified. This is a local research refit for comparison only; frozen model, production roles and probabilities unchanged.

## Reproduce using pinned research functions

The independent local replay reimplemented sample/ratings/weights/fit as specified in P6/P7 sources; equivalent shorter verification below uses the published candidate functions (not a separate execution of this wrapper). Run in authorized historical checkout containing both modules, with private history directory and private Phase7 lock/calibration. No private bytes printed or published. Fail closed on hashes and compare rounded betas.

```python
import hashlib,json,sys
from pathlib import Path
from scripts.research.ncaafb_p6 import PIN,freeze,sample,Model
from scripts.research.ncaafb_p7 import fit
p=Path(sys.argv[1]); q=Path(sys.argv[2])
sha=lambda b:hashlib.sha256(b).hexdigest()
for n,h in PIN.items():
    assert sha((p/n).read_bytes())==h,n
lock=json.loads((q/'lock.json').read_bytes())
assert sha((q/'lock.json').read_bytes())=='c469dcf1ce1498920bdef2797ac95e05f7403af9fc574581e34aa3d50be3c10b'
assert sha((q/'calibration.json').read_bytes())==lock['hashes']['calibration.json']
cal=json.loads((q/'calibration.json').read_bytes())
blob=freeze(p)
assert sha(blob)==lock['phase6_sha256']
model=Model(blob)
tr=list(sample(p,True)); te=list(sample(p,False))
assert len(tr)==2851 and len(te)==1306
assert len({r[2] for r in tr+te})==4157
for year in (2024,2025,2026):
    rows=[r for r in te if r[0]<year]
    expected=cal[str(year)]
    assert sha(json.dumps(rows).encode())==expected['training_sha256']
    actual=fit(model,rows,year)
    assert actual==expected,(year,actual['games'])
    print(year,len(rows),'match')
```

## E2/E5 and carry-forward

Public refresh Dec31: static specials and static booster show 12 matched Dec31 football promotional identities with matching displayed prices but clock difference ten hours (04:05 Jan1 vs 18:05 Dec31). Primary generic booster still displays Dec30 material. Cross-sport Dec30 primary vs static booster: 2 of 3 displayed prices differ; stated reference time differs. Sources https://www.bovada.lv/sports/specials/parlay-booster and https://static.bovada.lv/sports/specials/parlay-booster and https://static.bovada.lv/sports/specials . Zero newly qualified standard executable offers; no hypothetical prices admitted. Direct git ls-remote failed 128 DNS again. No full regression execution, 41/260 last core, 287 permanent inventory incl 27 self-tests. No new permanent cases. Cohort remains 34: 10 strict settlement, 1 supplemental,12 provisional,11 pending. Prior Brier deltas P7-P6 strict +.000896468,+.004695844,+.006350462; provisional -.002456359,+.000533948,+.000265132; no new marginal scores or actual cash P&L. Formal 7/16 unchanged. E1 advanced input/fit reproducibility, E2 partial, E3 pending, E4 blocked, E5.1 blocked, E5.3 outstanding. Next: independently verify raw provider snapshot revision timing and recover exact Python bytes, or advance new independent pregame cohort if unavailable. No private files, personal account information or secrets committed.
