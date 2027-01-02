# NCAABB Plan A | December 25 research night | December 26, 2026, 06:00 Chicago

[Opening plan](2026-12-25-ncaabb-night-plan.md) priority 4 extension M3x [specified at 05:00](2026-12-26-ncaabb-05.md). Verified 38 overnight files plus JOB_SCOPE_RULES.md and docs/engineering-policy.md against [draft PR 78](https://github.com/jbergmann56/sports-betting/pull/78) at 021c3f3a477c345e48ccccfcea3bb26f58e9d1f0. Main unchanged since 05:00 at 4d7b33758e6a7263c4f712efbe2c491f52ffc197. The all-sports reporting requirement is already in the policy and linked from the scope rules.

## M3x | Where did Brier error increase?

The largest component was poorer alignment of probabilities with actual away covers among games in the same week and price category. It accounted for 58.85% of the V4 increase and 68.32% for the midpoint. Fixed weights gave 59.22% and 68.04%. These are shares of point estimates of the full Brier change. The ratios in M3t–M3v used different denominators. The decomposition does not identify a cause.

[Effects, levels and limits](2026-12-26-ncaabb-06-effects.csv) · [All omissions](2026-12-26-ncaabb-06-omissions.csv) · [Analysis](../../../scripts/research/ncaabb/spread_brier_change.py)

| Forecast and price mix | 2022 | 2023 | 2023 minus 2022 [95%] | Positive omissions |
|---|---:|---:|---:|---:|
| V4 observed | .249726 | .252364 | +.002638 [+.001229, +.003997] | 44/44 |
| V4 fixed | .249667 | .252397 | +.002730 [+.001182, +.004196] | 44/44 |
| Midpoint observed | .249599 | .250735 | +.001136 [+.000447, +.001807] | 44/44 |
| Midpoint fixed | .249569 | .250757 | +.001188 [+.000429, +.001913] | 44/44 |
| Constant 50%, either mix | .250000 | .250000 | 0 exact | 0/44 |

Lower is better. Both forecasts passed the criterion for worsening, positive lower 95% limits and every omission positive in both mixes. The two forecasts use the same games and probabilities transformed deterministically. They are dependent evidence.

| Signed change in loss | V4 observed [95%] | Midpoint observed [95%] | V4 fixed | Midpoint fixed |
|---|---:|---:|---:|---:|
| Squared distance from 50% | +.000732 [+.000516, +.000920] | +.000183 [+.000129, +.000230] | +.000708 | +.000177 |
| Product of mean departures | +.000304 [+.000039, +.000606] | +.000152 [+.000019, +.000303] | +.000343 | +.000171 |
| Between weeks | +.000069 [−.000145, +.000270] | +.000034 [−.000072, +.000135] | +.000061 | +.000031 |
| Between price groups within weeks | −.000019 [−.000114, +.000076] | −.000009 [−.000057, +.000038] | +.000001 | +.000001 |
| Within week and price group | +.001553 [+.000303, +.002811] | +.000776 [+.000152, +.001406] | +.001617 | +.000808 |

For away-cover indicator y and forecast p, subtract .25 from mean squared error to get mean squared distance from .5 minus twice the mean product of p−.5 and y−.5. Split that product into the product of the two means plus covariance. Apply total covariance by week and then by price group inside week. The four alignment terms enter with negative signs. Positive table entries increase loss. The mean product differs from calibration bias. Midpoint p equals (V4 + .5)/2. Returning to V4 multiplies the squared term by four and each alignment term by two. Sum unrounded components before rounding. Percentile limits are computed on each contrast directly and are not additive.

## Data, chronology and limits

[Source pins](2026-12-20-ncaabb-00.md) for NCAABB_V4_COMPLETE_PACKAGE.zip, libfile_a9f877c956448191bfbfdf9cfe17724b, SHA-256 e02a0a4a128fd6879e549fff292f7f115da28194ae7c3ba0312a429d23a6924c. Inputs training_cache/NCAABB_DB_CLEAN_REBUILT_2021_2025.csv, training_cache/SPREAD_CORE_OUT_OF_FOLD.csv, NCAABB_V4_WALK_FORWARD_PREDICTIONS.csv and NCAABB_V4_WALK_FORWARD_SCORING.csv. Archived NCAABB_V4_PROD_THROUGH2025 Segment_Rule walk-forward, prior before stored week 8 and current pregame SRS thereafter, earlier court and Beta(25,25) segment history. Known latest rating result dates precede game day. Retained 226 unknown. Opposing sides from one book and snapshot per game across 14 books. Quote lead 21–79,500 seconds before scheduled tip, median 263. Original receipt, publication and feature build times unverified.

29,008 games yielded 24,714 D1 safe-week pregame SRS verified spread records. Excluded 2,017 initial, 1,104 partial history, 396 pushes and 10,964 unpaired 2024–25 decisions. Included 10,233 games on 283 dates. November 9, 2021–April 4, 2022 provided 4,830 with 2,475 away covers. November 7, 2022–April 3, 2023 provided 5,403 with 2,622. Equal opposing American prices occurred in 3,118 and 4,882 games respectively. Fixed weights use pooled shares 8,000/10,233 equal and 2,233/10,233 unequal. Observed weights give each game equal weight.

Use 10,000 independent season draws of 22 Monday–Sunday weeks with replacement, seed 27052025, paired across forecasts, groups and terms. Recompute weights per draw. Drop each week separately with the other season intact. Two inspected seasons, serial dependence, repeated teams, multiple comparisons and only 521 unequal-price games in 2023 limit inference. These are retrospective diagnostics. No new holdout, prospective validation, V5 comparison, actual cash, ROI or Kelly results. No fit, tuning, promotion or authorization change.

## Validation

From root with OPENBLAS_NUM_THREADS=1 and PYTHONPATH=legacy_models/ncaabb_v4, use python -B. Call analyze in scripts.research.ncaabb.spread_brier_change on *verified(Path(package)) from scripts.research.ncaabb.spread_price_mix. Serialize effects and omissions using to_csv(index=False). Two passes byte-identical, both M3w pins matched. Reconciled all five terms to game-level squared errors for both seasons, forecasts and mixes including all draws and omissions within 1e-12. Independent calculation directly centered each forecast at game, group and week levels and matched seasonal components, changes, intervals and omissions. Synthetic constant, perfect and inverted forecasts passed, invalid outcomes rejected. Local NCAABB tests 38 passed and two skipped for external fixtures and pinned model environment. Six path tests passed. Gambling audit integrity OK with zero foreign-key errors.

SHA-256

- Script cf345711f24143d30e0aeed668422ff9a4539aba52835c435df728702c37044c
- Effects 9a2b3e10ae4e5b25fccff1e058d8701a45749a76aa88d1ca175869464364ada5
- Omissions 0ab04893dfb32f9fad4651459ca4282c298bf720fd5b9908bb46caa5e6c2f71a

## Overnight summary

All nine slots have research records. The midnight attempt failed and its recovery counts once. The 05:00 type check was corrected and rerun. No other missing slots identified this night. The gap between the previous December 22 close and this opening remains unverified.

1. A7/A12 partial, A9-S3 blocked. [22:00](2026-12-25-ncaabb-22.md) matched all 1,095 ratings using the reconstructed 2025 prior and 2025 scoring mean. The zero prior and 2026 mean missed all 1,095 at 1e-9, SRS MAE 2.676933 and maximum 6.361258. These are input differences. Rechecked GAMBLING_DAILY_FEATURE_SOURCE_REPRO_20261112.zip via libfile_9f19703d4d988191ab1d661129f15713 against the November 1 manifest including master, schedule and exact prior bytes. [Prior offline replay](2026-12-14-ncaabb-prior-rating-reproduction.md) already passed 365 × 8 with zero error. No new saved files returned since 11:00 UTC. Still need event- and side-matched pre-tip spreads for 763 decisions December 22, 2025–January 10, 2026.
2. M3q complete at 22:00, joint criterion failed. Observed 2023 midpoint improved Brier by .001629 and log loss by .003282 versus V4 but lost by .000735 and .001473 to 50%. Same ordering with fixed weights.
3. A7 diagnostic complete, certification open. [23:00](2026-12-25-ncaabb-23.md) ran 12 synthetic cases and checked 157 UTC cutoffs. Of 6,318 schedule rows, 5,752 unique final games with both conference IDs qualified. UTC shifted 3,088 dates and changed membership on 140 cutoffs versus CSV dates. [01:00](2026-12-26-ncaabb-01.md) verified 56 calendar dates. December 20 alone crossed the week-8 threshold under the alternative anchor. Actual availability still requires original weeks, eligibility, result timestamps, 28-day histories, independent builds and linked forecasts and quotes.
4. M3r–M3x complete. [00:00](2026-12-26-ncaabb-00.md) split Brier. [01:00](2026-12-26-ncaabb-01.md) separated means and covariance. [02:00](2026-12-26-ncaabb-02.md) found a −.000801 midpoint covariance contribution change. [03:00](2026-12-26-ncaabb-03.md) assigned 95.70% of it within weeks. [04:00](2026-12-26-ncaabb-04.md) assigned 81.34% of the observed within-week decline to equal prices. [05:00](2026-12-26-ncaabb-05.md) found no reliable per-game difference between price groups, −.000319 [−.002519, +.001570], 43/44 negative omissions. [06:00](2026-12-26-ncaabb-06-effects.csv) reconciled total Brier increases. Retain both groups and frozen V4, V5 shadow.

Next priority is the A7/A12 event-level chronology and A9-S3 price evidence check. If still blocked, M3y sensitivity will exclude the 226 missing latest rating result dates and repeat the M3x Brier change and within-week-price attribution on 10,007 games. Preserve both mixes and paired week sampling, disclose support changes, require 1e-12 reconciliation, positive lower 95% limits and positive changes for all supported week deletions in both mixes before calling a finding robust. This tests sensitivity only.
