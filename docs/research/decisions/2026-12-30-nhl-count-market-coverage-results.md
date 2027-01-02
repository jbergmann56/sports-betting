# How well did game-specific forecasts work outside the 68 archived totals?

December 30, 2026 · Started 5:42:07 a.m. Central. [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) at 075ae4c64c2eb8a64fd15d1be2c78363eb15aac9. Main a49a4a255f3df1a775e8b55cc466081980d8decd. [Progress and overnight summaries](nhl-plan-a-current-progress.md).

**The models still assigned higher Over probabilities to games that went Over on average, but the benefit was much smaller in 2024–25.** On the 1,298 games that season on dates with no verified 6.5 contract, the improvement over each model’s own daily average ranged from 0.000017 to 0.000104 in Brier score. The corresponding improvement a season earlier was 0.000631 to 0.000909. Only the direction carried over consistently in the complete samples. A single omitted week could reverse the later result for every variant.

## Population and safeguards

Applied the [fixed coverage plan](2026-12-30-nhl-count-market-coverage-protocol.md) c426ee4be5aaecd2e0898e37e3ba8e959f03f584a1c774a02402bdf4dec0bd1f. Reopened [Gambling cleanup, model progress and archived NHL Model](2026-12-29-nhl-original-training-sources.md). Verified five chronological fits and 18 historical summaries within 5.1e−11 from cf369649bcd18e23375f5903d1bcb89d38db06e0208b00d4a5539d344913ab96. Reproduced [326 contracts](../reproduction/nhl-2026-12-04/anchor_market_pairs.csv) 79b2cf2195be4d63db9059fd9b5711ac36a136b6863b4018a50c34f2ac8cb419, [2,798 game predictions](../reproduction/nhl-2026-12-04/count_ranking_games.csv) aa8b79e9ea7564255456546312d33bae0bc1fb72d149a8c543e7135661f01baf and all three [variance reports](2026-12-30-nhl-count-market-variance-results.md) against their pinned hashes.

Retained every game, including overtime and shootouts. Applied the same binary threshold of seven or more goals throughout. The 68 verified contracts come from archived Bovada Over and Under 6.5 sides, with captures before cutoff. No price, line or original forecast issuance inferred for the 2,730 other games. Same date means the NHL league date, independent of UTC capture date. No December–January prospective outcomes.

The 2023–24 development games use training through 2022–23. The previously inspected holdout_2025 games use training through 2023–24. NHL-COUNT-STRUCT-EXP-v1 expands from 2021–22. NHL-COUNT-STRUCT-ONE-v1 uses only the preceding season. NHL-COUNT-TIE-EXP-v1 and NHL-COUNT-TIE-ONE-v1 apply the frozen regulation-tie adjustment to the respective means. Form uses earlier dates. These reconstructions remain separate from issued Day-0 forecasts and the final V15 Count V6 fit that includes holdout_2025.

| Season | Group | Games | Dates | Both outcomes | Singleton dates | Weeks |
|---|---|---:|---:|---:|---:|---:|
| 2023–24 | Verified contracts | 41 | 13 | 5 | 5 | 8 |
| | Other games on those dates | 61 | 11 | 9 | 0 | 8 |
| | Dates without verified contracts | 1,298 | 219 | 159 | 32 | 38 |
| | Full season | 1,400 | 232 | 170 | 32 | 38 |
| 2024–25 | Verified contracts | 27 | 13 | 4 | 6 | 7 |
| | Other games on those dates | 73 | 12 | 9 | 2 | 6 |
| | Dates without verified contracts | 1,298 | 211 | 155 | 32 | 37 |
| | Full season | 1,398 | 224 | 167 | 33 | 37 |

## What the daily average explains

Each reference assigns the model’s mean predicted probability to every game in the same group on the same date. Center probabilities and outcomes by group and date. A positive covariance means higher probabilities tended to align with Overs. Subtract twice that covariance from the probability variance to obtain the change in Brier score versus the reference. Lower is better. Equal game weights retain singleton dates at zero change. Recompute means across all games for the full season comparison.

**Values below use 1,000 times the original units.** Ranges cover all four variants. Every full-sample covariance was positive and every full-sample Brier change was negative. These comparisons measure the value of differentiating games. No market comparison is possible for the unverified games.

| Season | Group | Covariance | Probability variance | Brier change |
|---|---|---:|---:|---:|
| 2023–24 | Verified | 0.186 to 0.243 | 0.089 to 0.139 | −0.394 to −0.235 |
| | Same date, other games | 1.248 to 1.339 | 0.231 to 0.283 | −2.442 to −2.219 |
| | Other dates | 0.430 to 0.599 | 0.229 to 0.289 | −0.909 to −0.631 |
| | Full season | 0.488 to 0.643 | 0.226 to 0.288 | −0.998 to −0.749 |
| 2024–25 | Verified | 0.406 to 0.551 | 0.044 to 0.048 | −1.056 to −0.765 |
| | Same date, other games | 1.022 to 1.272 | 0.184 to 0.312 | −2.231 to −1.860 |
| | Other dates | 0.099 to 0.111 | 0.115 to 0.184 | −0.104 to −0.017 |
| | Full season | 0.157 to 0.175 | 0.119 to 0.190 | −0.227 to −0.128 |

The 134 other games on dates with a verified market showed the largest gains. Removing the week of October 7, 2024 reversed both covariance and Brier improvement in that 73-game later subset for all four methods. In the 41-game earlier verified subset both signs reversed twice in eight omissions for every method. Neither sign reversed in the 61-game earlier same-date group or 27-game later verified group.

### Other dates and full schedules

Removed one entire covered week at a time. Ranges below show Brier changes multiplied by 1,000. Reversals refer to a change from improvement to deterioration. Covariance stayed positive in all these omissions. No missing denominators.

| Season | Variant | Other dates range | Reversals | Full season range | Reversals |
|---|---|---:|---:|---:|---:|
| 2023–24 | STRUCT EXP | −0.796 to −0.488 | 0/38 | −0.907 to −0.621 | 0/38 |
| | STRUCT ONE | −1.072 to −0.737 | 0/38 | −1.151 to −0.819 | 0/38 |
| | TIE EXP | −0.804 to −0.493 | 0/38 | −0.917 to −0.627 | 0/38 |
| | TIE ONE | −1.083 to −0.744 | 0/38 | −1.163 to −0.828 | 0/38 |
| 2024–25 | STRUCT EXP | −0.182 to +0.124 | 12/37 | −0.282 to +0.002 | 1/37 |
| | STRUCT ONE | −0.226 to +0.040 | 1/37 | −0.341 to −0.097 | 0/37 |
| | TIE EXP | −0.182 to +0.128 | 12/37 | −0.284 to +0.004 | 2/37 |
| | TIE ONE | −0.228 to +0.042 | 1/37 | −0.345 to −0.097 | 0/37 |

Reconciled the verified groups against the prior terms through every weekly omission. Full-date covariance, variance and Brier differences equal the game-weighted subgroup contributions plus the differences between group means within shared dates, to 1e−12. On 11 shared dates in 2023–24 that last term contributed −0.051 to −0.048 to the season Brier change in the scaled units above. Across 12 dates in 2024–25 it contributed −0.012 to +0.019. Directly averaging the subgroup results would miss this term.

These omissions share games and training inputs. No independent replications, tests of significance, new model selection or claims of market advantage. Next [quantify week-cluster uncertainty with simultaneous intervals](2026-12-30-nhl-count-coverage-intervals-protocol.md).

## Reproduce and continue

[Implementation](../reproduction/nhl-2026-12-04/count_market_coverage.py) and [tests](../reproduction/nhl-2026-12-04/test_count_market_coverage.py). SQLite 74b160ab38ba97b1ab8c9246f1f122c13a01e053437c0b8fd0069d6c0602eefb. Reverified the pinned 2,080-object registry snapshot. [Live monitor and receipts](2026-12-29-nhl-prospective-watch.md). Keep all 21 prospective pairs sealed. Original dispatch and historical issuance remain unresolved. Keep v0.1 and dependent discovery blocked. No change to Day-0, original authorizations, sizing or the daily app. No cash P&L evaluation.

| Output in original units | Rows | SHA-256 |
|---|---:|---|
| [Group results and omitted weeks](../reproduction/nhl-2026-12-04/count_market_coverage_scores.csv) | 748 | d78c609c5e97a783a380bb2ea37d3241fc0b8978e5e6aafe39fd4d72871f5cbf |
| [Sensitivity ranges](../reproduction/nhl-2026-12-04/count_market_coverage_ranges.csv) | 96 | c159083a9c8a6950bddab6e16d7b4cae8a0ecb0e29b418f6507f2ab9d8e1a2cb |
| [Reconciliation of full dates to subgroups](../reproduction/nhl-2026-12-04/count_market_coverage_bridge.csv) | 308 | 5054009263a5422c4d818292b1c2c201f1c169a59cda4f630f713213a5989241 |

From docs/research/reproduction/nhl-2026-12-04 with private sources, these commands passed. Eight focused tests preceded saving results. Independently checked all 1,152 rows using population variance, covariance, direct squared-error differences and reconciliation of the subgroup sums.

```powershell
python registry_dec29_2230.py C:/Github/Sports-Betting/data/gambling.sqlite
python price_origin.py
python dec29_native.py "$HOME/Documents/ChatGPT/Gambling/outputs" C:/Github/Sports-Betting/data
python anchor_market.py "$HOME/Downloads/NHL_SEGMENT_CHAMPION_CHALLENGER_PACKAGE.zip" "$HOME/Documents/ChatGPT/Gambling/outputs"
python anchor_ranking.py --save
python count_distribution.py "$HOME/Documents/ChatGPT/Gambling/outputs"
python count_tie.py
python count_ranking.py --save
python count_frequency.py --save
python count_phase.py --save
python dec30_export.py "$HOME/Documents/ChatGPT/Gambling/outputs"
python count_market.py --save
python count_market_dates.py --save
python count_market_variance.py --save
python -m unittest test_count_market_coverage -q
python count_market_coverage.py --save
```

From repository root, `python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py" -q` passed 1006 tests and `python -m unittest discover -s scripts/research -p "test_nhl*.py" -q` passed 34. Staged scope, local links, pregame ledger and `git diff --cached --check` passed. Registry audit command `python -m unittest discover -s tests -p "test_nhl*registry*audit.py" -q` passed ten tests. Verification completed at 5:47 a.m. Central.
