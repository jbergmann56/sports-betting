# Descriptive calibration identifiability — 2026-12-12

## Objective and hypothesis
Continue PR #26 at db3793ff52557a23e1cc6729f3f465b19be00339 after original fold integrity. Begin B5 calibration slope/intercept research by assessing the fixed26-game common outer sample's forecast variation, outcome support and season/week structure. Do not fit or replace forecast probabilities.

Hypothesis: narrow and season-dependent forecast ranges may make a two-parameter calibration diagnostic weakly identified even when its design is algebraically full rank. Finding: every simple intercept/logit-slope design has rank2 and overlapping outcome support, but the Pooled predictor is constant within season and adds no rank beyond a season indicator. The other candidates provide more variation yet still have only26 games/10 season-week clusters.

## Exact source, population and model identity
Original NCAAFB_SLOPE_CALIBRATION_SUPPORT.zip, saved source ID libfile_8700a0ed5de481918c47e70ee9416d8d, SHA256d26edebb597baa5aafa9a470380546fda084d5aba9f6041ad79c1dc16aab84c5. Read only slope_calibration_oct23/outer_predictions.csv; its exact member hash and aggregate design/level evidence are in [review.json](evidence/20261212_calibration_identifiability/review.json).

The78 source candidate records represent26 physical selected spread games:16 from2024 and10 from2025, with14 wins/12 losses and no pushes. All three candidate populations match exact game IDs. The no-vig market baseline is copied once from the same26 records, not counted as a fourth independent game sample. Games cover10 season/week clusters in2 seasons. No newly discovered or cherry-picked cohort is substituted.

The archived comparison is slope-calibration-comparison-2026-10-23, with Pooled, Partial pooling and Continuous candidates. These are historical diagnostic candidate identities, not the later45-contract NCAAFB-W8PLUS-SPREAD-PARTIAL-POOLING-V2-20261028 Champion or Shadow V3. Forecasts are decisive selected-contract probabilities on explicit-close source lines, not unconditional probabilities over all spread games.

Prior source/fold audits established the stored membership structure but did not authenticate original historical feature-observation, quote-capture or execution times. Those limits and retrospective candidate/threshold design remain. This is not new prospective or untouched validation.

## Method
Inventory source ForecastP values (MarketP for baseline) and binary y outcomes. Preserve exact numeric values; rounding to12 decimal places is used only for distinct-level counting and grouped display.

For x=logit(p), inspect rank of [1,x] and [1,season2025,x], within-season distinct values and outcome-support overlap. No fit is needed to establish Pooled's season collinearity. Check simple one-dimensional complete/quasi-separation by ordered win/loss x ranges; no such separation is found for any unadjusted intercept/slope design. This does not certify all richer models or guarantee precise estimation.

As a prospective-design sensitivity measure only, calculate expected slope information at identity calibration alpha=0,beta=1 under independent Bernoulli outcomes:
- w=p(1-p)
- xbar_w=sum(w*x)/sum(w)
- I_slope=sum(w*(x-xbar_w)^2)
- reference_SE=1/sqrt(I_slope)

This is a conditional reference calculation at identity, not a fitted coefficient SE, robust/cluster SE, confidence interval or significance test. It illustrates how little slope information the forecast spread supplies under those assumptions; actual diagnostic uncertainty can differ. No outcome likelihood is fitted, no calibration coefficient is estimated and no output probability changes.

## Quantitative results
|Predictor|Distinct forecast levels|Forecast range|SD of logit forecast|Identity-reference slope SE|
|---|---:|---|---:|---:|
|Pooled|2|55.3846%–55.5556%|0.003434|117.208|
|Partial pooling|4|55.5027%–59.5120%|0.055267|7.342|
|Continuous|26|54.5617%–67.7110%|0.143521|2.905|
|No-vig market|8|40.8472%–54.6770%|0.097442|4.147|

Each [1,x] design has rank2. Pooled's [1,season2025,x] also has rank2, because its two forecasts are merely the two season-specific constants. Partial pooling, Continuous and the market baseline have rank3 with that same season indicator. Rank is a structural result, not a precision guarantee.

|Pooled season|Games|Stored forecast|Wins/losses|
|---|---:|---:|---:|
|2024|16|0.5538461538461539|9/7|
|2025|10|0.5555555555555556|5/5|

Pooled varies only0.17094 percentage points across the two seasons. A free unadjusted slope can therefore largely express the between-season outcome contrast; a slope conditional on a season intercept cannot be separately identified. It must not be interpreted as independently measured within-season discrimination.

Partial pooling's four levels have group sizes5,14,2,5. The two-game level has2 wins/0 losses; small level-specific cells limit stable calibration inference even though the overall simple design is not separated. Continuous has26 distinct values, but26 unique forecasts are still only26 games. There are too few seasons to claim reliable season-cluster asymptotics, and10 week clusters also require explicit small-sample caution.

## Interpretation, uncertainty and decision
This completes the identifiability inventory and advances the B5 calibration-slope/intercept item from Pending to Partial. Estimation and uncertainty remain open. B1–B5/B8 remain Partial overall; B6/B7 Pending.

Decision for the next descriptive diagnostic:
- Separate calibration-in-the-large (intercept with slope fixed at1) from the free intercept/slope diagnostic.
- Do not estimate a Pooled slope conditional on season because the design is rank deficient.
- If reporting an unadjusted free slope for the historical candidates, center the logit predictor for numerical stability, retain its estimand, use explicit small-sample likelihood/cluster sensitivity and do not turn an unstable coefficient into a recalibration rule.
- Use the exact same26 physical games and market comparator; no candidate rows or repeated folds as independent observations.

No Brier/log loss, ROI, drawdown or actual cash P&L is newly calculated. The expected-information reference values are not evidence of calibration failure, model superiority or a usable correction. Model probabilities, tiers, eligibility, Full/Adjusted Kelly, daily betsheets and authorization remain unchanged. No modeldata import, account access or wager occurred; zero new prospective games.

## Verification and exact next task
Read-only checks pass for identical26 unique IDs across all comparators, finite interior probabilities,14/12 outcome support, reconciled forecast-level counts, rank/season collinearity, simple outcome-overlap checks and equality of the Schur-complement reference SE to the inverse full2x2 information matrix within relative1e-10. Documentation/aggregate evidence only; no repository executable or unit-test change. Prior fitting/replay tests are not rerun or claimed as new.

Next: estimate descriptive calibration-in-the-large on these fixed probabilities and assess a centered-logit free-slope diagnostic with explicit likelihood-based uncertainty and limited-cluster sensitivity. Fit diagnostic parameters only, never rewrite forecasts or call the operational scorer. Keep the original retrospective/chronology limits and distinguish estimates from any future release proposal.
