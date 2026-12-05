# NFL-B06 constrained projection V1 experiment — December 4, 2026

## Decision

Keep NFL_TARGET_PROJECTION_FIXED_PUSH_V1_RESEARCH_20261204 research only.
The candidate solves coherently on all 974 archived games and improves mean
proper losses over the saved independent-calibration output, but still trails
the market-only control on every tested probability metric. Do not promote.

## Fixed experiment specification

Before evaluation, fix equal squared-error weights for the Spread/Home,
Moneyline/Home and Total/Over decisive win targets. Keep the original frozen
physical-score support and the pre-tilt empirical distribution's three push/tie
masses fixed. These push masses are the prior masses, not necessarily the
archived achieved tilted forecast's masses. Fit no new coefficients.

Stage 1 minimizes the sum of squared changes in conditional win probabilities
over nonnegative settlement-pattern weights, subject to normalization and fixed
push masses. The fixed decisive denominators make this a convex quadratic
problem. Stage 2 holds the projected targets fixed and selects the pattern
masses closest to the prior in Euclidean distance. Within each settlement
pattern retain the prior relative score weights. Zero-prior states stay zero.
SLSQP uses analytic gradients, 1e-13 objective tolerance and 1,000 iterations;
output constraint checks use 1e-8. Equality rows are rank-reduced by pivoted QR.

The projection API accepts no outcomes or prices. A separate evaluator uses
outcomes only after projections to measure performance. Candidate choices were
fixed before this run, but the historical cohort was already inspected.

## Sources and population

The four source hashes in 2026-12-04-target-projection-results.json pin the
original module, 70,718-row ledger, outer-season fits and pregame features.
They match the sources reconciled in prior runs. All 974 independent-calibration
games in 2020–2025 are evaluated, with canonical Home/Over sides in all three
markets: 2,922 paired game/market comparisons. There is no positive-EV filter.
Reconstruct each season's empirical support using only earlier-season training
rows and the archived fit/bandwidth/tie estimate. No hyperparameters are retuned.
Candidate/original/control comparisons use identical game, side, line, price
and settlement. All four source files remain byte-identical after evaluation.

## Numerical and movement results

All 974 games solve. Maximum normalization error is 1.11e-15; maximum push-mass
error is 1.39e-16. A distribution on physical scores supplies coherent market
probabilities for every output. Requested targets may move by design.

| Previously flagged group | Market | Mean absolute target movement | Maximum |
|---|---|---:|---:|
| 196 flagged games | Spread | 3.197 percentage points | 16.387 pp |
| 196 flagged games | Moneyline | 3.268 pp | 17.607 pp |
| 196 flagged games | Total | <0.00001 pp | <0.00004 pp |
| 778 other games | Spread | 0.117 pp | 7.967 pp |
| 778 other games | Moneyline | 0.121 pp | 8.060 pp |

In 65 previously unflagged games spread and moneyline targets move by over
1e-6. Fixing prior push masses is more restrictive than the earlier test that
allowed push masses to vary. This is therefore a distinct candidate definition,
not an exact reproduction of the old solver with a larger iteration budget.

## Proper-loss comparison

Lower is better. Decisive Brier excludes pushes/ties and conditions probabilities
on a decisive outcome; three-way log loss includes refunds as an outcome.

| Market | Original log loss | Projected log loss | Market control log loss | Original decisive Brier | Projected decisive Brier | Control decisive Brier |
|---|---:|---:|---:|---:|---:|---:|
| Spread | 0.843504 | 0.771372 | 0.768655 | 0.250494 | 0.250441 | 0.249503 |
| Moneyline | 0.667472 | 0.651545 | 0.610372 | 0.223352 | 0.222875 | 0.204671 |
| Total | 0.736130 | 0.735446 | 0.734614 | 0.250320 | 0.250320 | 0.249695 |

Total decisive probabilities barely move, but its three-way loss changes
because prior push masses can differ from the old achieved forecast's pushes.

New exploratory intervals use 2,000 season-week block bootstrap draws over 65
blocks. Negative log-loss differences favor the candidate. These intervals do
not include refit uncertainty or correct for multiple comparisons.

| Projected minus comparison | Market | Mean delta | Exploratory 95% interval |
|---|---|---:|---|
| Original | Spread | -0.072132 | [-0.143351, -0.015891] |
| Original | Moneyline | -0.015927 | [-0.048418, +0.000696] |
| Original | Total | -0.000684 | [-0.001598, -0.000041] |
| Market control | Spread | +0.002717 | [-0.001452, +0.006985] |
| Market control | Moneyline | +0.041173 | [+0.028066, +0.055154] |
| Market control | Total | +0.000833 | [-0.001065, +0.002855] |

The strongest improvement is removing the old spread log-loss damage. Moneyline
still trails the market control substantially. Numerical coherence alone does
not establish better predictive calibration, profitability or useful sizing.

## Verification and reproduction

Seven targeted tests pass: analytic projection of an impossible target pair,
feasible-target invariance, push/tie preservation, source immutability,
permutation invariance, zero-prior support preservation, invalid inputs and
undefined decisive events. Tests are in research/nfl/tests and use an isolated
CI environment so research dependencies do not affect frozen-history checks.

    python -m unittest discover -s research/nfl/tests -p 'test_target_projection.py' -v
    python -m research.nfl.evaluate_target_projection PATH_TO_NFL_V2 NEW_OUTPUT.json

The hashed source archive remains external. CI runs the synthetic algorithm
tests; the 974-game data-dependent evaluation ran locally. Requirements pin the
observed package versions, not wheel hashes or a complete environment lock.

## Limits and next step

Previously inspected retrospective seasons and potentially closing odds remain
the central limitations. This candidate reuses hyperparameters selected under
the old method. The experiment neither repeats nested model selection nor adds
prospective games. The repair's fixed-push restriction also changes some
previously unflagged games. No wagering profitability or actual cash P&L was
computed. Original release registry entries, stored forecasts, tiers, Kelly
allocations and operational scoring are unchanged.

Next: apply this fixed candidate definition to the market-adjusted/control
branches and compare each repaired branch on identical contracts. Require
paired improvements against a coherent control before considering more complex
projection objectives or a separate training-only hyperparameter experiment.
