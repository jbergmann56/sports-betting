# NHL Plan A — December 20 independently preserved cohort

**Night:** December 20, 2026 CT  
**Checkpoint:** 04:00 CST, December 21  
**Classification:** independently preserved pregame probability evidence; no eligible pricing evidence  
**Authority effect:** none

## Objective and hypothesis

Extend the locked Plan A Day-0 Champion versus Week 8 Structural comparison by market and the totals-only V15 comparison using an independently preserved pregame export. The hypothesis was that one additional untouched date might strengthen a stable proper-score advantage for a challenger. The comparison baseline is the frozen 80-game, 11-date research cohort. No parameter, probability, tier or production role is refit.

## Sources, chronology and population

- Private source: `NHL_Betsheet_2026-12-20_Updated.json`, SHA-256 `1a769229851dd560602973bb02cf755a6e1b6d900c5e718a87625242b43fe927`; Library ID `libfile_1ef66cf79bb48191a38fa481d12d70ac`.
- Preserved: `2026-12-20T13:55:25.918674Z`.
- First represented start: `2026-12-20T18:00:00Z`; lead 14,674.081326 seconds.
- Feature/history cutoff: 575 finals through December 19, Buffalo at Seattle corrected December 6, and no same-day games.
- Official outcome source: [NHL scores for December 20, 2026](https://www.nhl.com/scores), plus eight pinned NHL game-summary URLs in the result.
- Export population: 8 represented games, 144 input rows, 112 supported probability rows and 56 canonical scored forecasts.
- Official slate coverage: 8/9 games. Ottawa at Chicago is absent and excluded.
- Included markets: ML, PL and OU. V15 is totals-only.
- Excluded: unsupported V15 ML/PL; prices, EV, returns and account/cash fields; PuckCast/MomentumNHL because no matched verified forecast artifact exists for this cohort.

Release identities are pinned in the result: Day-0 ML/PL/OU `NHL-*-DAY0-V1-2026-10-25`, Week 8 `Legacy SegmentChampion (research)`, and totals V15 `NHL-OU-CONDITIONAL-COUNT-AUTH-V6-2026-10-22`.

## Method

For each game-market-model, score the away-side canonical ML/PL forecast and Over canonical total as a legal win/push/loss triplet. Report mean summed three-state Brier and natural log loss. Pair each challenger to the same game and market Day-0 forecast, extending the locked cohort to 88 games across 12 dates.

Uncertainty uses a paired whole-date bootstrap with 10,000 draws and seed 20261220. Historical date sums are reconstructed from the committed aggregate and leave-one-date-out diagnostics. Totals also receive a secondary push-normalized binary diagnostic on decided games; the earlier Brier baseline was available only to six decimals.

## New-date scores

| Market/model | n | 3-way Brier | Log loss |
|---|---:|---:|---:|
| ML Day-0 | 8 | 0.418869 | 0.607447 |
| ML Week 8 | 8 | 0.417277 | 0.606899 |
| PL Day-0 | 8 | 0.521375 | 0.717719 |
| PL Week 8 | 8 | 0.524387 | 0.723099 |
| OU Day-0 | 8 | 0.499907 | 0.731236 |
| OU Week 8 | 8 | 0.510107 | 0.760319 |
| OU V15 | 8 | 0.501167 | 0.746786 |

The eight totals split 4 Over / 0 Push / 4 Under. Week 8 was marginally better for ML on the date but worse for PL and OU. V15 was slightly worse than Day-0 under three-state totals scoring.

## Augmented paired comparison

Negative delta favors the challenger.

| Challenger vs same-market Day-0 | n | Brier delta | Nominal 95% interval | Log-loss delta | Nominal 95% interval |
|---|---:|---:|---:|---:|---:|
| ML Week 8 | 88 | -0.007686 | [-0.017205, +0.004037] | -0.008443 | [-0.018820, +0.004648] |
| PL Week 8 | 88 | -0.005938 | [-0.013072, +0.001660] | -0.005672 | [-0.013425, +0.002732] |
| OU Week 8 | 88 | -0.001749 | [-0.019309, +0.015135] | -0.018211 | [-0.078265, +0.021970] |
| OU V15 | 88 | +0.000211 | [-0.015122, +0.016104] | -0.016948 | [-0.075168, +0.014697] |

Every interval crosses zero. Leave-one-date-out Brier remains negative for ML and PL Week 8, but the clustered uncertainty gate is not met. OU Week 8 and V15 remain directionally unstable.

The secondary decided-total diagnostic at n=82 favors Day-0: Brier/log loss are 0.247843/0.688838 for Day-0, 0.248499/0.690188 for Week 8 and 0.249215/0.691483 for V15. On December 20 alone V15 had the lowest binary total loss, but n=8 does not outweigh the augmented cohort.

## Uncertainty, limitations and decision

This adds one date and eight games. The export omits one official game and has no eligible saved prices; it cannot support EV, ROI, CLV, tier, Kelly, drawdown or cash-P&L analysis. Bootstrap dates are few, earlier aggregates are reused, and conditional Brier baselines have six-decimal precision. No external-baseline comparison is made without matched verified forecasts.

**Decision:** advance the locked probability cohort to 88 games/12 dates and keep Plan A active. Retain every frozen authority and role. No model, probability, tier, Kelly, wager, production or daily-betsheet change is supported.

## Reproduction

- `scripts/research/nhl_plan_a_dec20_20261221.py`
- `scripts/research/test_nhl_plan_a_dec20_20261221.py`
- `docs/research/results/2026-12-21-nhl-plan-a-dec20.json`

Two focused tests pass. A fresh normalized in-memory rerun exactly matches the result JSON object.
