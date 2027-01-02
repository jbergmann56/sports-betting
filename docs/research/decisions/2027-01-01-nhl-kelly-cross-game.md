# Adjusted Kelly research on errors across NHL games

**The direction of the relationship reversed between seasons for both Anchor and Bovada.** The average product of two games' forecast errors was positive in 2023–24 and negative in 2024–25. The reversal survived removing each group of dates sharing a response and recalculating the mean error. These observations provide no stable dependence estimate for portfolio sizing. Keep Adjusted Kelly blocked.

## What was measured

Followed the [previously recorded plan](2027-01-01-nhl-ml-shared-responses.md#next-comparison), SHA-256 a7f57eb37044b2c504835812e947e89c7464eaca5532d388d11d4d28ee912676. For each game the error is the home-win indicator minus its probability. Two errors with the same sign give a positive product. Opposite signs give a negative product. Magnitudes depend on the forecasts. The product is neither a correlation coefficient nor a score where lower is better.

Counted each unordered pair of distinct games once within its NHL date and archived Bovada response. Averaged all eligible products on that date, then weighted dates equally. For linked weighting, first averaged dates sharing a response within their group, then gave each group equal weight. Games from different dates never formed a pair. The centered calculation subtracts the seasonal mean error across eligible games, counting each game once, before multiplying errors. The same outcomes supply the mean. Centering is descriptive and may itself introduce negative association in small samples.

| Season | Matched games | Eligible games | Unpaired | Pairs | Dates | Linked groups |
|---|---:|---:|---:|---:|---:|---:|
| 2023–24 | 58 | 58 | 0 | 244 | 8 | 8 |
| 2024–25 | 75 | 74 | 1 | 295 | 11 | 9 |

Colorado at Utah on December 27, 2024 had its own response. It contributes to coverage only. On December 2, 2023, two separate responses with two and four games provided seven eligible pairs. No cross-response pairing or price substitution. All four playoff dates had just one pair each. Some regular-season dates had as many as 91. The 539 pairs overlap heavily and cannot be counted as independent observations.

## Results

| Season | Source | Mean game error | Raw by date | Raw by group | Centered by date | Centered by group |
|---|---|---:|---:|---:|---:|---:|
| 2023–24 | Anchor | +0.04899 | +0.06159 | +0.06159 | +0.06862 | +0.06862 |
| | Bovada | +0.04621 | +0.07169 | +0.07169 | +0.07912 | +0.07912 |
| 2024–25 | Anchor | −0.05788 | −0.07275 | −0.05451 | −0.07495 | −0.05600 |
| | Bovada | −0.06325 | −0.07493 | −0.05605 | −0.07655 | −0.05732 |

Anchor and the market share the same outcomes and much of their probability information. Agreement on the reversal is not independent validation. Outcome variation, price coverage, common forecast error and game dependence can all affect the products.

## Uncertainty

Omitted one linked group at a time, eight times in 2023–24 and nine in 2024–25. Recomputed each source's centering mean on eligible games remaining after each omission. These ranges describe sensitivity without confidence levels. There was no threshold search, fitting, significance testing or subset selection.

| Season | Source | Raw group range | Centered group range |
|---|---|---:|---:|
| 2023–24 | Anchor | +0.03759 to +0.07519 | +0.04024 to +0.08832 |
| | Bovada | +0.04996 to +0.08657 | +0.05384 to +0.10105 |
| 2024–25 | Anchor | −0.06086 to −0.02819 | −0.06221 to −0.02972 |
| | Bovada | −0.06460 to −0.02781 | −0.06395 to −0.03004 |

The closest raw Anchor result to zero came from omitting May 17 in 2023–24 and May 7–8 together in 2024–25. The two May 2025 dates shared one response. Removing a single group leaves the direction unchanged within each season. The difference across seasons is the main limitation.

## Sources and verification

Reopened [Cleanup NHL Dataset Modeling, Continue NHL Model Progress and archived NHL Model](2026-12-29-nhl-original-training-sources.md). Replayed the [historical capture audit](2027-01-01-nhl-ml-capture-timing.md) and rebuilt [linked response groups](2027-01-01-nhl-ml-shared-responses.md). The NHL-ML-DIRECT-V3-2026-10-07 master supplied schedules, physical IDs, results and roles. The original Anchor_probability fits end in 2023 for 2023–24 development and 2024 for the previously inspected 2024–25 test. Both include playoffs. No later recalibration entered this comparison. The benchmark uses proportional normalization of both archived Bovada prices. Forecast issuance before the quotes remains unverified.

From 202 scheduled games, 39 lacked verified moneylines and 30 were on dates with verified prices for only one start group. The remaining 133 are the preregistered sample. The original four quotes after the first start on December 2 remain eligible under their own game cutoffs. A second calculation used the squared sum of errors minus the sum of squares within each response and date. It rechecked prices and deadlines, then reproduced 152 season and omission estimates and 76 daily estimates within 1e−12.

No native outcomes, cash performance, staking decisions or changes to probability authority. [Joint uncertainty and the approved optimizer inputs](2026-12-30-nhl-kelly-inputs-results.md) remain unverified. This does not justify assuming independence or setting a portfolio correlation.

## Artifacts

[Run report and commands](2026-12-29-nhl-prospective-watch.md#january-1-cross-game-moneyline-errors). SHA-256 uses LF for repository text.

- [Selected contracts](../reproduction/nhl-2026-12-04/anchor_market_pairs.csv) 79b2cf2195be4d63db9059fd9b5711ac36a136b6863b4018a50c34f2ac8cb419
- [Linked groups](../reproduction/nhl-2026-12-04/ml_shared_responses_groups.csv) 773b7b5da1b5a616e8209fadddfa74b30459244b2f64687aa09417caa78a74ef
- [Calculation](../reproduction/nhl-2026-12-04/kelly_cross_game.py) 52e9a7f3c6025512ee5d1b5bcaf67edd0d4d11b5218eacb648df61474fa304c5
- [Fixtures](../reproduction/nhl-2026-12-04/test_kelly_cross_game.py) 51b444bdb51f6424996d2cb28f6790052b1a34cb801dd185e84fae98effd913d
- [Season results](../reproduction/nhl-2026-12-04/kelly_cross_game.csv) f7db023744810b1d318af648ae1867c9a654472fbc7daa6fb55ef7017547c787
- [Daily products](../reproduction/nhl-2026-12-04/kelly_cross_game_days.csv) 554007a8226d346a17ddcd3e089437692c5732b6859411f2ffc7c02cacc9e467
- [Group omissions](../reproduction/nhl-2026-12-04/kelly_cross_game_cuts.csv) 1afcb6c2ebeb9d506684fea69da49adecf8dde120f0e268cb7d1241f4bdc88ed

## Next comparison

Check the influence of the number of pairs per date. Use the same 539 pairs and both forecast sources. Compare equal-date and equal-pair means by season, with and without the four playoff dates. Recompute the mean game error for each centered version. Reconcile each raw change using daily contributions, report the share of pairs on the two busiest dates per season, and omit one linked group at a time. Pair weights describe a different average and do not confer independence. No model fitting, sizing, selection or prospective results.
