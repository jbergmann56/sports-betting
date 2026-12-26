# NHL Grand Salami delta evidence gate — December 21, 2026 at 22:00 CST

**Task key:** `nhl-gs|2026-12-21|pr94|a1-a2`  
**Assigned research HEAD:** PR #94 opening head `c6431cf93ec0b8881af2bff79560b5198762dbf4`  
**Evidence class:** retrospective intake/protocol coverage; no outcome scoring, pricing or authority

## Objective and hypothesis

Determine whether anything added after the December 20 close supplies new eligible A1/A2 Grand Salami evidence. The hypothesis is that the December 21 slate improves official membership and identity coverage but remains ineligible because original quote provenance is absent. Baseline: zero admitted dates under the registered December 4 paired-cohort protocol.

## Sources, population and exclusions

The prior population is the latest archived run on December 11, 12, 13 and 19: four dates, 30 games, eight direct-total sides and 60 constituent-total sides. Its pinned result is `docs/research/results/2026-12-21-nhl-gs-blocker-coverage.json`, SHA-256 `3df99043bd8f344f6f7d64856945e7063e3562fdbfa5d5e279c5570290e4d931`.

The only new #94 source evidence after close is the December 21 slate result, Git blob `d1ca222589e9c7643ec4d540b6d2efaaf786d81a`, SHA-256 `f6c78ea85d44ad2623bbea1cba78e75b3a4d9b8a8abe17fb023a9c5c964c7021`. It identifies official games `2026020585` through `2026020589`, two direct total sides and ten constituent total sides. The aggregate source digest is `047e9bdc9d85e310a500e80e8cbc88f8b4cd7b2da9207771024b6334d27d3a1b`; constituent source digest `90c858de79148190e878cc695bb3679001449281733b08b6a19c960da17c7ad6`; official schedule digest `7e1ecff2f75fa9bf352850d1911ad80cc9d8c7e348b8f50b4c027a53a27e380e`. Feature history ends December 20.

The storage timestamps, 16:04:29 UTC and 16:27:32 UTC, are preservation times and are explicitly excluded as bookmaker observation times. Outcomes, prices without original provenance, account data, individual-game calibration, portfolios and segments are excluded.

Read-only delta checks found:

- #80 advanced 15 commits and 16 paths after the handoff snapshot `739c2dd...`; all are individual-game or historical individual-market work. New A1/A2 source evidence: 0.
- #99 advanced one consolidation commit and 11 paths after `d9fa4f...`; it references #94 but adds no independent A1/A2 source evidence. New A1/A2 source evidence: 0.

## Method and findings

Validate the two committed JSON inputs by SHA-256, add the new slate once, and map documented and missing fields to the registered primary gates. No overlapping game or source counts are added from #80 or #99.

| Coverage | Prior four dates | December 21 addition | Combined |
|---|---:|---:|---:|
| Dates | 4 | 1 | 5 |
| Games | 30 | 5 | 35 |
| Direct total sides | 8 | 2 | 10 |
| Constituent total sides | 60 | 10 | 70 |
| Original quote timestamps | 0 | 0/12 | 0 |
| Eligible primary dates | 0 | 0 | 0 |

| Registered evidence field | Dates passing / 5 | Interpretation |
|---|---:|---|
| Complete official membership | 1/5 | December 21 only |
| Stable official IDs | 1/5 | December 21 only |
| Explicit rule field present | 1/5 | User-supplied rule; independent settlement confirmation pending |
| Authenticated direct GS quote | 0/5 | Missing |
| Original direct quote times | 0/5 | Missing |
| Original constituent quote times | 0/5 | Missing |
| Independently verified same-book identity | 0/5 | Missing |
| Verified five-minute pre-puck window | 0/5 | Cannot be computed |

The new slate has 0% timestamp coverage across its 12 required total sides. It therefore cannot enter the primary cohort even though official membership, stable IDs and prior-only features are documented.

## Release, comparison baseline and decision

This does not score a model. V14 original remains an audit comparator; integer split and parity remain registered challengers; market-sum Poisson remains the control. Exact V15 stays blocked because its originally issued ledger, event joins and feature cutoffs have not been recovered. Frozen V11 and all operational roles remain unchanged.

Decision: `NO_NEW_ELIGIBLE_A1_A2_EVIDENCE_PRIMARY_COHORT_REMAINS_EMPTY`. Proposed application change: none. Prospective Brier/log loss, calibration, EV, ROI, CLV, Kelly, tiers, stakes, wagering authorization, promotion and actual cash P&L are unavailable.

## Reproduction, parity target and next task

Research module `scripts/research/nhl_gs_night_delta_20261221.py` has SHA-256 `815b4109b593ce515c967dd9c6aea20e8c1a1c9b6c672e86fbf3bd91c2925828`. Result `docs/research/results/2026-12-21-nhl-gs-night-delta.json` has SHA-256 `b0c9ed10067b296e0c4ffd6e3219cd1aebba34b21923338bee064e779fafbde6`. Twelve assertions validate source pins, counts, zero timestamp coverage, zero admissions, PR-scope classification and no authority effect.

Parity target for any Claude handoff: reproduce all five dates, 35 games, ten direct and 70 constituent total sides; preserve zero eligible dates; never substitute storage time for quote time or treat the user-supplied rule as independently authenticated book settlement evidence.

Next task: admit only a new complete same-book direct/constituent capture with original per-quote times and independently verified rules, or immutable original V15/October 25 receipt evidence. Do not repeat the exhausted archive audit.
