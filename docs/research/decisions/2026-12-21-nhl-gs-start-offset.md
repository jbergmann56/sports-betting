# December 21 Grand Salami | Which clock governs eligibility?

A1/A2 • P2/P5 • 23:00 CST same-slot addendum • `nhl-gs|2026-12-21|pr94|a1-a2`

Use the earliest independently verified scheduled start for the registered paired cohort. A complete list of games and a five-minute span alone cannot establish that the quote set was available before the scheduled cutoff. The research validator trusts the start supplied by its caller. No application change or new authorization is proposed.

## Scope and evidence

Resume [#94](https://github.com/jbergmann56/sports-betting/commit/b918feaa05e4fc71a0c62b4fbdb9216d6e0a342a) after the [membership test](2026-12-21-nhl-gs-slate-boundary.md). [#80](https://github.com/jbergmann56/sports-betting/commit/1ffee99ea41be6f223fbd86646c5934fc4232cc3) supplied the pinned schedule. Its [later update](https://github.com/jbergmann56/sports-betting/commit/5f903b55d7575ad3d0229d37f10678b5c6695202) concerns individual markets and adds no A1/A2 evidence. [#99](https://github.com/jbergmann56/sports-betting/commit/58920c44dfbf1c1b1c88dd33877a286bdbc1e482) added only an individual-game plan. Its Dec 21 handoff blob a653cdf62829ae3db1aa3af60b6164fd9b357387 is unchanged. No new direct receipt, original October 25 contract or exact historical V15 issue ledger appeared. No archive search or duplicate date. Both reference PRs are read-only.

Use the [frozen schedule](https://github.com/jbergmann56/sports-betting/blob/1ffee99ea41be6f223fbd86646c5934fc4232cc3/docs/research/reproduction/nhl-2026-12-04/dec21_native_totals_schedule.csv) for the complete December 21 Chicago regular-season set, IDs 2026020585–2026020589. Its first scheduled start was 19:00 UTC, with the [first actual start](https://www.nhl.com/scores/htmlreports/20262027/GS020585.HTM) reported to the minute at 19:08. The [protocol](../plans/2026-12-04-nhl-grand-salami-paired-cohort.md) requires all quotes and features strictly before 19:00. The interval from earliest to latest capture must be at most 300 seconds. Actual feature history ends December 20. The coverage record has zero of 12 original side timestamps. The supplied official-time rule needs independent confirmation, as do common book and direct provenance. No release-specific direct line or score snapshot is admitted. Archive timestamps cannot fill these gaps.

## Experiment and result

Hypothesis — shifting only the supplied first start by d seconds moves the last acceptable whole second by d, even with complete membership. Use the unchanged December 21 synthetic manifest, one timestamp per pair, constant matching book and rule, two sides per pair and synthetic features at 16:00 UTC. Hold the five constituent pairs together. Put the direct pair 300 seconds after them, then repeat with the order reversed. At each of 961 latest-capture seconds from 18:52:00 through 19:08:00 UTC inclusive, vary only the start argument. No archived price, outcome, model output or external forecast enters.

| Supplied UTC start | Passes per order | Late passes | Early exclusions | Last pass UTC |
|---|---:|---:|---:|---|
| 18:59 | 420/961 | 0 | 60 | 18:58:59 |
| 19:00 scheduled | 480/961 | 0 | 0 | 18:59:59 |
| 19:01 | 540/961 | 60 | 0 | 19:00:59 |
| 19:08 reported start minute | 960/961 | 480 | 0 | 19:07:59 |

Both orders agree. The 480 extra admissions cover exactly 19:00:00 through 19:07:59. These deterministic scenarios overlap. They estimate neither real misclassification rates nor deployed behavior. They do not show that any real quote was late. Uncertainty intervals, calibration, pricing and return statistics are unavailable. The prospective integer-split minus market-sum Poisson Brier comparison remains empty. No frozen V11 or other model scoring changes.

## Reproduction and decision

Pass byte strings keyed by the [result](../results/2026-12-21-nhl-gs-start-offset.json) source map and the pinned research manifest module to the [analysis](../../../scripts/research/2026-12-21-nhl-gs-start-offset.py) function `analyze`. The boundary, protocol and manifest come from #94 above, the schedule from #80. Python standard library, no random draws. All eight counts matched 480 + d, four negative controls rejected a 301-second span or a feature at cutoff, four individual source mutations failed integrity checks, and sorted two-space JSON with trailing newline reproduced byte for byte.

- Research manifest SHA-256 `d618ba3c5ccdb271f5c86af219e453a9d98a3b14918488bfeab0675d84955f30`
- Analysis SHA-256 `aec9fc9984f71ae0165e9a243ed3f0a8aa82f10070c63ba055fc83b5377d4b99`
- Result SHA-256 `287f7092efea21d72d11e64b2cfa2b800f649dbef7f2adce988373b70f2012a4`

Retain the independent schedule as the reference. The parity target under the scheduled clock is 480 passes in each order and zero late admissions. Next review new original evidence only. If absent, quantify how using pair timestamps can conceal a stale or late side when the two sides have distinct capture times. Keep the study active.
