# What drove the moneyline Brier differences?

December 31, 2026 · 2:15 a.m. Central · [PR #80](https://github.com/jbergmann56/sports-betting/pull/80)

**In the 36 home +1.5 games from 2024–25, the models tracked game outcomes more closely than the market despite overestimating home wins by more.** The original anchor forecast a 44.95% average home win rate. Bovada implied 43.49% and the home team won 13 of 36 (36.11%). The anchor's larger average error cost it 0.00237 Brier points. Its lower error after centering saved 0.01218, for a net reduction of 0.00981.

The same pattern did not hold the previous season. On 32 home +1.5 games in 2023–24, all three models had higher centered error and higher total Brier scores than Bovada. In the home −1.5 group all three models trailed on total Brier in both seasons. Preserve current authority.

## Average forecasts and observed home wins

The signed line identifies which games entered each fixed group. Each probability and score below concerns the home moneyline. Values are percentages. All rows include playoffs where available.

| Season | Home line | Games | Observed | Bovada | Anchor | Prior | Update |
|---|---|---:|---:|---:|---:|---:|---:|
| 2023-24 | all | 73 | 52.05% | 52.88% | 52.63% | 50.56% | 53.13% |
| 2023-24 | -1.5 | 41 | 68.29% | 60.53% | 58.63% | 56.57% | 59.07% |
| 2023-24 | +1.5 | 32 | 31.25% | 43.10% | 44.95% | 42.87% | 45.51% |
| 2024-25 | all | 90 | 48.89% | 54.26% | 53.83% | 55.09% | 54.70% |
| 2024-25 | -1.5 | 54 | 57.41% | 61.43% | 59.75% | 60.99% | 60.56% |
| 2024-25 | +1.5 | 36 | 36.11% | 43.49% | 44.95% | 46.24% | 45.91% |

In the 2024–25 home −1.5 sample, the three models were closer to the observed rate than Bovada on average. Each still had higher error after centering. A closer group mean by itself is insufficient evidence of better game forecasts.

## Contributions to the score difference

For a forecast p and a home win indicator y, binary Brier is the mean squared difference between p and y. Subtract the market score on the same games. Positive values favor the market. The mean term is the difference between squared average forecast errors. The centered term equals the forecast variance difference plus the covariance contribution, which is −2 times the difference in forecast-outcome covariance. All moments divide by the number of games. Adding the mean and centered terms gives the total gap. Rounding can affect the final digit.

| Season | Line | Model | Mean term | Variance | Covariance contribution | Centered | Total | Lower after removal |
|---|---|---|---:|---:|---:|---:|---:|---:|
| 2023-24 | all | anchor | -0.000036 | +0.001273 | +0.007668 | +0.008942 | +0.008906 | 0 / 10 |
| 2023-24 | -1.5 | anchor | +0.003310 | +0.003542 | +0.001572 | +0.005113 | +0.008423 | 0 / 8 |
| 2023-24 | +1.5 | anchor | +0.004739 | +0.004925 | -0.000139 | +0.004786 | +0.009525 | 0 / 8 |
| 2023-24 | all | prior | +0.000153 | +0.001333 | +0.007706 | +0.009040 | +0.009193 | 0 / 10 |
| 2023-24 | -1.5 | prior | +0.007711 | +0.003816 | +0.001610 | +0.005426 | +0.013137 | 0 / 8 |
| 2023-24 | +1.5 | prior | -0.000529 | +0.004676 | -0.000008 | +0.004668 | +0.004140 | 2 / 8 |
| 2023-24 | all | update | +0.000046 | +0.000984 | +0.008606 | +0.009590 | +0.009636 | 0 / 10 |
| 2023-24 | -1.5 | update | +0.002478 | +0.003201 | +0.002694 | +0.005895 | +0.008372 | 0 / 8 |
| 2023-24 | +1.5 | update | +0.006308 | +0.004886 | +0.000060 | +0.004946 | +0.011254 | 0 / 8 |
| 2024-25 | all | anchor | -0.000435 | +0.000027 | -0.001586 | -0.001558 | -0.001993 | 8 / 8 |
| 2024-25 | -1.5 | anchor | -0.001070 | +0.001810 | +0.002476 | +0.004286 | +0.003216 | 1 / 8 |
| 2024-25 | +1.5 | anchor | +0.002373 | +0.003525 | -0.015706 | -0.012181 | -0.009808 | 7 / 7 |
| 2024-25 | all | prior | +0.000971 | -0.000082 | -0.001451 | -0.001534 | -0.000563 | 4 / 8 |
| 2024-25 | -1.5 | prior | -0.000333 | +0.001655 | +0.002679 | +0.004335 | +0.004001 | 1 / 8 |
| 2024-25 | +1.5 | prior | +0.004822 | +0.003574 | -0.015805 | -0.012232 | -0.007409 | 6 / 7 |
| 2024-25 | all | update | +0.000496 | +0.000054 | -0.001014 | -0.000960 | -0.000465 | 5 / 8 |
| 2024-25 | -1.5 | update | -0.000626 | +0.001765 | +0.004129 | +0.005894 | +0.005268 | 0 / 8 |
| 2024-25 | +1.5 | update | +0.004149 | +0.003918 | -0.017131 | -0.013213 | -0.009064 | 7 / 7 |

For Anchor in the later home +1.5 games, forecast-outcome covariance was +0.00694 versus −0.00091 for Bovada. The resulting −0.01571 contribution more than offset the +0.00352 cost of greater forecast variance. The covariance comparison includes differences across dates as well as differences among games on the same date. It cannot yet establish within-date performance.

## Sensitivity and limitations

Removed each linked calendar group from all three samples together. Weeks connected by game, response or capture day stay together. The last column counts removals with lower model Brier among removals changing that sample. The [complete omission table](../reproduction/nhl-2026-12-04/ml_brier_parts_blocks.csv) also retains unchanged subsets. No subset became empty.

- On the later home +1.5 sample, the centered term favored each model in all seven effective exclusions. Anchor and Update retained lower total Brier in seven of seven. Prior retained it in six. Removing seven games in the group beginning December 23, 2024 left 29 games and a Prior gap of +0.000315.
- On all 90 later games, the anchor gap was −0.00199, with a range of −0.00512 to approximately −0.00001. Only four of eight omissions favored Prior and five favored Update. On all 73 earlier games, none of the ten omissions favored any model.
- These are linked and overlapping historical samples. [The line audit](2026-12-31-nhl-ml-line-orientation-results.md) found nearly disjoint prices between groups. Neither season is an untouched holdout. This diagnostic has no significance tests, multiplicity-driven selection, causal conclusion, segment change, staking or P&L claim. The mean term measures average calibration only.

## Chronology and reproducibility

Applied the [prespecified calculation](2026-12-31-nhl-ml-line-orientation-results.md#next-calibration-check), SHA-256 fa29f1f5574a5ab4ca7a5de22aeb6f96e31a8255e359a2ff3fc5e87af1fbd88f. Reopened [Cleanup NHL Dataset Modeling](https://chatgpt.com/c/6ac3c3ed-89fc-83ea-9ed1-6499f435de94), [Continue NHL Model Progress](https://chatgpt.com/c/6ac676b4-1c2c-83e9-a231-0e371361862f) and [archived NHL Model](https://chatgpt.com/c/6ada20ea-b618-83ea-8368-8467abee1f54). Used the [original training audit](2026-12-29-nhl-original-training-sources.md) and recovered NHL-ML-DIRECT-V3-2026-10-07 game master for physical identities, historical results and cohort roles. Kept six-book repairs, wagers, V14 aggregate claims and later model rebuilds separate.

The 2023–24 development cohort spans November 28, 2023 to June 15, 2024. The inspected holdout_2025 spans October 4, 2024 to June 4, 2025. Original Anchor_probability used base fits and calibration through the seasons ending 2023 and 2024 respectively. [NHL-ANCHOR-PRIOR-v1 and NHL-ANCHOR-UPDATE-v1](2026-12-29-nhl-anchor-season-protocol.md) were historical intercept recalibrations. Prior used the preceding full season. Update weighted that season as 100 games and added current outcomes at least seven days old. Replayed five annual fits and 18 original checks within 5.10e−11. No refitting or prospective outcomes.

Of 174 games with 326 verified contracts, the same 163 had eligible moneylines. Confirmed 95 home −1.5 and 68 home +1.5 events. Normalized both original Bovada prices from one pregame response by their implied probability sum. Capture preceded both cutoffs. Original model issuance remains unverified. No price substitutions. Matched original season means and Brier scores, every prior sample count and all weighted identities. A second calculation from decimal odds, raw signed lines and population covariances verified all 18 summaries and 162 removal rows within 1e−12.

[Commands and watch evidence](2026-12-29-nhl-prospective-watch.md#december-31-moneyline-brier-components). [Original verifier](../reproduction/nhl-2026-12-04/kelly_contract_check.py) pins the master CSV and original model package. Repository SHA-256 values use LF.

- [Season forecasts](../reproduction/nhl-2026-12-04/anchor_season_games.csv) d282cfe1b955ec1eb2ba4368785b56dbba49f2cb9106e9d53ee4abe9ed37136d
- [Archived contract rows](../reproduction/nhl-2026-12-04/anchor_market_pairs.csv) 79b2cf2195be4d63db9059fd9b5711ac36a136b6863b4018a50c34f2ac8cb419
- [Original scores](../reproduction/nhl-2026-12-04/anchor_market_summary.csv) 0171c6d02940e52b9850235f5dbe2137d0a0e2851df7237b4985feb16f270f78
- [Calculation](../reproduction/nhl-2026-12-04/ml_brier_parts.py) 26fb4a540cbd49a07f5d4f42eafccdcb8583a04e98a58c529b2b2c982a12a01a
- [Summary](../reproduction/nhl-2026-12-04/ml_brier_parts.csv) 8fa232299b2ffe041b50b1de50a96f47f49970486be937c070c58a8a2e38c7d2
- [Calendar omissions](../reproduction/nhl-2026-12-04/ml_brier_parts_blocks.csv) ad9bb3654203b932d70a650d77cea20557641709741d7a78335644f474c4fa70

## Next date comparison

Keep these same games, signs, seasons and estimates. Separate the centered Brier gap, variance and covariance contributions into within-date and between-date components using official game dates and game weights. Report dates, singleton dates and games on multi-game dates. Verify reconstruction against all 18 summaries and 162 omissions. Count singleton contributions as zero within-date and retain them in the denominator. No hypothesis testing, selection, new segments, price substitution or promotion.
