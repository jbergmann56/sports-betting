# December 2, 2026 — $1 exploratory betsheet source recovery, checkpoint 3

**Scope:** private Bovada December 1 account export and previously saved research betsheets. This file contains aggregate analytical findings only; individual ticket IDs and account export content are not committed.

**Status:** Research evidence, not a scoring or model promotion. No model, eligibility, stake sizing or registered authority changed.

## Current reconciled $1 cohort

- **37 settled $1 tickets; actual cash P&L -$6.25.**
- **10 exact archived side/line/odds matches**, all with archive time earlier than bet placement; matched cash **-$0.46**.
- **21 selection/market matches whose original placed price is different, unverified, or absent**; cash **-$6.51**. These are not certified original quote-price model recommendations.
- **6 without recoverable original matching selection/contract evidence**; cash **+$0.72**.
- Buckets are disjoint; 10+21+6 = 37 and -0.46-6.51+0.72 = -6.25.
- Any matched bet may appear with several model scores. Cash counts once per sportsbook wager, not once per model.

### Important newly recovered comparisons

- November 28 NCAA basketball: all **12 $1 selections** appear on a preserved pre-placement positive-EV sheet, predominantly V4 **Lean**. Display/selection matching does not verify original bet odds. Combined actual cash -$3.93.
- November 29 NCAA basketball: all **8 $1 selections** have pre-placement market/side/line archive evidence, **6 exact price matches** and 2 prices changed. Combined cash -$2.30. V4 and V5 frequently disagree; model Pass/Lean must be preserved.
- November 25 Grand Canyon -9.5 $1 loss: exact -110 archive from before placement. V4 +4.88% modeled EV but status **PASS**; V5 approximately +4.11% research EV. Positive model EV does not imply production authorization.
- November 27 Utah Jazz moneyline $1 loss: archived R3 B+ model score used a **different +300 price** from the placed +330; match is selection-only, not same-price original authorization.
- December 1 Chattanooga -11.5 $1 loss: archived -115 quote vs placed -110, V4 Lean and V5 Pass, research status.
- Four NFL $1 wagers, one Nov26 Hawaii -16.5 NCAA basketball wager, and one Nov27 Tulsa -1 NCAA football wager have not been assigned an identical original scored contract. Nearby source quotes are insufficient (e.g. LV +4.5 != LV +6; Tulsa +1 != Tulsa -1).
- Previously recovered NHL Week 8 Over cohort of 27 same-price archived-before-placement tickets remains a research comparison with negative realized cash P&L. Bookmaker quote-time provenance and original authorization are unverified.

## Current-season actual-profit direction candidates (partial itemized archive)

The authoritative Dec 1 workbook reports 1,234 resolved/voided wagers, $26,857.74 staked, and -$3,451.79 *ticket-level* actual cash P&L before a separate -$130.12 football accounting adjustment. Its itemized sheets expose **1,204** distinct tickets; 30 remaining summary-covered tickets represent **$72.61** staked and **-$22.29** ticket P&L, not attributable to an individual model in this read.

Normalize case variations in market names before ranking:
- NHL Puck Line **Home**: 39 decisive itemized tickets, **+$172.44 actual cash**, approximate ROI **+25.3%**.
- NBA Spread **Home**: 33 decisive itemized tickets, **+$141.03 actual cash**, approximate ROI **+17.4%**.
- NHL game Total **Over**: 170 itemized tickets, 162 decisive, **-$378.14** cash.
- NCAA basketball Spread **Home**: 103 itemized tickets, 98 decisive, **-$281.29** cash.
These are **directional market cohorts, not verified original frozen model/version/tier segments**. No automatic authority promotion from a profitable direction or incomplete archive. The prior condition of 30 decisive settled tickets + positive *current-season cash P&L* applies only after true model-specific attribution; multiple tickets on the same game remain correlated.

## Required next work

1. Source the six remaining exact historical prebet quotes/scores or mark permanently unresolved. Explicitly mark line/price mismatch and after-placement scores.
2. Recover the 30 tickets absent from the itemized export and close the itemization-to-summary bridge.
3. Produce unique, exact-original model/version/tier attribution across all 1,234 tickets, with research/Pass/Lean and retrospective fallback separated.
4. Compare current-season net dollar profit first, then 30-bet gates, trend, $1-flat performance, realized vs expected EV, matched-price outside baselines, and staking policy.
5. Keep non-Git private data outside the repo; add redacted synthetic fixtures and unit tests before any implementation, then PR review. **No code tests executed in this research-only checkpoint.**
