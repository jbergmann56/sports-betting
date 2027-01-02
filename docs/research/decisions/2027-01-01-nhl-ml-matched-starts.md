# Comparing first and later moneylines on the same dates

**The earlier games looked better relative to Bovada in 2024–25 only.** On 11 dates with verified prices in both groups, Anchor beat Bovada by 0.03110 Brier points for the earliest starts and trailed by 0.00347 for later starts. On eight dates from 2023–24 the average comparison reversed. No change to model authority.

## Matched comparison

Followed the [plan recorded before this calculation](2027-01-01-nhl-ml-start-groups.md#next-comparison), SHA-256 ec9deeff168f9d5d8a68ced8714ef2c45240a270f98f18214d1c84c2397ea2fb. For each date, averaged model error minus normalized Bovada error separately for the first scheduled games and all later games. Subtracted the later average from the first, then gave each date equal weight. Negative gaps favor earlier starts. A group can compare favorably to the other group even if both trail the market.

| Season | Model | First Brier vs market | Later Brier vs market | First minus later | Dates favoring first / later |
|---|---|---:|---:|---:|---:|
| 2023–24 | Anchor | +0.00721 | −0.00007 | +0.00728 | 5 / 3 |
| | Prior | +0.00762 | −0.00383 | +0.01145 | 4 / 4 |
| | Update | +0.00940 | +0.00314 | +0.00626 | 5 / 3 |
| 2024–25 | Anchor | −0.03110 | +0.00347 | −0.03458 | 8 / 3 |
| | Prior | −0.03220 | +0.00793 | −0.04013 | 8 / 3 |
| | Update | −0.03498 | +0.01174 | −0.04672 | 8 / 3 |

| Season | Model | First log loss vs market | Later log loss vs market | First minus later | Dates favoring first / later |
|---|---|---:|---:|---:|---:|
| 2023–24 | Anchor | +0.01722 | −0.00076 | +0.01798 | 5 / 3 |
| | Prior | +0.01720 | −0.00803 | +0.02523 | 4 / 4 |
| | Update | +0.02164 | +0.00579 | +0.01585 | 5 / 3 |
| 2024–25 | Anchor | −0.06438 | +0.00641 | −0.07079 | 8 / 3 |
| | Prior | −0.06660 | +0.01539 | −0.08200 | 9 / 2 |
| | Update | −0.07219 | +0.02296 | −0.09515 | 8 / 3 |

## Coverage and exclusions

The 2023–24 comparison covers 24 first and 34 later games on eight dates. The 2024–25 comparison covers 28 first and 47 later games on 11 dates. Each season includes two playoff dates. Of 163 verified moneylines, 133 entered this comparison. The other 30 were on 11 dates where just one group had a verified price. The [daily ledger](../reproduction/nhl-2026-12-04/ml_matched_starts_days.csv) retains those dates with blank contrasts.

- No first-group price on January 4, March 10, May 16, December 14 and December 28, 2024.
- No later-group price on January 17, April 26, June 15, October 4 and October 11, 2024, and June 4, 2025. Some schedules had no later game.

Reconstructed all 202 games on the 30 archive dates before assigning groups. The 39 games without a verified moneyline contribute only to schedule position. Checked the resulting schedule against the prior frozen file. This comparison changes both eligibility and weighting relative to the preceding game-weighted study.

## Sensitivity to individual weeks

The 2023–24 Anchor gap favored first starts on five of eight dates, but its average favored later starts. The May 17 playoff date contributed a +0.09286 Brier gap from just two games. Removing the week of May 13 reversed the seasonal average. Anchor ranged from −0.00494 to +0.01823 Brier and −0.00613 to +0.04158 log loss across the seven weekly omissions.

On May 7 and 8, 2025, two games each day produced Anchor gaps of −0.17565 and −0.09515. Removing their shared week left a −0.01217 Brier gap. All three models continued to favor first starts relative to the market in all seven 2024–25 weekly checks on both metrics. Anchor ranged from −0.04572 to −0.01217 Brier and −0.09377 to −0.02610 log loss.

Each season had seven Monday weeks and seven capture blocks. Both omission schemes dropped the same sets of matched dates, including the October dates after excluding October 4. Their results provide one sensitivity check per partition. The overlapping samples do not support independent replication claims. No significance tests, search, fitting or selection. Matching dates leaves different teams, numbers of games, playoff composition and price coverage. No inference about the causal effect of start time.

## Evidence and validation

Reopened [Cleanup NHL Dataset Modeling, Continue NHL Model Progress and archived NHL Model](2026-12-29-nhl-original-training-sources.md). Used the [verified source editions and release history](2027-01-01-nhl-ml-start-groups.md#source-and-chronology-checks). NHL-ML-DIRECT-V3-2026-10-07 supplies schedule, results and original roles. Only the [selected historical Bovada pairs](../reproduction/nhl-2026-12-04/anchor_market_pairs.csv) supply prices. The pregame capture times are verified. Issuance of the historical forecasts before those quotes remains unverified.

Anchor_probability retains fits through 2023 for 2023–24 development and 2024 for the inspected 2024–25 test. NHL-ANCHOR-PRIOR-v1 and NHL-ANCHOR-UPDATE-v1 are later research recalibrations. Prior uses the preceding season. Update weights it as 100 games and admits results at least seven days old. No new independent holdout, native outcomes, cash P&L, sizing or segment decision.

A separate pass rechecked the prices, capture cutoffs and start groups against the master. Difference-of-squares and log probability ratio calculations reproduced both group averages, both gaps and the date counts for all six season rows and 84 omission rows within 1e−12.

## Reproduction

[Run report and commands](2026-12-29-nhl-prospective-watch.md#january-1-matched-moneyline-dates). SHA-256 uses LF for repository text.

- V3 master 17573bed423f4f428ce4603d868b370572abb1c9777f80c5bf8defa5f160b8a8
- Selected contracts 79b2cf2195be4d63db9059fd9b5711ac36a136b6863b4018a50c34f2ac8cb419
- [Frozen schedule](../reproduction/nhl-2026-12-04/ml_start_groups_schedule.csv) 727bd8b32f8e38233c3afaae25e840be0a63bb94e1253436a30634e40a10b5a1
- [Analysis](../reproduction/nhl-2026-12-04/ml_matched_starts.py) e99b91118f37a9183abb820b1a20ca9fd6b75144db4d565522967c6ac13402f0
- [Fixtures](../reproduction/nhl-2026-12-04/test_ml_matched_starts.py) b15786c37fc3bfa72333b5096ea1ba4dfd6bbfb1da29d3695322cbbe70e68c01
- [Summary](../reproduction/nhl-2026-12-04/ml_matched_starts.csv) 0bed8e55a88dbc0ad011e20479883e22a3aa154738f8e82bcdb6baf56e3e18e6
- [Daily comparisons](../reproduction/nhl-2026-12-04/ml_matched_starts_days.csv) 4d1064475e05149e459c0336446a698c625cb20e0b6d0f03257fec30b2be5d83
- [Omissions](../reproduction/nhl-2026-12-04/ml_matched_starts_cuts.csv) ab35bdd68f27cd662af335d372039cb1889818bbf9361630388b68af66d0ac25

## Next comparison

Quantify playoff influence on the 19 matched dates. Keep the same three forecasts, normalized Bovada benchmark, earliest group, date weights and both scores. Reconcile the full gap to regular-season and playoff contributions by season. Remove all playoff dates together, then omit each remaining Monday week from the regular season once. Report remaining dates, games and gap ranges. Do not choose a preferred subset or introduce a threshold. Keep prospective outcomes sealed.
