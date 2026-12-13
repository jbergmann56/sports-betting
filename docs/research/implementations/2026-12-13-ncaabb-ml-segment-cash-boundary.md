# NCAABB moneyline selected-side, segment and cash boundary

**Plan A:** A10/A11/A12. **Evidence class:** retrospective coverage/provenance audit; no segment profitability or actual-cash attribution.

## Objective and correction

Audit whether the 94 paired November 8–10 away-moneyline probability rows are original V4 selected-side rows with structural segment/tier evidence, and whether they link to actual wagers. The prior probability diagnostics used V4 saved Away probabilities on November 9/10. Most of those Away rows are the **opposite/non-selected** orientation and have no V4 tier/segment. The binary probabilities remain numerically valid for the paired away-win diagnostic because they equal the complement of the original selected Home probability to within floating-point precision; they must not be called selected-side tier or profitability observations.

## Source, population and method

Read-only `data/GAMBLING_ROLLING_AUTHORITATIVE_QUOTES_AND_SCORES.zip`, SHA-256 `a6ab7b0a36a0bedf6c55a769396034208b1fc98fe83edf4e6ced00b81effa9e1`. Embedded SQLite member SHA-256 `55e8774b2c286df6d9f80c12b6afd81b2960ae8d37a63366df666a4868773577`. Fixed cohort/batch IDs: `NCAABB_20261108_133817Z_UPDATE` (14 paired ML games), `NCAABB_20261109_203707Z_UPDATE` (29), and `NCAABB_20261110_132610Z_UPDATE` (51). These are 94 distinct games in three dates; later same-day captures are excluded. V4 release `NCAABB_V4_THROUGH2025` remains champion; V5 `NCAABB_V5_PROSPECTIVE_SHADOW` remains research challenger. Original feature-build cutoffs, source WEEK and complete raw bookmaker quote chain remain uncertified.

For V4, identify the one saved Moneyline row per game with a non-null original tier, retain its original side and source-row `core_segment`/`full_segment`. On Nov 9/10 compare its away-oriented probability (Away p, Home 1-p) against the saved Away row used in the earlier diagnostic. For V5, inspect `matched_side_segment_ids` on the Away row. Count `wager_links` in the embedded SQLite separately from `quote_outcomes`; the latter are hypothetical quote grading, not account cash.

| Date | Paired games | V4 originally selected Away / Home | V4 selected rows with core/full segment | V5 Away rows with matched segment IDs | Saved V4 Away rows lacking selected tier |
|---|---:|---:|---:|---:|---:|
| Nov 8 | 14 | 5 / 9 | 14/14 | 0/14 | Not applicable: only selected V4 rows saved |
| Nov 9 | 29 | 4 / 25 | 29/29 | 0/29 | 25/29 |
| Nov 10 | 51 | 11 / 40 | 51/51 | 2/51 | 40/51 |
| Total | 94 | 20 / 74 | 94/94 | 2/94 | 65/80 on Nov 9–10 |

For all 80 November 9/10 games, saved V4 Away p equals the original selected-side away orientation within 2.5e-16 maximum absolute difference (29/29 Nov 9 within 1.7e-16; 51/51 Nov 10 within 2.5e-16). The read-only runner now fails if the selected side is ambiguous or differs from the Away probability by more than 1e-12, and pins the side counts. The previously reported Brier/log-loss values are **unchanged**. Their release attribution is valid as a binary probability comparison; selected-side tier or segment attribution must use the original selected V4 row.

The embedded `wager_links` table has **0 rows overall**. The three pregame canonical batches include zero settlement rows. `quote_outcomes` is hypothetical quote grading. The saved V5 `settlement_status='Pregame frozen'` does not establish a wager. No actual cash P&L, segment ROI or P&L per bet can be assigned from this archive.

## Decision and next task

A10 remains blocked for profitability by missing reconciled Bovada wager/settlement/account transactions, and V5 matched-side segment IDs cover only 2/94 paired ML games in these cohorts. Descriptive V4 segment coverage is 94/94 selected rows, but three dates cannot establish stability. Do not infer cash from hypothetical quote returns or promote V5 from the probability diagnostic. Next audit exact V4 segment counts by date and event, search a separately reconciled account export for eligible wager links without publishing private records, and broaden independent date coverage with certified feature/quote cutoffs. No frozen model, historical score, tier, wager authorization or private account record changed.
