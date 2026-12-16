# NCAABB totals — current-season SRS sensitivity, December 16, 2026

Research follow-up to PR #83 at 772df036c0970a6dcc1155ded34b165c646c1b3c. Main 895bb76ae4a3e09e01b4620641457542437c1560, sport/ncaabb d8ad121d81dfde752782be6ed652325401d56da0. Read-only Python diagnostics with sklearn 1.8.0. No role change. Plan A parked.

## Data and checks

Private outputs/NCAABB_BETSHEET_2026-12-16. SHA-256 digests:

- provenance.json 6ec56169be1c808639934e81a0c467631aa8b56624d0a531f97ce190051fe3d1
- scored/inputs.csv 4950ac853d24a399e689e56bfc664d7731d632a83364e82512bde1fddea78e11
- scored/v4.csv 87e73e606e80847d3387a1993fceb995bb7cf18a4db87f21783904b0eadd5c00
- scored/v5pred.csv ad1f327282f5f373e1b00e2fb4571cb49814deeb4441413a9dd6c212af1dee2b

Verified all 44 ESPN response hashes Nov 2–Dec 15 against provenance. Deduplicate ESPN ID, completed regular-season events, both conference IDs and both teams in the 365-team prior file. 2,356 finals, 1,894 with conference IDs, 1,885 retained. Nine excluded games involve ID 2697. Matched 84/84 team counts on 42 eligible games out of 43 Dec 16 events. One event blocked by missing prior/count and tip discrepancy. The originally reported 124-game board remains unidentified.

Verified November 1 golden fixture prior_2026_ratings.csv e1e3cc4dbef8a08b30154e0d68069df1a3ea9966854ecd9808e00889acb16efa and prepare_and_score.py 47a789b9e91139345926efe5ee6afd2329a1afee27bf5a10fc06792697cfe5f9. Reused solve_season with prior weight five and prior league baseline 74.717229. Data are retrospective snapshots. Same-day results excluded. Weeks inferred from Nov 2. No prospective verification of original source availability.

## Paired points diagnostic

For each date Nov 16–Dec 15 rebuild ratings from strictly earlier dates. Forecast total as twice prior baseline plus both offensive and both defensive allowance components. Before each tested switch use prior ratings. After switch use rebuilt ratings. This is a transparent component projection, separate from V4 HGB. Compare identical 1,251 games across 30 dates, excluding one of 1,252 games with incomplete pregame history.

| Switch week | MAE | RMSE |
|---|---:|---:|
| 3 | 13.836 | 17.855 |
| 4 | 14.111 | 18.194 |
| 5 | 14.575 | 18.771 |
| 6 | 14.944 | 19.218 |
| 7 | 15.489 | 19.862 |
| 8 (prior throughout) | 15.537 | 19.903 |

Week 3 minus prior MAE difference −1.701 points, nominal 95% date bootstrap [−2.123, −1.265], resample 30 dates with replacement 10,000 times using NumPy default_rng(123), sum paired absolute-error differences divided by resampled game counts. Weekly differences −1.130, −1.680, −1.474, −2.819, −1.291 (304,346,313,242,46 games). Current model overpredicts by 2.011 points vs prior 4.050. Correlation with actual total 0.424 vs 0.256. Earlier-date league mean alone MAE 15.188. Prior plus earlier league mean less twice prior baseline MAE 15.599. Exploratory comparisons, no adjustment for cutoff search or repeated teams. Week 3 is earliest tested. No Week 8 observations or independent season confirmation.

## Frozen scorer sensitivity

NCAABB_V4_PROD_THROUGH2025 binary 0f5f198fdc448755fd4dd0be48e32434097d14635aa9b868f093d1c402e4fd90 verified. All six pregame components equal prior values in the saved inputs. For manual research only, populate feature_table market_total with the supplied line and rating_total_edge with twice prior baseline plus offense_sum plus allowance_sum minus line. Quote timing unverified. Use frozen HGB predict_proba class 1 then calibrate. Saved week 7 V4 and V5 shadow primary probabilities reproduced exactly for all 42 games. Setting week 8 with copied priors changed zero probabilities. Using rebuilt ratings in the established regime with slopes still missing moved Over by 0.000235 pp on average in absolute value, maximum 0.000706 pp. Raw range 50.1908–51.2173%, calibrated 50.85312–50.85433%. Week 7 with established flag produced same range.

Conservative all-input bound: sum each tree's minimum and maximum leaf values separately with the frozen baseline raw logit, giving [−0.18786125, 0.17682965]. Apply expit and the same increasing calibrator. All conditional Over probabilities lie within 50.8473–50.8582% (outward rounded). Extremes may be unattainable jointly. Even valid slopes cannot overcome this bound. V5 inherits V4. Neither side reaches −105 break-even.

## Decision

Evaluate Week 3 as a candidate in a separate chronological totals calibration study. Obtain matched pregame lines, historical master, independent seasons and verified slopes. Compare errors against the line, conditional Brier and log loss by regime, and push rates. A market edge and the optimal cutoff remain open. No wager results, authorization, or production edits.