# Do the recalibrations improve joint home margin forecasts?

December 30, 2026 · 11:45 p.m. Central · [PR #80](https://github.com/jbergmann56/sports-betting/pull/80)

**Both recalibrations reduced average error on both measures in both seasons. The gains are too uncertain to support a change.** Update led in 2023–24 and Prior led in 2024–25. The closest comparison, Update versus Prior in 2024–25, differed by just 0.000092 in summed Brier score. Its direction reversed when seven individual weeks were removed in turn. Preserve Day-0 and all existing release roles.

## Mean losses per game

Lower is better. Use full precision for differences. Each forecast divides home outcomes into loss, win by one and win by two or more. We scored each physical game once per model and metric, including playoffs.

| Original cohort | Games | Weeks | Model | Summed Brier | Natural-log loss |
|---|---:|---:|---|---:|---:|
| 2023–24 development | 1,400 | 38 | Anchor | 0.616774 | 1.027790 |
| | | | Prior | 0.616091 | 1.025349 |
| | | | Update | 0.615333 | 1.024350 |
| 2024–25 inspected holdout | 1,398 | 37 | Anchor | 0.630421 | 1.045854 |
| | | | Prior | 0.628572 | 1.041894 |
| | | | Update | 0.628665 | 1.042213 |

[The previous run](2026-12-30-nhl-margin-coverage-results.md) showed that Prior nearly eliminated the average one-goal shortfall. Joint scores also account for where the probabilities moved in the other categories and how well they distinguished individual games. In 2024–25, Prior reduced Brier by 0.001849 and log loss by 0.003961 relative to Anchor. The 95% intervals also allow increases of 0.000781 and 0.001761, respectively.

## All planned comparisons

Values are first model minus second, with negative differences favoring the first. The confidence intervals use weekly clusters and are unadjusted. Holm correction across the 12 two-sided tests gave 1.000 for every adjusted p-value. The last column counts exclusions favoring the first model.

| Season | Loss | Difference | Mean | 95% interval | Raw p | Exclusions below zero |
|---|---|---|---:|---|---:|---:|
| 2023-24 | brier | prior minus anchor | -0.000684 | -0.005238 to +0.003871 | 0.7627 | 38 / 38 |
| 2023-24 | brier | update minus anchor | -0.001441 | -0.005271 to +0.002389 | 0.4507 | 38 / 38 |
| 2023-24 | brier | update minus prior | -0.000757 | -0.003259 to +0.001744 | 0.5433 | 38 / 38 |
| 2023-24 | log | prior minus anchor | -0.002441 | -0.010288 to +0.005407 | 0.5325 | 38 / 38 |
| 2023-24 | log | update minus anchor | -0.003439 | -0.011060 to +0.004182 | 0.3664 | 38 / 38 |
| 2023-24 | log | update minus prior | -0.000999 | -0.004580 to +0.002582 | 0.5754 | 38 / 38 |
| 2024-25 | brier | prior minus anchor | -0.001849 | -0.004478 to +0.000781 | 0.1626 | 37 / 37 |
| 2024-25 | brier | update minus anchor | -0.001756 | -0.004352 to +0.000840 | 0.1785 | 37 / 37 |
| 2024-25 | brier | update minus prior | +0.000092 | -0.000990 to +0.001175 | 0.8635 | 7 / 37 |
| 2024-25 | log | prior minus anchor | -0.003961 | -0.009682 to +0.001761 | 0.1689 | 37 / 37 |
| 2024-25 | log | update minus anchor | -0.003642 | -0.008938 to +0.001655 | 0.1718 | 37 / 37 |
| 2024-25 | log | update minus prior | +0.000319 | -0.001444 to +0.002082 | 0.7157 | 1 / 37 |

All 300 whole-week omissions comparing either recalibration with Anchor preserved the negative direction. These subsets overlap heavily. This sensitivity result shows no single week reversed the sign, while sampling uncertainty across weeks remains substantial. The 150 direct recalibration comparisons show greater sensitivity in 2024–25. Prior versus Update is unresolved. No model selection, tier update or sizing change follows.

## Methods and evidence

Used the [fixed plan](2026-12-30-nhl-margin-coverage-results.md#next-joint-scoring-comparison) at SHA-256 d40307efab27c0030ec481ee5d9946d2dfd9736507ec976fb8ee3460636a1243. For each game and model use probabilities (1 − W, W − C, C) with W for the home moneyline and C for home −1.5. Sum all three squared deviations from the observed class indicators, without division by three. Take minus the natural logarithm of the observed probability as the second measure. All 8,394 distributions were valid and positive. Zero exclusions, no clipping, no missing games.

Use equal game weights for each mean difference. For G Monday-based weeks and N games, sum centered game differences within each week. The standard error is the square root of the sum of squared weekly sums times G/(G−1), divided by N. Use a t reference with G−1 degrees of freedom. This allows dependence within a week but cannot account for every cross-week team or training effect. Recompute means without each week, keeping estimates fixed. The 12 comparisons form one exploratory family. No fresh independent test set or correction for earlier research iterations.

Reopened [Cleanup NHL Dataset Modeling](https://chatgpt.com/c/6ac3c3ed-89fc-83ea-9ed1-6499f435de94), [Continue NHL Model Progress](https://chatgpt.com/c/6ac676b4-1c2c-83e9-a231-0e371361862f) and [archived NHL Model](https://chatgpt.com/c/6ada20ea-b618-83ea-8368-8467abee1f54). Following the [training evidence rules](2026-12-29-nhl-original-training-sources.md), checked the recovered NHL-ML-DIRECT-V3-2026-10-07 physical-game master against the original segment package and kept aggregate V14, multi-book repairs, wagers and later research variants separate. V3 master CSV SHA-256 17573bed423f4f428ce4603d868b370572abb1c9777f80c5bf8defa5f160b8a8. Original package SHA-256 cf369649bcd18e23375f5903d1bcb89d38db06e0208b00d4a5539d344913ab96.

October 10, 2023 through June 24, 2024 used Anchor_probability trained and calibrated through the season ending 2023. October 4, 2024 through June 17, 2025 used the season ending 2024 cutoff. The original holdout_2025 has already been examined. [NHL-ANCHOR-PRIOR-v1 and NHL-ANCHOR-UPDATE-v1](2026-12-29-nhl-anchor-season-protocol.md) are historical research recalibrations. Prior uses the preceding full season. Update starts with that season weighted as 100 games and adds results at least seven calendar days old. Reproduced five annual fits and 18 original checks within 5.10e−11. No new fitting. No price filter, assumed quote, live issuance claim or sealed holdout outcomes. Returns, cash and Kelly are outside this comparison.

[Run commands and monitoring evidence](2026-12-29-nhl-prospective-watch.md#december-30-joint-margin-scores). An independent pivot using 1 plus the sum of squared probabilities minus twice the observed probability reproduced Brier scores. Rechecked log losses, clustered estimates and 450 omitted-week means with the existing reference calculation and direct row exclusions. All differences were below 1e−12. SHA-256 values below use LF.

- [Frozen season forecasts](../reproduction/nhl-2026-12-04/anchor_season_games.csv) d282cfe1b955ec1eb2ba4368785b56dbba49f2cb9106e9d53ee4abe9ed37136d
- [Verified archive for subset alignment](../reproduction/nhl-2026-12-04/anchor_market_pairs.csv) 79b2cf2195be4d63db9059fd9b5711ac36a136b6863b4018a50c34f2ac8cb419
- [Scoring and inference](../reproduction/nhl-2026-12-04/margin_joint.py) 311f26f086dde660f4472bae79b43d1e9eddb08f16915c06a9ffa22bd1936b74
- [All contrasts](../reproduction/nhl-2026-12-04/margin_joint.csv) 8a9045a66b8f07d3851e50c79f93f9627944b740d80e65fdf494d99baa94aa76
- [Week exclusions](../reproduction/nhl-2026-12-04/margin_joint_weeks.csv) 42705901263283541a3a3865cfb3e5ccd6d00555ed297c3f4a362a0e7994b250

## Next market comparison

Before scoring, lock the [95 paired games and normalized Bovada distributions](2026-12-30-nhl-kelly-margin-results.md). For each season compare Anchor, Prior and Update separately with the same-event proportional market distribution. Verify both quoted sides, pregame clocks, outcome and forecast alignment, exclude invalid vectors explicitly and never clip. Report the same two paired scores, each linked calendar block omission and number of distinct calendar groups available. Treat eight groups per season as descriptive only. Report all 12 differences without selection or significance claims. No imputed prices, stakes, profit estimates or model changes.
