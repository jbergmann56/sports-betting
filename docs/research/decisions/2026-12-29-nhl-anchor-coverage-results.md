# Does the archived NHL price sample represent the full schedule?

December 29, 2026. Began 9:11:04 p.m. Central. [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) starting head 7fa031ea3f464019cfbf1ee9116b973d7f8ff089 and main a49a4a255f3df1a775e8b55cc466081980d8decd. [Progress and previous night](nhl-plan-a-current-progress.md).

**The 2024–25 home-win forecast overpredicted by 4.94 percentage points in the 90 matched games and underpredicted by 3.87 points in the remaining 1,308.** The 8.81-point gap cautions against generalizing from the archived comparisons. We cannot attribute the difference to the price source. Keep Day-0 and all existing authorizations. No probability, application or sizing changes.

## Sample and controls

Reread the [Gambling cleanup and progress chats plus archived NHL Model](2026-12-29-nhl-original-training-sources.md). Applied the [coverage protocol](2026-12-29-nhl-anchor-coverage-protocol.md), SHA-256 8d8587bdc41b3f3562cdba8df4c63a015e69f52347f0ea73948deeb714ad5f89. Verified [14 source ledgers](../results/2026-12-29-nhl-package-v3-seasonal-pins.json) and the original package cf369649bcd18e23375f5903d1bcb89d38db06e0208b00d4a5539d344913ab96. Reproduced five prior-season fits and 18 archived summaries, maximum difference 5.1e−11. The [seasonal forecasts](2026-12-29-nhl-anchor-season-results.md) include Anchor_probability, NHL-ANCHOR-PRIOR-v1 and NHL-ANCHOR-UPDATE-v1. The rolling adjustment uses prior-season weight 100 and excludes seven days of recent results. The 2022–23 season initializes the comparison. Previously inspected seasons span October 10, 2023 to June 24, 2024 and October 4, 2024 to June 17, 2025 including playoffs.

Reverified every [selected Bovada match](2026-12-29-nhl-anchor-market-results.md), original receipt, both prices, team and outcome clocks. Compared the [full predictions](../reproduction/nhl-2026-12-04/anchor_season_games.csv), SHA-256 d282cfe1b955ec1eb2ba4368785b56dbba49f2cb9106e9d53ee4abe9ed37136d, to the 326 contracts on 174 games with [pinned references](2026-12-29-nhl-anchor-margin-results.md) eb1b97c7a075d85f348e9815994ae296a219694ab4a06aefa74bd5be2a1defef. Matched all nine full-ledger fields for each eligible game and market. Kept all 2,798 games in each market. Other games may have had prices or other lines. No hypothetical prices, replay or historical delivery assumed.

## Results

Each row compares the same original anchor forecast across groups. The first difference is mean natural log loss on matched games minus all other games, one vote per game. The second uses dates with both groups and averages each date's difference equally. Positive means higher prediction error among matched games. These values compare model performance across samples. No market score assigned to unmatched games.

| Season and outcome | Matched | Other games on matched dates | Games on other dates | Shared dates | Overall difference | Same-date difference | Range omitting one shared date |
|---|---:|---:|---:|---:|---:|---:|---:|
| 2023–24 home win | 73 | 19 | 1,308 | 5 | −0.00581 | −0.08779 | −0.12562 to −0.06042 |
| 2023–24 home −1.5 | 41 | 38 | 1,321 | 7 | +0.09743 | +0.21937 | +0.18220 to +0.25872 |
| 2023–24 Over 6.5 | 41 | 61 | 1,298 | 11 | −0.00160 | −0.00863 | −0.01633 to +0.00541 |
| 2024–25 home win | 90 | 20 | 1,288 | 4 | −0.00590 | +0.02589 | −0.06984 to +0.13785 |
| 2024–25 home −1.5 | 54 | 53 | 1,291 | 11 | +0.05735 | +0.02020 | −0.02880 to +0.07973 |
| 2024–25 Over 6.5 | 27 | 73 | 1,298 | 12 | +0.01836 | +0.04754 | +0.02851 to +0.06448 |

- All three 2024–25 moneyline comparisons changed direction under the same-date restriction. Only 19 matched and 20 other games shared four dates. Each range crossed zero.
- The largest anchor gap was the 2023–24 puck line. Matched loss was 0.71478 against 0.61735 elsewhere. The same-date gap stayed positive after each date deletion. Next separate contract eligibility from clock and archive coverage.
- On 2024–25 totals, all three forecasts had greater loss on matched games in both comparisons. The anchor overpredicted by 3.29 points in matched games and 3.51 in the complement. Similar average bias can coexist with different game-level errors.
- Across 18 comparisons, five changed direction between weighting schemes and nine same-date ranges crossed zero. The samples share games, teams and dates. Ranges measure sensitivity. No new statistical tests, multiplicity family, independent holdout or causal inference. Prior linked calendar inference and [club exclusions](2026-12-29-nhl-anchor-club-results.md) remain separate. No P&L or promotion.

| Output | Rows | SHA-256 |
|---|---:|---|
| [Counts, rates, bias, Brier and log loss](../reproduction/nhl-2026-12-04/anchor_coverage_cohorts.csv) | 90 | f4f78b84bbca76d03a6fbc3506cfe962d088708be57d8aa67d23e89115080fa5 |
| [Differences and sensitivity](../reproduction/nhl-2026-12-04/anchor_coverage_comparisons.csv) | 18 | ec19f19ce2ecb4df9c24b4b714bea70a175e2ce522e85d60e6cb1feb857f8ff4 |
| [Date differences](../reproduction/nhl-2026-12-04/anchor_coverage_dates.csv) | 150 | 5b7aee430a7597457366dd5bece0f42ae8ab73e99d0af42c3a65cddd724186cc |

## Live checks and constraints

[All 11 actual starts verified](../reproduction/nhl-2026-12-04/dec29_starts_0311.csv). GitHub receipt preceded the earliest conservative cutoff by 10 hours 32 minutes 32 seconds. The two final starts were 8:48 and 9:08 p.m. Central. No holdout grading. [Watch, gaps and receipts](2026-12-29-nhl-prospective-watch.md). December 30 remains 0/5 before the 3 p.m. Central opener.

Live SQLite SHA-256 changed to adef24db7efc549e09dc2eaf4f6a58f64e4200617f9e9ea2c05231e7e4f285d9. The market/model inventory stayed at 2,080 objects, SHA-256 91e3f64a8b0f748fb1244d361018ca5845504216caabe6417df9276759820ef8. The read-only screen again matched only the known generator. The original v0.1 registry and verified quote-time issuance cohort remain missing. Keep replay and dependent discovery blocked. Next [attribute same-date differences by original eligibility reason](2026-12-29-nhl-anchor-eligibility-protocol.md).

## Reproduction

From docs/research/reproduction/nhl-2026-12-04 with private sources mounted, ran the following. Eight focused checks passed before saving reports. All five means reconstructed within 1e−14. Independent date filtering reproduced all 18 log-loss comparisons and deletion ranges. The first start-ledger checks exposed a duplicate status key and newline normalization on raw NHL HTML. Separated HTTP and verification fields and checked original bytes without conversion. Both corrected checks passed.

```powershell
python registry_dec29_2230.py C:/Github/Sports-Betting/data/gambling.sqlite
python price_origin.py
python dec29_native.py "$HOME/Documents/ChatGPT/Gambling/outputs" C:/Github/Sports-Betting/data
python anchor_market.py "$HOME/Downloads/NHL_SEGMENT_CHAMPION_CHALLENGER_PACKAGE.zip" "$HOME/Documents/ChatGPT/Gambling/outputs"
python anchor_margin.py --save
python -m unittest test_anchor_coverage -q
python anchor_coverage.py --save
python dec29_close_clock.py "$HOME/Documents/ChatGPT/Gambling/outputs"
```

From repository root, `python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py"` passed 874 tests and `python -m unittest discover -s scripts/research -p "test_nhl*.py"` passed 34. Staged scope, local links, pregame ledger and `git diff --cached --check` passed. Registry audit command `python -m unittest discover -s tests -p "test_nhl*registry*audit.py" -q` passed ten tests. Verification completed at 9:16 p.m. Central.
