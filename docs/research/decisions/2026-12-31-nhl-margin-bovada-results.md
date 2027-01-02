# NHL home margins against the paired Bovada market

December 31, 2026 · 12:15 a.m. Central · [PR #80](https://github.com/jbergmann56/sports-betting/pull/80)

**Bovada had lower average error in all 12 comparisons.** In 2024–25, Prior was the closest model on both measures. Its summed Brier score exceeded the market by 0.005204 and its log loss exceeded the market by 0.006048. Either difference reversed when one of two influential groups of games was omitted. The 95 games span only eight linked calendar groups per season. Keep current probability authority unchanged.

## Scores and sensitivity

Each game contributes a single three-outcome distribution per source. Lower scores are better. The difference is model minus market, so positive values favor Bovada. Ranges omit one whole calendar group at a time. The last column counts omissions favoring the model out of eight. Differences use unrounded scores.

| Season | Metric | Model | Model score | Market score | Difference | Omission range | Model lower |
|---|---|---|---:|---:|---:|---:|---:|
| 2023-24 | brier | anchor | 0.648777 | 0.639759 | +0.009018 | -0.004110 to +0.021934 | 1 / 8 |
| 2023-24 | log | anchor | 1.063491 | 1.053960 | +0.009531 | -0.010372 to +0.024268 | 1 / 8 |
| 2023-24 | brier | prior | 0.667484 | 0.639759 | +0.027725 | +0.012882 to +0.038617 | 0 / 8 |
| 2023-24 | log | prior | 1.089910 | 1.053960 | +0.035950 | +0.018948 to +0.049568 | 0 / 8 |
| 2023-24 | brier | update | 0.661783 | 0.639759 | +0.022023 | +0.011388 to +0.033950 | 0 / 8 |
| 2023-24 | log | update | 1.084440 | 1.053960 | +0.030480 | +0.020059 to +0.046009 | 0 / 8 |
| 2024-25 | brier | anchor | 0.682528 | 0.669685 | +0.012843 | -0.001430 to +0.021843 | 1 / 8 |
| 2024-25 | log | anchor | 1.116688 | 1.096907 | +0.019781 | -0.000918 to +0.032892 | 1 / 8 |
| 2024-25 | brier | prior | 0.674889 | 0.669685 | +0.005204 | -0.003709 to +0.012300 | 2 / 8 |
| 2024-25 | log | prior | 1.102955 | 1.096907 | +0.006048 | -0.003234 to +0.015112 | 2 / 8 |
| 2024-25 | brier | update | 0.679357 | 0.669685 | +0.009672 | +0.000950 to +0.017783 | 0 / 8 |
| 2024-25 | log | update | 1.109506 | 1.096907 | +0.012599 | +0.002892 to +0.023123 | 0 / 8 |

The market retained lower error in 88 of 96 overlapping omissions. The other eight results came from three calendar groups. In each case both metrics reversed together.

| Season | Group starting | Games removed | Games left | Model with lower error after removal |
|---|---|---:|---:|---|
| 2023–24 | Nov 27, 2023 | 9 | 32 | Anchor |
| 2024–25 | Nov 11, 2024 | 13 | 41 | Anchor and Prior |
| 2024–25 | Dec 9, 2024 | 10 | 44 | Prior |

The [full-season comparison](2026-12-30-nhl-margin-joint-results.md) found small gains for both recalibrations over Anchor. With paired prices, both trailed Anchor in 2023–24 and improved on it in 2024–25. Neither beat Bovada across a full paired season. Quote availability, small samples and timing differences limit generalization. The omissions are sensitivity checks on overlapping observations. No significance tests, selection across comparisons, tier changes or promotion. This work measures forecast error. It establishes neither hypothetical returns nor reconciled account performance.

## Sample and chronology

| Original role | Games with prices | Regular / playoffs | Bovada responses | Dates | Training cutoff |
|---|---:|---:|---:|---|---|
| 2023–24 development | 41 of 1,400 | 39 / 2 | 11 | Nov 28, 2023 – Jun 15, 2024 | Season ending 2023 |
| 2024–25 holdout_2025 | 54 of 1,398 | 52 / 2 | 12 | Oct 8, 2024 – Jun 4, 2025 | Season ending 2024 |

Applied the [comparison fixed before scoring](2026-12-30-nhl-margin-joint-results.md#next-market-comparison), SHA-256 17b1613d74ce308fe5103ef27f32811a675632bbd43d5a7740fa8840d957b516. From 2,798 historical games, 2,703 lacked this pair in the selected archive. The 326 verified contracts cover 174 games. Of those, 79 lacked the exact matched pair. Required both sides of the home moneyline and home −1.5 puck line in the same original response and event. Verified market and side identifiers, team and schedule alignment, capture before both cutoffs, original fitting windows, forecasts and outcomes. The archive does not verify contemporaneous model issuance. No synthetic fills, substituted books or later prices.

For each market divide the home implied probability by the sum for both sides. For home win probability W and home cover probability C, the distribution is (1 − W, W − C, C) for loss, win by one and win by at least two. All 380 vectors were valid, with zero exclusions or infinite losses. Used summed three-category Brier and natural-log loss on the observed category without clipping. The comparison weights games equally. Grouped weeks connected through a shared game, response or capture day. Verified no split of those groups. Only eight groups per season, with at most 13 games removed together.

The original Anchor_probability used prior-season base fitting and calibration. [NHL-ANCHOR-PRIOR-v1 and NHL-ANCHOR-UPDATE-v1](2026-12-29-nhl-anchor-season-protocol.md) are historical research recalibrations. Prior uses the preceding full season. Update weights that season as 100 games and adds current results at least seven calendar days old. The original holdout has already been inspected. No new fits or prospective outcomes. Archived model comparisons do not authorize changes to Day-0, V15, sizing or the daily application.

## Evidence and checks

Reopened [Cleanup NHL Dataset Modeling](https://chatgpt.com/c/6ac3c3ed-89fc-83ea-9ed1-6499f435de94), [Continue NHL Model Progress](https://chatgpt.com/c/6ac676b4-1c2c-83e9-a231-0e371361862f) and [archived NHL Model](https://chatgpt.com/c/6ada20ea-b618-83ea-8368-8467abee1f54). Followed the [original training source audit](2026-12-29-nhl-original-training-sources.md). Used the recovered NHL-ML-DIRECT-V3-2026-10-07 master for physical games, results and roles. Its six-book repairs, subsequent rebuilds, wager records and aggregate V14 remain separate. The [source verifier](../reproduction/nhl-2026-12-04/kelly_contract_check.py) pins the original segment package and V3 master. Reproduced five annual fits and 18 original checks within 5.10e−11.

[Run commands and monitoring evidence](2026-12-29-nhl-prospective-watch.md#december-31-paired-market-comparison). Independently recomputed all 12 comparisons and 96 omissions directly from American prices converted to decimal odds. Used the equivalent Brier identity of one plus the sum of squared probabilities minus twice the observed-class probability. Model means, market means and differences matched within 1e−12. Repository SHA-256 values use LF.

- [Season estimates](../reproduction/nhl-2026-12-04/anchor_season_games.csv) d282cfe1b955ec1eb2ba4368785b56dbba49f2cb9106e9d53ee4abe9ed37136d
- [Archive](../reproduction/nhl-2026-12-04/anchor_market_pairs.csv) 79b2cf2195be4d63db9059fd9b5711ac36a136b6863b4018a50c34f2ac8cb419
- [Calendar groups](../reproduction/nhl-2026-12-04/edition_blocks_blocks.csv) 0857ac786cd811ff28b19088aa2885134c9ae1bca716f873015db8b41863cf51
- [Comparison](../reproduction/nhl-2026-12-04/margin_bovada.py) acfc967a7122cd38d790ee30cb2eeefcc6441b405e64436b8f58bdc58dd89c63
- [Scores](../reproduction/nhl-2026-12-04/margin_bovada.csv) 0ad71280d6a064af52c22dc373d9cb5b3ff755c2d4c28799c74892e057dca968
- [Omissions](../reproduction/nhl-2026-12-04/margin_bovada_blocks.csv) 378a02b1b4af0c02dc3faaa7815da3046fa8c54b3095a7b7d6ac1aca68b51456

## Next comparison

On these same 95 games, separate the three-category log loss into the binary home win term and the conditional margin term given a home win. The second contribution is zero on home losses. On wins use C/W for a win by at least two. Verify exact reconstruction per game, per season and after each linked group omission against the locked outputs above. Report model minus market contributions on the all-game denominator, along with the number of home wins and conditional mean on those wins. Do not clip, impute, fit or select a model. Treat all results as descriptive.
