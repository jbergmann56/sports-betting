# When the 133 matched NHL moneylines were captured

**On 17 of 19 dates, all selected prices came from one archived Bovada response per date.** All 133 prices preceded their own scheduled starts, bookmaker starts and recorded cutoffs. Of those, 129 also preceded the first scheduled game on their NHL date. Four later games on December 2, 2023 only qualify at their individual deadlines.

The May 7 and 8, 2025 playoff dates that contributed 71.2% of Anchor's 2024–25 Brier gap used **one response for all four games**. The archive captured it May 7 at 12:49:52 UTC. Those two dates share a price source, and the May 8 quotes had an extra day of lead time. The prior weekly omission removed both together. Historical forecast issue times remain unverified. This audit cannot establish a live pricing advantage.

## Two dates with mixed captures

- **December 2, 2023.** Tampa Bay at Dallas and Chicago at Winnipeg came from the 08:35:09 UTC capture. The first start was 19:00 UTC. A second capture at 20:14:59 UTC supplied Rangers at Nashville, Islanders at Florida, Buffalo at Carolina and Boston at Toronto. The later group's mean scheduled start was 210 minutes later and its mean capture 559.87 minutes later, shortening the average lead by 349.87 minutes.
- **December 27, 2024.** Seven games came from the 21:59:46 UTC capture, including all four earliest games. Colorado at Utah came from 22:20:26 UTC. Both captures preceded the first scheduled start at 00:00 UTC December 28. The later group's mean start was 120 minutes later and mean capture 5.17 minutes later, increasing lead by 114.83 minutes.

The 19 dates used 19 distinct response hashes. The two mixed dates each added a second response. October 9–10, 2024 shared one response across dates, as did May 7–8, 2025. A common capture only describes the selected contracts. Some dates lack prices for other scheduled games.

## Lead times

Lead means scheduled game start minus archive capture. For each date, subtract the earliest group's mean from the later group's mean. The lead difference equals the difference in scheduled starts minus the difference in capture times. All times below are minutes, rounded separately. Each date has equal weight in the last three columns.

| Season and phase | Dates | One response per date | Games before first / selected | Start spacing | Capture difference | Lead difference |
|---|---:|---:|---:|---:|---:|---:|
| 2023–24 regular | 6 | 5 | 50 / 54 | 130.83 | 93.31 | 37.52 |
| 2023–24 playoffs | 2 | 2 | 4 / 4 | 105.00 | 0.00 | 105.00 |
| 2024–25 regular | 9 | 8 | 71 / 71 | 166.17 | 0.57 | 165.59 |
| 2024–25 playoffs | 2 | 2 | 4 / 4 | 150.00 | 0.00 | 150.00 |
| All | 19 | 17 | 129 / 133 | 146.87 | 29.74 | 117.13 |

Across individual games the 52 earliest quotes had a median lead of 63.53 minutes, ranging from 16.82 to 2,050.13. The 81 later games had a median of 196.82 minutes, ranging from 46.82 to 2,200.13. These game medians use a different weighting from the paired date averages. The recorded cutoff was the game's own scheduled start for 57 contracts and an earlier slate deadline for 76. The [game ledger](../reproduction/nhl-2026-12-04/ml_capture_timing_games.csv) preserves the three lead times in seconds.

## Reproduction and boundaries

Followed the [previously specified audit](2027-01-01-nhl-ml-playoff-influence.md#next-comparison), SHA-256 50f5f14c359437db6a8035f816ac834fd75fac444a9a16d429ef080852216184. Reopened [Cleanup NHL Dataset Modeling, Continue NHL Model Progress and archived NHL Model](2026-12-29-nhl-original-training-sources.md). Rebuilt the schedule from NHL-ML-DIRECT-V3-2026-10-07. Rechecked retained raw Bovada responses, archival receipts, URLs, capture and retrieval times, event, market, outcome and price IDs and both prices against the original selected editions. Archive capture is distinct from later retrieval, the bookmaker's last update and forecast issuance.

Preserved [the original cohort](2027-01-01-nhl-ml-matched-starts.md#coverage-and-exclusions). Of 202 scheduled games on 30 dates, 39 had no verified moneyline and 30 priced games were on 11 dates missing one comparison group. Earliest start uses the full schedule. The original Anchor_probability fits end in 2023 for development and 2024 for the previously inspected test. NHL-ANCHOR-PRIOR-v1 and NHL-ANCHOR-UPDATE-v1 remain separate research recalibrations. No new fitting, price selection, forecast pairing, native outcome access or promotion. The historical moneyline archive cannot certify a contemporaneous Grand Salami board.

An independent pass compared every first and later game pair within each date using UTC seconds. It reproduced all 133 game clocks, 19 date comparisons and nine summaries, including lead distributions. This is a descriptive timing audit. No estimated forecast improvement, confidence intervals, significance tests or model search. Reused responses must remain clustered. No change to the frozen authorizations, Kelly, cash or daily app.

## Artifacts

[Run report and commands](2026-12-29-nhl-prospective-watch.md#january-1-moneyline-capture-timing). SHA-256 uses LF for repository text.

- [Selected contracts](../reproduction/nhl-2026-12-04/anchor_market_pairs.csv) 79b2cf2195be4d63db9059fd9b5711ac36a136b6863b4018a50c34f2ac8cb419
- [Verified editions](../reproduction/nhl-2026-12-04/edition_market_pairs.csv) c01d044e0fd7a91fc0f2ea065faea65f1b85bf35bd840b3ddb80929848b227fb
- [Calculation](../reproduction/nhl-2026-12-04/ml_capture_timing.py) e4e03807c22059b81235b4d296772b0ed9d1434720054fd7f2f859bfee354401
- [Fixtures](../reproduction/nhl-2026-12-04/test_ml_capture_timing.py) cebf3b2f246dba83b5cd92c5782aa1a5fdae5c678463aa8616c2ff02bcbb5ce6
- [Summary](../reproduction/nhl-2026-12-04/ml_capture_timing.csv) 71aea65a3c1da3d3bbaca38b6cd88286f81604e895783528c89a8153b86e67dc
- [Dates](../reproduction/nhl-2026-12-04/ml_capture_timing_days.csv) cb026fb25f3f8deb1ce04c41c093036b76780f4a871ec4c0dd6121e9a5a8c1fd
- [Games](../reproduction/nhl-2026-12-04/ml_capture_timing_games.csv) 7b8df4725f3df1d9b4cb770beb5c93e533d2703343c191657dc24e37da150c86

## Next comparison

Measure how the 19 historical date comparisons change when a response spans two dates. Keep all selected contracts. Report each model's mean first-minus-later Brier and log-loss gaps relative to Bovada by season, first with equal date weights and then with equal weights for connected sets of dates sharing responses. Include both mixed dates as intact units. Omit each connected set once. Record date and game counts and sign changes. No price replacement, selection or prospective results.
