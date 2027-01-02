# Paired external and native moneyline forecasts over three dates

Base 6ecc2d2bd0a7451d3fa6ed3d1ba82d660b39aa36. Extend the [17-game paired analysis](2026-12-21-nhl-two-date-native-external-ml.md) with the [five December 21 finals](2026-12-22-nhl-full-slate-paired-loss.md). December 19–21 contribute 9, 8 and 5 physical games. Ottawa–Chicago on Dec 20 remains excluded for missing paired native evidence. All 22 games have matching forecasts for all four methods. Use one binary outcome per game. Home and away scoring produce identical errors when both the event and probability are complemented.

| Forecast | Mean Brier | Mean log loss | Difference in Brier vs Day-0 when omitting each date, min to max |
|---|---:|---:|---:|
| Day-0 ML V1 | .248454 | .689289 | 0 |
| Week 8 Structural | .258662 | .713030 | +.004376 to +.016496 |
| PuckCast | .246131 | .684670 | −.005636 to −.000220 |
| MomentumNHL | .237680 | .667550 | −.020084 to −.003641 |
| Neutral 50% | .250000 | .693147 | −.020751 to +.028433 |

MomentumNHL and PuckCast each retained lower average Brier than Day-0 under every single-date omission. Exact publisher versions and equivalent capture horizons remain unverified; only three adjacent calendar dates contribute. There is no independent week-level uncertainty estimate, multiple-testing selection or promotion. The two publishers are external baselines. The native releases, original receipt cutoffs and source hashes are pinned in the two linked analyses.

Replay the two Python blocks in the December 20 native/external and two-date reports sequentially. Append Brier and log_loss from ML rows in the full-slate paired-loss CSV, grouped by forecast. Use .25 and ln(2) for the neutral forecast. Require five additional observations per method, average by physical game and recalculate paired differences after dropping each complete date.

For the current slate, separately fetched the [MomentumNHL page](https://www.renenunez.dev/nhl/games) at 06:18:43.026418 UTC on Dec 26 and the [official scoreboard](https://api-web.nhle.com/v1/score/2026-12-26?check=20261226T061842Z) at 06:18:43.279411 UTC. The publisher still displayed Dec 25 with zero games; the NHL feed listed eleven Dec 26 games. No Dec 26 MomentumNHL probabilities admitted. The [pregame PuckCast cohort](2026-12-26-nhl-puckcast-pregame-enrollment.md) remains available. Raw files and per-response receipts are retained in Gambling/outputs/NHL_MOMENTUM_20261226T061842Z. SHA-256 values are 3e5c8fccb87e693b208b593867a833b036b65e316c2bfc83234af64c528366b7 and 38eae53728fdc2c4d167e9e3a5055aa503be8ba4e8213d4ae533413892d71467 respectively. Recheck the publisher when its slate advances. All 34 scoped NHL research tests passed.
