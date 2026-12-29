# Prospective frozen R3/R4 comparison • protocol v1

Recorded December 28, 2026 Central before the first target slate. Research only under Plan B. Existing retrospective findings are in [the paper review](PAPER_RETURN_REVIEW.md) and [selection review](SELECTION_REVIEW.md). No scoring, role, capture, tier, sizing or operational change is requested.

## Question and fixed baseline

Does frozen R3 reduce margin MAE relative to frozen R4 on newly recorded future paired games? R4 NBA_PREVIOUS_PRODUCTION_R4_20261030 is baseline. R3 NBA_AUTHORITATIVE_R3_20261029 is challenger. Pin core and shared V27 coefficient hashes in SELECTION_REVIEW.md. V3 broad uses NBA_V3_FULL_MARKET_20261122 and stays separate from structural outputs and original tiers. No refitting or threshold selection from this cohort.

## Window and selection

Target Central slate dates December 29, 2026 through January 25, 2027 inclusive. This bounded 28-day research window is an analyst-chosen prospective design and does not change nightly schedules. Do not require a particular game count to admit valid records, and do not extend the end based on observed performance.

Use existing operational archived captures and model-data exports. Select the earliest recorded paired forecast for each exact slate date/away/home, ordered by input cutoff then run ID, before examining that game's result. Exclude nonphysical/live events, unresolved team identity, incompatible release fingerprints, missing paired features/forecasts, missing raw-source or pin evidence, late source/forecast/registration and history at or after slate date or more than seven days old. Retain every exclusion and reason. No replacement with later captures after seeing an outcome. A revised clock rule or new release creates a separately documented cohort.

Match original captured quote/provider content and forecasts to the sealed index and source bytes. Require receipt <= scoring start <= both model freezes <= original first-source forecast registration < scheduled tip, with unique nonlive physical identity. A valid earlier identical input may be reused only by tracing its original provenance and input pin. The known reused start in manifest finish/seal cannot be an independent completion witness. Record source and registration clock provenance and availability limits explicitly. Historical input availability checks accompany structural admission. Quote-dependent analysis requires authenticated open full-game contracts, side, line, odds and as-of. No external time-signature rule is added.

These rules specify documented temporal validation. They do not retroactively recover an original fitting script or certify every upstream clock. Preserve that distinction. Missing evidence remains missing.

## Outcomes and methods

Match unique final official game identity, date, away/home and scores only after admission is recorded. Pending or conflicting finals remain ungraded. No actual account data, stakes or cash-P&L inference.

Primary endpoint is paired R3 minus R4 mean absolute home-margin error in points over the full admitted cohort. Secondary endpoints are home-win Brier and natural-log loss, total MAE/RMSE, fixed ten-point calibration bands and mean predicted versus observed home wins. Report every endpoint, not just favorable ones. Fixed stage diagnostics are both teams below 20 games, both at least 20, and mixed. Fixed fatigue diagnostics are equal versus unequal back-to-back flags. These segments do not change selection.

At window end report paired calendar-week block-bootstrap intervals, 3,000 draws, seed 2911, and a paired game-date cluster sensitivity. Four or five week blocks give limited uncertainty resolution; disclose that. R3's primary interval wholly below zero supports evidence of reduced error within this window. An interval spanning zero is inconclusive; one wholly above zero favors R4. Discuss probability and calibration tradeoffs separately. This is a research conclusion, never an automatic promotion rule.

For original tiers and V3 broad portfolios report the existing EV>0 rule separately, hypothetical equal $100 risk per selected contract, win/loss/push, expected and realized paper returns with pushes refunded and denominator including pushes. Authentic archived prices are assumed accessible at recorded capture, not proven fills. Actual cash P&L unavailable. Do not merge overlapping model portfolios or treat repeated sides/captures as independent games. No EV threshold optimization during this window.

## Reporting, stopping and task status

Nightly incremental reports are descriptive with complete sample and exclusions. The fixed-window primary interpretation occurs after January 25 finals are reconciled, preventing repeated testing from changing the plan. If captures stop or evidence fails, publish the incomplete sample and exact gap. No new capture system or automation is authorized by this document. Preserve original nightly plan and 6 AM close.

This preregistration is forward work, not a completed evaluation. MOD-01 source and retrospective analysis conditions have advanced; independent future comparisons and profitability remain. MOD-02–05 partial, MOD-06 pending, MOD-07–08 partial and MOD-09 pending. Plan A and frozen releases remain unchanged. Update the same Page after every run. Next eligible task is a reusable outcome-blind admission manifest for this window built from the already tested research checks, then validate it against both passing and deliberately invalid fixtures before the first target outcome.