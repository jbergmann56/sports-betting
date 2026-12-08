# Week12 integer-line push-count diagnostic — 2026-12-05

## Objective and hypothesis
Resume draft PR #26 from `677d419c7e986e605ba45efcdeb3970cb5a5bb1a`, after reading the latest PLAN_B.md and VERIFICATION_LEDGER_EVALUATOR.md. The preceding spread segmentation flagged four pushes versus approximately1.15 expected. This follow-up asks how unusual that count is under the frozen per-game marginal probabilities and explicit dependence assumptions. It is **post-hoc, exploratory, single-week** research; neither the diagnostic nor its tail direction was selected before seeing the push count.

## Exact sources, population and exclusions
Read only the prior committed [61-game CSV](evidence/20261205_spread_segments/games.csv), SHA-256 `6762cbc7a560e7f6da10209c04c7aabd5e8b414dd275504e525f41abcbb80ec0`, and [aggregate reference](evidence/20261205_spread_segments/results.json), SHA-256 `fbdca2bb7172baa21cd199dda505d6dc4897faadbffac0c8bcd630d6d1d2305e`. Both are pinned before parsing. The earlier projection's upstream source hashes are copied into the new evidence. These derivatives preserve outcomes from the existing all61 primary-verification ledger; no final is reverified and no ledger integration is repeated.

Include all35 integer-line games, one canonical physical-game observation each, regardless of EV, tier or result. Exclude26 half-point games from the integer diagnostic because a half-point line cannot push; all26 have exactly zero predicted and observed pushes. No other exclusions. Four observed pushes are retained.

| Game ID | Away line | Shadow push probability | Market push probability |
|---|---:|---:|---:|
|401858310 |-21 |0.023350 |0.023345 |
|401856865 |-7 |0.061230 |0.061393 |
|401858307 |+21 |0.023349 |0.023345 |
|401856870 |-3 |0.065835 |0.065813 |

## Model family, release and timing
Shadow release is `NCAAFB-KEYAWARE-COHERENT-SLOPE-MLE-SHADOW-v3-20261119`. Probabilities are copied from the earlier projection. The market-only reference uses the original key-aware kernel (sigma15.803; key3=3.091; key7=2.853) with saved market center and no slope shift. The references share a kernel, so near agreement is not independent corroboration.

Quote: November17,2026 13:44:23.846721 UTC. Freeze: November19 14:49:08.979391 UTC. Declared feature cutoff: completed Week11/November15; exact verified feature_cutoff_utc remains null. Historical training-feature timestamps and contemporaneous quote availability remain unverified. Earlier saved-export recovery searched original artifacts beyond Git; the bounded search is not rerun without new source versions. Week13 exact quote-capture/native provenance and feature-build cutoffs remain unresolved. No new timing gate or prospective game is admitted.

Champion/Challenger conditional-only or unsupported push estimates remain unsupported; no push probability is borrowed. Missing Challenger2 release identity remains missing. Original tiers/eligibility are neither inputs to selection nor changed.

## Method and comparison baseline
Let N be the integer-line push count. Under conditionally independent Bernoulli indicators with frozen probabilities p_i, compute the complete Poisson-binomial PMF by exact finite convolution: initialize f(0)=1, then update f_new(k)=(1-p_i)f(k)+p_i f(k-1). No simulation, fitting, probability changes or scorer execution occurs. Report expected count, variance, P(N=4), P(N>=4), discrete equal-tail predictive range and binary push-event Brier score.

Sensitivity:
- A shared uniform U, with each push indicator 1[U<=p_i], preserves every marginal but makes indicators comonotonic. Its P(N>=4) is the fourth-largest p_i. This is one deliberately extreme dependence scenario, not a fitted correlation or worst-case bound.
- Markov gives P(N>=4)<=E[N]/4 under arbitrary dependence with the same marginals. It is an upper bound, not an estimated probability.
- Multiply marginal probabilities by1.5,2,3 (capped at1) solely as fixed stress scenarios. These are hypothetical sensitivity inputs, not proposed or estimated model parameters.
- Report min(1,14*tail) as an **illustrative union-bound reference** for the14 overlapping slices in the preceding diagnostic. It is not a valid selection-adjusted p-value for this adaptive follow-up: the actual family of possible post-hoc diagnostics is unknown and broader.

## Quantitative results

| Statistic | Frozen Shadow | Shared-kernel market |
|---|---:|---:|
| Integer games / observed pushes |35 /4 |35 /4 |
| Observed push rate |11.43% |11.43% |
| Expected pushes |1.153446 |1.153792 |
| Independent count variance |1.103845 |1.104171 |
| P(N=4), independent |2.1396% |2.1415% |
| P(N>=4), independent |2.6624% |2.6650% |
| Central95% predictive count range |0–4 |0–4 |
| Binary push-event Brier |0.105774 |0.105767 |
| Shared-uniform P(N>=4) |6.5824% |6.5742% |
| Arbitrary-dependence Markov upper bound |28.8361% |28.8448% |
| Illustrative14-comparison union bound |37.2732% |37.3101% |

Four pushes are at the upper endpoint of the discrete central95% range, not outside it. The one-sided tail and central interval answer different questions; discreteness makes them compatible. The binary push score is not the three-category spread Brier and must not be pooled with it. Its tiny Shadow/market difference is descriptive, with no uncertainty-supported superiority claim.

| Hypothetical marginal multiplier | Shadow expected pushes | Shadow independent P(N>=4) | Market independent P(N>=4) |
|---|---:|---:|---:|
|1.5x |1.730169 |9.1109% |9.1188% |
|2x |2.306891 |19.5251% |19.5396% |
|3x |3.460337 |46.1301% |46.1543% |

These sensitivity values do not estimate the amount of any underprediction. Full PMFs and unrounded values are in [results.json](evidence/20261205_push_count/results.json).

## Uncertainty, calibration and limitations
Only one week,35 integer games and four events are available. The small conditional tail is a descriptive discrepancy under fixed probabilities and conditional independence, not proof of miscalibration. Cross-game dependence, parameter/training uncertainty, stale quotes, unknown exact feature timing and post-hoc multiplicity are not resolved. Comonotonic sensitivity and Markov bounds show that marginal probabilities alone do not determine the count tail. Stress multipliers do not validate a replacement kernel.

No calibration slope/intercept, updated key-number weight or probability release is estimated. A push-count check cannot identify which structural component caused the discrepancy or establish seasonal stability. The original full spread log-loss gain/interval remains unchanged and includes zero. This run adds zero independently timed OOS/prospective games.

## Decision impact and next step
The planned fixed-cohort push-count subtask is complete. B2 key-number/calibration and B5 validation remain Partial; B6/B7 remain Pending. No model promotion, recalibration, tier/eligibility/sizing change, wager, cash P&L or modeldata import occurs; probability representation stays separate from authorization.

Next unblocked source task: resolve the four missing event IDs documented in the [Week13 source audit](WEEK13_SOURCE_AUDIT_20261204.md) against original roster identities and independent official schedules. Preserve explicit unmatched states and do not substitute the separate40-game quote board. Identity recovery alone cannot establish quote/feature chronology or admit a game to prospective validation. This narrows a multiweek coverage blocker without repeating completed frozen replays or source-export scans.

## Reproduction and acceptance
```sh
python3 scripts/research/ncaafb_week12_push_diagnostic.py --games docs/research/ncaafb/evidence/20261205_spread_segments/games.csv --reference docs/research/ncaafb/evidence/20261205_spread_segments/results.json --out push_count.json
python3 -m unittest discover -s tests -p 'test_ncaafb_week12*.py'
```

Eight new tests (60 combined) pass: independent exhaustive Bernoulli enumeration, closed-form binomial equality, degenerate/empty vectors, invalid probabilities, moments, exact tails/dependence formulas, count-domain checks and checksum rejection before parsing. Two complete CLI outputs are byte-identical. Source evidence bytes match the current GitHub head. PMFs reconcile to total mass1 and Bernoulli moments. Documentation, offline regression and frozen-history checks are inspected after synchronization. Results do not replace or edit prior evidence.
