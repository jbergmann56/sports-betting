# Home-win calibration on two matched December slates

December 21 at 21:13 UTC, PR #80 base 8ba0ca5. Did the four frozen moneyline forecasts systematically over- or underpredict the number of home wins on the previously matched December 19 and 20 slates? Calculate 100 times the mean of home-win probability minus the observed home-win indicator, once per physical game. Negative values mean fewer predicted home wins than occurred. The previously reported Brier scores measure a different property.

| Forecast | Dec 19 error (pp) | Dec 20 error (pp) | Pooled error (pp) |
|---|---:|---:|---:|
| Day-0 ML V1 (2026-10-25) | -2.13 | -6.56 | -4.22 |
| Week 8 Legacy SegmentChampion (research) | -2.95 | -7.42 | -5.05 |
| PuckCast | -2.93 | -6.03 | -4.39 |
| MomentumNHL | -1.76 | -7.34 | -4.38 |
| Neutral 0.50 | -5.56 | -12.50 | -8.82 |

Home teams won five of nine and five of eight respectively. The native forecasts implied 9.28 (Day-0) and 9.14 (Week 8) home wins across the 17 games. All four forecasters underpredicted on both dates. The date columns are also the leave-one-date-out estimates. Two adjacent dates do not establish persistent bias or support a week-clustered interval. This is retrospective descriptive calibration with no fitted correction, threshold search or multiple-comparison test. The December 19 native completion time lacks independent verification. Ottawa at Chicago was absent from the December 20 native export. Capture times vary by publisher. The native authority stays frozen.

## Reproduction

At 8ba0ca5 run both Python blocks in the [paired replay](2026-12-21-nhl-two-date-native-external-ml.md) and its linked December 20 prerequisite, in prerequisite order. They verify identities, results and source hashes. Native input Git refs d559a59 and 66d9f2d; publishers and finals 608c2e8. To obtain the table, for each name in dec19 and each (forecasts, results) in [(p19, final19), (pred, final)], sum forecasts[g][name] over g in forecasts; subtract the count of home final scores strictly exceeding away final scores on those IDs. Divide by the date denominator and multiply by 100. Pool the two numerators over 17. Both underlying replay blocks and the calibration computation were executed. All 32 tests passed with python -m unittest discover -s scripts/research -p "test_nhl*.py" -q.

The [official scoreboard](https://api-web.nhle.com/v1/score/2026-12-21?refresh=2113) retrieved at 21:13:18 UTC shows Washington at Toronto live and the other four games future. Its private raw capture Gambling/outputs/NHL_DEC21_STATUS_2113/score.json has SHA-256 e82f82c6e171fb7b8ca00b60a89681de5e38e1c94cb8f87f714e573cc433d73f. Five Day-0 OU V1/V15 V6 pairs remain preserved, four before still-future starts. One actual start verified, zero finals. No December 21 results enter this audit. Next confirm Washington–Toronto's final before grading its moneyline forecasts. Preserve the registered fixed-window totals analysis.
