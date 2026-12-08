# NFL-B03/B04/B05 eligible push/tie audit — December 4, 2026

## Decision and question

Audit observed refund rates and probability quality before proposing another
push-probability transformation. The recovered historical data support a real
eligible-population analysis. This completes the initial descriptive audit for
B03/B04/B05; it does not validate a calibrated replacement or authorize promotion.

Market-adjusted V1's projected average probabilities lie within the descriptive
observed-rate intervals. Its spread probabilities improve Brier score relative
to a simple earlier-season frequency reference, but the corresponding log-loss
interval includes zero. Totals and moneylines show no demonstrated proper-loss
advantage over that reference. Keep probabilities and release authority unchanged.

## Sources and fixed method

Use all 974 shared regular-season week-8+ games in 2020–2025 and the four hashed
source artifacts from the prior three-branch experiment. The projection and
three saved branches are unchanged. All 18 previous aggregate probability
metrics reproduce within 1e-14. The existing diagnostic callback collects copies
of original and projected probabilities for each canonical Home/Over contract.
Source hashes are recorded in 2026-12-04-push-calibration-results.json.

Group spreads/totals by exact integer versus half-point line, using 1e-9 only
for representation tolerance. Reject other fractions and missing lines.
Moneylines include all 974 games. Opposite sides are not extra independent
observations. Verify zero push probabilities and outcomes on half-point lines.
There is no positive-EV or outcome filter.

Report observed rates, mean probabilities, expected refund counts, binary Brier
and log loss. Brier is squared error for refund versus no refund. Log loss uses
the existing probability floor 1e-9. Fixed reliability bins are [0,1%), [1,2.5%),
[2.5,5%), [5,10%) and [10,100%], with the final upper edge included. These bins
were set before reading audit results; no calibration curve is fitted.

The reference uses eligible earlier-season week-8+ feature rows only, with
Jeffreys probability (refunds+0.5)/(eligible games+1). Spread/total references
use integer lines; the moneyline reference uses all earlier week-8+ rows.
Half-point reference probability is mathematically zero. This is a descriptive
research control, not a replacement release or the model's original all-week
frozen tie estimator. No current/test-season outcome enters this reference.

## Eligible populations

| Market/population | Games | Refunds | Observed rate | Descriptive Wilson 95% interval |
|---|---:|---:|---:|---|
| Integer spread | 457 | 24 | 5.252% | [3.554%, 7.695%] |
| Integer total | 410 | 10 | 2.439% | [1.330%, 4.431%] |
| Moneyline tie | 974 | 2 | 0.205% | [0.056%, 0.746%] |
| Half-point spread | 517 | 0 | Structurally zero | Not estimated |
| Half-point total | 564 | 0 | Structurally zero | Not estimated |

All original/projected branches return zero push probability on half-point
markets. Wilson intervals are binomial descriptive intervals, not dependence-
adjusted proof of calibration. In particular, two ties provide weak information.

## Average predictions and proper losses

| Market-adjusted stage | Population | Mean predicted refund rate | Binary Brier | Binary log loss |
|---|---|---:|---:|---:|
| Original | Integer spread | 5.184% | 0.049247 | 0.199967 |
| Projected | Integer spread | 4.250% | 0.049127 | 0.201088 |
| Original | Integer total | 2.934% | 0.023970 | 0.116928 |
| Projected | Integer total | 2.824% | 0.023906 | 0.115864 |
| Original | Moneyline | 0.536% | 0.002060 | 0.016022 |
| Projected | Moneyline | 0.539% | 0.002060 | 0.016055 |

Original/projected average probabilities all fall inside the observed-rate
intervals. This does not certify calibration across games. An aggregate average
close to the observed rate can still hide poor probability assignments.
The projected market-adjusted spread expects 19.42 refunds versus 24 observed;
integer total expects 11.58 versus ten, and moneyline expects 5.25 versus two.

The independent-calibration spread branch improves binary log loss from
0.354788 to 0.201264 and Brier from 0.050725 to 0.049128. It removes four
zero-probability observed spread pushes and one zero-probability observed tie.
Those are source-forecast defects, not evidence of a newly profitable strategy.

## Paired comparisons and uncertainty

Negative differences favor the projected market-adjusted probabilities.
Comparisons match identical game/market/side/line/price records and resample
season-week blocks with 2,000 draws. Integer spreads and moneylines cover 65
blocks; integer totals cover 53. Intervals are exploratory, unadjusted for
multiple comparisons and exclude reference-estimation/refit uncertainty.

| Comparison | Population | Brier difference [95% interval] | Log-loss difference [95% interval] |
|---|---|---|---|
| Projected minus original | Integer spread | -0.000119 [-0.000590, +0.000426] | +0.001121 [-0.003848, +0.006584] |
| Projected minus original | Integer total | -0.000064 [-0.000116, +0.000002] | -0.001064 [-0.001880, -0.000194] |
| Projected minus prior-season reference | Integer spread | -0.001950 [-0.003120, -0.000703] | -0.013963 [-0.028270, +0.002327] |
| Projected minus prior-season reference | Integer total | +0.000094 [-0.000279, +0.000365] | +0.000872 [-0.004525, +0.005195] |
| Projected minus prior-season reference | Moneyline | +0.000009 [-0.000016, +0.000026] | +0.000663 [-0.003503, +0.003323] |

The earlier-season reference averages 7.319% for spreads, 2.592% for totals and
0.223% for moneylines. Its closer total/tie averages do not alone establish
superior per-game calibration. Projected market-adjusted and projected market-
only refund forecasts are nearly identical; all spread/total paired intervals
span zero, and their tie forecasts agree to numerical precision.

## Fixed-bin reliability example

Projected market-adjusted integer-spread predictions:

| Predicted bin | Games | Pushes | Mean prediction | Observed rate |
|---|---:|---:|---:|---:|
| Below 1% | 24 | 1 | 0.608% | 4.167% |
| 1% to below 2.5% | 145 | 3 | 1.922% | 2.069% |
| 2.5% to below 5% | 108 | 6 | 3.547% | 5.556% |
| 5% to below 10% | 180 | 14 | 7.034% | 7.778% |

The first bin has only one event. These descriptive bins do not justify fitting
or scaling probabilities to their realized rates. Full tables, observed-rate
intervals and season counts are in the JSON receipt.

## Verification, limits and next action

Twenty-one targeted tests pass locally: existing 15 projection/comparison/
decomposition checks plus six checks for integer/half-point eligibility,
unsupported fractions, binary scoring, Wilson boundaries, earlier-season
reference construction and future-outcome mutation. Existing CI runs the same
isolated suite; the data-dependent audit runs locally against external hashes.

Historical prices may be closing, original source publication timing remains
unverified, and historical features can be revised. Previously inspected years,
sparse refund counts, fixed bins and multiple comparisons limit inference.
No model was refitted, no prospective game added and no operational probability,
release, tier, sizing, cash P&L or account record changed.

Next: freeze this push/tie audit as a reference and prioritize verification of
the exact prospective export and quote/feature receipts (B01/B13). The recovered
retrospective evidence does not support tuning another push transformation to
these same observed outcomes. Preserve the zero-probability refund defects as
regression cases when a separately validated replacement is considered.
