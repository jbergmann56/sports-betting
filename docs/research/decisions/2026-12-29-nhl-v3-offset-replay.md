# Historical V3 moneyline training and OffsetLinear replay

December 28, 2026, 11:31–11:40 p.m. Central. PR #80 base eefe10b26ee04ac87fd235188aeb8e1ff2621e89. Main a49a4a255f3df1a775e8b55cc466081980d8decd.

**Four additional V3 models reproduced on every archived forecast.** The [prior check](2026-12-29-nhl-v3-ml-validation.md) reproduced MarketAnchor and SegmentChampion. Adding BaseStructural, OffsetLinear, MarketPlatt and MarketIsotonic brings the count to six of eight paths in NHL-ML-MARKET-V3-2026-10-07. This establishes numerical agreement on the historical population only. The exact executable is missing. The v0.1 segment router is a separate artifact and remains blocked.

## Provenance and chronology

Revisited the [original training conversations](2026-12-29-nhl-original-training-sources.md), including the Gambling cleanup chat's V3 moneyline master. Retrieved the exact raw schedule named by the V3 manifest from nhl_validation/data/raw/modern_nhl_schedule.json inside the pinned October 6 segment ZIP. SHA-256 79ddbe13affd746bb33044494258bcd51a80018c38f933072cca6338daa260e8. The earlier [authority audit](2026-12-03-nhl-authority-overlay-audit.md) had found neither this file nor the executable in the nested ML package.

Use the reviewed October 6 warmup_2020, prior_stats and features functions after checking the archive and both source hashes. Retain 1,200 final regular-season and playoff games in 2019–20 for the structural warmup. Subsequent features come from the October 7 master, including all games without paired prices. On 13,102 team appearances in 6,551 games from January 13, 2021 through June 17, 2025, all 159 team-season openers have empty history dates and all 12,943 subsequent history dates match the team's immediately preceding game date. No team plays twice on one date. Dates cannot establish the actual hour of feature publication or prediction delivery.

| Season predicted | Last season used | Structural training games | Paired ML training games | Predictions per path | Offset fit iterations |
|---|---|---:|---:|---:|---:|
| 2021–22 discovery | 2020–21 | 2,152 | 949 | 1,401 | 9 |
| 2022–23 selection | 2021–22 | 3,553 | 2,350 | 1,399 | 12 |
| 2023–24 validation | 2022–23 | 4,953 | 3,749 | 1,398 | 12 |
| 2024–25 historical test | 2023–24 | 6,353 | 5,147 | 1,398 | 12 |

Every training fold ends before the forecast season. Only earlier outcomes enter the fit. The last season's outcomes were excluded from the label series. Compare forecasts to the archived probabilities for all four seasons. No new accuracy comparison or model selection used the test outcomes. The historical price pairs include several sources and cutoffs, with no verified common pregame timestamp. None were enrolled as newly issued forecasts.

## What reproduced

- **BaseStructural** uses standardized logistic regression with C = 0.1 on strength, rest, back-to-back and recent net scoring differences, early-season and playoff flags and the missing-prior flag. Use all prior physical games. The 2021–22 check without the 2019–20 warmup missed by up to 0.1710. Including the warmup but dropping unpriced training games missed by up to 0.00597. Including all prior games matched. The October 6 calibrated probability column cannot stand in for this path.
- **OffsetLinear** uses the normalized market logit as a fixed offset. Its standardized inputs are the first six structural columns plus prior strength difference, slope difference, the season-forward structural probability, that probability minus the normalized market probability, and the market logit. The separate missing-prior flag is omitted. Train only on earlier paired moneylines. Use summed logistic loss plus 50 times the sum of squared coefficients including the intercept. L-BFGS-B starts at zero with relative tolerance 2.220446049250313e−9. The earlier tighter tolerance changed predictions by up to 0.0000479. The archived optimizer settings were inferred by forecast agreement. No claim of unique identification follows.
- **MarketPlatt** applies an intercept and slope to market logit using logistic regression with C = 10. **MarketIsotonic** fits a monotone map to the market probability, bounding the fitted values to [0.01, 0.99] and clipping outside the training domain. Bounding only after interpolation missed one season by up to 0.00878.

All 167,880 comparisons of 30 feature columns on 5,596 forecast rows passed at 1e−8. Maximum absolute error was below 5.01 × 10⁻¹⁰. The 22,384 probability checks for these four models had maximum absolute error below 5 × 10⁻¹¹. Two executions produced the same [fold ledger](../reproduction/nhl-2026-12-04/v3_offset_replay.csv).

## Evidence limits

Identification used archived predictions to test candidate specifications, so the match is an implementation check. It cannot serve as a fresh holdout. There was no new hypothesis test, clustering, return, sizing or cash calculation. The [paired validation](2026-12-29-nhl-v3-ml-validation.md) on 1,398 games in 38 weeks still governs the performance interpretation. OffsetLinear's log loss was 0.657041 against MarketAnchor's 0.656759. The difference of +0.000282 had a pointwise 95% interval of −0.003502 to +0.004065 and Holm p = 1 across seven comparisons. No promotion.

GradientResidual and MarketStructuralGBM remain unverified. The October 6 boosting settings on the identified OffsetLinear inputs missed the 2021–22 saved probabilities by up to 0.1171 and 0.1381 respectively. Exploring learning rates 0.03–0.05, 5–7 leaves, 75–150 minimum leaf games, regularization 5–20 and up to 150 iterations on the discovery season did not yield a match. Do not use approximate replacements. Next seek original boosting feature and training specifications or the exact script. No v0.1 dispatch, pre-quote forecast receipt, new tier or production authorization follows from this work.

## Archive integrity and reproduction

The search for script SHA-256 2d396f5a777f740980db94e64db5205f0fad53c21a9932800a1b4bc5beabc6b4 examined NHL-named paths in Gambling, Downloads and the main Sports-Betting checkout. It covered 30 distinct ZIP payloads and 3,945 distinct candidate source files (Python, notebooks, R, JS, MJS, including nested members through four levels). No matching digest surfaced. This excludes files outside the named locations, larger than 55 MB and folders such as .git and virtual environments. The four source hashes containing MarketStructuralGBM were local research audits.

Two ZIP payloads lacked a readable directory, including an unrelated temporary test fixture. The other was NHL_ML_MODEL_CURRENT_AUTHORITATIVE_V3.zip inside NHL_UNIFIED_MODEL_AUTHORITY_V9_PACKAGE.zip. Its 3,632,028 bytes matched the local copy, SHA-256 95b8d516ce3edfa42c121424fb970df6b8a4c9f8675f9d0f2ca2c055387800ce. Starting at byte zero, read each 30-byte ZIP local header and declared name/extra lengths. Inflate the declared compressed bytes as raw DEFLATE. All first 14 entries matched their uncompressed lengths, CRC32 and the extracted files byte for byte, including the walk-forward forecasts. The fifteenth header at byte 2,154,311 names the hypothetical wager ledger and declares zero compressed length. No central directory is present. Exclude that entry. No missing content was reconstructed.

Use the [previous replay's private input paths](2026-12-29-nhl-v3-ml-validation.md#reproduction-and-next-step). Run python v3_offset_replay.py V3DIR DIRECT SEGMENT in the reproduction directory. [Replay code and source hashes](../reproduction/nhl-2026-12-04/v3_offset_replay.py) · [Tests](../reproduction/nhl-2026-12-04/test_v3_offset_replay.py). Python 3.11, NumPy 1.26.3, pandas 2.2.0, SciPy 1.15.3 and scikit-learn 1.8.0. Both executions produced LF-normalized CSV SHA-256 e2ccdfdfb7f6383108ee09ddefe3e28809879890d2c03782b47eae495a7cf596. Python unittest discovery passed all 29 reproduction tests (test_*.py) and all 34 tests under scripts/research (test_nhl*.py).
