# Why the 2024–25 moneyline comparison reversed

December 31, 2026 · 1:15 a.m. Central · [PR #80](https://github.com/jbergmann56/sports-betting/pull/80)

**The 36 games without a verified home −1.5 match accounted for the entire 2024–25 moneyline advantage.** All three models had lower average home-win log loss than Bovada on those 36 games. All three trailed on the 54 games with a match. The same split showed no advantage in 2023–24, when Bovada had lower error across both subsets.

A game in the remaining group still has both moneyline prices. The missing item is the exact home −1.5 pair under the archive rules. Other puck lines may exist. The groups also differ in outcomes. In 2024–25 the home team won 31 of 54 paired games (57.4%) and 13 of 36 remaining games (36.1%). In 2023–24 it won 28 of 41 (68.3%) and 10 of 32 (31.3%). These are selected historical samples. No causal effect of quote availability, betting segment or pricing edge is established.

## Reconciled results

Natural-log loss per game, lower is better. Each difference is model minus Bovada. A negative difference favors the model. The rows labeled All combine the next two rows and are not additional games.

| Season | Sample | Games | Anchor | Prior | Update | Bovada | Anchor gap | Prior gap | Update gap |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 2023-24 | all | 73 | 0.660793 | 0.661190 | 0.662274 | 0.642152 | +0.018641 | +0.019039 | +0.020122 |
| 2023-24 | paired | 41 | 0.657892 | 0.667205 | 0.657808 | 0.638797 | +0.019095 | +0.028408 | +0.019011 |
| 2023-24 | remaining | 32 | 0.664510 | 0.653484 | 0.667996 | 0.646450 | +0.018060 | +0.007035 | +0.021547 |
| 2024-25 | all | 90 | 0.663860 | 0.666826 | 0.666918 | 0.668542 | -0.004683 | -0.001717 | -0.001625 |
| 2024-25 | paired | 54 | 0.671734 | 0.673313 | 0.675850 | 0.665779 | +0.005955 | +0.007534 | +0.010071 |
| 2024-25 | remaining | 36 | 0.652048 | 0.657095 | 0.653519 | 0.672687 | -0.020639 | -0.015592 | -0.019168 |

For the 2024–25 anchor, the 54 paired games contributed +0.003573 to the 90-game mean difference. The 36 remaining games contributed −0.008256. Their sum was −0.004683. All weighted scores and differences reconstructed within 1e−12, using full precision before rounding.

## Removing one linked calendar group at a time

All three samples use the same date group removal in each comparison. The ranges below cover every omission, including omissions leaving a subset unchanged. Counts in parentheses show how often each model had lower error than Bovada. The earlier season has ten omissions and the later season eight.

| Season | Sample | Groups present | Unchanged | Anchor gap range | Prior gap range | Update gap range |
|---|---|---:|---:|---|---|---|
| 2023-24 | all | 10 | 0 | +0.011126 to +0.027226 (0) | +0.013264 to +0.026216 (0) | +0.010694 to +0.029024 (0) |
| 2023-24 | paired | 8 | 2 | +0.006080 to +0.037212 (0) | +0.010470 to +0.044930 (0) | +0.006213 to +0.037490 (0) |
| 2023-24 | remaining | 8 | 2 | +0.002385 to +0.029776 (0) | -0.007235 to +0.017831 (2) | +0.004085 to +0.035295 (0) |
| 2024-25 | all | 8 | 0 | -0.010871 to -0.000437 (8) | -0.006898 to +0.004085 (5) | -0.006869 to +0.003272 (6) |
| 2024-25 | paired | 8 | 0 | -0.002687 to +0.012463 (1) | -0.002145 to +0.012528 (1) | +0.002162 to +0.015634 (0) |
| 2024-25 | remaining | 7 | 1 | -0.033565 to -0.004391 (8) | -0.028203 to -0.000077 (8) | -0.032801 to -0.002501 (8) |

The 2024–25 remaining subset had seven represented groups. All three models retained lower loss after each of the seven effective removals. Prior's smallest advantage was only 0.000077. Across all 90 games, the anchor stayed ahead in eight of eight omissions, Prior in five and Update in six. Across the 54 paired games, only one omission favored Anchor and Prior and none favored Update. No subset was empty. The overlapping omissions are sensitivity checks. The [original full-market tests](2026-12-29-nhl-anchor-market-results.md) found no reliable advantage. The current descriptive split adds no independent holdout, significance test, selection or promotion.

## Population and chronology

Applied the [prespecified coverage check](2026-12-31-nhl-margin-parts-results.md#next-moneyline-coverage-comparison) at SHA-256 8023d952ee0a8c40d2831bfda3bdd239e9cf56e36ca11c4b9e01107f96da9fca. Of 174 games with 326 verified contracts, 163 had an eligible moneyline and 11 did not. Use one home win outcome per physical game. Reproduce [full market scores](../reproduction/nhl-2026-12-04/anchor_market_summary.csv) and [paired winner scores](../reproduction/nhl-2026-12-04/margin_parts.csv) before scoring the remainder. The 95 paired games require the same Bovada event and response for the home moneyline and home −1.5. Group weeks linked by date of capture, physical game or response. No group is split across an omission.

| Cohort | Game dates | Games incl. playoffs | Dates | Responses | Anchor fit through season ending |
|---|---|---:|---:|---:|---:|
| 2023–24 development | Nov 28, 2023 – Jun 15, 2024 | 73 incl. 7 playoffs | 14 | 13 | 2023 |
| 2024–25 holdout_2025 | Oct 4, 2024 – Jun 4, 2025 | 90 incl. 5 playoffs | 16 | 14 | 2024 |

Reopened [Cleanup NHL Dataset Modeling](https://chatgpt.com/c/6ac3c3ed-89fc-83ea-9ed1-6499f435de94), [Continue NHL Model Progress](https://chatgpt.com/c/6ac676b4-1c2c-83e9-a231-0e371361862f) and [archived NHL Model](https://chatgpt.com/c/6ada20ea-b618-83ea-8368-8467abee1f54). Followed the [original training source audit](2026-12-29-nhl-original-training-sources.md). Used the NHL-ML-DIRECT-V3-2026-10-07 master for identities, historical scores and roles. Excluded six-book repairs, wager records and aggregate V14 from the price comparison. [Original source verification](../reproduction/nhl-2026-12-04/kelly_contract_check.py) pins the V3 master CSV 17573bed423f4f428ce4603d868b370572abb1c9777f80c5bf8defa5f160b8a8 and original segment package cf369649bcd18e23375f5903d1bcb89d38db06e0208b00d4a5539d344913ab96. Five annual fits and 18 checks matched within 5.10e−11.

Anchor_probability used the original base fits and calibration. [NHL-ANCHOR-PRIOR-v1 and NHL-ANCHOR-UPDATE-v1](2026-12-29-nhl-anchor-season-protocol.md) are subsequent research recalibrations. Prior uses the preceding season. Update weights that season as 100 games and adds current results at least seven days old. Both seasons have been inspected. No verified original pre-quote model issuance. The normalized benchmark uses both prices at the same capture, before the pregame cutoff and bookmaker start. No synthetic prices or outcome substitutions. No sealed prospective results, cash performance, sizing or model changes.

## Verification and files

An independent calculation rejoined by game, event, timestamp and response hash. It converted American quotes to decimal and evaluated binary log loss from log odds. All 18 summary and 162 omission rows matched within 1e−12. [Run commands and checks](2026-12-29-nhl-prospective-watch.md#december-31-moneyline-coverage). SHA-256 uses LF line endings.

- [Season forecasts](../reproduction/nhl-2026-12-04/anchor_season_games.csv) d282cfe1b955ec1eb2ba4368785b56dbba49f2cb9106e9d53ee4abe9ed37136d
- [Contracts](../reproduction/nhl-2026-12-04/anchor_market_pairs.csv) 79b2cf2195be4d63db9059fd9b5711ac36a136b6863b4018a50c34f2ac8cb419
- [Original market summary](../reproduction/nhl-2026-12-04/anchor_market_summary.csv) 0171c6d02940e52b9850235f5dbe2137d0a0e2851df7237b4985feb16f270f78
- [Paired winner losses](../reproduction/nhl-2026-12-04/margin_parts.csv) 403388abe55c6430b94b5f6b255c1a2c977def3b02de7d749eff3bc029eeb1ea
- [Calculation](../reproduction/nhl-2026-12-04/ml_pair_coverage.py) 9c1ec01ac7a55de93b4a4561fb7c394310266524979bf9a3e881e1ec88fa7ecf
- [Coverage summary](../reproduction/nhl-2026-12-04/ml_pair_coverage.csv) 48baadc5139c71722057ca2a5f713982c0c4c712ba25935c4eb290fc3b67994e
- [Linked group checks](../reproduction/nhl-2026-12-04/ml_pair_coverage_blocks.csv) 5a47e2ae2995dc7298841ea64cf466ca4b7ca059753459b6432fde498a292fdd

## Next coverage audit

For these exact 163 moneyline events, check the original [selected edition](../reproduction/nhl-2026-12-04/edition_market_pairs.csv) and response IDs. Account for paired home −1.5, opposite signed line, other line, failed eligibility and absent evidence separately. Cross-tabulate by season and home favorite, even or underdog using the two normalized ML prices. Report common probability support across paired and remaining games. Keep other editions separate. Do not substitute a line, assume market absence, infer a cause, fit a model or create a segment.
