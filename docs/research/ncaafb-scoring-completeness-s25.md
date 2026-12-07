# S25 — Verified historical cash cohorts and sizing archive search (2026-12-06)

## Result

The 52-task NCAAFB Scorecard Population Remediation plan is now **30/52 complete (57.7%)**. This advances D6–D8 from the locally recovered historical cash registry and closes E2 after a full archive search. The Dec. 5 current-board score rows remain unchanged and research-only.

### Historical cash registry — D6–D8 complete

The local v7 workbook and companion cohort files link 36 settled account wagers to archived score sheets using exact game, selection, line and price. Each source score workbook predates the recorded placement. The registry groups those records by original workbook, original model version, market and original tier; it does not reclassify them under a later model.

- 36 matched historical wagers across 10 archived cohorts
- $652.53 risk; −$185.54 realized cash P&L; −$5.15 per wager; −28.43% ROI
- Source bridge: Rev5 read-only snapshot, SHA-256 `45ab1ae0091faee771f73f3ecfab60aeb32868fd6b6be72f8e2a16910eff87fd`
- Structural segment and Adjusted Kelly were not supplied by the archived rows and remain null with explicit reasons.
- These aggregates are in separate historical workbook tabs. No cash is assigned to any Dec. 5 score row; the 36 records are not presented as the full NCAAFB account history.

The transaction-level source and workbook remain local; no wager identifiers or account exports were added to this PR.

### Adjusted Kelly archive search — E2 complete, recovery still open

Searched all 56 ZIP archives under Sports-Betting and Gambling and inspected NCAAFB-specific source members, including the nested Week 11 package in the exact R13 import. The R13 import checksum is unchanged: `01d61849512f9422078c7c451f17718b9da5c34fdf58d428da5479ea097fe247`.

The recovered NCAAFB authority describes a shared-μ/group-Beta joint expected-log allocation, but its archived scorer does not implement that optimizer. The 14,401-row `posterior_quadrature.csv` supplies Intercept/Slope/Weight nodes for the continuous challenger; it is not the Champion's group-posterior nodes or a portfolio-sizing implementation. No NCAAFB-specific executable optimizer or Champion posterior-node archive was found. A generic NBA optimizer was not reused. E3–E6 remain open; no sizing values were inferred.

### Repeatability and Dec. 5 package

The two saved Dec. 5 replay receipts have identical hashes for `all.csv`, `positive.csv` and `features.csv`. This verifies deterministic output for the same saved inputs only; it does not authenticate the manual Bovada quote time or the retrospective feature snapshot. F9 therefore remains open.

The local v7 Excel readback contains seven sheets, 50 current-board score rows and 36 separate archived historical score rows. Its companion exports retain the research-only status. The 50 rows have 10 internal EV/Full Kelly values from Shadow V3, 10 SP+ moneyline EV comparisons, published SP+ probabilities/margins on 50 rows, zero Adjusted Kelly, and zero row-level historical cash. SP+ spread/total EV remains uncertified. No model, tier, calibration or production authorization changed.

## Full plan position

| Workstream | Complete | Total |
|---|---:|---:|
| A — Internal model scoring | 3 | 11 |
| B — Historical inputs | 3 | 7 |
| C — SP+ benchmark | 6 | 10 |
| D — Historical cash performance | 8 | 9 |
| E — Adjusted Kelly | 2 | 6 |
| F — Scorecard delivery | 8 | 9 |
| **Total** | **30** | **52** |

**Completed:** A1–A3; B1, B2, B4; C1–C6; D1, D2, D4–D9; E1–E2; F1–F8.

**Remaining:** A4–A11; B3, B5–B7; C7–C10; D3; E3–E6; F9.

- A — Separate numerical scoring from eligibility; restore supported Champion, Challenger, ML and PFPA outputs; validate complementary sides and push probabilities; execute and reconcile supported models.
- B — Verify remaining historical weeks; resolve provider game identity; automate refresh; certify pregame cutoffs and leakage controls.
- C — Recover spread/total calibration; resolve forecast/quote provenance; complete supported scorecard comparisons; automate forecast refresh.
- D — Recover structural segment assignments for historical cash.
- E — Recover Champion posterior nodes and the original/reconstructable optimizer; reproduce historical sizing; validate scorecard integration.
- F — Certify repeatability with authenticated daily inputs.

## Verification and GitHub

No code or model files changed in this checkpoint. The previously recorded S24 verification remains: 59 focused tests passed with zero skips; the pinned R13 golden replay produced eight identical outputs; full discovery had 219 passes and one unrelated NCAABB external-input skip. The new local workbook readback and replay hashes were checked for this checkpoint.

PR #29 remains open and draft into `sport/ncaafb`; this checkpoint does not merge the PR or promote a model.