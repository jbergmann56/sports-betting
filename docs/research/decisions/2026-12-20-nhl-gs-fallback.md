# NHL Grand Salami descriptive fallback — December 20, 2026

Status: research-only, no authority change. Night: December 19, 2026 CT. Checkpoint: 03:00 CST.

## Objective, hypothesis, and baseline

When the registered paired direct-versus-constituent cohort is empty, test the preregistered descriptive fallback: compare the saved V15 independent-Poisson Grand Salami total probability with a Poisson control whose mean is the sum of saved constituent game-total lines. Directional support would require lower V15 date-level Brier and log loss on a reliable share of dates and a paired date-bootstrap upper limit below zero.

This is a retrospective descriptive diagnostic. It is not a direct-price comparison, out-of-sample or prospective validation, return study, or cash-P&L record.

## Data, chronology, and exclusions

Primary: latest saved archives for December 11–13, 2026, 3 slate dates and 21 regular-season games. Expanded sensitivity adds December 19 for 4 dates and 30 games. Each archive hash, saved board, V15 rows, GS specification, audit, and scored output is pinned in the JSON result. Component release: `NHL-OU-CONDITIONAL-COUNT-AUTH-V6-2026-10-22`; aggregate release: `V15-INDEPENDENT-POISSON`. Feature cutoffs exclude the slate date and every team-history date is earlier than the slate. Official outcomes come from the pinned NHL records identified in the result.

Exclude superseded archive versions, incomplete joins, ambiguous game identities, non-regular-season games, and non-half-goal direct totals. Pricing, EV, ROI, calibration curves, Kelly, and tiers remain unavailable because no archived date satisfies the registered same-book five-minute quote protocol and eligible historical prices are incomplete.

## Results

| Cohort | Dates | Games | Metric | V15 | Market-sum | Difference | Paired date-bootstrap 95% |
|---|---:|---:|---|---:|---:|---:|---:|
| Primary Dec 11–13 | 3 | 21 | Brier | 0.408249 | 0.412632 | -0.004382 | [-0.063327, +0.039253] |
| Primary Dec 11–13 | 3 | 21 | Log loss | 0.601117 | 0.605340 | -0.004223 | [-0.063579, +0.039872] |
| Expanded through Dec 19 | 4 | 30 | Brier | 0.374291 | 0.390374 | -0.016083 | [-0.057257, +0.025090] |
| Expanded through Dec 19 | 4 | 30 | Log loss | 0.565975 | 0.582648 | -0.016673 | [-0.058801, +0.025455] |

The primary V15 score is lower on only 1/3 dates. Omitting December 13 reverses the primary Brier difference to +0.025090, while omitting December 11 or 12 leaves it negative. The expanded sensitivity is lower on 2/4 dates; all leave-one-date-out Brier differences are negative but the paired interval still includes zero. Bootstrap: equal date weights, 10,000 replicates, seed 20261204.

## Decision and limitations

No stable V15 advantage is established. Both primary and expanded intervals cross zero, and the preregistered three-date result is leave-one-date-out unstable. Do not promote a model, change frozen V11 scoring, infer price edge or cash performance, or change probability, tier, Kelly, stake, or operational behavior.

The control treats saved constituent lines as Poisson means and therefore is an approximation, not a market-implied distribution. Three primary dates cannot support dependable uncertainty or calibration conclusions. The corrected readiness gate remains 0/4 eligible dates.

The October 25 spread checkpoint provenance was recovered from `NHL_GS_SPREAD_DAY0_TRACKING_V2.zip` (SHA-256 `f8ae7fe03d6afbf2c682dafe4762bfd4d81a06e631bbe8a3f0c1a6d383fc647e`). It records `GS_SPREAD_DAY0_V1_RESEARCH`, five games, `HOME_GOALS_+2.5`, frozen probability 0.581754, and status `PENDING`; exact pregame price timing and settlement coverage remain unverified. It is not settled and is not cash evidence.

## Validation and next action

Fourteen unit tests pass across the corrected readiness gate and fallback calculation. The integration reproduction verifies all archive/source hashes, release IDs, game identities, chronology, saved GS probabilities, official outcomes, and spread-ledger provenance. Next: capture a complete eligible same-book slate; independently verify the original October 25 spread checkpoint before settlement; continue recovery of the operational receipt/readback and exact historical V15 ledger.
