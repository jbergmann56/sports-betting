# NCAABB Plan A | Night of December 18, 2026 | December 19, 06:00 Chicago close

[Opening plan](2026-12-18-ncaabb-night-plan.md) a6bf706, main d9e9e5f at close, draft [PR 78](https://github.com/jbergmann56/sports-betting/pull/78) at 8a6def1 before this checkpoint. Research only. Reporting instructions verified in docs/engineering-policy.md and linked in branch JOB_SCOPE_RULES.md.

## A9/A11 residual test

[05:00 protocol](2026-12-19-ncaabb-05.md) frozen before this run. Does the earlier offensive SRS update explain actual total minus the archived market line? The null comparator is zero association. V4_PRODUCTION_CANDIDATE structure_total_off is twice prior-season points per team plus both offensive ratings. Compare prior ratings with coupled offense/allowance estimates using prior weight five and only earlier game dates. No refitting of final probabilities.

Use [week8_residual.py](../../../scripts/research/ncaabb/week8_residual.py), compare(matched(package)), then to_csv(index=False). [All estimates and cohort digests](2026-12-19-ncaabb-06-residual.csv). Revalidated [pinned inputs](2026-12-19-ncaabb-04-margin.md) from GAMBLING_DAILY_FEATURE_SOURCE_REPRO_20261112.zip (libfile_9f19703d4d988191ab1d661129f15713, SHA-256 77d7637777806501e8bf47b62003e7d48864d85bf0a4cd63ee5e23287f2ac46a), both fixture CSV hashes and frozen cohort identities. The line test uses NCAABB/basketball_audit/v4/NCAABB_DB_CLEAN_REBUILT_2021_2025.csv only. The [later-season schedule](2026-12-19-ncaabb-04-replication.md) lacks matched lines.

Of 26,627 D1 games, take the 2,177 frozen games from season day 50 through the day before stored week 8 in seasons 2022–25, December 28, 2021 to January 11, 2025 across four windows. Season 2021 lacks the stored boundary. Remove 46 unverified and 14 missing lines. Require verified snapshot strictly before scheduled tip (median lead 262 seconds, range 202–6,562). Retain 25 pushes as zero residuals. No outcome or price filter. Remove the singleton December 24, 2024 only for within-date estimation.

For X = updated minus prior and Y = actual minus line, subtract each date's means and divide sum(XY) by sum(X²). Report points per point. Resample dates with replacement 10,000 times, seed 27052025, retaining all games per draw and recomputing the ratio. Percentile 95% intervals. Predeclared secondary analysis uses uncentered X and Y through zero. Hold estimates of game totals fixed for season and date omissions.

| Sample | Games / dates | Slope | 95% interval |
|---|---:|---:|---:|
| Primary within date | 2,116 / 52 | −0.01316 | [−0.13102, +0.12530] |
| Through zero | 2,117 / 53 | −0.03254 | [−0.15180, +0.10528] |
| Within 2022 | 340 / 12 | −0.07281 | [−0.42656, +0.21450] |
| Within 2023 | 606 / 12 | +0.02205 | [−0.21663, +0.38946] |
| Within 2024 | 461 / 11 | −0.01867 | [−0.26657, +0.30139] |
| Within 2025 | 709 / 17 | −0.01016 | [−0.19264, +0.24817] |
| Complete prices, exploratory within date | 946 / 24 | −0.01281 | [−0.21028, +0.22437] |

**Decision.** No positive incremental signal established. The primary slope and lower bound are negative. All four season omissions are negative (−0.02492 to −0.00300). Single-date omissions range from −0.04218 to +0.00186. The exploratory complete-price subset covers only seasons 2022–23. No claim of equivalence or inverse edge.

Descriptive decomposition added after the primary calculation. Using the same centered X, the slope for actual minus prior was +0.99511 and for line minus prior +1.00826. Their difference is the primary result. Both contrasts share the prior term. This identity helps explain why standalone error fell without reliable residual information. It cannot establish how the books set their prices. Repeated teams, dependence across dates, limited seasons, multiple inspected comparisons, unverified score publication times and missing independent current-season inputs limit inference. No V5 probability comparison, prospective validation, ROI, cash P&L or Kelly estimate.

## Verification

All 20 slopes independently matched least squares with date indicators or through zero as applicable. Count-weighted bootstrap endpoints and direct omission extrema matched across all 20 rows to 1e-11. Repeated source reconstruction and CSV serialization were byte-stable. NCAABB suite 38 passed, two external adapter cases skipped without configured external directory. Six path tests passed. Frozen audit integrity OK, zero foreign-key errors. No changes to roles, authorization, runtime, database or registry.

- Script SHA-256 81d21607d7420fa9400210fcec60799b5e89ea20681b89c4581d5adb819edff2
- CSV SHA-256 11137f7db28b316b35620fff78223aff9134e0a64d4b75addb5ae26657b33a5b

## Overnight summary

All nine hourly slots have research records including this close. No missing or failed slot identified. Multiple commits and overlapping samples count once. The opening plan remained in force. A9/A11 was a documented follow-up while independent timing evidence was blocked.

| Slot | Plan and evidence | Finding and disposition |
|---|---|---|
| 22:00 | [A11-R1/R2](2026-12-18-ncaabb-hgb-regime.md) 34d93ee | Both complete. V4 Total HGB Brier .249965 vs regime .250076 and pooled .249947 on 21,356 decisions. Difference vs regime −.000111 [−.000304, +.000083]. Log loss .693076 vs .693299 and .693042. Primary criteria failed. |
| 23:00 | [A11-R3](2026-12-18-ncaabb-r3.md) 509fff8 | Complete. 2022 accounted for 99.9985% of within-cell squared variation. On 16,480 common decisions excluding partial 2021 from rates, V4 beat regime rates but lacked a reliable advantage over global rates. |
| 00:00 | [A7/A12 December](2026-12-19-ncaabb-midnight.md) b2a6271 | 391 unique matchups, 781 of 782 team slots mapped, all 2,343 available values matched priors. No certified current SRS. |
| 01:00 | [November and A11](2026-12-19-ncaabb-01.md) 5741a98 | Recovered November 15 inputs. 1,302 internal market checks, 1,219 linked offers. Historical raw/calibrated AUC .50173/.50468. |
| 02:00 | [Manual provenance and ranking](2026-12-19-ncaabb-02.md) 277e462 | Eleven mismatches traced to manual inputs. Original quote times unknown. Same-date calibrated AUC .50169 [.49324, .50998] on 21,293. |
| 03:00 | [A7/A12 and week depth](2026-12-19-ncaabb-03.md) c740082 | 997 nonmanual links before both tips, 811 distinct game-market keys, zero independently certified. Identified early-update window. |
| 04:00 | [A7/A9 margins](2026-12-19-ncaabb-04-margin.md) 3f44718 and [replication](2026-12-19-ncaabb-04-replication.md) 2ddbc22 | Raw margin MAE 10.356 to 9.359 on 2,177 and 9.986 to 9.080 on 763. Both retrospective. |
| 05:00 | [A9/A11 totals](2026-12-19-ncaabb-05.md) 8a6def1 | Same cohorts. MAE 15.681 to 15.052 and 17.268 to 15.872. Matched market 13.162 vs updated 15.042. |
| 06:00 | A9/A11 residuals above | Complete. No basis for adjusting market totals from this update. |

[Prior replay](2026-12-14-ncaabb-prior-rating-reproduction.md) already complete before this night, 365 × 8 exact at 1e-9. A7/A12 remains open for source WEEK, immutable results and 28-day history, independent build times, native quotes and pre-tip release outputs. Frozen V4_PRODUCTION_CANDIDATE and NCAABB_V5_PROSPECTIVE_FREEZE_2026 unchanged.

Next A9 test if chronology remains blocked. On the frozen 2,177 historical games require verified pre-tip spreads and consistent away/home signs. Check actual away margin plus away spread against updated minus prior away-minus-home SRS. Center within dates with at least two games. Reuse the paired date bootstrap and omission rules above. Report market MAE and RMSE alongside both unchanged margin diagnostics. Require a positive slope with positive lower bound and positive season omissions to justify independent follow-up. No parameter selection or application change.
