# NCAABB Plan A | December 21 research night | December 22, 2026, 06:00 Chicago

## M3p | Does using the side prices beat shrinking V4 halfway to 50%?

[Prespecified test](2026-12-22-ncaabb-05.md) under [opening priority 4](2026-12-21-ncaabb-night-plan.md). Verified the opening plan, eight earlier reports and all five 05:00 files against [draft PR 78](https://github.com/jbergmann56/sports-betting/pull/78) at 7f00517e31a3c7cedb9a98156f15db13ec5a04b6. Main remains 09797ba99d082f077a18626d87944459bd08b244. All-sport reporting persists in docs/engineering-policy.md via JOB_SCOPE_RULES.md.

**Incremental benefit unproven.** The market midpoint averages V4 and no-vig away-cover probability. The neutral midpoint averages V4 and 0.5. The latter retains the original spread line and changes only the probability benchmark. The 8,000 equal-price forecasts matched exactly. Lower error is better. Differences below subtract neutral from market midpoint, computed before rounding.

| Season and sample | Market midpoint Brier | Neutral Brier | Difference [95%] | Log loss difference | Negative Brier omissions |
|---|---:|---:|---:|---:|---:|
| 2023 observed | .250739426 | .250735484 | +.000003942 [−.000029999, +.000035552] | +.000007778 | 3/22 |
| 2023 fixed | .250765835 | .250756914 | +.000008921 [−.000075511, +.000077669] | +.000017602 | 3/22 |
| 2023 unequal | .250935363 | .250894483 | +.000040881 [−.000346039, +.000355930] | +.000080664 | 3/22 |
| 2022 observed | .249591592 | .249599214 | −.000007621 [−.000126694, +.000107228] | −.000015416 | 17/22 |
| 2022 fixed | .249564329 | .249569021 | −.000004692 [−.000078440, +.000066025] | −.000009491 | 17/22 |
| 2022 unequal | .249720777 | .249742279 | −.000021502 [−.000359462, +.000302568] | −.000043494 | 17/22 |

In primary 2023 all three comparisons failed all three requirements for a market advantage. The upper Brier bound, all 22 omission differences and mean log difference each had to be negative. The three mixes share the same unequal-price signal. The remaining games contribute exactly zero difference. The descriptive 2022 direction reverses. Neither equivalence nor harm established.

Observed 2023 V4 Brier .252364020, market .250016571, neutral improvement over V4 .001628536. Neutral closed 69.37% of that gap and market midpoint closed 69.21% (point estimates only). Neutral mean 50.29% versus 48.53% covers. Constant 50% scores .25 by definition on binary non-push outcomes. No evidence here warrants a model change.

[Paired effects](2026-12-22-ncaabb-06-effects.csv) · [Neutral weekly sums](2026-12-22-ncaabb-06-weekly.csv) · [Week deletions](2026-12-22-ncaabb-06-omissions.csv) · [Analysis](../../../scripts/research/ncaabb/spread_neutral_midpoint.py)

## Design and checks

NCAABB_V4_COMPLETE_PACKAGE.zip, libfile_a9f877c956448191bfbfdf9cfe17724b, SHA-256 e02a0a4a128fd6879e549fff292f7f115da28194ae7c3ba0312a429d23a6924c. [Member pins](2026-12-20-ncaabb-00.md) for training_cache/NCAABB_DB_CLEAN_REBUILT_2021_2025.csv, training_cache/SPREAD_CORE_OUT_OF_FOLD.csv, NCAABB_V4_WALK_FORWARD_PREDICTIONS.csv and NCAABB_V4_WALK_FORWARD_SCORING.csv. NCAABB_V4_PROD_THROUGH2025 Segment_Rule historical walk-forward folds with earlier court and Beta(25,25) segment evidence, prior ratings before stored week 8, current pregame SRS thereafter. Known latest results predate game day, 226 unknown retained. Paired opposite spreads on one book and snapshot per game from 14 books, 21–79,500 seconds before scheduled tip, median 263. Divide implied away probability by the sum across both sides. Native result publication, build and quote receipt times remain unverified.

29,008 games yielded 24,714 D1 safe-week pregame SRS verified spread records. Excluded 2,017 initial, 1,104 partial-history, 396 evaluation pushes and 10,964 unpaired 2024–25 decisions. November 9, 2021–April 4, 2022 contributed 4,830 games, 2,475 away covers, 1,712 unequal. November 7, 2022–April 3, 2023 contributed 5,403 games, 2,622 covers, 521 unequal. Total 10,233 games across 283 dates. Fixed equal and unequal weights 8,000/10,233 and 2,233/10,233. Observed uses each game once. Paired 95% percentile intervals from 10,000 shared resamples of 22 Monday–Sunday weeks per season, seed 27052025. Repeated teams, cross-week dependence and multiple analyses of inspected seasons constrain interpretation. No independent holdout, prospective evidence, V5 comparison, cash P&L, ROI or Kelly estimate.

From repository root use OPENBLAS_NUM_THREADS=1 and PYTHONPATH=legacy_models/ncaabb_v4 with python -B. Import verified from scripts.research.ncaabb.spread_price_mix and analyze from scripts.research.ncaabb.spread_neutral_midpoint. Call analyze(*verified(Path(package))) and serialize effects, weekly, omissions in order with to_csv(index=False). Two runs identical. M3o pins reproduced. Verified Brier identity on every draw and deletion. Independent factored squared errors and log ratios with week multiplicities matched 16 differences, 32 interval endpoints and 352 omission values to 1e-12. Synthetic mislabeled prices rejected. NCAABB 38 passed, two external environment skips, six path tests passed. Gambling audit integrity OK with zero foreign-key errors.

SHA-256

- Script 74b0126614318c189a4f3cf050e71c214cd44adf9f26454d90b9e99e871a04a1
- Effects 4a96d4fa37751eb1875e675c5deb6568896046ec6e4e31cf8b69ed758f574414
- Weekly 5a06484a1518f4483bb654a4e40dae1c495240ea20fe3e8b9059dc0293a96c87
- Omissions 3da7ca56bf66b911b04dc99f72cd1a1a07ff76a5d9944b90b16d486cfbf79479

## Overnight summary

All nine slots accounted for, eight completed before this close. No missing or failed earlier run. Priority 4 continued through predeclared extensions M3k–M3p. One historical cohort throughout.

1. A7/A12 and A9-S3 blocked. No saved-file changes since 10:55 UTC. Rechecked libfile_9f19703d4d988191ab1d661129f15713, package and three CSV manifest hashes. [Prior reproduction](2026-12-14-ncaabb-prior-rating-reproduction.md) previously complete, 365 × 8, maximum error zero at 1e-9. Still need original week mapping, eligibility, timed results and 28-day histories, independent builds, native receipts and linked pre-tip forecasts. Need event- and side-matched pre-tip spreads for 763 games December 22, 2025–January 10, 2026.
2. [22:00 M3h](2026-12-21-ncaabb-22.md) complete. Weaker ordering contributed −2.825 percentage points to the −2.479 point AUC change. All 44 omissions negative.
3. [23:00 M3i](2026-12-21-ncaabb-23.md) complete. Equal-week ordering −2.555 points with interval crossing zero.
4. [00:00 M3j](2026-12-22-ncaabb-00.md) and [01:00 M3k](2026-12-22-ncaabb-01.md) attributed the 25.524 point tie drop to fewer ties between two global fallback games, offset by other keys. [02:00 M3l](2026-12-22-ncaabb-02.md) and [03:00 M3m](2026-12-22-ncaabb-03.md) found no robust ranking advantage from more detailed segmentation. [04:00 M3n](2026-12-22-ncaabb-04.md) V4 minus broader Brier +.000396 with interval crossing zero. [05:00 M3o](2026-12-22-ncaabb-05.md) market midpoint improved on V4 but trailed market. 06:00 M3p found no reliable gain from side prices beyond neutral shrinkage.

Carry forward priority 1. If blocked, test the neutral midpoint directly against unchanged V4 and constant 50% using the same two mixes, draws and omissions. Require negative upper Brier bound, 22 negative deletions and lower mean log loss against both references in both mixes in 2023. Report 2022 separately. No tuning. V4 frozen, V5 shadow, no role, runtime, sizing or authorization changes.
