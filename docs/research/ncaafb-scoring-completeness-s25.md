# S25 — Kelly archive search and cash chronology correction (2026-12-06)

## Correction to the first S25 draft

The first S25 commit incorrectly credited D6–D8 using the earlier v7 workbook's 36 exact contract matches. A later timing audit in v10 and the superseding v14 workbook corrected the comparison to account placement timestamps. The original v7 aggregates must not be treated as verified model-attributed cash:

- 34 of the 36 exact-contract archive matches were created after account placement and are excluded from model attribution.
- The other two archive timestamps precede placement, but both account rows are marked `NOT_INDEPENDENTLY_VERIFIED`.
- None of those 36 rows supports closing D6–D8. The structural segment and Adjusted Kelly fields remain unavailable.

This correction supersedes the initial S25 cash-registry claim. The S24/v14 workbook is the current local deliverable.

## Result and progress

Only E2 is newly complete after S24. The 52-task plan is **27/52 complete (51.9%)**. The reconciled two-ticket cash cohort remains available as separate actual account performance: $39 risk, −$39 cash P&L and −$19.50 per bet. The matched Arkansas ticket is shared by two pre-wager research signals and is counted once; it is not production-authorized and is not assigned to any Dec. 5 score row.

### E2 — Search original optimizer archives: complete

Enumerated all 56 ZIP archives in Sports-Betting and Gambling (3,032 top-level archive members) and searched local NCAAFB model/source files. Both nested NCAAFB Week 11 packages were inspected, including the package inside the exact R13 import. The original NCAAFB authority describes a shared-μ/group-Beta joint expected-log method, but the archived NCAAFB scorer does not implement that optimizer. The 14,401 data rows in `posterior_quadrature.csv` are Intercept/Slope/Weight nodes used by the continuous challenger, not the Champion's group posterior or a portfolio-sizing implementation. No NCAAFB-specific executable optimizer or Champion posterior-node archive was found. A generic NBA optimizer was not reused.

The exact R13 import checksum remains `01d61849512f9422078c7c451f17718b9da5c34fdf58d428da5479ea097fe247`. E3–E6 remain open; no Adjusted Kelly value was inferred.

## Current scorecard evidence

The local v14 workbook readback has eight sheets, 50 Dec. 5 score rows, zero score rows with cash assigned, and a separate recovered-signal match tab. The two research signals map to one actual ticket, non-additively. The separate account report has two settled NCAAFB tickets, $39 risk, −$39 cash P&L and −$19.50 per bet.

The Dec. 5 rows remain research-only: 10 numeric EV/Full Kelly values are from Shadow V3 research; no Adjusted Kelly is available; published SP+ probabilities/margins are normalized but unverified, with no certified SP+ EV. The manual Bovada board time and native quote IDs are unverified, and features are marked retrospective. No model, tier, calibration, production authorization or wager instruction changed.

Verified local deliverable hashes:
- Excel: `389007e897ce5701196da887f2e0ba101df0b15aef2c734993d8e8c994eb9838`
- CSV: `30c8aa938fd30b2ce69884d04bee3a95a04695eb21a0c4b844e82172a454c9d1`
- JSON: `f7c68755901bf0787a29a13e7eaa24a0a4bf53907cca255bafd9d5bbf4eace97`
- Interactive HTML: `b06d4266cd659080dba8da739afa444436d08dfc360d019672500d1dcc9ac02a`

These remain local; no account export or ticket-level transaction data was added to GitHub.

## Full plan position

| Workstream | Complete | Total |
|---|---:|---:|
| A — Internal model scoring | 3 | 11 |
| B — Historical inputs | 3 | 7 |
| C — SP+ benchmark | 6 | 10 |
| D — Historical cash performance | 5 | 9 |
| E — Adjusted Kelly | 2 | 6 |
| F — Scorecard delivery | 8 | 9 |
| **Total** | **27** | **52** |

**Completed:** A1–A3; B1, B2, B4; C1–C6; D1, D2, D4, D5, D9; E1–E2; F1–F8.

**Remaining:** A4–A11; B3, B5–B7; C7–C10; D3, D6–D8; E3–E6; F9.

- A — Separate numerical scoring from eligibility; restore supported Champion, Challenger, ML and PFPA outputs; validate complementary sides and push probabilities; execute and reconcile supported models.
- B — Verify remaining historical weeks; resolve provider game identity; automate refresh; certify pregame cutoffs and leakage controls.
- C — Recover spread/total calibration; resolve forecast/quote provenance; complete supported scorecard comparisons; automate forecast refresh.
- D — Recover structural segment assignments; build a verified compatible cash registry; populate model-attributed cash P&L and P&L per bet.
- E — Recover Champion posterior nodes and an authorized/reproducible optimizer; reproduce historical sizing; validate integration.
- F — Certify daily repeatability with authenticated inputs. Same-input replay hashes are identical, but do not authenticate the board or pregame features.

## Verification and GitHub

No code or model files changed. S24 recorded 59 focused tests passed with zero skips, eight identical pinned golden outputs, and full discovery with 219 passes and one unrelated NCAABB external-input skip. The earlier incorrect S25 draft was superseded by this chronology correction.

PR #29 remains open/draft/unmerged into `sport/ncaafb`. This checkpoint does not merge the PR or promote a model.