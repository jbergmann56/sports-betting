# NHL home winning margins from matched moneylines and puck lines

December 30, 2026 · 10:45 p.m. Central · [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) · Historical research

**All 380 probability pairs were internally consistent.** In the 2024–25 sample the original anchor assigned 17.35% to a one-goal home win. Those wins occurred in 13 of 54 games (24.07%). The shortfall persisted when any one covered week was removed. Eight weeks of selected quotes are insufficient for a release or sizing decision.

## Question and scope

The [predeclared comparison](2026-12-30-nhl-kelly-dependence-results.md#next-comparison-specified-before-calculation) extends the outcome study to probabilities for each game. Given home win probability W and home −1.5 cover probability C, require 0 ≤ C ≤ W ≤ 1. The three disjoint probabilities are 1 − W for a home loss, W − C for a one-goal home win and C for a larger home win. Independent multiplication would assign (1 − W) × C to a home loss with a home cover, which cannot occur. Average that product over games separately for each source. The earlier study multiplied pooled outcome rates.

From [174 games with 326 contracts](../reproduction/nhl-2026-12-04/kelly_dependence_inventory.csv), require the same physical game, Bovada event, response, time and both sides for the home moneyline and home −1.5. Exclude the 79 games without this pair. No push contracts, synthetic fills or market substitutions. Verify observed margin class using V3 final goals and verify the home price against both sides after proportional removal of bookmaker margin. All 190 contracts matched, including four EVEN prices. No missing, invalid or inverted pairs, no clipping.

| Original role | Game dates | Regular + playoff | Responses | Weeks | Actual losses / one / larger |
|---|---|---:|---:|---:|---:|
| 2023–24 development | Nov 28, 2023 – Jun 15, 2024 | 39 + 2 | 11 | 8 | 13 / 8 / 20 |
| 2024–25 holdout_2025 | Oct 8, 2024 – Jun 4, 2025 | 52 + 2 | 12 | 8 | 23 / 13 / 18 |

## Expected and observed margins

Values are percentages. The one-goal gap equals expected minus observed in percentage points. Ranges remove each covered week once without refitting. The last column is the mean impossible probability **if** independence were imposed. Each source assigns zero to that outcome under the three-category construction.

| Season | Source | Loss | Win by one | Win by 2+ | One-goal gap | Weekly gap range | Impossible if independent |
|---|---|---:|---:|---:|---:|---:|---:|
| 2023–24 | Observed | 31.71 | 19.51 | 48.78 | — | — | — |
| 2023–24 | Bovada | 39.47 | 20.93 | 39.60 | +1.41 | −1.83 to +6.38 | 15.20 |
| 2023–24 | Original anchor | 41.37 | 17.56 | 41.06 | −1.95 | −5.29 to +2.88 | 16.25 |
| 2023–24 | Prior | 43.43 | 21.81 | 34.76 | +2.30 | −1.09 to +7.18 | 14.38 |
| 2023–24 | Update | 40.93 | 23.42 | 35.65 | +3.91 | +0.49 to +8.75 | 13.92 |
| 2024–25 | Observed | 42.59 | 24.07 | 33.33 | — | — | — |
| 2024–25 | Bovada | 38.57 | 21.43 | 40.00 | −2.65 | −6.89 to +1.92 | 14.99 |
| 2024–25 | Original anchor | 40.25 | 17.35 | 42.40 | −6.72 | −10.92 to −2.11 | 16.46 |
| 2024–25 | Prior | 39.01 | 21.52 | 39.48 | −2.56 | −6.75 to +2.07 | 14.81 |
| 2024–25 | Update | 39.44 | 21.12 | 39.44 | −2.95 | −7.12 to +1.78 | 14.96 |

The original anchor implied 9.37 one-goal wins against 13 observed in the later cohort. Bovada implied about 11.57. Market, prior and update gaps crossed zero in the weekly checks that season. For larger home wins all four sources were low in the earlier sample and high in the later sample. The shared reversal makes coverage a plausible issue to investigate. It does not identify the cause.

These are descriptive checks on previously inspected games. Weekly deletions assess sensitivity to clustered dates. The ranges are not confidence intervals. No hypothesis tests, multiplicity-based selection, ranking, profit, cash P&L or portfolio calculations. Joint uncertainty, available exposures and approval remain unverified. Preserve Day-0 and keep Adjusted Kelly blocked.

## Evidence and chronology

Reopened [Cleanup NHL Dataset Modeling](https://chatgpt.com/c/6ac3c3ed-89fc-83ea-9ed1-6499f435de94), [Continue NHL Model Progress](https://chatgpt.com/c/6ac676b4-1c2c-83e9-a231-0e371361862f) and [archived NHL Model](https://chatgpt.com/c/6ada20ea-b618-83ea-8368-8467abee1f54). Followed the [source audit](2026-12-29-nhl-original-training-sources.md). Used the recovered NHL-ML-DIRECT-V3-2026-10-07 master for games, roles and outcomes, keeping six-book ML repairs, wagers, aggregate V14 and later rebuilds separate. The [source verifier](../reproduction/nhl-2026-12-04/kelly_contract_check.py) pins master CSV 17573bed423f4f428ce4603d868b370572abb1c9777f80c5bf8defa5f160b8a8 and original segment ZIP cf369649bcd18e23375f5903d1bcb89d38db06e0208b00d4a5539d344913ab96. All five annual fits and 18 original checks reproduced within 5.10e−11. Archived Bovada captures precede both start cutoffs. Forecast issuance remains unverified.

The original Anchor_probability used base fits and calibration through the seasons ending in 2023 and 2024 respectively. The [two subsequent research recalibrations](2026-12-29-nhl-anchor-season-protocol.md) shift intercepts separately for each market. NHL-ANCHOR-PRIOR-v1 uses the preceding full season. NHL-ANCHOR-UPDATE-v1 gives that season weight 100 and adds current games at least seven calendar days old. No changes to those estimates or use of the prospective holdout.

Reproduce with the [run commands](2026-12-29-nhl-prospective-watch.md#december-30-home-margin-check). A separate pivot of game IDs, weeks and seasons verified all 72 rows against the input, including probability differences within 1e−12 pp. SHA-256 identifiers use LF line endings.

- [Input](../reproduction/nhl-2026-12-04/anchor_market_pairs.csv) 79b2cf2195be4d63db9059fd9b5711ac36a136b6863b4018a50c34f2ac8cb419
- [Verifier](../reproduction/nhl-2026-12-04/kelly_margin.py) f221892edeeda6e1ea3688d8c68a607ac73960e71f17b57ecb59edd81443688d
- [Eight source summaries](../reproduction/nhl-2026-12-04/kelly_margin.csv) 33ffe591f11e9da66bff362ab70b1dfd0e98c896637e2cefeff576b91bfdbe2b
- [64 weekly exclusions](../reproduction/nhl-2026-12-04/kelly_margin_weeks.csv) 1e17913f72f8776933ddb04ec4bddddf5f0511737603f6b1887d3d27531dce01

## Next coverage check

Before calculating, fix the [2,798 historical games](../reproduction/nhl-2026-12-04/anchor_season_games.csv) at SHA-256 d282cfe1b955ec1eb2ba4368785b56dbba49f2cb9106e9d53ee4abe9ed37136d. Reproduce them and verify the 95-game subset by ID, market, outcome and forecast. For each season separately, compare original anchor, prior and update margin distributions across the full season, paired games and remaining games. Count invalid or inverted pairs and abstain on those. Report expected minus observed for all three margins and whole-week deletion ranges, with no imputed prices, tests, promotion or sizing. Determine whether the later one-goal shortfall also appears outside the archived paired sample.
