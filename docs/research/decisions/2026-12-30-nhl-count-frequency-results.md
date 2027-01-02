# Do NHL Over 6.5 forecasts improve on the previous season’s rate?

December 30, 2026 · 12:12:02 a.m. Central start. [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) base 75acdb5c3c6943a8a57096e77ff25682b43da2a0. Main a49a4a255f3df1a775e8b55cc466081980d8decd. [Plan and progress](nhl-plan-a-current-progress.md).

**Three models had lower average error in 2024–25, but none showed a statistically reliable advantage.** The prior-season Poisson model led on both measures. About 93.5% of its Brier improvement came from moving its average prediction closer to that season’s scoring rate. Its improvement on regular-season games partly disappeared in the playoffs.

## Evidence and chronology

Followed the [prespecified comparison](2026-12-29-nhl-count-frequency-protocol.md) c2b9830ec55ed5520500559c72f0eb8017ede68c2f895f1189dad52066856b5b. Revisited [Gambling cleanup and progress conversations and the archived NHL Model](2026-12-29-nhl-original-training-sources.md). Reproduced the five chronological fits from package cf369649bcd18e23375f5903d1bcb89d38db06e0208b00d4a5539d344913ab96 and 18 original summaries to within 5.1e−11. Reproduced all six [ranking reports](2026-12-29-nhl-count-ranking-results.md), including [2,798 forecasts](../reproduction/nhl-2026-12-04/count_ranking_games.csv) aa8b79e9ea7564255456546312d33bae0bc1fb72d149a8c543e7135661f01baf.

Both clubs’ official records agree on all 4,198 physical games, including playoffs, overtime and shootouts. [Club receipts](../reproduction/nhl-2026-12-04/gs_v13_receipts.json) db8a42eca28e8302457b2dcd2aa72cb4427f78160dd719ce116d5d0c42b9929e. The exact prior-season proportions reproduce the rounded rate column of [the original forecast ledger](../reproduction/nhl-2026-12-04/structural_anchor_games.csv) 62cb4891bef695b15355da6ba5cd6d1eb697d682a79d5e5b1a041ae5f066e237 within 5.01e−11.

- Through June 13, 2023, 676/1,400 games reached seven goals. Used 48.29% for every 2023–24 game. Forward validation ran October 10 to June 24, with 633/1,400 Overs across 38 Monday weeks.
- Through June 24, 2024, those 633/1,400 games set the next benchmark at 45.21%. The original 2025 final test ran October 4 to June 17, with 599/1,398 Overs (42.85%) across 37 weeks. Both seasons have since been inspected. No new holdout claim, exclusions or current-season adjustment to the benchmark.
- STRUCT denotes Poisson and TIE includes a regulation tie adjustment. NHL-COUNT-{STRUCT,TIE}-{EXP,ONE}-v1 uses expanding history from 2021–22 or the preceding season only, fitted through the previous season with earlier dates for form. The historical Anchor_probability is descriptive. These later research models are separate from issued Day-0 and V15.

## Paired results

Differences subtract the constant benchmark. Negative favors the model. Bias is predicted minus observed in percentage points. Baseline Brier and natural log loss were 0.248653 and 0.690452 in 2023–24, then 0.245444 and 0.684014 in 2024–25.

| Season | Forecast | Mean | Bias | Brier difference | Log loss difference |
|---|---|---:|---:|---:|---:|
| 2023–24 | Anchor | 48.39% | +3.17 | −0.000327 | −0.000669 |
| | STRUCT EXP | 44.22% | −1.00 | −0.001335 | −0.002688 |
| | STRUCT ONE | 44.76% | −0.45 | −0.001836 | −0.003709 |
| | TIE EXP | 46.59% | +1.38 | −0.001247 | −0.002507 |
| | TIE ONE | 47.14% | +1.93 | −0.001492 | −0.003004 |
| 2024–25 | Anchor | 46.35% | +3.50 | +0.002011 | +0.004048 |
| | STRUCT EXP | 43.40% | +0.56 | −0.000525 | −0.001066 |
| | STRUCT ONE | 42.29% | −0.56 | −0.000567 | −0.001139 |
| | TIE EXP | 45.77% | +2.92 | +0.000301 | +0.000600 |
| | TIE ONE | 44.64% | +1.79 | −0.000273 | −0.000550 |

In 2024–25 we clustered paired game losses by Monday week, using G/(G−1) and two-sided t intervals with 36 degrees of freedom. All eight unadjusted 95% intervals contain zero. Raw p values ranged from 0.445 to 0.601. All eight Holm-adjusted p values were 1.00 at a 5% family threshold. STRUCT ONE scored 0.244877 and 0.682875. Its respective differences had intervals [−0.002714, +0.001581] and [−0.005518, +0.003241]. No independence assumed within a week. The calculation does not address dependence across weeks or past use of these seasons.

Omitting one week at a time never changed the sign for any count variant in either season on either metric. The descriptive anchor changed sign twice on each metric in 2023–24. STRUCT ONE’s 2024–25 Brier difference ranged from −0.000968 to −0.000175 across omissions. The omission range tests sensitivity to individual weeks, not sampling uncertainty.

The 2024–25 STRUCT ONE Brier change equals the change in squared average bias (−0.0005295) plus prediction variance (+0.0002181) minus twice prediction-outcome covariance (2 × 0.0001276). The remaining improvement after the bias term was only 0.000037. Regular-season and playoff contributions were −0.001189 and +0.000623, respectively, from 1,312 and 86 games. In 2023–24 both contributions favored the model (−0.001269 and −0.000568 from 1,312 and 88). The phase reversal motivates a [fixed follow-up](2026-12-30-nhl-count-phase-protocol.md).

## Reproduction and controls

| File | Rows | SHA-256 |
|---|---:|---|
| [Bias and decomposition](../reproduction/nhl-2026-12-04/count_frequency_summary.csv) | 10 | d8dd441969c584af7733f000e6fd12679940ecf1fd04e4939d45e8a5d16afccb |
| [Scores and intervals](../reproduction/nhl-2026-12-04/count_frequency_scores.csv) | 20 | 5d7a7085dcd792e4dbb4b6ed25b93b2b781c0c3bb616968509845bab2f3216fe |
| [Week omissions](../reproduction/nhl-2026-12-04/count_frequency_weeks.csv) | 750 | d1d61edb015b70605e3dec85cf22c4bba2e3110e4b67e4debe407af54a472925 |
| [Phase contributions](../reproduction/nhl-2026-12-04/count_frequency_phases.csv) | 40 | 34e73183389d5276aee35c0825b71616da1e17e38e35bde312e8723af716c0b4 |

A second calculation using grouped weekly residual sums and their sample standard deviation confirmed the paired scores, p values and interval upper bounds. The first diagnostic print used a conflicting pandas attribute for observed counts. Selecting the column explicitly returned 633 and 599 without changing any results.

[Prospective watch](2026-12-29-nhl-prospective-watch.md). December 30 remains 0/5 ahead of the 3 p.m. Central opener. All 16 prospective pairs remain sealed. SQLite SHA-256 c96818a1e8adf578798e9ac5c47c15cb18b7c9eef971fd8c939bcab7a8a8539f. The 2,080 market/model objects reproduced inventory 91e3f64a8b0f748fb1244d361018ca5845504216caabe6417df9276759820ef8. Only the known generator matched. Original v0.1 rules and historical issuance evidence remain absent. Leave replay and discovery blocked. Preserve Day-0, existing authorizations, probabilities, app and sizing. No P&L or promotion. The records supply no evidence of a market advantage.

From docs/research/reproduction/nhl-2026-12-04 with private inputs the following checks passed, including eight focused tests before saving reports.

```powershell
python registry_dec29_2230.py C:/Github/Sports-Betting/data/gambling.sqlite
python price_origin.py
python dec29_native.py "$HOME/Documents/ChatGPT/Gambling/outputs" C:/Github/Sports-Betting/data
python anchor_market.py "$HOME/Downloads/NHL_SEGMENT_CHAMPION_CHALLENGER_PACKAGE.zip" "$HOME/Documents/ChatGPT/Gambling/outputs"
python anchor_ranking.py --save
python count_distribution.py "$HOME/Documents/ChatGPT/Gambling/outputs"
python count_tie.py
python count_ranking.py --save
python count_frequency.py
python -m unittest test_count_frequency -q
python count_frequency.py --save
```

From repository root, `python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py" -q` passed 922 tests and `python -m unittest discover -s scripts/research -p "test_nhl*.py" -q` passed 34. Staged scope, local links, pregame ledger and `git diff --cached --check` passed. Registry audit command `python -m unittest discover -s tests -p "test_nhl*registry*audit.py" -q` passed ten tests. Verification completed at 12:17 a.m. Central.
