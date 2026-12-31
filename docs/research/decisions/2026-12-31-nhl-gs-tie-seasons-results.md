# Grand Salami winner and tie forecasts across three seasons

December 31, 2026 · 5:45 a.m. Central · [PR #80](https://github.com/jbergmann56/sports-betting/pull/80)

**Grouping games by market strength improved the historical winner forecasts in all three seasons. Tie results were mixed.** The two-season model reduced overall log loss in all 84 comparisons that omitted a week. Its smallest improvement came in the previously inspected 2024–25 holdout. These comparisons use a pooled historical forecast as the baseline. They do not establish an advantage over a sportsbook or support promotion.

## Results

The three possible outcomes are aggregate home goals ahead, a tie and aggregate away goals ahead. Lower natural log loss is better. Each date counts once. Differences subtract the pooled score from NHL-GS-MARGIN-2Y-v1. The tie and winner contributions add to the total difference before rounding.

| Season | Dates | Grouped log loss | Pooled log loss | Difference | Tie contribution | Winner contribution | Difference after removing one week |
|---|---:|---:|---:|---:|---:|---:|---:|
| 2022–23 | 177 | 0.856652 | 0.892421 | −0.035769 | +0.000117 | −0.035887 | −0.042639 to −0.032170 |
| 2023–24 | 181 | 0.775423 | 0.815045 | −0.039623 | −0.000749 | −0.038874 | −0.042985 to −0.035503 |
| 2024–25 | 178 | 0.800805 | 0.819893 | −0.019088 | −0.000325 | −0.018763 | −0.023026 to −0.013005 |

On the 507 decisive dates, the conditional winner log loss differences by season were −0.038731, −0.040438 and −0.019762. For the table, each season’s conditional difference is multiplied by its fraction of decisive dates. The remaining contribution measures the binary decision between tied and decisive results. Only the winner term consistently favored the grouped forecast in all seasons.

| Season | One-game dates | Ties | Observed | Grouped forecast | Pooled forecast | Grouped tie Brier | Pooled tie Brier |
|---|---:|---:|---:|---:|---:|---:|---:|
| 2022–23 | 4 | 13 | 7.34% | 5.92% | 6.03% | 0.067176 | 0.067201 |
| 2023–24 | 6 | 7 | 3.87% | 6.37% | 6.36% | 0.036537 | 0.036609 |
| 2024–25 | 9 | 9 | 5.06% | 5.64% | 5.64% | 0.047534 | 0.047502 |

All 19 one-game dates retained zero tie probability. Neither method assigned zero probability to an observed outcome. The tie log loss and Brier differences both changed sign under individual weekly omissions in the first and last seasons. In the middle season both favored the grouped model under every omission, though it overpredicted tie frequency by 2.50 percentage points. There were only 29 ties across all seasons.

## Chronology and exclusions

Followed the [locked comparison](2026-12-31-nhl-gs-v13-tie-results.md#next-season-comparison), SHA-256 fa8bf1372c39bae74f23b0d208a6a3ea2a0b1195c65923f96d8a3dcb731e77b1. The [historical window protocol](2026-12-29-nhl-gs-window-protocol.md) fixes the two preceding regular seasons, five away win probability groups, 100 pooled observations per group and independent integer margin convolution. The benchmark draws each game from the same two seasons without grouping. Only the stored edition entered this analysis.

| Evaluation season | Original role | Training games | Training cutoff | Games scored | Dates excluded for missing moneylines |
|---|---|---:|---|---:|---|
| 2022–23 | Development | 2,178 | May 1, 2022 | 1,299 | Dec 17, 2022 |
| 2023–24 | Development | 2,623 | Apr 14, 2023 | 1,300 | Jan 18 and Mar 29, 2024 |
| 2024–25 | Inspected holdout | 2,621 | Apr 18, 2024 | 1,312 | None |

Only complete slates were scored. The three excluded dates contained 25 games. No postseason games entered. The first two periods are season-forward reconstructions. Only the final period matches the previously reconstructed V13 distributions. Each season has 28 Monday weeks. The 84 omissions overlap and the training windows share games. The ranges are sensitivity checks with no assigned confidence level. No additional hypothesis tests, multiple-comparison selection, market grading, staking or release changes.

## Source verification

Reopened Gambling’s [Cleanup NHL Dataset Modeling](https://chatgpt.com/c/6ac3c3ed-89fc-83ea-9ed1-6499f435de94), [Continue NHL Model Progress](https://chatgpt.com/c/6ac676b4-1c2c-83e9-a231-0e371361862f) and the [archived NHL Model](https://chatgpt.com/c/6ada20ea-b618-83ea-8368-8467abee1f54). All were accessible. The [source guide](2026-12-29-nhl-original-training-sources.md) identifies the closest cleanup title and original cohort roles. Rechecked the direct V3 package, October V13 data, earlier workbook, archived closing inputs, Seattle derivations and later club schedules through the [source replay](../reproduction/nhl-2026-12-04/gs_earlier.py). Retained the shortened first training season, six Seattle normalizations in applicable training windows, Toronto orientation flag, seven boundary cases and later SportsbookReview opening fallbacks documented in the [earlier study](2026-12-29-nhl-gs-window-results.md). The complete set of inputs is unverified at first puck drop. Original scorer identity, issuance and aggregate settlement rules remain unresolved. No prospective outcomes were accessed.

Regenerated the original nine fit rows, 1,608 date rows across three archived modes, nine test rows and 27 diagnostics. They matched the saved files. The calculation matched each grouped forecast to the stored scores and four spread thresholds. A separate calculation summed integer margin weights directly for the three outcomes and verified the daily loss split, season means and all omissions to 1e−12. The last season’s daily, weekly and summary tables reproduced the [previous V13 analysis](2026-12-31-nhl-gs-v13-tie-results.md) byte for byte before relabeling the grouped model. [Run commands and receipts](2026-12-29-nhl-prospective-watch.md#december-31-grand-salami-seasons).

SHA-256 values use LF for text.

- [Window replay](../reproduction/nhl-2026-12-04/gs_window.py) becb7726ed0aa93f0f80ffd77bc3bcd2ea66d0b48b82f472c4f509866f950e50
- [Training windows](../reproduction/nhl-2026-12-04/gs_window_fits.csv) 488631290186e45db0dcf2905400a58e806d8d9c31b9587cdd5018879c9541c7
- [Window ledger](../reproduction/nhl-2026-12-04/gs_window_dates.csv) 18bcec5e7bdece3a1303b0fa33472e87761b214d9053273fc03d78cc12b7aff5
- [Prior V13 summary](../reproduction/nhl-2026-12-04/gs_v13_tie.csv) d20358f2bf0d5b6f74bf60ba1397241632eb8c3daf6d72ac4e4e2d77d7902d7d
- [Calculation](../reproduction/nhl-2026-12-04/gs_tie_seasons.py) 5d7cff527e5f4033d1ab8f5976087c21109663d3242f683ebd575e9613d876b1
- [Season summaries](../reproduction/nhl-2026-12-04/gs_tie_seasons.csv) 47e5429f36f72c4c0ba67bc59165a310e2bbd720317304a57d7f880054773392
- [Weekly omissions](../reproduction/nhl-2026-12-04/gs_tie_seasons_weeks.csv) ec7a7fe966b6b367718876f3e97a7b232bc56c354ee11d5eec0e697d5bead55b
- [Daily records](../reproduction/nhl-2026-12-04/gs_tie_seasons_days.csv) 03e2d8288a2dd52697bd46fb954bd38cd758c6a5dbc84b7016de2e6267340bed

## Next winner calibration check

Keep the same three seasons, 536 slates, two-season grouped and pooled methods, cutoffs and exclusions. For the 507 decisive dates, compare conditional home win probabilities with observed home wins. Report mean prediction, signed bias and binary Brier by season. Separate squared mean error from centered error, retaining all 28 weekly omissions per season. Verify conditional log losses against this replay. No new fits, thresholds, tests of significance, promotion or market grading.
