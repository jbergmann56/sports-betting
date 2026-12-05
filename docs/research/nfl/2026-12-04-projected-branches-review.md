# NFL-B06 same-projection branch comparison — December 4, 2026

## Decision and question

Keep projection V1 research only. Does the same physical-score projection improve
the stronger market-adjusted branch, and does repairing the control change the
incremental-value conclusion? All 2,922 branch/game projections solve, but no
market-adjusted advantage over the projected market control is established.

The original projection definition is unchanged:
NFL_TARGET_PROJECTION_FIXED_PUSH_V1_RESEARCH_20261204. Its implementation is
research/nfl/target_projection.py as committed in a4f1e8dfdccddc3cf468ab3ee41837b9c6af2d0e.
The projection receives no outcomes or prices. Fixed prior push/tie masses,
equal squared decisive-target movement and closest-prior pattern masses remain
the same. No objective weights, support rules or solver settings were tuned.

## Sources, population and method

Use the same four hashed source files as the prior experiment: frozen original
module, 70,718-row forecast ledger, OUTER_FITS.json and PREGAME_FEATURES.csv.
Their identities are recorded in 2026-12-04-projected-branches-results.json.
All 974 unique week-8+ games in 2020–2025 are represented in each of independent
calibration V2, market-adjusted V1 and market-only V1. This is 2,922 branch/game
projections and 8,766 branch/game/market outputs, not 2,922 independent games.
No positive-EV or outcome filter is applied.

For each branch/outer season, construct the physical score support and prior
from earlier-season data and its own saved fit/bandwidth/tie estimate. Saved
hyperparameters are reused. No fits or new nested model selection are performed.
Compare Home spread, Home moneyline and Over total on exact game/market/side/
line/price keys. Reject duplicates, missing counterparts and disagreement in
settlement, season or week. Check complementary sides against the same physical
weights. Source bytes remain unchanged after evaluation.

## Numerical result and target movement

Every branch solves on 974/974 games. Maximum probability normalization error
is 1.11e-15, maximum push-mass error 2.19e-16 and complementary-side error zero.
The independent branch reproduces the prior V1 experiment's aggregate log loss
and decisive Brier to within 1e-14.

| Branch | Previously flagged games | Flagged spread mean absolute adjustment | Flagged moneyline mean absolute adjustment | Other games changed above 1e-6 |
|---|---:|---:|---:|---:|
| Independent calibration | 196 | 3.197 percentage points | 3.268 pp | 65 |
| Market-adjusted | 18 | 0.844 pp | 0.854 pp | 35 |
| Market-only | 1 | 0.465 pp | 0.470 pp | 51 |

Other-game counts refer to spread and moneyline changes. Total target movements
stay below 1e-6. Fixing prior push masses is more restrictive than the original
feasibility test; some previously unflagged targets must therefore move.

## Probability performance

Three-way log loss includes pushes/ties. Lower is better; each cell covers the
same 974 physical games. These are archived research candidates and controls,
not a prospective Champion/Challenger evaluation.

| Model/stage | Spread log loss | Moneyline log loss | Total log loss |
|---|---:|---:|---:|
| Independent original | 0.843504 | 0.667472 | 0.736130 |
| Independent projected | 0.771372 | 0.651545 | 0.735446 |
| Market-adjusted original | 0.769373 | 0.610321 | 0.735026 |
| Market-adjusted projected | 0.769771 | 0.610471 | 0.734578 |
| Market-only original | 0.768655 | 0.610372 | 0.734614 |
| Market-only projected | 0.769424 | 0.610389 | 0.734200 |

The market-adjusted spread and moneyline log losses worsen slightly after
projection; total improves. Its spread decisive Brier improves from 0.249734
to 0.249669 while spread log loss worsens, so the two metrics do not justify
a blanket claim of improvement. Moneyline decisive Brier worsens from 0.204689
to 0.204746; total decisive Brier is essentially unchanged at 0.249886.

Compared with projected market-only, the projected market-adjusted branch has
higher mean log loss and worse decisive Brier in every market.

## Newly computed uncertainty and season stability

Pair per-game losses before bootstrapping. Resample 65 season-week blocks using
2,000 draws with fixed seed 20261204. Negative differences favor the candidate.
Intervals are exploratory, unadjusted for multiple comparisons and do not
include refit uncertainty or prove predictive calibration.

| Difference | Market | Mean log-loss delta | 95% interval |
|---|---|---:|---|
| Market-adjusted projected minus original | Spread | +0.000397 | [-0.001924, +0.002916] |
| Market-adjusted projected minus original | Moneyline | +0.000150 | [-0.000034, +0.000360] |
| Market-adjusted projected minus original | Total | -0.000448 | [-0.000810, -0.000087] |
| Projected market-adjusted minus projected control | Spread | +0.000347 | [-0.000376, +0.001105] |
| Projected market-adjusted minus projected control | Moneyline | +0.000082 | [-0.001340, +0.001500] |
| Projected market-adjusted minus projected control | Total | +0.000377 | [-0.000509, +0.001292] |

All three projected market-adjusted/control intervals contain zero. The
projected independent-calibration moneyline remains worse than projected
control, with mean delta +0.041156 and interval [+0.028120, +0.055181].

Projected market-adjusted minus projected control by season:

| Season | Spread delta | Moneyline delta | Total delta |
|---|---:|---:|---:|
| 2020 | +0.001264 | +0.000603 | +0.000078 |
| 2021 | -0.000157 | -0.001500 | -0.000306 |
| 2022 | -0.000298 | -0.001165 | -0.000490 |
| 2023 | -0.000265 | -0.000457 | +0.000315 |
| 2024 | +0.001388 | +0.001755 | +0.002479 |
| 2025 | +0.000222 | +0.001293 | +0.000152 |

The direction varies by season: spread and moneyline win in three of six
seasons, totals in two. This is descriptive evidence, not a season-selection rule.

## Verification, limits and next step

Ten targeted tests pass locally: seven existing projection tests and three
new comparison tests for known paired differences, mismatched/missing/duplicate
quotes and conflicting outcome/chronology labels. Existing isolated CI runs
the same test file. The private 974-game data-dependent evaluation runs locally,
not in repository CI. Full source hashes and aggregate season results are in
the companion JSON.

Archived possibly closing prices, previously inspected seasons, revised feature
archives and reused fold hyperparameters remain limitations. The three branches
use their own frozen priors; imposing the same repair definition does not make
those priors identical. No hypothetical returns, Kelly sizing or actual cash
P&L was computed. Original scoring and release authority are unchanged.

Next: decompose three-way log loss into push/no-push and conditional decisive
terms, then examine how much of the changes comes from fixed push masses versus
target movement. This is a diagnostic of the observed mixed results, not an
outcome-tuned change to V1. Do not promote or change tiers on this evidence.
