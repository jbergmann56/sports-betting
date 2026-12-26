# A8 historical 28-day slope replay

December 16, 2026. The preceding checkpoint fixed the January 5–18, 2025 cohort before this test. We tested whether saved team slopes equal the difference between current and lagged SRS, using a daily rate (change divided by 28) as the alternative. The archive specifies the reference date and the V4 code specifies how the scorer uses slope_gap. The units reported here are verified empirically on this cohort.

## Sources and cutoff

Inspected main 56f331b and draft research PR 78 at 8c5b54e. Saved package libfile_9f19703d4d988191ab1d661129f15713, SHA-256 77d7637777806501e8bf47b62003e7d48864d85bf0a4cd63ee5e23287f2ac46a, and both source CSVs matched the November 1 V4 fixture MANIFEST.json. Used NCAABB/basketball_audit/v4/NCAABB_DB_CLEAN_REBUILT_2021_2025.csv, SHA-256 9d2e77c0ebf2815c3a2b073f1959e1d5372b043e47c36c0b5793d111100bf179. Included all 681 unique season-2025 D1-versus-D1 games on the fixed dates. Included both teams regardless of prices, outcomes or slope availability. The table is retrospectively reconstructed. Publication timestamps for input scores and original feature-build times are unavailable.

## Reconstruction and results

scripts/research/ncaabb/historical_slope_replay.py independently implements the archived weight-five SRS margin equation. At each endpoint, the right-hand side is cumulative margin plus five times prior SRS. The matrix diagonal is games played plus five, with the opponent game counts subtracted. Team priors must agree across all appearances available before that endpoint. Solved each graph using only game_date strictly before the endpoint, excluding every game on the endpoint date. The 14 stored references, December 8–21, 2024, were each exactly 28 days before the target, giving 28 distinct dated solves. Compared current SRS to the master and current minus lagged SRS to the saved slope, absolute tolerance 1e-9.

| Stored week | Games | Away slopes matched | Home slopes matched | Missing saved or reconstructed sides | Daily-rate matches |
|---|---:|---:|---:|---:|---:|
| 7 | 336 | 336 | 336 | 0 | 0/672 |
| 8 | 345 | 345 | 345 | 0 | 0/690 |

Max absolute errors were 7.11e-15 for current SRS and 8.88e-16 for the raw slope. All 1,362 saved slopes matched the total change. The daily-rate alternative had maximum error 7.13844. Using the unchanged legacy V4 feature_table with the archived model_early_season flag and saved slopes masked all 336 week-7 slope gaps. All 345 week-8 away-minus-home gaps matched the reconstructed gap within 8.88e-16. This executed the feature-table calculation only. No prices or quote cutoffs were required, and no probability, EV or wager was generated.

## Decision and limits

A8 has historical numerical and mask parity on this named cohort. Its complete endpoint coverage leaves the missing-slope rule untested. Stored weeks here are inferred. The source and saved comparison values reside in the same pinned master. Date separation establishes arithmetic chronology only. Current-season SRS and slopes for November 2026 still require independently timed inputs. The November 1 365-team prior reproduction is a separate completed result. No new predictive calibration, out-of-sample or prospective error, return, Kelly or actual cash evidence.

Next fix a season-opening cohort before comparison, trace endpoint eligibility and the source's handling of teams absent from the lagged rating graph, and compare stored missingness to the reconstruction. Additional dated 2026–27 sources remain necessary for live chronology.

Validation: the targeted NCAABB suite ran 40 tests (38 passed, two external-environment skips); frozen-history integrity passed with zero foreign-key errors. The scheduled reporting standard remains recorded in the research instructions.
