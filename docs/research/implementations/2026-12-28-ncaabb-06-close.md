# NCAABB Plan A | December 27 research night | December 28, 2026 at 06:00 Chicago

[Opening plan](2026-12-27-ncaabb-night-plan.md) priority 5, M5d.9 specified at [05:00](2026-12-28-ncaabb-05.md). Eight preceding runs completed. All 50 prior overnight files and the scope and reporting documents matched [draft PR 78](https://github.com/jbergmann56/sports-betting/pull/78) at [ad5f7c5](https://github.com/jbergmann56/sports-betting/commit/ad5f7c59511b76def60b74f2d756d00f0d3ccff4). Main unchanged at b08f6ca9811f500228a399fe3df498320abe4e81. The existing [reporting policy](../../engineering-policy.md#model-analysis-reporting--all-sports-and-runs) covers all sports and runs.

## Does the 2023 deterioration survive removal of both unequal-price groups?

Yes. In 4,123 games with identical opposing prices, fixed sportsbook weights and the same .5 market probability for every game, V4 went from better than .5 in 2022 to worse in 2023. The year-to-year increase was +.004135 Brier points. Removing unequal prices lowered the relative deterioration estimate by 25.6% compared with the four-group analysis. The paired interval narrowly includes zero, so the size of the reduction remains uncertain.

[Estimates](2026-12-28-ncaabb-06-effects.csv) · [Week omissions](2026-12-28-ncaabb-06-omissions.csv) · [Support](2026-12-28-ncaabb-06-coverage.csv) · [Analysis](../../../scripts/research/ncaabb/spread_equal_book_mix.py)

Brier is mean squared away-cover probability error. Lower scores are better. The gap subtracts market Brier from V4. Changes use 2023 minus 2022. Figures rounded after calculation.

| Metric | 2022 | 2023 | Change [95%] | Omit one week |
|---|---:|---:|---:|---:|
| Equal prices, observed V4 | .248929 | .252678 | +.003748 [+.002164, +.005447] | +.003266 to +.004032 |
| Equal prices, fixed V4 | .248748 | .252883 | +.004135 [+.002562, +.005781] | +.003742 to +.004464 |
| Equal prices, fixed market | .250000 | .250000 | 0 | 0 |
| Equal prices, fixed gap | −.001252 | +.002883 | +.004135 [+.002562, +.005781] | +.003742 to +.004464 |
| Four groups, fixed gap | −.001334 | +.004221 | +.005554 [+.003555, +.007623] | +.004934 to +.006109 |
| Equal minus four groups, gap | +.000082 | −.001338 | −.001419 [−.0028015, +.0000048] | −.001762 to −.000958 |

Fixed V4 intervals were [.247742, .249584] and [.251582, .254172]. Every 2023 deletion left a positive gap, +.002514 to +.003211. The four-group benchmark uses the paired price at the same book and time, normalized by the sum of both implied probabilities. Its change was −.000258. Equal-price market probabilities matched the selected-side ledger exactly after orientation to away. Removing games also changes case mix, so the difference cannot identify an effect of price symmetry.

| Dates | Retained / eligible | DraftKings / others | Away covers | Mean V4, observed | Inferred week games | Quote lead seconds min / median / max |
|---|---:|---:|---:|---:|---:|---:|
| Jan 16–Apr 2, 2022 | 1,658 / 2,546 | 405 / 1,253 | 871 (52.53%) | 50.62% | 148 | 120 / 300 / 79,500 |
| Jan 15–Apr 1, 2023 | 2,465 / 2,627 | 139 / 2,326 | 1,221 (49.53%) | 51.16% | 2,465 | 21 / 262 / 29,002 |

Hold DraftKings at 544/4,123 (13.19%) and all other books at 3,579/4,123 (86.81%). Bovada supplied 1,230 and 2,322 of the others. The 139 retained DraftKings games in 2023 receive 2.34 times their original weight. Both groups appeared in all 12 active weeks per year. Smallest bootstrap counts for DraftKings and others were 51 and 29 in 2022, 24 and 310 in 2023.

## Provenance and validation

[Coverage and chronology](2026-12-27-ncaabb-22.md). NCAABB_V4_COMPLETE_PACKAGE.zip, libfile_a9f877c956448191bfbfdf9cfe17724b, SHA-256 e02a0a4a128fd6879e549fff292f7f115da28194ae7c3ba0312a429d23a6924c. Inputs were training_cache/NCAABB_DB_CLEAN_REBUILT_2021_2025.csv, training_cache/SPREAD_CORE_OUT_OF_FOLD.csv, NCAABB_V4_WALK_FORWARD_PREDICTIONS.csv and NCAABB_V4_WALK_FORWARD_SCORING.csv. Frozen NCAABB_V4_PROD_THROUGH2025 Segment_Rule walk-forward forecasts use preseason fitting with earlier court and Beta(25,25) segment history. Current SRS as of game date with latest contributing result strictly earlier. Quote leads refer to scheduled tip. Independent receipt, result availability and feature build times remain unverified.

Of 29,008 games, 24,714 passed D1 safe-week pregame spread checks. Exclude 3,121 initial or partial 2021, 396 pushes, 1,154 opening and 8,237 subsequent prior-phase games. Of 11,806 current-phase games, 10,502 met common calendar positions 9–20 and stored model week above 8. Only 2022–23 had complete paired prices, leaving 5,173 games. Drop 888 and 162 unequal-price games respectively. Positive away margin plus spread defines cover. No imputation.

Resample 21 Monday–Sunday weeks with replacement 10,000 times per year, seed 27052025. Draw independently in ascending seasons and pair across methods within season. Direct percentile intervals are unadjusted. All draws supported. The fixed change passed the positive lower limit and unanimous omission criteria. All 42 deletions preserved the increase, 24 removing games. Repeated teams, few active weeks, changing team and book composition, inferred weeks and repeated tests limit inference. These are retrospective diagnostics on previously inspected walk-forward forecasts. No fresh holdout, prospective calibration, returns or actual cash evidence.

Reproduce with spread_equal_book_mix.analyze on the pinned package from repository root with legacy_models/ncaabb_v4 on PYTHONPATH. Rebuilt and byte-matched seven 04:00 and 05:00 tables. Repeated summarization matched all three closing tables byte for byte. Independent raw-game squared errors and factored loss differences with bootstrap multiplicities matched 12 rows of estimates and intervals and every deletion within 1e-12. Verified unique IDs, settlement, pre-tip timing and .5 benchmark. Four synthetic checks rejected reversed weeks, altered market losses, missing weeks and unsupported groups.

Ran `python -B -m unittest discover -s tests -p 'test_ncaabb*.py' -v` with 38 passes and two skips requiring GOLDEN_EXTERNAL_DIR and the pinned model environment. Six tests passed with `python -B -m unittest discover -s tests -p 'test_research_path_guard.py'`. The `python -B -m gambling audit` integrity check passed with zero foreign key errors.

SHA-256 digests follow.

```
b361a8409186c8b048dad93d44aa7e1ee9344006b701bb86213be519492ca9c9  scripts/research/ncaabb/spread_equal_book_mix.py
2648ce17adebc5237cbd7e5eb9a4552ad7d29a75c71117549cb99a93ff4dd947  docs/research/implementations/2026-12-28-ncaabb-06-coverage.csv
0c146aa8f28319930999ec4431d431ea2120eac734f833be04ab5c122756c3cd  docs/research/implementations/2026-12-28-ncaabb-06-effects.csv
615b7da37367768c960ce050609bccaaeca3f0fde14309975b3c66cfadb2311b  docs/research/implementations/2026-12-28-ncaabb-06-omissions.csv
```

## Overnight summary

The [opening plan](2026-12-27-ncaabb-night-plan.md) preceded analysis. All nine slots have research records including this close. No missed or failed slot identified. The comparisons reuse games and do not increase the original population.

1. A7/A12 and A9-S3. Rechecked GAMBLING_DAILY_FEATURE_SOURCE_REPRO_20261112.zip, libfile_9f19703d4d988191ab1d661129f15713, SHA-256 77d7637777806501e8bf47b62003e7d48864d85bf0a4cd63ee5e23287f2ac46a, both source hashes and prior fixture bytes. [November 1 historical prior replay](2026-12-14-ncaabb-prior-rating-reproduction.md) already matched 365 teams × 8 columns, maximum difference 0 against 1e-9, from 5,752 finals. No new relevant evidence among 12 titles modified since 10:55 UTC. November 8–10 original weeks and eligibility, timed results, 28-day histories, independent build times and linked forecasts and pre-tip quotes are still needed for current SRS. A9-S3 requires matched event and side pre-tip spreads for 763 decisions December 22, 2025–January 10, 2026.
2. [M5a, 22:00](2026-12-27-ncaabb-22.md). Week-only correlation fell .05883 on 5,801 games versus .05769 previously. The paired change −.00114 [−.00541, +.00317] includes zero.
3. M5b. Confirmed 6,005 of 10,964 later candidates, bringing the total to 11,806. No complete opposing prices for 2024–25. Original week codes absent after 2022.
4. M5c. Versus 2022 (2,829, Brier .249093), increases were +.003517 for 2023 (2,972), +.001658 for 2024 (3,049) and +.000690 for 2025 (2,956). Only the first two met both error and correlation criteria. Only 2023 clearly exceeded .25.
5. M5d. [23:00](2026-12-27-ncaabb-23.md) DraftKings restriction retained a +.003872 increase in 2023. [00:00](2026-12-28-ncaabb-00.md) common weeks gave +.003630 across books. [01:00](2026-12-28-ncaabb-01.md) excluding week 8 gave +.004154. [02:00](2026-12-28-ncaabb-02.md) DraftKings and other increases were +.006067 and +.004259, with uncertain difference. [03:00](2026-12-28-ncaabb-03.md) observed market-relative increase +.004375. [04:00](2026-12-28-ncaabb-04.md) pooled standardization +.005554. [05:00](2026-12-28-ncaabb-05.md) 2022 and 2023 weights gave +.006648 and +.004494. Changes within groups added .005571 and composition offset .001196. M5d.9 at close confirms +.004135 after removing unequal prices. Original-code-only comparison remains blocked.

The 2023 finding survives these restrictions. Its cause, persistence and remedy remain unresolved. Keep V4 frozen, V5 shadow and authorization unchanged. Next check original evidence first. If still blocked, decompose the .004135 change on these exact 4,123 games into forecast variance, squared mean displacement from .5, mean forecast versus outcome alignment and covariance within each book group. Use fixed book shares, identical draws and omissions, require reconciliation to 1e-12 and report component intervals. No fitting or tuning.
