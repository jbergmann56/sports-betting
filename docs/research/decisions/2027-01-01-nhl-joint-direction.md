# When the two Day-0 histories disagree with the market

**The largest source of excess Brier error was the group where both models lowered home-win probabilities.** Across 793 games, those adjustments hurt both forecasts in both seasons. The 1,217 disagreements all went in one direction. The shorter fit moved below the market, and the expanded fit moved above it. Those 1,217 games were exactly the existing moderate home favorite group. Direction therefore cannot provide independent confirmation of that group.

## Contribution to each season

Followed the [previous plan](2027-01-01-nhl-market-adjustment.md#next-comparison), SHA-256 57320c36e09550b54837d2a813e990be9d329e2036c0f752defbb06ed86a0d9c. Compared each archived home-win probability with its normalized historical market probability before rounding. For each group, sum model squared errors minus market squared errors and divide by the number of games in the entire sample. The resulting contributions add to the season Brier gap. Negative favors Day-0. Within-group mean gaps are also in the linked data.

Numbers are millionths of Brier score, rounded independently. The last two columns count how often each model had lower error in that group after omitting each of the 28 Monday-based weeks in turn.

| Season | Short / expanded vs market | Games | Short contribution | Expanded contribution | Short ahead | Expanded ahead |
|---|---|---:|---:|---:|---:|---:|
| 2023–24 | Above / above | 305 | −11.51 | −75.59 | 19 | 28 |
| 2023–24 | Below / above | 614 | +124.06 | −17.11 | 0 | 22 |
| 2023–24 | Below / below | 391 | +277.44 | +422.64 | 0 | 0 |
| 2024–25 | Above / above | 307 | −240.48 | −342.46 | 28 | 28 |
| 2024–25 | Below / above | 603 | +81.22 | −146.60 | 0 | 28 |
| 2024–25 | Below / below | 402 | +299.43 | +559.61 | 0 | 0 |

Neither season had a short forecast above the market with the expanded forecast below it. No exact ties occurred with the market for either model. The tables retain all six empty combinations in each sample as NO_GAMES with blank scores. Both models trailed the market overall. For expanded Day-0, the two favorable groups offset only part of the loss on moderate home underdogs, leaving season gaps of +0.000330 and +0.000071.

## Without the 18 opening prices

Removed the [same games](../reproduction/nhl-2026-12-04/opening_effect_sources.csv) from both models and the market. Denominators are now 1,308 and 1,296. The six empty combinations remain empty. The short fit's small 2023–24 advantage when both models moved above the market reversed after removing one game from that group.

| Season | Short / expanded vs market | Games | Short contribution | Expanded contribution | Short ahead | Expanded ahead |
|---|---|---:|---:|---:|---:|---:|
| 2023–24 | Above / above | 304 | +7.26 | −45.53 | 11 | 23 |
| 2023–24 | Below / above | 613 | +116.54 | −11.63 | 0 | 20 |
| 2023–24 | Below / below | 391 | +277.86 | +423.29 | 0 | 0 |
| 2024–25 | Above / above | 303 | −235.54 | −336.45 | 28 | 28 |
| 2024–25 | Below / above | 595 | +77.56 | −138.30 | 0 | 28 |
| 2024–25 | Below / below | 398 | +264.46 | +506.30 | 0 | 0 |

## Why the disagreements were one-sided

The [original fitted offsets](../reproduction/nhl-2026-12-04/day0_window_groups.csv) are fixed within each season, side and training group. Matched the original prediction segment by game ID, market ML and home side. For each season and group, checked both adjustment signs, agreement with short_offset and expanded_offset within 1e−7 and the original verified_sides counts. All 2,622 games matched. The group file has LF SHA-256 7036a3d467c6d375edb026ee664f8b12de58832db121d4ecb4313bc242b7ae55.

| Archived group | 2023–24 | 2024–25 | Short / expanded |
|---|---:|---:|---|
| Large home underdog | 53 | 39 | Above / above |
| Heavy home favorite | 252 | 268 | Above / above |
| Moderate home favorite | 614 | 603 | Below / above |
| Moderate home underdog | 391 | 402 | Below / below |

This explains the direction pattern. It does not establish that the adjustments caused any outcome. Weekly omissions overlap and describe sensitivity to time clustering. There are no independent replication counts, significance tests, selected tiers or new price rules. The study evaluates archived forecasts with no new fitting. Original authorization, v0.1 and its dependent discovery remain unchanged.

## Sources and checks

Reopened [Cleanup NHL Dataset Modeling, Continue NHL Model Progress and archived NHL Model](2026-12-29-nhl-original-training-sources.md). Replayed the [October Day-0 training windows](2026-12-29-nhl-day0-training-window-results.md), the NHL-ML-DIRECT-V3-2026-10-07 master and historical market selection. The shorter training history begins in 2022–23 and the expanded history in 2020–21. Both use data through 2022–23 for the [2023–24 development validation](2026-12-29-nhl-common-ml-results.md) and through 2023–24 for the [previously inspected 2024–25 test](2026-12-29-nhl-ml-replication-results.md). No later fit, new holdout outcome or model selection entered.

The 2023–24 sample contains 1,310 games over 182 dates after excluding 88 playoff games and two missing moneylines, 2023020691 and 2023021164. The second season contains 1,312 games over 178 dates after excluding 86 playoff games. Normalized both historical prices from the selected SportsbookReview book. The six books are DraftKings, FanDuel, BetMGM, Caesars, bet365 and BetRivers Colorado. Price availability at a specific Bovada cutoff and original model issuance remain unverified. No cash, sizing, significance or multiple-testing claim.

Reconciled all 232 earlier market gaps including week omissions. Independently joined the training-window ledger to the V3 walk-forward file, assigned signs using the original market baselines and checked both within-group differences and contributions with (model − market) × (model + market − 2 × outcome). All 1,392 numerical checks matched within 1e−12, and all 696 empty rows had blank errors. [Commands and run record](2026-12-29-nhl-prospective-watch.md#january-1-direction-of-moneyline-adjustments).

- [Calculation](../reproduction/nhl-2026-12-04/joint_direction.py) 9ea0d4b858987f8bc96efcebbf753319c481fe9975c0b5dc46cad7971c52406c
- [Tests](../reproduction/nhl-2026-12-04/test_joint_direction.py) ccb62df0a344265f51b0bc5cd5fdfd24f3548f3a5f582b1e77255c50301d55c6
- [Season results](../reproduction/nhl-2026-12-04/joint_direction.csv) 5d746e76b8b0d80ca65489ea0f3fde88e6d9c890fd82a4d9f9a24437e1366add
- [Week omissions](../reproduction/nhl-2026-12-04/joint_direction_weeks.csv) 0632efe5e8d9b4d36148b32e29e4599741d9b4dd0008acecff9a26d2902e3503

## Next comparison

For all four existing ML home training groups in each season, compare the two fitted offsets with the observed home-win rate minus average normalized market probability. Show week-omission ranges, verify that the two above-market groups reconcile to their combined Brier contribution, and repeat without opening games. Do not change cutoffs, select groups, tune offsets or score native outcomes.
