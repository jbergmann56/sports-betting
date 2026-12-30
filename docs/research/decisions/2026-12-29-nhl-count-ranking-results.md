# NHL Over 6.5 performance across four goal-count variants

December 29, 2026. Started 11:42:01 p.m. Central. [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) at faffe953c54d0598468c369fd498a65429a3ce1f and main a49a4a255f3df1a775e8b55cc466081980d8decd. [Progress and overnight summary](nhl-plan-a-current-progress.md).

**All four count variants had lower Brier score and log loss than the historical structural anchor in both seasons.** The Poisson forecast trained on just the preceding season had the lowest error in each. In 2024–25 it ranked the Over game higher in 51.26% of eligible pairs. Better probability estimates can still offer little help choosing between games. This comparison does not establish an advantage over issued Day-0, V15 or market prices.

## Inputs and chronology

Revisited [Gambling cleanup and progress chats and archived NHL Model](2026-12-29-nhl-original-training-sources.md). Followed the [fixed count ranking plan](2026-12-29-nhl-count-ranking-protocol.md), SHA-256 8d5a708a0d3566b46363889622171e4cd3db229b3948790a5ceb892c29efc9cf. Reverified the original model package cf369649bcd18e23375f5903d1bcb89d38db06e0208b00d4a5539d344913ab96, five chronological fits, 18 summaries within 5.1e−11, and the [anchor rankings](2026-12-29-nhl-anchor-ranking-results.md). Used the frozen [seasonal ledger](../reproduction/nhl-2026-12-04/anchor_season_games.csv) d282cfe1b955ec1eb2ba4368785b56dbba49f2cb9106e9d53ee4abe9ed37136d.

Reproduced the [count fits](../reproduction/nhl-2026-12-04/count_forward_fits.json) 7ef5b924075f95c3de63cc49f2ad94c866b926eacc1da0ffb477e5daaf72986b and [historical means](../reproduction/nhl-2026-12-04/count_distribution_rates.csv) d12a5aadd7b451a8dadeca47fa6d97f493a6b71735d5a48b52ac8e8e6cab345d. NHL-COUNT-STRUCT-EXP-v1 expands from 2021–22. NHL-COUNT-STRUCT-ONE-v1 uses the preceding season only. Both stop training at the prior season and use earlier league dates for form. NHL-COUNT-TIE-EXP-v1 and NHL-COUNT-TIE-ONE-v1 use the respective means and the [frozen regulation tie adjustment](2026-12-29-nhl-count-tie-results.md), predictions fa1d3878bca82c87f28dd709c5e0e35d4c4ff00a23691a6b037463c8198f2c78. Compared with Anchor_probability.

Checked dates, weeks, event identities and official final scores in both club records including overtime and shootouts. Summed final goal probabilities from seven through 80 with the tail bounded below 1e−12. Maximum difference from one minus the probability of zero through six was 1.39e−15. Only a 3–3 regulation tie crosses this threshold when adding the deciding goal. The independent check recomputed every probability using factorials and this tie term. No inferred price or historical issuance.

## Full-season scores

The observed Over 6.5 rates were 45.21% and 42.85%. Lower Brier score and natural log loss are better. Ranking compares two games from the same date with opposite outcomes. The Over game should receive the higher probability. Exact ties get half credit. The last two columns weight every eligible pair or every eligible date equally.

| Season and model | Predicted | Brier | Log loss | By pair | By date |
|---|---:|---:|---:|---:|---:|
| 2023–24 anchor | 48.39% | 0.248326 | 0.689783 | 54.15% | 51.20% |
| Poisson expanding | 44.22% | 0.247318 | 0.687765 | 53.12% | 54.19% |
| Poisson prior season | 44.76% | 0.246817 | 0.686743 | 55.08% | 56.13% |
| Tie expanding | 46.59% | 0.247406 | 0.687945 | 53.12% | 54.19% |
| Tie prior season | 47.14% | 0.247161 | 0.687448 | 55.08% | 56.13% |
| 2024–25 anchor | 46.35% | 0.247455 | 0.688062 | 49.80% | 49.07% |
| Poisson expanding | 43.40% | 0.244919 | 0.682948 | 51.33% | 50.76% |
| Poisson prior season | 42.29% | 0.244877 | 0.682875 | 51.26% | 50.88% |
| Tie expanding | 45.77% | 0.245744 | 0.684614 | 51.33% | 50.76% |
| Tie prior season | 44.64% | 0.245171 | 0.683464 | 51.26% | 50.88% |

- **Coverage.** All 1,400 games from October 10, 2023 to June 24, 2024 and 1,398 from October 4, 2024 to June 17, 2025 entered each score including playoffs. Zero exclusions. Ranking used 2,856 pairs on 170 of 232 dates, then 2,745 pairs on 167 of 224 dates. The remaining 62 and 57 dates lacked opposite outcomes. One anchor tie in 2023–24. No other eligible ties.
- **Ordering.** The prior-season Poisson forecast disagreed with the anchor on 1,101 eligible pairs in the first season and 704 in the second. Tie adjustments did not change any ordering versus their Poisson parents. The earlier [exact count benefit](2026-12-29-nhl-count-tie-results.md) did not carry over to Over 6.5. Tie adjustment increased Brier error and log loss in each full-sample comparison with its own parent.
- **Sensitivity.** Omitted each of 38 and 37 Monday weeks without retraining. All four variants retained lower error than the anchor in both metrics throughout. The prior-season Poisson minus anchor log-loss difference ranged from −0.004072 to −0.001731 and then −0.006394 to −0.004024. Its 2024–25 pooled ranking improvement ranged from 0.95 to 1.89 percentage points. Expanding Poisson ranked worse than the anchor by pair and better by date in 2023–24. Pairs overlap and the omission ranges are descriptive. Both seasons were previously inspected. No new significance tests or claims of independent validation.

## Evidence and decision

| Output | Rows | SHA-256 |
|---|---:|---|
| [Paired games](../reproduction/nhl-2026-12-04/count_ranking_games.csv) | 2,798 | aa8b79e9ea7564255456546312d33bae0bc1fb72d149a8c543e7135661f01baf |
| [Dates](../reproduction/nhl-2026-12-04/count_ranking_dates.csv) | 2,280 | a1d9e900ca5814a2335a3042e4a966291fe34b8169040efd19e915dfdb92b7aa |
| [Scores](../reproduction/nhl-2026-12-04/count_ranking_summary.csv) | 10 | 75da5ec76ff6e5a06edb837b1878123ddea26e84879a14dba610a64a5fd8f2fb |
| [Ordering](../reproduction/nhl-2026-12-04/count_ranking_ordering.csv) | 2,736 | 30a92ec98040451be4e3fc07063a63481f4840b5c4841b6843b0fa5d6337b09e |
| [Paired differences](../reproduction/nhl-2026-12-04/count_ranking_differences.csv) | 462 | 4ccc31949d604b025d155a206b75ef63b4e3a72930501c0c34ae0bc67e5dbcdf |
| [Weekly sensitivity](../reproduction/nhl-2026-12-04/count_ranking_ranges.csv) | 12 | 657a29729f9b85bdb143f544de95b285e8dade4a661eeb37fb585906fe83362b |

[Prospective watch](2026-12-29-nhl-prospective-watch.md). December 30 remains 0/5 ahead of the 3 p.m. Central opener. All 16 prospective pairs remain sealed. SQLite SHA-256 c96818a1e8adf578798e9ac5c47c15cb18b7c9eef971fd8c939bcab7a8a8539f. The 2,080 market/model objects reproduced inventory 91e3f64a8b0f748fb1244d361018ca5845504216caabe6417df9276759820ef8. Only the known generator matched. Original v0.1 rules and historical issuance evidence remain absent. Leave replay and discovery blocked. Preserve Day-0, existing authorizations, probabilities, app and sizing. No P&L or promotion. Next [compare with the previous season’s actual frequency](2026-12-29-nhl-count-frequency-protocol.md).

From docs/research/reproduction/nhl-2026-12-04 with private inputs the following checks passed, including eight focused tests before saving reports.

```powershell
python registry_dec29_2230.py C:/Github/Sports-Betting/data/gambling.sqlite
python price_origin.py
python dec29_native.py "$HOME/Documents/ChatGPT/Gambling/outputs" C:/Github/Sports-Betting/data
python anchor_market.py "$HOME/Downloads/NHL_SEGMENT_CHAMPION_CHALLENGER_PACKAGE.zip" "$HOME/Documents/ChatGPT/Gambling/outputs"
python anchor_ranking.py --save
python count_distribution.py "$HOME/Documents/ChatGPT/Gambling/outputs"
python count_tie.py
python -m unittest test_count_ranking -q
python count_ranking.py --save
```

From repository root, `python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py" -q` passed 914 tests and `python -m unittest discover -s scripts/research -p "test_nhl*.py" -q` passed 34. Staged scope, local links, pregame ledger and `git diff --cached --check` passed. Registry audit command `python -m unittest discover -s tests -p "test_nhl*registry*audit.py" -q` passed ten tests. Verification completed at 11:47 p.m. Central.
