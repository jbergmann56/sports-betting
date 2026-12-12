# Fixed outer-cohort calibration diagnostics — 2026-12-12

## Objective and decision
Continue PR #26 at b957b62ed1da80ebd9066d20b656be80fc5d98e5 after identifiability assessment. Estimate descriptive calibration-in-the-large separately from free intercept/slope diagnostics on the exact26-game original outer population; quantify nominal likelihood uncertainty and limited-cluster deletion sensitivity.

All four calibration-in-the-large intervals include zero. This is inconclusive evidence about a common log-odds offset, not validation of perfect calibration. Free slopes are unstable: Pooled's negative slope is season-confounded, Partial pooling's large positive slope has a nominal interval excluding1 but a nonfinite leave-one-season-out fit, and Continuous/market intervals include1. No diagnostic coefficient becomes a calibration rule or new release.

## Source, model identity and population
Original NCAAFB_SLOPE_CALIBRATION_SUPPORT.zip, saved ID libfile_8700a0ed5de481918c47e70ee9416d8d. Archive SHA256d26edebb597baa5aafa9a470380546fda084d5aba9f6041ad79c1dc16aab84c5.

Checksum-pinned member slope_calibration_oct23/outer_predictions.csv, SHA256974a7794f48253e9d24e50614b799ad69a4340a23e6f11f722743b72a3e5ab32. Reject modified bytes before parsing. The source78 candidate rows comprise26 matched physical games:16 in2024 and10 in2025;14 wins,12 losses, no pushes;10 season/week clusters. Compare each original Pooled/Partial pooling/Continuous candidate and the no-vig market on identical IDs, outcome and source-market records. No added/reselected games or new prices.

These are the archived slope-calibration-comparison-2026-10-23 candidates, not a new refit or validation of the later45-contract NCAAFB-W8PLUS-SPREAD-PARTIAL-POOLING-V2-20261028 Champion. Shadow V3 is absent. All probabilities are the original selected-contract decisive estimates. A source-level retrospective outer split is not verified prospective scoring; historical feature-observation, quote-capture and execution timestamps remain missing and candidate design was retrospectively informed.

[Machine-readable diagnostic output](evidence/20261212_calibration_diagnostics/results.json) includes parameters, nominal intervals, all deletion states and source hash. It contains no tickets, account transactions, stake calculations or actual cash P&L.

## Method and estimands
Let x=logit(original p) and y be the saved binary outcome. Fit diagnostic coefficients only:
1. Calibration-in-the-large: logit Pr(y=1)=alpha+x, fixing slope1. Perfect calibration-in-the-large corresponds to alpha0. Negative alpha indicates a downward log-odds offset on this selected sample.
2. Free calibration diagnostic: logit Pr(y=1)=a+b*(x-mean(x))/SD(x). Center/scale for numerical stability and map b back to original logit slope beta. Profile the intercept out when forming slope intervals. This fit is deliberately unadjusted for season; a season-adjusted Pooled slope is rank deficient and is not fitted.

Both fits maximize the independent Bernoulli likelihood without penalty, pseudocount or coefficient clipping. Detect constant predictors and complete/quasi-separation explicitly; report unavailable slopes rather than finite approximations. Coefficients are diagnostic results only. No fitted replacement probabilities are exported or written into source forecasts, the registry, operational eligibility or the daily pipeline.

Nominal95% likelihood-ratio intervals use2*(NLL_profile-NLL_min)<=chi-square_1(.95). They rely on the Wilks approximation and independent observations. Small selected samples,10 week clusters,2 seasons, reused training and retrospective model design limit coverage. Intervals are not cluster-robust or adjusted for multiple exploratory comparisons.

Delete each of10 season/week clusters and each of2 seasons separately, refitting diagnostic coefficients only. These are influence/sensitivity checks, not confidence intervals or a new independent test sample.

## New quantitative results
|Predictor|Offset alpha|Nominal95% LR interval|Free slope beta|Nominal95% profile interval|
|---|---:|---|---:|---|
|Pooled|-0.065|[-0.838, 0.724]|-36.315|[-269.964, 195.135]|
|Partial pooling|-0.132|[-0.906, 0.656]|18.280|[1.424, 42.938]|
|Continuous|-0.182|[-0.956, 0.609]|5.521|[-0.817, 14.639]|
|No-vig market|0.165|[-0.609, 0.954]|3.192|[-5.154, 13.847]|

The zero-offset value is inside every offset interval. Do not infer a verified common correction or adequate calibration from that lack of precision.

Partial pooling's nominal free-slope interval[1.424,42.938] excludes1 under the stated independent-likelihood assumptions, indicating a steeper within-sample fitted relationship. This is reported transparently but is not confirmation of a general calibration defect or useful multiplier: the predictor has only4 levels, one with2 wins/0 losses, and richer source/timing/model-selection uncertainty is not incorporated. The result is exploratory with no multiplicity adjustment.

Pooled beta=-36.315 is a consequence of extremely small between-season forecast variation; its profile interval spans approximately[-270,195]. It does not justify reversing a betting signal. Continuous beta=5.521 has a broad profile interval including0 and1. The market comparator is similarly imprecise.

## Limited-cluster sensitivity
|Predictor|Leave-one-week-out offset range|Leave-one-week-out slope range|
|---|---|---|
|Pooled|[-0.315, 0.068]|[-80.864, 26.345]|
|Partial pooling|[-0.384, -0.000]|[11.053, 38.896]|
|Continuous|[-0.432, -0.058]|[4.844, 8.280]|
|No-vig market|[-0.076, 0.301]|[1.894, 17.936]|

All40 leave-one-week model/comparator fits have finite free slopes; these are repeated subsets, not40 new cohorts. The ranges are influence summaries, not confidence intervals.

Season deletion:
- Pooled: free slope not identifiable after omitting either season because the remaining forecast is constant.
- Partial pooling: omitting2025 leaves the2024 two-level outcome pattern quasi-separated, so no finite slope MLE is reported. Omitting2024 produces a finite slope16.889.
- Continuous: slopes4.099 and19.488 across the two season deletions.
- Market: slopes-0.854 and16.214 across the two season deletions.

The nonfinite state is preserved in the evidence; it is not clipped, silently dropped or replaced with a regularized estimate. Two seasons cannot support reliable season-cluster asymptotics.

## Implementation and validation
Research-only CLI: scripts/research/ncaafb_calibration_diagnostics.py.
It reads a local source archive, enforces the exact external-member checksum and same-game/model population, and writes diagnostic JSON only to stdout. It never imports archived scorers, calls a sportsbook, changes forecasts, emits stakes or writes a database.

Reproduce in the repository with the external original archive:
```sh
python scripts/research/ncaafb_calibration_diagnostics.py --archive /path/to/NCAAFB_SLOPE_CALIBRATION_SUPPORT.zip > diagnostic-calibration.json
python -m unittest discover -s tests -p test_ncaafb_calibration_diagnostics.py -v
```

Seven new focused tests passed: analytic constant-half offset, analytic grouped-logistic coefficient, outcome-complement invariance, explicit separation state, invalid/one-class inputs, changed-source rejection and profile-interval agreement with an analytic normal likelihood. Full external replay completed; repeated output is byte-identical. The new code/test files are scoped research additions, not production scoring changes. Full repository CI is inspected separately; no prior test count is claimed as a fresh run.

## Interpretation, status and next task
The narrow26-game diagnostic fit/sensitivity task is complete. B5 slope/intercept remains Partial because broader independent chronology, validation coverage and defensible general uncertainty remain unresolved. B1–B5/B8 remain Partial; B6/B7 Pending.

This run fits diagnostic statistical parameters, not the frozen forecasting models. It calculates no new Brier/log loss, ROI, drawdown or actual cash P&L. Original p/EV/tier/eligibility/Kelly remain immutable; no release promotion, wager, account access, modeldata import or prospective sample expansion occurs.

Next original B5 item: assess Moderate/Strong segment stability by season on the original41 calibration population, separating calibration evidence from the26 original outer-test games. Begin with exact group-by-season sample/outcome support and small-cell uncertainty; do not fit new operational season effects or extrapolate this selected cohort to all games.
