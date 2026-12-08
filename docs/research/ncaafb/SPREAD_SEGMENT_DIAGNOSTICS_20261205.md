# Week12 spread-size and line-type diagnostics — 2026-12-05

## Objective and hypothesis

Continue draft PR #26 from head `0b7335d930d327c5d0dece2dbe2692a45c8c4063`, after reading VERIFICATION_LEDGER_EVALUATOR.md and current PLAN_B.md. Use the bins recorded in that checkpoint before this segmented analysis: absolute spread <=3; >3 to<=7; >7 to<=14; >14. Report integer/half-point lines separately. No threshold is selected after inspecting results.

Hypothesis: the fixed Shadow/market score differences may vary with offered spread size and push availability. This is a descriptive stability diagnostic, not an optimization or causal test.

**Finding:** the >7 to<=14 range has the largest point gain, n=16. Other size-bin gain intervals span zero. Integer and half-point gains are similar in magnitude; their overlapping pointwise intervals do not establish a between-type difference. Four pushes occur in35 integer-line games, versus mean Shadow push probability3.30%. That warrants a limited calibration diagnostic, not a model adjustment.

## Exact sources, population and inclusion/exclusion

Use the original five-file frozen Week12 bundle already documented by [the probability-contract adapter](PROBABILITY_CONTRACT_ADAPTER_20261205.md). It includes the hash-pinned V3 manifest,61-game frozen source, saved V3 predictions, historical feature rows and parameter audit. Compile only mass/cover definitions from the original freeze script (SHA-256 c791542d878414c6826556208b02b8268e09df106d8f389a34843b463038c189). No fitting function, original entry point or source writer runs.

Outcomes come from the existing all61_primary_verification.json, SHA-256 73a17b125ab5847d07eba7c8f0c993cb2d9b93164fcd2ce3ebcc871e06e19078. This is reuse of the already reviewed official-source ledger, not new source verification or ledger integration.

Global comparison reference is the existing summary_primary61.json, SHA-256 44dcb9d6a084068c708c5c52d9de3009b10085502565bbb190b865d2fa706029. The new group calculations must reconcile to its original point scores and outcome counts. Original full-cohort intervals are retained rather than re-estimated.

Include all61 original games and all4 pushes. Use the away side once per physical game. Do not select the winning side, positive-EV subset, favored tier or supported selective-model gate. Both the spread bins and line types partition the same61 games; cross-cells overlap those reported partitions and are not additional samples.

[Aggregate results and source hashes](evidence/20261205_spread_segments/results.json) and [per-game diagnostics](evidence/20261205_spread_segments/games.csv) provide exact group membership, outcomes, losses, timing and original strategy metadata.

## Model family, version and cutoffs

Release: NCAAFB-KEYAWARE-COHERENT-SLOPE-MLE-SHADOW-v3-20261119. Shadow probabilities are copied from its saved three-category vector.

The market-only baseline is not an independent published three-way forecast. It uses the original key-aware distribution with the saved paired-price market-center margin and no slope shift: sigma15.803, key3 multiplier3.091, key7 multiplier2.853. It shares that kernel with Shadow; the comparison isolates the saved slope adjustment at the same offered line. No parameter is re-estimated.

Quotes remain Nov17 13:44:23.846721 UTC; Shadow freeze remains Nov19 14:49:08.979391 UTC. Declared feature cutoff is completed Week11/Nov15; exact feature_cutoff_utc remains null. Historical training-feature chronology and stale-quote availability remain unverified. All rows remain research-only and unauthorized.

Original Champion/Challenger tiers are archived **selected-strategy game metadata**, not canonical-away policy assignments. The CSV retains the original selected side and scope explicitly. Champion has stored probabilities on two games but zero non-Pass tiers; Challenger has two qualifying original strategy games. Their conditional/selected coverage is not expanded to produce broad three-way segment comparisons.

## Method and comparison baseline

Implementation: [ncaafb_week12_spread_segments.py](../../../scripts/research/ncaafb_week12_spread_segments.py).

For canonical away margin m=away_final-home_final, classify m+away_line>0 as AWAY_COVER, =0 as PUSH, <0 as HOME_COVER. Evaluate all three categories:
- Brier is the sum of squared errors across win/push/loss (range0–2).
- Log loss is the negative natural log of the observed category probability; floor1e-15 is inactive for observed outcomes.
- Paired gain=market-only loss minus Shadow loss; positive favors Shadow.

This multicategory Brier is not directly pooled with the binary Brier used in the recent ML/totals comparison.

Within each predefined segment, resample physical games with replacement20,000 times, pairing market/Shadow losses using the same sampled indices. Seeds are fixed by the segment label hash. Percentiles use linear interpolation. Four size groups, two line types and eight cross-cells produce **pointwise**, overlapping exploratory comparisons; no simultaneous/familywise correction or between-group hypothesis test is performed.

Empty segments would be explicit null results, not zero losses. The actual cross-cells are nonempty but range down to only3 games.

## Quantitative results

The full61-game point scores reconcile to the previous result: market Brier/log loss0.557520/0.876835; Shadow0.550139/0.869344. Original full-cohort log-loss gain remains0.007491 with prior95% interval[-0.000786,0.015329].

### Predefined absolute-spread bins

| Absolute away spread | Games | Pushes | Market log loss | Shadow log loss | Paired log-loss gain | Pointwise95% empirical interval |
|---|---:|---:|---:|---:|---:|---|
| <=3 |12 |1 |0.887858 |0.884230 |+0.003628 |[-0.017240,0.024771] |
| >3 to<=7 |18 |1 |0.824645 |0.820742 |+0.003903 |[-0.007462,0.015032] |
| >7 to<=14 |16 |0 |0.700926 |0.681983 |+0.018943 |[0.003096,0.031618] |
| >14 |15 |2 |1.118282 |1.115609 |+0.002673 |[-0.014722,0.020374] |

Brier gains in the same order are0.003346,0.003925,0.018810 and0.002567. The full Brier intervals and per-game losses are in the evidence. The largest point gain is in the >7 to<=14 group; this does not authorize selecting that range for a tier or wagering rule.

### Integer versus half-point lines

| Line type | Games | Away covers / pushes / home covers | Market log loss | Shadow log loss | Paired gain | Pointwise95% empirical interval |
|---|---:|---|---:|---:|---:|---|
| Integer |35 |13 /4 /18 |1.011342 |1.003005 |+0.008337 |[0.000257,0.016189] |
| Half point |26 |13 /0 /13 |0.695769 |0.689416 |+0.006353 |[-0.009485,0.021428] |

Raw loss levels differ with outcome entropy and push availability; compare paired gains within each group rather than interpreting absolute integer-vs-half loss differences as a skill test. The integer group's lower interval endpoint is close to zero. Overlap and multiplicity prevent a new group-selection conclusion.

### Cross-cell coverage

| Absolute spread | Integer games | Half-point games |
|---|---:|---:|
| <=3 |7 |5 |
| >3 to<=7 |11 |7 |
| >7 to<=14 |5 |11 |
| >14 |12 |3 |

All61 games appear exactly once in this cross-table. Reported slice counts must not be summed with the size/line-type tables as independent observations.

### Push allocation flag

On the35 integer lines,4 pushes imply an observed rate11.43%. Mean predicted push rates are3.2956% for Shadow and3.2965% for the market-only kernel—approximately1.15 expected pushes each. Both models share the distribution kernel, so their agreement is not independent calibration evidence. Half-point predicted and observed push rates are zero.

This is a one-week, four-event discrepancy. No model coefficient, push distribution or eligibility rule is changed from it.

## Uncertainty, calibration and limitations

These are same-cohort descriptive diagnostics, not independently validated OOS or prospective evidence. Pointwise intervals ignore model-family/parameter uncertainty, historical feature timing, cross-game/season dependence and the multiplicity of overlapping slices. A positive interval in one slice cannot overcome the full-cohort uncertainty or justify threshold optimization.

The61-game full-cohort interval still includes zero improvement. There is only one week and small cross-cells; season stability is not established. Predefined conventional bins reduce discretionary slicing but do not make this a prospective experiment. Unsupported Champion/Challenger rows remain unsupported; no0.50 substitutes, borrowed pushes or out-of-domain probability extensions are used.

No calibration slope/intercept or new release is fit. Price persistence and precise source cutoffs remain unresolved. No ROI or actual cash P&L is computed.

## Decision impact and next task

Advance B2 spread-dependent performance segmentation from Pending to **Partial**, limited to this fixed-cohort diagnostic. Model-specific tier optimization stays Pending. B5/B8 validation remains Partial; B6 sizing and B7 promotion stay Pending. Preserve all frozen operational authority.

Next safe diagnostic: examine the35 integer-line push probabilities with the existing ledger, including the four observed pushes, predicted push-count distribution and independence sensitivity. Use a Poisson-binomial count calculation from the frozen per-game probabilities, without fitting. Label this follow-up as exploratory/post-hoc to the push-rate flag; account for small event count and prior multiple comparisons. Do not change the kernel or claim general calibration from this week.

## Reproduction and verification

Original files in SRC, existing ledger and reference summary in the repository; NumPy/SciPy required only to execute the checksum-pinned original market kernel:

```sh
python3 scripts/research/ncaafb_week12_spread_segments.py --source-dir SRC --verification-ledger docs/research/ncaafb/evidence/20261204_shadow_outcomes/all61_primary_verification.json --reference-summary docs/research/ncaafb/evidence/20261204_shadow_outcomes/summary_primary61.json --out new_segments.json
python3 -m unittest discover -s tests -p 'test_ncaafb_week12*.py' -v
```

Twelve new tests (52 combined) pass, covering bin boundaries, absolute signs/grid, multicategory scoring, push retention, canonical-side/strategy-tier scope, identity/coverage conflicts, partitions and weighted reconciliation, empty segments, deterministic paired resampling, invalid vectors, duplicate games and degenerate single-game intervals. Two full output runs are byte-identical. All partitions reconcile to61 games and original weighted scores within1e-12;35 integer/26 half-point games and four pushes are retained. Two altered ledger/reference-summary cases fail their checksum gates before analysis. Original sources and prior summary are unchanged.

The committed evidence is an aggregate JSON plus a compact per-game CSV with its checksum. The CLI's full JSON also includes source probabilities and row-level provenance. GitHub documentation/regression/frozen-history checks are inspected for the new commit. No modeldata import/receipt, actual-account settlement or wagering action occurs.
