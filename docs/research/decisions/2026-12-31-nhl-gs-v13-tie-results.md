# Grand Salami V13 performance on ties and decisive results

December 31, 2026 · 5:15 a.m. Central · [PR #80](https://github.com/jbergmann56/sports-betting/pull/80)

**Predicting the winning side accounted for 98.3% of V13’s lower three-outcome log loss.** The reconstructed model and the pooled benchmark each predicted ties on about 5.64% of dates. Nine of 178 dates ended level (5.06%). The two tie metrics favored different models by small amounts. Keep the current probability authority unchanged.

## How the scores add up

The three outcomes are home teams ahead, away teams ahead and equal aggregate goals. Each date counts once. The pooled benchmark uses the same number of games on each date and the same historical margin distribution for each game. V13 conditions the individual distributions on market strength. A negative difference favors V13.

| Score | Dates | V13 | Pooled | Difference | Difference after omitting one week |
|---|---:|---:|---:|---:|---:|
| Three-outcome log loss | 178 | 0.800805 | 0.819893 | −0.019088 | −0.023026 to −0.013005 |
| Tie versus decisive log loss | 178 | 0.194235 | 0.194560 | −0.000325 | −0.000662 to +0.000008 |
| Winner contribution to total | 178 | 0.606571 | 0.625333 | −0.018763 | −0.022821 to −0.012643 |
| Conditional winner log loss | 169 | 0.638873 | 0.658635 | −0.019762 | −0.024089 to −0.013345 |
| Binary tie Brier | 178 | 0.047534 | 0.047502 | +0.000031 | −0.000048 to +0.000078 |

For a decisive result, multiply the probability of any decisive result by the winning side’s conditional probability. Taking negative natural logs turns the product into a sum. On ties only the tie term contributes. The winner contribution therefore equals 169/178 times the conditional score. No observed outcome had zero probability. The nine single-game slates had exactly zero tie probability under both forecasts. No probabilities were clipped or adjusted.

### Sensitivity

- Omitting the week beginning February 24, 2025 reversed the tie log loss comparison. Omitting January 13 reversed the binary tie Brier comparison. The observed tie rate ranged from 4.09% to 5.26% across the 28 omissions.
- V13 retained lower three-outcome log loss in every omission. These highly overlapping comparisons measure sensitivity only. The [original paired analysis](2026-12-29-nhl-gs-margin-results.md) gave a 95% week-clustered interval of −0.04729 to +0.00777 for conditional winner log loss, with Holm-adjusted p = 0.410 across three original comparisons. That interval applies only to the conditional score. This decomposition adds no new significance tests, searches or selection.
- Both the original holdout and the tie counts were previously inspected. The result is descriptive. Nine ties provide limited information about rare outcomes. No new tier, promotion, sizing or return estimate.

## Chronology, authority and inputs

Applied the [locked comparison](2026-12-31-nhl-ml-slate-size-results.md#next-grand-salami-check), SHA-256 a467d3722ac27cd01569ba59ea5a6616f2f6d7e99251f2e4cb5cd23444f944f2. Reopened Gambling’s [Cleanup NHL Dataset Modeling](https://chatgpt.com/c/6ac3c3ed-89fc-83ea-9ed1-6499f435de94), [Continue NHL Model Progress](https://chatgpt.com/c/6ac676b4-1c2c-83e9-a231-0e371361862f) and the [archived NHL Model](https://chatgpt.com/c/6ada20ea-b618-83ea-8368-8467abee1f54). Followed the [historical evidence guide](2026-12-29-nhl-original-training-sources.md). All three were accessible. The exact NHL Data Clean title remains unconfirmed.

Replayed the [frozen V13 reconstruction](2026-12-29-nhl-gs-margin-protocol.md). Verified 3,936 regular games against both club schedules and the October 7 direct V3 package. The historical six-book SportsbookReview selection and no-vig probabilities match. Three development games lack eligible moneylines and remain excluded. The 2,621 eligible games cover October 7, 2022 through April 18, 2024. The preserved start discrepancy for game 2022020949 remains flagged. Training includes five opening fallbacks. The prior reconstruction used five fixed away-probability groups and 100 pooled observations per group. We regenerated those same historical distributions without estimating any new parameters.

The inspected 2024–25 test spans October 4, 2024 through April 17, 2025. All 1,312 games on 178 dates were included, with 16 opening fallbacks. Aggregate margins use final results including overtime and the recorded shootout goal. The first-start availability of all constituent prices, original scorer identity, forecast issuance and aggregate settlement rules remain unverified. V14 aggregate totals, later rebuilds, direct book prices and the sealed prospective sample remain separate.

## Reproduction

The [run log](2026-12-29-nhl-prospective-watch.md#december-31-grand-salami-ties) contains commands and watch receipts. The original games, dates and tests reproduced byte for byte with LF normalization. The independent distribution check used frequency-domain multiplication. A separate calculation from the rounded date archive took the log of the observed outcome directly and subtracted the tie term to recover the winner contribution. It agreed on all 178 dates and 28 weekly omissions within 2e−9. Both original conditional loss means reconciled at full precision.

SHA-256 values use LF for text.

- Original NHL_DB_DAY0_MARKET_COMPLETE_AUTH_V13.csv ae2b264667e91ea1fc16e2b35ca9f840ff8624750cd6d84bc5f65ee10ae5df12
- Direct V3 package 508bde322897706e25da16e6ccc4f13c4c863caa06382a3cee9e6be10ac65bd2
- [Club schedules](../reproduction/nhl-2026-12-04/gs_v13_clubs.zip) 509b1af1f5b9b201a2729e81100fd51d4b51a8682b1b1cb7c54fcec17b0da9c4
- [96 receipts](../reproduction/nhl-2026-12-04/gs_v13_receipts.json) db8a42eca28e8302457b2dcd2aa72cb4427f78160dd719ce116d5d0c42b9929e
- [Games](../reproduction/nhl-2026-12-04/gs_v13_games.csv) d5632cf9cdcc2064a538053446f5610ae91d8b6d24e93917c83d62636d12a3f7
- [Dates](../reproduction/nhl-2026-12-04/gs_v13_dates.csv) d9f9a85386de54bf7a6cf03b546e897fbcce63e005ec6ad73eb3ad6d4039a321
- [Prior tests](../reproduction/nhl-2026-12-04/gs_v13_tests.csv) cb70c8ec1de09f9009e8e4444b67619ab19e4d1ff7af86520b0dc9a6ccfa002f
- [Calculation](../reproduction/nhl-2026-12-04/gs_v13_tie.py) 15c46d0c41afce01c8e4c9ae9c8e79a60853246afaf7fb4b212d90a0d0c8ba1b
- [Summary](../reproduction/nhl-2026-12-04/gs_v13_tie.csv) d20358f2bf0d5b6f74bf60ba1397241632eb8c3daf6d72ac4e4e2d77d7902d7d
- [Omissions](../reproduction/nhl-2026-12-04/gs_v13_tie_weeks.csv) 3adf27b7372db3e0e87516470d0d162f4995b18159078569b79a65416ceb5cc6
- [Daily scores](../reproduction/nhl-2026-12-04/gs_v13_tie_days.csv) 57a0b6ac919d0413c19b2e467a180671d7f7259691f8c75b19def11e9e4a454c

## Next season comparison

Use the [previously frozen two-season margin reconstruction](2026-12-29-nhl-gs-window-results.md) on the same 536 eligible dates across 2022–23, 2023–24 and 2024–25. Reproduce the [window ledger](../reproduction/nhl-2026-12-04/gs_window_dates.csv), SHA-256 18bcec5e7bdece3a1303b0fa33472e87761b214d9053273fc03d78cc12b7aff5. Compare the two-season grouped forecast against the corresponding two-season pooled forecast in each evaluation season using the identical tie and winner decomposition. Verify the final season against this report. Keep all exclusions, earlier source limitations and historical roles. Report week omissions by season. No new fitting, optimization, significance testing, settlement, selection or promotion.
