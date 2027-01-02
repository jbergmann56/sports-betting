# NHL same-day ranking on full schedules and archived prices

December 29, 2026. Started 11:12:31 p.m. Central. [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) starting head 2e48a0d14d91e50d06e15e5338b4f8e24847436e and main a49a4a255f3df1a775e8b55cc466081980d8decd. [Progress and overnight log](nhl-plan-a-current-progress.md).

**The 2024–25 Over 6.5 forecast ranked the higher-scoring game correctly in 49.80% of eligible same-date comparisons.** Moneyline and puck-line ranking remained above 50% in both seasons. The archived market ranked both better on the matched pairs, but those samples cover few dates. No change to Day-0, model releases or authorizations.

## Method and checks

Revisited [Gambling cleanup, progress and the archived NHL Model conversation](2026-12-29-nhl-original-training-sources.md). Applied the [fixed ranking plan](2026-12-29-nhl-anchor-ranking-protocol.md), SHA-256 fad8642ace65ae5b089381923670c92a2bda0ae1c51308f9d7ab051d5e25a40f. Rechecked original model archive cf369649bcd18e23375f5903d1bcb89d38db06e0208b00d4a5539d344913ab96 and [14 source pins](../results/2026-12-29-nhl-package-v3-seasonal-pins.json). Five chronological fits reproduced 18 archived summaries to 5.1e−11. Reproduced the [date decomposition](2026-12-29-nhl-anchor-dates-results.md) and [326 paired markets](2026-12-29-nhl-anchor-market-results.md). Pinned seasonal forecasts d282cfe1b955ec1eb2ba4368785b56dbba49f2cb9106e9d53ee4abe9ed37136d and selected quotes 79b2cf2195be4d63db9059fd9b5711ac36a136b6863b4018a50c34f2ac8cb419. Reconciled both price IDs, captures, input clocks, market, date, outcome and three forecasts. No replacement prices, claimed historical issuance or prospective grading.

Each pair consists of two distinct games on the same league date, one with and one without the target event. A correct ranking gives the game with the event a higher probability. Exact ties receive half credit. Checked direct enumeration against average ranks. Dates with no opposite outcomes have no ranking score. A pooled rate gives larger slates more weight. The daily mean gives every eligible date equal weight. This measures ordering, not game-level accuracy or profitability.

Kept the archived Anchor_probability, NHL-ANCHOR-PRIOR-v1 (previous season intercept correction) and NHL-ANCHOR-UPDATE-v1 (prior weight 100, current results at least seven days old). Across 34,215 same-date game comparisons counting each market separately, the three models had zero ordering disagreements, including changes to ties. This is expected because each adjustment shifts log odds by the same amount for every game on a given date. The earlier improvement in [average calibration](2026-12-29-nhl-anchor-brier-results.md) did not change the ranking.

## Full schedule

The 2022–23 season initialized calibration. Included all 1,400 games on 232 dates from October 10, 2023 to June 24, 2024 and 1,398 games on 224 dates from October 4, 2024 to June 17, 2025. Both cohorts include playoffs and have already been inspected. All three models give the same results.

| Season and event | Eligible dates | Opposite-outcome pairs | Pooled | Daily mean | Pooled range omitting one week |
|---|---:|---:|---:|---:|---:|
| 2023–24 home win | 167 | 2,875 | 62.89% | 60.43% | 62.29–63.43% |
| 2023–24 home −1.5 | 160 | 2,566 | 61.85% | 59.20% | 61.26–62.40% |
| 2023–24 Over 6.5 | 170 | 2,856 | 54.15% | 51.20% | 53.52–54.68% |
| 2024–25 home win | 174 | 2,783 | 60.40% | 60.82% | 59.73–61.55% |
| 2024–25 home −1.5 | 168 | 2,570 | 59.34% | 61.50% | 58.45–61.04% |
| 2024–25 Over 6.5 | 167 | 2,745 | 49.80% | 49.07% | 49.23–50.38% |

The 2024–25 totals model got 1,367 comparisons right and 1,378 wrong. Omitting each Monday week moved the pooled result above 50% seven times. The daily mean ranged from 48.20% to 50.21%. There is no basis for reversing the forecast. The 2023–24 sample had one forecast tie on totals.

## Identical games with verified Bovada prices

Only the [original selected contracts](2026-12-29-nhl-anchor-eligibility-results.md) enter this table. The market reference normalizes the two implied probabilities by their sum. The gap is the model rate minus the market rate in percentage points. Linked calendar groups preserve dates and common captures.

| Season and event | Eligible dates / available | Pairs | Pooled model | Pooled market | Pooled gap range omitting one group | Equal-date gap |
|---|---:|---:|---:|---:|---:|---:|
| 2023–24 home win | 7/14 | 129 | 55.81% | 67.44% | −18.54 to −8.65 | −24.77 |
| 2023–24 home −1.5 | 7/10 | 44 | 45.45% | 60.23% | −24.29 to −8.54 | −26.35 |
| 2023–24 Over 6.5 | 5/13 | 34 | 52.94% | 35.29% | +4.17 to +25.00 | 0.00 |
| 2024–25 home win | 13/16 | 178 | 61.80% | 64.04% | −4.28 to +0.34 | −2.06 |
| 2024–25 home −1.5 | 6/14 | 57 | 31.58% | 36.84% | −7.32 to −2.27 | −18.75 |
| 2024–25 Over 6.5 | 4/13 | 9 | 11.11% | 22.22% | −16.67 to 0.00 | −12.50 |

The 2023–24 totals advantage disappears with equal date weights. Only nine pairs on four dates support the 2024–25 totals comparison. All six market cohorts had four to seven linked groups with eligible pairs. Pairs share games and clubs, so their counts are not independent sample sizes. Ranges are descriptive. No new significance tests, multiple-testing family, release, tier, sizing, app or P&L changes. Next [compare the original totals ranking with the frozen goal-count models](2026-12-29-nhl-count-ranking-protocol.md).

## Evidence

| Output | Rows | SHA-256 |
|---|---:|---|
| [Date results including empty dates](../reproduction/nhl-2026-12-04/anchor_ranking_dates.csv) | 4,424 | e939c712df6be03b573463f098db3825bd509eca9eb5958eed636825a4993c39 |
| [Ordering checks](../reproduction/nhl-2026-12-04/anchor_ranking_ordering.csv) | 4,344 | 3a1ea293ba5021e070d8976ed59109ce17581e88a584b60846ecbb7601c32a8c |
| [Scores](../reproduction/nhl-2026-12-04/anchor_ranking_summary.csv) | 42 | 2fc55864eb806a7c80e045b7bcd6678a3917ca3e9c4731214f61244e19538a74 |
| [Group exclusions](../reproduction/nhl-2026-12-04/anchor_ranking_omissions.csv) | 863 | d4b292c82e76a99dd6a03f6bc32bacbbfdc0ba7115aecb6b074b0ecf4b3a3190 |
| [Model minus market](../reproduction/nhl-2026-12-04/anchor_ranking_differences.csv) | 159 | 80bd5ee273f0d1e98160835e5fe744d25e0152db8cb9159d427a50bc61b22178 |
| [Ranges, reversals and missingness](../reproduction/nhl-2026-12-04/anchor_ranking_ranges.csv) | 60 | e2f64ac8afa4a536690c24f8bce1fe2f0ce7da4b7d60a05e4ad2d49c71c158a8 |

[Forecast watch](2026-12-29-nhl-prospective-watch.md). No December 30 pairs yet. Washington at the Islanders is scheduled at 3 p.m. Central. Sixteen earlier pairs remain sealed. SQLite SHA-256 c96818a1e8adf578798e9ac5c47c15cb18b7c9eef971fd8c939bcab7a8a8539f. The 2,080 market and model objects reproduced inventory 91e3f64a8b0f748fb1244d361018ca5845504216caabe6417df9276759820ef8. Only the known generator matched. The frozen v0.1 rules and historical issuance evidence remain missing. Keep replay and discovery blocked.

From docs/research/reproduction/nhl-2026-12-04 with private inputs, the following commands passed. Nine focused checks passed before report creation. The initial workspace helper was unavailable and was restored before running the checks.

```powershell
python registry_dec29_2230.py C:/Github/Sports-Betting/data/gambling.sqlite
python price_origin.py
python dec29_native.py "$HOME/Documents/ChatGPT/Gambling/outputs" C:/Github/Sports-Betting/data
python anchor_market.py "$HOME/Downloads/NHL_SEGMENT_CHAMPION_CHALLENGER_PACKAGE.zip" "$HOME/Documents/ChatGPT/Gambling/outputs"
python anchor_margin.py --save
python anchor_dates.py --save
python -m unittest test_anchor_ranking -q
python anchor_ranking.py --save
```

From repository root, `python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py" -q` passed 906 tests and `python -m unittest discover -s scripts/research -p "test_nhl*.py" -q` passed 34. Staged scope, local links, pregame ledger and `git diff --cached --check` passed. Registry audit command `python -m unittest discover -s tests -p "test_nhl*registry*audit.py" -q` passed ten tests. Verification completed at 11:18 p.m. Central.
