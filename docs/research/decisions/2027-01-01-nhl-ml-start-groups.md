# Individual home moneylines by scheduled start

**Only the earliest games in 2024–25 favored the models over Bovada.** All three had lower Brier error and log loss on those 31 games. That result held when removing any single week, but reversed across seasons. All three trailed Bovada at both start times in 2023–24 and on later games in 2024–25. These sparse historical comparisons support keeping current authority unchanged.

## Which games were covered?

The earliest group includes every game sharing the first scheduled instant of its NHL date. The [full schedule](../reproduction/nhl-2026-12-04/ml_start_groups_schedule.csv) contains 202 games on 30 dates. All starts were available. The 39 games without verified Bovada moneylines determined schedule position but received no score. On January 4, March 10, May 16, December 14 and December 28, 2024, the archive had no verified moneyline for the earliest start. Using only priced games would misclassify later games on those dates.

| Season | Group | Verified / scheduled | Dates with prices | Weeks | Playoff games scored | Home wins |
|---|---|---:|---:|---:|---:|---:|
| 2023–24 | First | 28 / 34 | 11 | 8 | 4 | 14 |
| 2023–24 | Later | 45 / 58 | 11 | 9 | 3 | 24 |
| 2024–25 | First | 31 / 36 | 14 | 9 | 3 | 17 |
| 2024–25 | Later | 59 / 74 | 13 | 7 | 2 | 27 |

Only 8 of 14 dates in the first season and 11 of 16 in the second have priced games in both groups. Dates can appear in both rows. Start time, schedule composition and archive coverage cannot be separated by these pooled comparisons.

## Forecast error relative to Bovada

Followed the [recorded comparison](2026-12-31-nhl-gs-later-only.md#next-comparison), SHA-256 ea37d3674b2fb9241a66e980a11e21b9fa1eb4a24d65f060baf878da43285271. Each entry below gives the model's Brier difference and log-loss difference against the proportional no-vig home probability from the same two-sided Bovada quote. Negative favors the model. Games have equal weight.

| Season | Group | Anchor | Prior | Update |
|---|---|---:|---:|---:|
| 2023–24 | First | +0.00904 / +0.02145 | +0.00883 / +0.01971 | +0.00911 / +0.02165 |
| 2023–24 | Later | +0.00883 / +0.01690 | +0.00942 / +0.01862 | +0.00996 / +0.01917 |
| 2024–25 | First | −0.00952 / −0.02056 | −0.00960 / −0.02071 | −0.01020 / −0.02184 |
| 2024–25 | Later | +0.00196 / +0.00366 | +0.00418 / +0.00826 | +0.00465 / +0.00899 |

Mean predicted home win probability minus observed home win rate, in percentage points. Positive indicates overestimation.

| Season | Group | Bovada | Anchor | Prior | Update |
|---|---|---:|---:|---:|---:|
| 2023–24 | First | +5.17 | +3.03 | +0.96 | +3.59 |
| 2023–24 | Later | −1.87 | −0.95 | −3.02 | −0.50 |
| 2024–25 | First | −0.48 | −0.91 | +0.35 | +0.15 |
| 2024–25 | Later | +8.44 | +8.02 | +9.28 | +8.79 |

On later games in 2024–25, home teams won 27 of 59. The market and all three models overestimated that share by at least eight points. Anchor had less mean bias than Bovada but higher Brier error, 0.228000 against 0.226037.

## Stability and interpretation

Omitted each of the 10 and 9 Monday-based weeks within its season, including omissions that leave a group unchanged. Also omitted the 10 and 8 previously defined capture blocks separately to keep related editions together. The latter combine two adjacent weeks in October 2024. These are sensitivity ranges with overlapping samples, without confidence levels. No hypothesis testing, threshold search, model selection or refitting.

- In 2023–24 both metrics favored Bovada for all three models in both groups under every omission.
- In 2024–25 Anchor's first-start Brier difference ranged from −0.01483 to −0.00411 when a week was removed. Its log-loss difference ranged from −0.03131 to −0.00936. All three models beat Bovada there under every week and block omission.
- On later games in 2024–25, removing the week beginning November 11 reversed Anchor's result on both metrics. Its weekly Brier differences ranged from −0.00118 to +0.00588. Prior and Update trailed throughout.

## Source and chronology checks

Consulted [Cleanup NHL Dataset Modeling, Continue NHL Model Progress and archived NHL Model](2026-12-29-nhl-original-training-sources.md). Used the NHL-ML-DIRECT-V3-2026-10-07 master for physical IDs, teams, game types, scheduled instants, historical results and roles. Verified all 163 IDs against the [same selected contracts](../reproduction/nhl-2026-12-04/anchor_market_pairs.csv) from 27 archived responses. Used no replacement sportsbook prices. Original forecast issuance before each quote remains unverified.

[Anchor_probability](2026-12-31-nhl-ml-pair-coverage-results.md) retains the original calibrated forecasts. [NHL-ANCHOR-PRIOR-v1 and NHL-ANCHOR-UPDATE-v1](2026-12-29-nhl-anchor-season-protocol.md) are separate historical recalibrations. The former uses the preceding season. The latter weights it as 100 games and includes current-season results at least seven days old. The original fits end in 2023 for 2023–24 development and 2024 for the already inspected 2024–25 test. Initialization used 2022–23. Checked feature boundaries and update lags. No new holdout evidence, native outcomes, cash P&L, sizing, segment decision or operational change.

Reconciled season scores to prior Brier and log-loss tables. A separate calculation verified both American prices, pregame capture, the earliest instant, both biases and both score differences across all 234 rows within 1e−12 using the difference of squares and log probability ratios. Its initial numeric parser rejected EVEN. Repeating with EVEN at +100 passed. The research scorer already handled EVEN.

## Reproduction files

[Run report and commands](2026-12-29-nhl-prospective-watch.md#january-1-moneyline-start-groups). SHA-256 uses LF for repository text.

- V3 package 508bde322897706e25da16e6ccc4f13c4c863caa06382a3cee9e6be10ac65bd2
- V3 master 17573bed423f4f428ce4603d868b370572abb1c9777f80c5bf8defa5f160b8a8
- Selected contracts 79b2cf2195be4d63db9059fd9b5711ac36a136b6863b4018a50c34f2ac8cb419
- [Calculation](../reproduction/nhl-2026-12-04/ml_start_groups.py) 539b041676be23ce59215d9bcb2b024efdc72dbdcffd870827d71604cdb2bebf
- [Fixtures](../reproduction/nhl-2026-12-04/test_ml_start_groups.py) e9a843be24f79ca0df96ed24ad0ea069b75efd20d2503fbb615aa9c454a202f2
- [Summary](../reproduction/nhl-2026-12-04/ml_start_groups.csv) 64c07cc939aa599957bd0234b9311954f64e97077f4cb76e537855f35a4bcf21
- [Omissions](../reproduction/nhl-2026-12-04/ml_start_groups_cuts.csv) 72bff48718bfbd86869e8cfc0842c3dc5cc398d5901690f6e0ec3ac51cfac927
- [Schedule](../reproduction/nhl-2026-12-04/ml_start_groups_schedule.csv) 727bd8b32f8e38233c3afaae25e840be0a63bb94e1253436a30634e40a10b5a1

## Next comparison

Hold date composition fixed on the 8 and 11 dates with verified prices in both groups. For each model and each date, take mean model minus market Brier error and log loss within each start group. Compare first minus later on the same date, weight dates equally by season, and report how many favor each group. Omit each represented Monday week and capture block in turn. Keep the same schedule, prices, releases and roles. Report excluded dates explicitly. No timing inference, refit, selection or access to prospective outcomes.
