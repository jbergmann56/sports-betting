# NBA MOD-01 R3 versus R4 comparison decision — December 29, 2026 Central

## Decision

The frozen R3 challenger has a consistent retrospective margin-error advantage over frozen R4 in both reconstructed seasons, but MOD-01 is not prospectively certified and does not authorize promotion. Preserve R4 as the operational baseline, R3 as the research challenger, and keep Plan A, tiers, probabilities, sizing and registry unchanged.

## Objective and hypothesis

Objective: compare NBA_AUTHORITATIVE_R3_20261029 with NBA_PREVIOUS_PRODUCTION_R4_20261030 on matched games under prior-date, seven-day freshness and fixed release rules. Hypothesis: R3 reduces margin error relative to R4 without worsening the other primary probability metrics. The decision criterion is descriptive only unless a genuinely untouched, source-authenticated prospective cohort is admitted.

## Sources, population and provenance

Read PR #60, NBA PLAN_B.md, the MOD-01 prospective protocol, release-content selection review, same-day R3/R4 replay, nested-population review, V3 ledger review and prospective source-coverage review.

Pinned releases and repository content were byte-matched. The comparison used:

- 2024/25: 1,321 source games; 2 stale opening games excluded; 1,319 paired games.
- 2025/26: 1,315 source games; 2 stale opening games excluded; 1,313 paired games.
- Total paired structural replays: 2,632 games per release.
- All 2,632 forecast triples were invariant to reversing within-date prediction/history order.
- Ten December 25 games matched separate prior-history rebuilds exactly.
- Zero target-outcome conflicts.

The nested population audit independently mapped 8,439 ledger rows to 8,909 master games. Candidate arithmetic matches 1,523 spread and 1,502 total observations, but original executed folds, fit receipts and selection history remain unverified.

## Quantitative comparison

Lower is better. Differences are R3 minus R4.

| Season | Metric | R3 | R4 | Difference | 95% interval |
|---|---|---:|---:|---:|---:|
| 2024/25 | Home-win Brier | 0.210093 | 0.213814 | -0.003721 | [-0.006355, -0.001154] |
| 2024/25 | Home-win log loss | 0.606544 | 0.615383 | -0.008839 | [-0.014709, -0.002978] |
| 2024/25 | Margin MAE | 11.066108 | 11.315867 | -0.249760 | [-0.366493, -0.135593] |
| 2024/25 | Total MAE | 15.082004 | 15.080871 | +0.001134 | [0.000000, 0.003768] |
| 2025/26 | Home-win Brier | 0.205598 | 0.206703 | -0.001105 | [-0.003701, +0.001510] |
| 2025/26 | Home-win log loss | 0.598521 | 0.601587 | -0.003066 | [-0.008785, +0.002585] |
| 2025/26 | Margin MAE | 11.409894 | 11.562710 | -0.152816 | [-0.257844, -0.052304] |
| 2025/26 | Total MAE | 15.407267 | 15.402215 | +0.005052 | [0.000000, 0.016665] |

Intervals are Monday-week cluster bootstrap intervals with 3,000 draws, seed 2911, and are descriptive within each reconstructed season. They do not account for prior model selection or establish live value.

## Same-day and historical diagnostics

On 1,321 reserved 2024/25 V27 reconstructed predictions, replacing league_avg_total with a prior-date season mean changed 1,107 later rows. Mean absolute shift was 0.002049 total points; maximum 0.129411. MAE changed from 15.081853 to 15.082041 (+0.000188) and RMSE from 18.816705 to 18.817003 (+0.000298). This is a conditional feature sensitivity, not proof of training contamination.

The V3 ledger reconciliation reproduced all twelve stored Brier/log-loss values within 4e-15. Reserved validation counts were 352 decisive spread observations plus 4 pushes, 352 decisive total-under observations plus 4 pushes, and 347 moneyline observations. These V3 ledger results are separate from the R3/R4 structural comparison and do not certify nested execution.

## Uncertainty, limitations and missing evidence

- The season replays are retrospective reconstructions, not untouched prospective validation.
- Original fold membership, fit execution logs, original selection clocks and complete feature/quote availability remain unresolved.
- The latest checked backup contained 57 NBA LIVE manifests and zero December 29–January 25 candidates; the source refresh found no newer timestamped backup.
- Certified untouched paired sample remains zero.
- Earlier external/original conversation retrieval was inaccessible in this session; repository and archived-file evidence were used instead.
- Total-error differences are small and consistently favor R4 numerically, while R3's margin advantage is the robust retrospective finding.
- No actual cash P&L, fill evidence, ROI, Kelly result or promotion evidence was computed.

## Interpretation and decision impact

The supported conclusion is: R3 is better than R4 on retrospective margin MAE in both reconstructed seasons, with intervals below zero in each season; home-win probability metrics also favor R3 in 2024/25 and are inconclusive in 2025/26; total-error metrics slightly favor R4. This supports further research, not a production change.

MOD-01 remains **in progress**, not complete as a prospective comparison. Completion requires an authenticated, outcome-blind paired cohort admitted before outcomes, with original fit/selection chronology and source/feature/quote evidence. The next task is the synthetic chronology/membership boundary test and, if an eligible post-freeze pair appears, the immutable-admission/official-final join. If no pair appears, retain the decision and report the exact blocker.

## Verification and links

- [PR #60](https://github.com/jbergmann56/sports-betting/pull/60)
- [Same-day R3/R4 replay](https://github.com/jbergmann56/sports-betting/blob/6b6f310df3555f7dc56e8429afc7331547303ff9/docs/research/nba/manual-20261228/SAME_DAY_R3_R4.md)
- [Nested population review](https://github.com/jbergmann56/sports-betting/blob/da83b02cdc98be07efe2fc87a9773c4ebbf1ee31/docs/research/nba/manual-20261228/NESTED_POPULATION_REVIEW.md)
- [Prospective source coverage review](https://github.com/jbergmann56/sports-betting/blob/965ddac0d809565d82ab892c8d5031913d7ed6b2/docs/research/nba/manual-20261228/PROSPECTIVE_SOURCE_COVERAGE_REVIEW.md)

No production model, tier, probability, sizing, registry, runtime or account data changed.


## December29 source-trace verification

Three original source URLs used file blob IDs as commit refs and returned GitHub404. The links above now use verified commits containing the exact same source documents. All eight comparison rows (40 numeric cells) match the saved TIMING_RESULTS.json within six-decimal rounding, maximum absolute difference4.971e-7; paired counts remain1,319+1,313=2,632 per release. No historical games or target outcomes were rerun/read. This is evidence trace verification, not new model validation. See [the source audit](../manual-20261228/DECISION_SOURCE_AUDIT_REVIEW.md). No decision, release role or operational behavior changes.
