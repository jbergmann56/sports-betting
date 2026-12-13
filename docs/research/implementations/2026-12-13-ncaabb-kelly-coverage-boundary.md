# NCAABB Nov 8–10 Kelly-field coverage and authorization boundary

**Plan A:** A14. **Evidence class:** read-only saved-field/status inventory, not sizing-method validation.

## Objective and hypothesis

Check whether the 94 fixed paired moneyline games have the fields and evidence needed to evaluate V4 evidence-factor Adjusted Kelly against V5 joint portfolio sizing. Hypothesis: saved V4 Adjusted Kelly is present but explicitly legacy, while V5 joint Adjusted Kelly is unavailable.

## Source, population and method

Read-only `data/GAMBLING_ROLLING_AUTHORITATIVE_QUOTES_AND_SCORES.zip` SHA-256 `a6ab7b0a36a0bedf6c55a769396034208b1fc98fe83edf4e6ced00b81effa9e1`; embedded SQLite SHA-256 `55e8774b2c286df6d9f80c12b6afd81b2960ae8d37a63366df666a4868773577`. One pregame capture per date: Nov 8 `NCAABB_20261108_133817Z_UPDATE` (14 eligible paired ML games), Nov 9 `NCAABB_20261109_203707Z_UPDATE` (29), Nov 10 `NCAABB_20261110_132610Z_UPDATE` (51). Include only the 94 pre-tip-status games with original selected `NCAABB_V4_THROUGH2025` row and `NCAABB_V5_PROSPECTIVE_SHADOW` Away row. Exclude 12 missing-moneyline games, other markets and repeated captures. Inspect saved `full_kelly`, `adjusted_kelly` and `adjusted_kelly_status`; do not calculate or recommend stakes. Original feature cutoffs, complete quote provenance, open exposures, account bankroll and joint dependence are not certified.

| Date | Paired games | V4 Full / Adjusted present | V4 status | V5 Full present | V5 Adjusted present | V5 status |
|---|---:|---:|---|---:|---:|---|
| Nov 8 | 14 | 14 / 14 | Legacy evidence factor, not joint portfolio Kelly | 14 | 0 | Pending joint portfolio implementation |
| Nov 9 | 29 | 29 / 29 | Same | 29 | 0 | Same |
| Nov 10 | 51 | 51 / 51 | Same | 51 | 0 | Same |
| **Total** | **94** | **94 / 94** | **Not portfolio certified** | **94** | **0 / 94** | **Unavailable** |

The exact saved status strings are `LEGACY_EVIDENCE_FACTOR_NOT_JOINT_PORTFOLIO_KELLY` for every V4 selected row and `PENDING_JOINT_PORTFOLIO_IMPLEMENTATION` for every V5 Away row. Presence of V4 numbers is not evidence of calibrated sizing or realized growth. V5 Full Kelly cannot be silently relabeled Adjusted Kelly. There are zero embedded `wager_links`, so no actual cash return or realized sizing comparison can be computed from this archive. Hypothetical quote returns are excluded from actual cash.

## Decision and next task

A14 remains pending method validation. Preserve V4's legacy method label and V5's missing Adjusted Kelly. Before any joint portfolio policy, obtain calibrated probability uncertainty, contemporaneous prices, open exposures, bankroll conventions, dependence estimates, holdout evaluation and separately reconciled actual wagers. No model probability, Kelly field, release, tier, authorization or private account record changed.
