# NFL-B06 V1 loss decomposition — December 4, 2026

## Finding and decision

The independent model's large spread log-loss gain is almost entirely a
push/no-push prediction effect. Of its -0.072132 mean loss change, -0.072033
(99.86%) comes from that binary event; only -0.000099 comes from conditional
win/loss prediction. The latter interval includes zero. This explains the large
three-way score improvement alongside a very small decisive Brier change.

In the stronger market-adjusted branch, spread conditional prediction improves
slightly, but push/no-push prediction worsens more. Total improvement is almost
entirely a push effect. The repair does not establish an incremental predictive
advantage over the repaired market control. Keep V1 research only.

## Question, sources and unchanged comparison

Why does the same coherent repair help one proper-loss measure while worsening
another? Use the unchanged V1 projection and all three archived research
branches on the same 974 games in 2020–2025. Exact source hashes, identities,
chronology and comparator rules are inherited from the previous controlled
branch experiment and recorded in the companion results JSON.

The evaluator adds a diagnostic callback receiving copies after probabilities
are scored. It does not alter the projection API or parameters. Reproduce all
18 prior model/stage/market aggregate metrics within 1e-14 before accepting this
diagnostic. All 2,922 branch/game projections solve again; inspect 17,532
probability rows across original and repaired stages. This is still only 974
independent physical games, not 17,532 independent observations.

## Exact scoring decomposition

Let t be predicted push/tie mass and q the conditional win probability given
a decisive outcome. The observed three-way loss is the binary push/no-push
loss, plus conditional win/loss loss when the outcome is decisive. The latter
contribution is zero on observed pushes. All reported mean contributions use
the same 974-game denominator.

For a win, -log(P(win)) = -log(1-t) -log(q). For a loss, use 1-q.
For a push, the entire loss is -log(t).

Keep the archived probability floor max(P(observed),1e-9). An explicit floor
correction reconciles separately clipped components with the clipped joint
score. The identity holds on every inspected row, with zero measured residual;
no real row needs a floor correction larger than 1e-10. The original calibration
output has four observed spread pushes and one moneyline tie below the joint
floor. No projected observation hits that floor. This is a prediction problem,
not an unexplained scoring-arithmetic discrepancy.

## Original to repaired attribution

Negative deltas improve log loss. Components below share the all-game
denominator; the floor correction is negligible.

| Branch | Market | Push/no-push delta | Conditional decisive delta | Full delta |
|---|---|---:|---:|---:|
| Independent | Spread | -0.072033357 | -0.000098571 | -0.072131928 |
| Independent | Moneyline | -0.014984393 | -0.000942537 | -0.015926930 |
| Independent | Total | -0.000683590 | -0.000000012 | -0.000683601 |
| Market-adjusted | Spread | +0.000525971 | -0.000128477 | +0.000397494 |
| Market-adjusted | Moneyline | +0.000032654 | +0.000117046 | +0.000149700 |
| Market-adjusted | Total | -0.000447973 | +0.000000003 | -0.000447970 |
| Market-only | Spread | +0.000791667 | -0.000022526 | +0.000769141 |
| Market-only | Moneyline | +0.000000128 | +0.000017050 | +0.000017177 |
| Market-only | Total | -0.000413246 | -0.000000002 | -0.000413248 |

Independent-model push/no-push contributions explain 99.86% of the net spread
improvement and 94.08% of the net moneyline improvement. Totals' conditional
decisive probabilities are essentially unchanged, so their three-way gains
should not be described as improved Over/Under direction prediction.

There are 24 spread pushes, two moneyline ties and ten total pushes among the
974 games. For independent spreads, the 24 actual pushes contribute -71.465
summed loss change, while the 950 decisive outcomes contribute +1.209. Thus the
net full-score gain is concentrated in refund outcomes. This outcome split is
diagnostic only, not a proposed outcome-based filter.

## Component uncertainty and remaining market gap

Resample the same 65 season-week blocks with 2,000 draws, pairing all component
deltas within each draw. This preserves the decomposition when assessing
uncertainty. Intervals are exploratory and not multiplicity-adjusted.

| Comparison/component | Mean delta | 95% interval |
|---|---:|---|
| Independent spread push/no-push | -0.072033 | [-0.143758, -0.016219] |
| Independent spread conditional decisive | -0.000099 | [-0.001056, +0.000838] |
| Market-adjusted spread push/no-push | +0.000526 | [-0.001757, +0.003072] |
| Market-adjusted spread conditional decisive | -0.000128 | [-0.000337, +0.000057] |
| Market-adjusted total push/no-push | -0.000448 | [-0.000810, -0.000087] |

Projected market-adjusted minus projected control attribution:

| Market | Push/no-push gap | Conditional decisive gap | Full gap |
|---|---:|---:|---:|
| Spread | +0.000000595 | +0.000346334 | +0.000346929 |
| Moneyline | Approximately zero | +0.000081612 | +0.000081612 |
| Total | -0.000001144 | +0.000378504 | +0.000377361 |

Their remaining gaps are therefore primarily conditional win/loss differences.
All three full-gap intervals still include zero, as in the prior experiment.
The much weaker independent moneyline remains behind projected control because
of conditional decisive prediction, with gap +0.041156.

## Verification, limitations and next action

Fifteen targeted tests pass locally: ten existing projection/comparison tests
and five decomposition tests covering win/loss, refunds, zero probabilities,
explicit clipping correction, degenerate decisive events and invalid inputs.
All prior probability metrics reproduce, and source bytes remain unchanged.
The isolated scientific CI suite runs the same tests. Full real-data evaluation
runs locally with the external hashed source archive.

Reproduce with:

    python -m unittest discover -s research/nfl/tests -p 'test_target_projection.py' -v
    python -m research.nfl.evaluate_loss_decomposition PATH_TO_NFL_V2 PREVIOUS_BRANCH_RESULTS.json NEW_OUTPUT.json

This is algebraic attribution on previously inspected archived seasons, not
proof of future calibration or causal feature value. Historical prices and
feature availability remain limited, bootstrap intervals exclude refit
uncertainty, and the moneyline push result rests on only two ties. No refit,
prospective game, model release, tier, sizing, operational-score or cash-P&L
change was made.

Next: audit push/tie calibration on the eligible integer-spread, integer-total
and moneyline populations, with half-point markets kept separate. Record
sample sizes, observed rates, mean probabilities, binary proper losses and
uncertainty before proposing any push-probability change. This advances B03–B05
using recovered real observations without tuning a new repair to outcomes.
