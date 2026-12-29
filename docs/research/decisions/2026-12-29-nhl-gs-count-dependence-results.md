# NHL Grand Salami bias and dependence in aggregate totals

December 29, 2026, from 3:45 a.m. Central. [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) starting head 6b25e1101e1ccc4d5a9d6dbab2b7d3ee56e360c3, main a49a4a255f3df1a775e8b55cc466081980d8decd.

**NHL-COUNT-TIE-EXP-v1 overpredicted by 0.83 goals per slate. Most of the gap between forecast variance and observed squared error came from individual games.** The cross-game estimate has a wide interval spanning zero. It cannot establish independence or justify a portfolio adjustment.

## Checks and cohort

Revisited the [Gambling cleanup and progress chats and archived NHL Model](2026-12-29-nhl-original-training-sources.md). Applied the [fixed protocol](2026-12-29-nhl-gs-count-dependence-protocol.md), SHA-256 159ea61dc8addcb8ed5c2e06c4d2cad08a6d67454abf41ca3f3bf71d3c67beb7. Reproduced [all five parent ledgers](2026-12-29-nhl-gs-count-results.md) byte-for-byte including the prior-season structural fits' forecast outputs, original club schedule checks, whole-slate distributions, score comparisons and prior-date timing screen. Parent date SHA-256 2525b099d70e33fda8fb819d66cdc528cc29ea75445492122c60565dec8066d7.

All 2,798 games across 456 official league dates from October 10, 2023 through June 17, 2025 were retained, including 65 single-game dates with zero cross-game contribution. Official goals include shootout decisions. Season ending 2023 supplies history, 2024 supplied 1,400 development games and 2025 supplied 1,398 previously inspected holdout games. All inputs follow the prior-only training and pre-date feature rules of the parent. The previous results motivated this exploratory follow-up. No independent holdout, settlement, pricing or V13/V14 replication claim.

## Results and uncertainty

For each date, sum signed errors (forecast minus observed) and sum predicted game variances V. Divide squared slate error by V and subtract one. Its two components are the sum of individual squared errors divided by V minus one, and twice the sum of distinct error pair products divided by V. Zero is the reference for each diagnostic. Average these ratios by date, giving each date equal weight.

| Diagnostic | Mean | Pointwise 95% interval | Holm p | Leave-one-week-out range |
|---|---:|---:|---:|---:|
| Bias, goals | +0.83355 | +0.28796 to +1.37915 | .00965 | +.75034 to +.89309 |
| Relative aggregate error | −.16626 | −.27503 to −.05748 | .00965 | −.18619 to −.15501 |
| Individual contribution | −.14905 | −.20210 to −.09599 | .00000140 | −.15710 to −.13993 |
| Cross-game contribution | −.01721 | −.11130 to +.07689 | .71662 | −.03540 to −.00815 |

Used 75 Monday-start weeks with dates and physical games intact, G/(G−1) cluster variance correction, t intervals with 74 degrees of freedom, one Holm family of four two-sided tests and weekly omissions. Mean squared slate error was 83.37% of predicted variance on this date-normalized scale. Individual errors account for 14.90 percentage points of the 16.63-point shortfall. Shared bias, omitted features and sampling variation can affect the remaining 1.72 points. An interval crossing zero leaves meaningful contributions in either direction possible.

## Prior-season sensitivity

Subtracted each preceding season's average game error from each game error, without changing stored forecasts. The offset was −.054781 for 2023–24 and +.108642 for 2024–25, each from exactly 1,400 previous games. These descriptive comparisons have no additional tests.

| Group | Dates | Bias before / after | Cross term before / after |
|---|---:|---:|---:|
| All | 456 | .834 / .669 | −.017 / −.022 |
| 2023–24 | 232 | .656 / .986 | −.046 / −.036 |
| 2024–25 | 224 | 1.018 / .340 | +.012 / −.008 |
| Regular | 361 | .929 / .733 | −.007 / −.014 |
| Playoffs | 95 | .471 / .423 | −.056 / −.053 |
| 1–3 games | 164 | .837 / .805 | +.011 / +.011 |
| 4–7 games | 126 | .298 / .115 | +.111 / +.103 |
| 8+ games | 166 | 1.237 / .954 | −.143 / −.149 |

Centered relative aggregate error was −.17074, comprising individual −.14884 and cross −.02190. The only sign change was the cross term in 2024–25. Prior-season centering worsened 2023–24 bias and improved 2024–25. No stable adjustment is supported. The [next historical comparison](2026-12-29-nhl-gs-empirical-mean-protocol.md) holds means fixed while changing distribution shape.

## Reproduction and decision

Ran [the decomposition](../reproduction/nhl-2026-12-04/gs_count_dependence.py) twice via `python gs_count_dependence.py C:/Users/jberg/Documents/ChatGPT/Gambling/outputs`. Repeated hashes were identical. [Dates](../reproduction/nhl-2026-12-04/gs_count_dependence_dates.csv) SHA-256 98b5be274936779497788b39e35d18d97a79eec31f6614ca467905a7a7cc5e53. [Group summaries](../reproduction/nhl-2026-12-04/gs_count_dependence_summary.csv) d47cff153d6d3167d6f896df71f465d095ef15d5b8741d5846a8421dc57dc18c. [Inference](../reproduction/nhl-2026-12-04/gs_count_dependence_tests.csv) 60b2180e388819989c329bdc9165af667ba0b625fcbda801d372c52c67e9de76. Ran `python -m unittest test_gs_count_dependence -v`, three tests passed. Independent [score-grid and error checks](../reproduction/nhl-2026-12-04/test_gs_count_dependence.py) verified both clubs, per-game variances, off-diagonal pair sums, centering, clustered uncertainty and future-data perturbations.

[Market provenance and original workbook audit](2026-12-29-nhl-edition-24h-workbook.md) added 44 official reports and verified 12 original rows after correcting a literal-only cell assumption. No new eligible forecast issuance. The [3:46 a.m. watch](2026-12-29-nhl-prospective-watch.md) added zero pairs. Live outcomes remain sealed. The original dated v0.1 rules, range and missing-value behavior, dispatch and timed forecast evidence remain missing. Replay and dependent segment discovery stay blocked. No changes to tiers, probabilities, daily application, authorization, sizing or P&L.

From repository root, `python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py"` passed 209 tests and `python -m unittest discover -s scripts/research -p "test_nhl*.py"` passed 34. Staged scope, local links, pregame ledger and `git diff --cached --check` passed. All final checks passed at 3:55 a.m. Central after the documented workbook and search corrections.
