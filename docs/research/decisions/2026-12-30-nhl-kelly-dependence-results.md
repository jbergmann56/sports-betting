# NHL same-game outcomes and the independence assumption

December 30, 2026 · First overnight run · Historical research only

**Decision.** Home −1.5 requires a home win. Treating these two outcomes as independent assigns substantial probability to an impossible result. The apparent negative association with Over 6.5 is fragile in the later season. Neither observation provides calibrated joint probabilities. Keep Adjusted Kelly and joint optimization blocked.

## What was compared

Following the [fixed protocol](2026-12-30-nhl-kelly-dependence-protocol.md), measure how often two events happened together compared with multiplying their observed rates on exactly the same games. Use the home win (ML), home −1.5 cover (PL) and Over 6.5 (OU). There are no pushes, alternate handicaps or home +1.5 observations in the fixed sample. Match by physical game, teams, date, start time, same pregame Bovada response and event, market and side identifiers. Use one observation per game within each pair. Verify results from original final scores. All 326 contracts passed the checks. No unverified price replacements.

| Original role | Game dates | Fit through season ending | Games | One / two / three markets | Responses |
|---|---|---:|---:|---:|---:|
| 2023–24 development | Nov 28, 2023 – Jun 15, 2024 | 2023 | 83 | 32 / 30 / 21 | 14 |
| 2024–25 holdout_2025 | Oct 4, 2024 – Jun 4, 2025 | 2024 | 91 | 23 / 56 / 12 | 14 |

The 55 single-market games cannot inform a joint rate. Of the 119 eligible games, 33 contribute to all three pair comparisons. The rows overlap and must not be pooled as independent observations. See [game inventory](../reproduction/nhl-2026-12-04/kelly_dependence_inventory.csv) and [missing markets by pair](../reproduction/nhl-2026-12-04/kelly_same_game.csv). Both seasons include playoffs. The original holdout has already been examined. No prospectively enrolled game was used.

## Joint results

Read the four counts in order as both, first only, second only, neither. The gap in percentage points is 100 times the difference between the joint rate and the product of the two marginal rates. The product uses sample frequencies. It is a descriptive baseline, with no fitting or model forecasts.

| Season | Pair | Games | Joint counts | Both | Product | Gap (pp) |
|---|---|---:|---|---:|---:|---:|
| 2023–24 | ML / PL | 41 | 20 / 8 / 0 / 13 | 48.78% | 33.31% | +15.47 |
| 2023–24 | ML / OU | 31 | 7 / 13 / 6 / 5 | 22.58% | 27.06% | −4.47 |
| 2023–24 | PL / OU | 21 | 3 / 7 / 7 / 4 | 14.29% | 22.68% | −8.39 |
| 2024–25 | ML / PL | 54 | 18 / 13 / 0 / 23 | 33.33% | 19.14% | +14.20 |
| 2024–25 | ML / OU | 26 | 3 / 7 / 8 / 8 | 11.54% | 16.27% | −4.73 |
| 2024–25 | PL / OU | 12 | 0 / 1 / 5 / 6 | 0.00% | 3.47% | −3.47 |

A home loss with a home −1.5 cover is impossible. There were zero violations in 95 games. Under independence the probability assigned to that impossible cell is the home loss rate times the cover rate. This equals the ML / PL gap in each season. In contrast, home −1.5 and Over 6.5 can both win. Zero such outcomes in those 12 games is a sample observation only.

## Sensitivity to whole weeks

Recompute both marginal rates and the joint rate after removing each represented week. Counts below give the number of deletions producing each sign. These ranges describe dependence on the available weeks. They are not confidence intervals.

| Season | Pair | Weeks | Gap range (pp) | Positive / zero / negative |
|---|---|---:|---:|---:|
| 2023–24 | ML / PL | 8 | +13.88 to +17.58 | 8 / 0 / 0 |
| 2023–24 | ML / OU | 7 | −7.18 to −2.37 | 0 / 0 / 7 |
| 2023–24 | PL / OU | 6 | −13.49 to −5.56 | 0 / 0 / 6 |
| 2024–25 | ML / PL | 8 | +11.44 to +15.82 | 8 / 0 / 0 |
| 2024–25 | ML / OU | 7 | −7.64 to +2.49 | 1 / 0 / 6 |
| 2024–25 | PL / OU | 5 | −4.94 to 0.00 | 0 / 1 / 4 |

Removing the week beginning November 11, 2024 dropped seven ML / OU games. On the remaining 19 games, both happened 3 times versus 6 × 8 / 19 expected, reversing the gap. Removing that same week dropped five PL / OU games including the sole cover. The remaining seven games had no cover, so the gap was zero and the binary correlation was undefined. All 41 deletions retained a nonempty sample. One correlation was undefined. See [week details](../reproduction/nhl-2026-12-04/kelly_same_game_weeks.csv). Rechecked all 47 gaps using direct means within 1e−12 pp.

Sparse and uneven coverage, shared responses and differences in game mix limit interpretation. No significance testing, selection across the six comparisons, profitability estimate, Kelly fraction, log growth, drawdown or cash settlement. Joint uncertainty, contemporaneous forecasts, open exposures and the original approved sizing method remain unverified. No production or tier change.

## Evidence and reproduction

Applied the [original training source rules](2026-12-29-nhl-original-training-sources.md) and [eligibility checks](2026-12-29-nhl-anchor-eligibility-results.md). Reviewed available Gambling excerpts from [Cleanup NHL Dataset Modeling](https://chatgpt.com/c/6ac3c3ed-89fc-83ea-9ed1-6499f435de94), [Continue NHL Model Progress](https://chatgpt.com/c/6ac676b4-1c2c-83e9-a231-0e371361862f) and [archived NHL Model](https://chatgpt.com/c/6ada20ea-b618-83ea-8368-8467abee1f54). Used the 6,551-game V3 master for identities, scores and original roles. Kept six-book ML repairs, wager records, V14 aggregate authority and later rebuilds separate. Archive capture predates the game cutoff and bookmaker start. Original forecast issuance remains unverified.

The [source verifier](../reproduction/nhl-2026-12-04/kelly_contract_check.py) pins the protocol, package, V3 master, contracts and inventory by SHA-256. Repeated the [full source replay](2026-12-29-nhl-prospective-watch.md#december-30-historical-contract-replay). Five annual fits and 18 checks matched within 5.10e−11. From the [reproduction directory](../reproduction/nhl-2026-12-04/kelly_same_game.py) run the commands in the [run report](2026-12-29-nhl-prospective-watch.md#december-30-first-overnight-run). Output SHA-256 values use LF line endings.

- kelly_same_game.csv — 6c9e86bc685f0b9d518b9ad981462fff46b311626a31c4835226c8255a71e7e3
- kelly_same_game_weeks.csv — 0f195b3397633660ee32ed75bfc34cc06f4521d742f9d5d56678f567a93736a7

## Next comparison specified before calculation

On the 95 matched home ML and home −1.5 games, check the coherence of the archived normalized market, historical structural anchor, prior and update columns separately. Preserve season and original roles. Verify definitions and both quoted sides before use. Count invalid, unavailable and inverted probabilities without clipping. For valid pairs compare the implied loss, one-goal win and larger-win frequencies to the observed distribution, and report the mean impossible probability under independent multiplication. Repeat with each covered week excluded. This is a historical consistency check. Do not refit, rank, promote or size.
