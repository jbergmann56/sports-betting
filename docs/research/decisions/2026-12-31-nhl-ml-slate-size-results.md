# How slate size and missing moneylines affected the calibration comparison

December 31, 2026 · 4:45 a.m. Central · [PR #80](https://github.com/jbergmann56/sports-betting/pull/80)

**Changing the weights reduced Anchor’s average overestimate on verified games in both seasons. The size of the reduction depended on which dates had incomplete coverage.** In 2023–24 the count of unverified games accounted for 3.40 of the 5.71 percentage points separating game and date weighting. In 2024–25 it accounted for 0.85 of 2.12 points. The later result changed sign when either of two early weeks was excluded.

| Verified games | Games on those dates | Verified | Dates | Bias per date | Bias per game | Slate contribution | Missing count contribution | Net change |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 2023–24 | 92 | 73 | 14 | +6.29 | +0.58 | −2.31 | −3.40 | −5.71 |
| 2024–25 | 110 | 90 | 16 | +7.07 | +4.94 | −1.28 | −0.85 | −2.12 |

Values are percentage points, rounded independently. Each term describes a change in the weight given to a date. The calculations use only the verified games’ errors on that date. They cannot identify what prices were available on the missing games or explain why the archive has gaps.

## What changed the scores

- On the four 13-game dates in 2023–24, 41 of 52 games had verified moneylines. Those dates accounted for 11 of the 19 missing games. In 2024–25 a single 15-game date accounted for 10 of 20 missing games. [Exact size counts](../reproduction/nhl-2026-12-04/ml_slate_size_counts.csv) cover every slate size from one through 16. Empty cells have zero dates and blank scores.
- Switching from equal date weights to equal game weights narrowed Anchor’s Brier advantage over the prior-season rate by 0.01005 in the earlier verified sample. The missing count contributed +0.00850. In the later sample, the advantage widened by 0.01247. Slate size contributed −0.01484 and the missing count offset +0.00237. Log loss showed the same direction in both seasons.
- Across all games, switching weights changed bias by just +0.014 and +0.359 percentage points. Both full-season estimates remained below the observed rate. Both verified samples remained above it. The reweighting alone cannot account for this difference between samples.

## Calculation and uncertainty

Followed the [locked slate size calculation](2026-12-31-nhl-ml-rate-coverage-results.md#next-slate-size-check), SHA-256 08822688edeffe1ce37fd81dbbae8cd2ce224e8aeb942d18ec9c68e6179b4c5b. For every official date in a sample, let S be the total number of games, M the number outside that sample and N = S − M the number contributing. Let X be the daily mean signed error or loss difference. Using population covariances across dates gives

`game mean − date mean = Cov(X,N) / mean(N) = Cov(X,S) / mean(N) − Cov(X,M) / mean(N)`

Only the verified sample can have partial dates. Covered dates include all games on dates with at least one verified moneyline. Other dates have no verified moneyline. Both groups include every game on their respective dates. Missing counts refer to omissions within an included slate. All single-game dates are retained.

Omitted each Monday week synchronously. Among removals changing the verified sample, the bias change ranged from −9.42 to −1.97 points in 2023–24 and −5.37 to +0.60 points in 2024–25. Omitting September 30 or October 7, 2024 as a week start reversed the later change. Only ten and nine weeks contribute. [All 900 omission rows](../reproduction/nhl-2026-12-04/ml_slate_size_weeks.csv) include unchanged samples. Ranges measure sensitivity without a confidence level. The samples overlap and both seasons have been inspected. No hypothesis testing, bin selection, pricing substitution, new segment, authorization, sizing or cash inference.

## Complete decomposition

Bias is home win probability minus observed home win frequency, in probability units below. Brier and natural log loss gaps subtract the verified prior-season rate benchmark from Anchor. Negative gaps favor Anchor. Negative changes reduce the reported quantity when counting games equally. The final column gives the range of changes among effective omissions.

| Season | Sample | Measure | Date | Game | Slate | Missing | Change | Change range |
|---|---|---|---:|---:|---:|---:|---:|---:|
| 2023-24 | Full | Bias | -0.01260 | -0.01246 | +0.00014 | 0.00000 | +0.00014 | -0.00569 to +0.00417 |
| 2023-24 | Full | Brier gap | -0.00914 | -0.01214 | -0.00300 | 0.00000 | -0.00300 | -0.00382 to -0.00174 |
| 2023-24 | Full | Log gap | -0.01874 | -0.02468 | -0.00593 | 0.00000 | -0.00593 | -0.00765 to -0.00337 |
| 2023-24 | Covered dates | Bias | +0.04415 | +0.01105 | -0.03310 | 0.00000 | -0.03310 | -0.07015 to -0.00048 |
| 2023-24 | Covered dates | Brier gap | -0.01274 | -0.01367 | -0.00093 | 0.00000 | -0.00093 | -0.00794 to +0.00527 |
| 2023-24 | Covered dates | Log gap | -0.02569 | -0.02774 | -0.00205 | 0.00000 | -0.00205 | -0.01625 to +0.01058 |
| 2023-24 | Other dates | Bias | -0.01624 | -0.01412 | +0.00213 | 0.00000 | +0.00213 | -0.00398 to +0.00652 |
| 2023-24 | Other dates | Brier gap | -0.00891 | -0.01203 | -0.00312 | 0.00000 | -0.00312 | -0.00401 to -0.00178 |
| 2023-24 | Other dates | Log gap | -0.01830 | -0.02446 | -0.00616 | 0.00000 | -0.00616 | -0.00803 to -0.00344 |
| 2023-24 | Verified | Bias | +0.06289 | +0.00577 | -0.02308 | -0.03404 | -0.05712 | -0.09417 to -0.01974 |
| 2023-24 | Verified | Brier gap | -0.02553 | -0.01548 | +0.00155 | +0.00850 | +0.01005 | -0.00143 to +0.01926 |
| 2023-24 | Verified | Log gap | -0.05210 | -0.03151 | +0.00306 | +0.01753 | +0.02059 | -0.00271 to +0.03952 |
| 2024-25 | Full | Bias | -0.03660 | -0.03301 | +0.00359 | 0.00000 | +0.00359 | -0.00315 to +0.00803 |
| 2024-25 | Full | Brier gap | -0.00729 | -0.00813 | -0.00084 | 0.00000 | -0.00084 | -0.00223 to -0.00011 |
| 2024-25 | Full | Log gap | -0.01548 | -0.01684 | -0.00137 | 0.00000 | -0.00137 | -0.00432 to +0.00012 |
| 2024-25 | Covered dates | Bias | +0.04720 | +0.04188 | -0.00532 | 0.00000 | -0.00532 | -0.03741 to +0.02449 |
| 2024-25 | Covered dates | Brier gap | -0.00625 | -0.01581 | -0.00956 | 0.00000 | -0.00956 | -0.01237 to -0.00664 |
| 2024-25 | Covered dates | Log gap | -0.01459 | -0.03411 | -0.01952 | 0.00000 | -0.01952 | -0.02538 to -0.01357 |
| 2024-25 | Other dates | Bias | -0.04305 | -0.03941 | +0.00364 | 0.00000 | +0.00364 | -0.00348 to +0.00853 |
| 2024-25 | Other dates | Brier gap | -0.00737 | -0.00747 | -0.00010 | 0.00000 | -0.00010 | -0.00159 to +0.00069 |
| 2024-25 | Other dates | Log gap | -0.01554 | -0.01537 | +0.00017 | 0.00000 | +0.00017 | -0.00298 to +0.00179 |
| 2024-25 | Verified | Bias | +0.07068 | +0.04945 | -0.01277 | -0.00847 | -0.02124 | -0.05367 to +0.00602 |
| 2024-25 | Verified | Brier gap | -0.00345 | -0.01592 | -0.01484 | +0.00237 | -0.01247 | -0.01547 to -0.00987 |
| 2024-25 | Verified | Log gap | -0.00817 | -0.03371 | -0.03014 | +0.00460 | -0.02554 | -0.03185 to -0.02027 |

## Historical evidence

Reopened [Cleanup NHL Dataset Modeling](https://chatgpt.com/c/6ac3c3ed-89fc-83ea-9ed1-6499f435de94), [Continue NHL Model Progress](https://chatgpt.com/c/6ac676b4-1c2c-83e9-a231-0e371361862f) and [archived NHL Model](https://chatgpt.com/c/6ada20ea-b618-83ea-8368-8467abee1f54). Used the [original training audit](2026-12-29-nhl-original-training-sources.md) and recovered NHL-ML-DIRECT-V3-2026-10-07 game master for physical identities, historical results and cohort roles. Kept six-book repairs, wagers, V14 aggregate claims and later model rebuilds separate.

Used only original Anchor_probability home win forecasts. The first cohort spans October 10, 2023 through June 24, 2024, with fits and calibration through the season ending 2023. The second spans October 4, 2024 through June 17, 2025 with training through the season ending 2024. The first is development in the physical master and forward validation in the forecast archive. The second is the inspected holdout_2025 and original final test. Regular season and postseason included. Verified all 2,798 game IDs, dates, weeks, results and original probabilities. Replaying five archived annual fits for verification reproduced 18 original comparisons within 5.10e−11. No new fit, recalibration or prospective outcome.

The [contract verification](../reproduction/nhl-2026-12-04/kelly_contract_check.py) recovered 326 pregame Bovada contracts, including 73 and 90 home moneylines. Original model issuance is unverified. No prices were substituted. The archived prior-season rates match 728/1,400 through June 13, 2023 and 752/1,400 through June 24, 2024 at ten decimal places. Reproduced all three prior tables. Reconciled 16 weighted summaries and 600 prior omissions against the new components. A second calculation from historical game rows used direct sums of products and log probability ratios. It verified 24 summary rows, 900 omission rows and 128 size counts within 1e−12. [Commands and receipts](2026-12-29-nhl-prospective-watch.md#december-31-slate-size).

Repository SHA-256 values use LF.

- [Original forecast rows](../reproduction/nhl-2026-12-04/structural_anchor_games.csv) 62cb4891bef695b15355da6ba5cd6d1eb697d682a79d5e5b1a041ae5f066e237
- [Season forecasts](../reproduction/nhl-2026-12-04/anchor_season_games.csv) d282cfe1b955ec1eb2ba4368785b56dbba49f2cb9106e9d53ee4abe9ed37136d
- [Archived contracts](../reproduction/nhl-2026-12-04/anchor_market_pairs.csv) 79b2cf2195be4d63db9059fd9b5711ac36a136b6863b4018a50c34f2ac8cb419
- [Full-season reference](../reproduction/nhl-2026-12-04/structural_anchor_summary.csv) 7ee95b18a2303eccc596481baf441301e6b72f6c558c0af51af08e258df1d5e4
- [Verified reference](../reproduction/nhl-2026-12-04/anchor_market_summary.csv) 0171c6d02940e52b9850235f5dbe2137d0a0e2851df7237b4985feb16f270f78
- [Coverage counts](../reproduction/nhl-2026-12-04/ml_rank_coverage.csv) 44cfbc4df55293c4ef9ebb04a321700212c330df87cc41c291102904e4b473d3
- [Prior calculation](../reproduction/nhl-2026-12-04/ml_rate_coverage.py) 7bca4edae922f6197543fcefd6b6a5e83eac73cb1ff37a835b757a5ee53342c8
- [Prior summary](../reproduction/nhl-2026-12-04/ml_rate_coverage.csv) a68dbc236455ed4e48122f881218585cbf726c3de487f477969c92984133af3b
- [Prior weekly omissions](../reproduction/nhl-2026-12-04/ml_rate_coverage_weeks.csv) 5681299268ddce27de4474bcfb17a6eba3bfae831e4dc6e660e5b22125abf3a7
- [Daily means](../reproduction/nhl-2026-12-04/ml_rate_coverage_days.csv) 544a2bf3da0d1f7dbbe09181633bd2293283e9077191b26dbdbb563238f8c546
- [Calculation](../reproduction/nhl-2026-12-04/ml_slate_size.py) 3f95101b7d84e9312d35b83523f7b9ce6412185d40411b31425479517a12d2d0
- [Summary](../reproduction/nhl-2026-12-04/ml_slate_size.csv) 36d569ad915d66f9bc8faa16a8da7fedeef02cf8a8fdf413f5a35ea15758befc
- [Weekly omissions](../reproduction/nhl-2026-12-04/ml_slate_size_weeks.csv) 46de4b90c6a7081a7d5438b43f5f70ea6fe3766753c3b8a5587e6bac09b4fc7e
- [Exact counts](../reproduction/nhl-2026-12-04/ml_slate_size_counts.csv) 48f69f18d00cff7811b6a14a82eb51730ffc345baa4bb5d1a6574c553af8dfe5

## Next Grand Salami check

Return to the [V13 aggregate margin comparison](2026-12-29-nhl-gs-margin-results.md). Verify the original release, sources and cutoff and reproduce the [178 historical dates](../reproduction/nhl-2026-12-04/gs_v13_dates.csv), SHA-256 d9f9a85386de54bf7a6cf03b546e897fbcce63e005ec6ad73eb3ad6d4039a321. Compare V13 and pooled three-outcome log loss by separating tie versus decisive loss from the conditional winner term. Reconcile with the saved decisive losses. Report predicted and observed tie frequencies, tie Brier, the number of single-game slates and whole-week omission ranges. Preserve zero tie probability for single games and flag any zero probability for an observed outcome. No pricing, settlement assumptions, fitting, testing, selection or promotion.
