# A1/A2 | December 21 Grand Salami schedule test

Night of December 21, 2026 • 23:00 CST • nhl-gs|2026-12-21|pr94|a1-a2 • P2/P5

## Decision

Keep December 21 excluded. Use an independent frozen schedule as the official set and derive the cutoff from its earliest scheduled start. The existing research manifest check compares supplied fields. Agreement between lists by itself cannot establish complete membership. No change to a release or to the preregistration.

## New chronology evidence

Against [PR #94 at opening checkpoint](https://github.com/jbergmann56/sports-betting/commit/e92c252156ac6f1ad700a0e6769a6176e31ff35f), [#80](https://github.com/jbergmann56/sports-betting/commit/1ffee99ea41be6f223fbd86646c5934fc4232cc3) added two commits since 56f26a94, including the fifth start record. [#99](https://github.com/jbergmann56/sports-betting/commit/2e4eb6309e3e46e4b15250faefe0e5741acbaa5a) still points to the same Dec 21 handoff. Neither supplied new paired receipts, the Oct 25 book contract or the original V15 issue ledger. No archive recheck.

The five games 2026020585–589 belong to one Chicago regular-season date. Match the #94 constituent and aggregate storage hashes to #80's first and duplicate snapshot metadata. Restrict linkage to OU using game ID, market, exact line, release and first snapshot digest. The 15 keys cover five games across Day-0 V1, Legacy SegmentChampion (research) and V15 Conditional Count V6. Four lines are 6.5 and one is 6. No extra games or forecasts enter the study. The direct GS line and release-specific forecast snapshot are unavailable in this coverage record. Exclude aggregate winner sides and all outcome and probability fields.

In ID order the scheduled UTC times were Dec 21 19:00 and Dec 22 00:00, 00:00, 02:00, 03:00. Actual starts from the pinned #80 notes were 8, 9, 8, 12 and 8 minutes later to reported precision. The [first NHL report](https://www.nhl.com/scores/htmlreports/20262027/GS020585.HTM) independently confirmed 14:08 EST. Direct retrieval of the other four reports failed here, so their timestamps rely on the cited notes. The exclusive cutoff remains 19:00 UTC, including the eight-minute gap before play. History ends December 20. Constituent and aggregate files were preserved 10,530.626643 and 9,147.608163 seconds before cutoff. Those storage times cannot establish quote freshness or a violation of the 300-second span. Zero of 12 original total-side timestamps, direct authenticity, common book and independent settlement confirmation remain unresolved. The all-games-official rule was supplied. Keep 0/5 paired dates and 0 new observations.

## Independent schedule sensitivity

Hypothesis: removing the same members from every list can conceal both a membership failure and a late timestamp. Cross all 31 nonempty subsets with 18:59 and 19:01 UTC. Use synthetic simultaneous times, a pre-cutoff feature timestamp and identical book, rule and two-sided fields from the unchanged synthetic control. Compare each submitted set as its own reference with the pinned schedule as reference. In both arms compute first start from the reference. No actual prices, outcomes or score estimates enter.

| Test | Internal reference passes | Independent reference passes |
|---|---:|---:|
| 18:59 full | 1/1 | 1/1 |
| 18:59 incomplete | 30/30 | 0/30 |
| 19:01 full | 0/1 | 0/1 |
| 19:01 incomplete | 15/30 | 0/30 |

The 15 late passes are exactly the nonempty subsets of the four later games. Both arms agree on the complete control at both times. These paired scenarios overlap. Counts describe the designed cases only. The prior 12 single/compound mutations tested different conditions. No inference about deployed behavior, model quality or real error rates follows.

## Verification and handoff

The [result](../results/2026-12-21-nhl-gs-slate-boundary.json) pins all source paths, commits, and SHA-256 values. To replicate, pass original bytes by source key and the pinned manifest module to the [analysis](../../../scripts/research/2026-12-21-nhl-gs-slate-boundary.py) function analyze. Python 3.12, deterministic. Verify every size k against C(5,k) before cutoff and C(4,k) after for the internal arm. Independent reference accepts only the early full set. All five size checks passed, 11 single-source byte mutations raised digest errors, and sorted two-space JSON with trailing newline reproduced exactly.

- Analysis SHA-256 `50962202a7f450f439eae612d8db456458ffcfa0dd91d26371722ce2f02adec0`
- Result SHA-256 `03db0ff90838d5614db487b693d3ced856bd46fe9753f8df01a3d14094e99c5e`
- Release under test is the research manifest dated 2026-12-21, SHA-256 `d618ba3c5ccdb271f5c86af219e453a9d98a3b14918488bfeab0675d84955f30`. No application change proposed. The parity target is one early full-set pass and zero other passes across the 62 schedule-referenced scenarios. The registered integer-split minus market-sum Poisson Brier comparison remains pending. V14 is audit-only, parity matched secondary, exact V15 excluded.
- Next check fresh receipts only. If absent, test whether an inconsistent supplied first start alone shifts eligibility with membership fixed and the quote span held constant. No operational action.
