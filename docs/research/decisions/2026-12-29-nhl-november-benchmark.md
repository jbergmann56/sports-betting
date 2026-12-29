# What the 26-game November moneyline comparison establishes

December 29, 2026 from 6:11:44 a.m. Central. [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) starting at 02cb603a4dad35765b13f5b8f1fc3dc09cb451fd. Main a49a4a255f3df1a775e8b55cc466081980d8decd. [Protocol and prior knowledge](2026-12-29-nhl-november-benchmark-protocol.md) · [Pregame watch](2026-12-29-nhl-prospective-watch.md)

**Keep Day-0 unchanged.** All original V11 benchmark scores reproduce and all 26 recorded outcomes agree with official finals. The comparison is sensitive to which dates are represented and how heavily they count. No publication-time receipts were established. November remains separate from the [December comparison](2026-12-26-nhl-three-date-external-ml.md).

## Historical comparison

Count one home win indicator per physical game. November 21 contributed 14 games, November 22 five and November 23 seven. There were 15 home wins. Use archived Day-0 ML V1 (October 25), Week 8 Structural (the historical SegmentChampion challenger) and PuckCast v2.0 probabilities. All 52 paired records reconcile with the three game boards, the internal and external exports, and the official schedule. No dated MomentumNHL forecasts were present in the internal comparisons. Lower Brier and natural-log loss are better. Bias is average home probability minus observed home win rate in percentage points.

| Forecast | Brier, 26 games | Log loss | Bias | Brier, equal date weights | Brier difference vs Day-0, omit one date |
|---|---:|---:|---:|---:|---:|
| Day-0 | .240519 | .673847 | −3.73 | .239387 | 0 |
| PuckCast | .243284 | .680423 | −2.75 | .240428 | −.001692 to +.003893 |
| Week 8 | .245413 | .685014 | −3.74 | .244860 | +.004229 to +.005988 |

PuckCast overtakes Day-0 in both losses if November 21 is omitted. Week 8 trails under every single-date omission. Day-0's mean bias shifts from −3.73 to +0.36 points when the three dates have equal weight. The home win counts were 9/14, 2/5 and 4/7. This illustrates why the small aggregate gap is insufficient evidence for a promotion or a calibration adjustment.

## Comparison with separate pregame market receipts

[Raw capture lineage](2026-12-29-nhl-nov22-parity.md) rechecked from the pinned private SQLite snapshot. Matched the 19 November 21–22 games with two open, pregame, main-market Bovada moneyline prices. Normalize implied home probability by the sum for both sides. Exclude all seven November 23 games from every method here. The receipts predate package delivery, but the November 22 receipt follows that day's initial chat board. The comparison cannot measure simultaneous executable prices.

| Forecast | Brier, 19 games | Log loss | Brier, equal dates | Log loss, equal dates |
|---|---:|---:|---:|---:|
| Day-0 | .246099 | .686047 | .246394 | .686320 |
| Verified Bovada reference | .248103 | .691040 | .244811 | .683827 |
| PuckCast | .250432 | .695955 | .248701 | .693226 |
| Week 8 | .251037 | .698116 | .252215 | .699490 |

The market trails by .002004 Brier per game but leads by .001583 with equal date weights. With just two adjacent market dates, there is no reliable calendar-block uncertainty estimate. These are descriptive omissions of whole dates across already inspected historical records. No independent holdout, model selection, significance tests, multiple-testing claims, returns or sizing. No retrospective enrollment.

## Which timestamps and features survive audit?

- **November 21.** The November 20 19:24:14 UTC feed agrees with the later web board on both terms in 7/14 moneylines, 8/14 puck lines and 9/14 totals. All 45 positive model rows in the morning display match the package prices and rounded estimates. Exclude the later third-party price refresh. The construction script assigns 420000 plus row index. The 252 Week 8 rows claim a pasted API and November 18 feature date. Both are hardcoded. The board is labeled untimestamped web evidence.
- **Week 8 inputs.** Verified 358 games through November 19, then rebuilt team form, rest, prior-season and current strength and seven-day slope. November 20 had no games. For 21/28 teams the most recent game was November 19. All 28 ratings match the later cutoff, with maximum error below 4e-15 across checked features. Stopping on November 18 changes all 28 ratings by 0.00075 to 0.14041. Correct the research interpretation only. Preserve the historical labels and authorization.
- **November 22.** The 13:20:13 UTC feed falls between the early board and the linked replay. Both sides matched in one of five moneylines and four of five totals. No puck line matched. The alternate source was NHL Sharps. Never copy a receipt time onto a different board.
- **November 23.** The script assigns event IDs starting at 523000 and formats the runtime clock as the quote time on all 42 records. Its 13:24:33 UTC is 222.485 seconds after the thread's recorded completion at 13:20:50.515 UTC. The chat says 7:24 a.m. Central. This unresolved timing conflict prevents authentication. The quote ledger uses the hockey page while the score rows use the NHL page. Across all three dates, legacy Day-0 exports label the source BetUS while the evidence fields say Bovada. None of these labels creates a receipt.
- **PuckCast.** The three exports list 03:17 ET. In the V11 external SQLite database, all 26 publication timestamps are null and all evidence flags are ARCHIVED_TIMING_UNKNOWN. Recomputed each receipt_sha exactly from the sorted-key JSON of its own fixture board. The hashes identify those inputs and do not authenticate publisher responses.
- **Totals.** Rebuilt V15 Conditional Count V6 (October 22) from strictly earlier game histories of 358, 372 and 377 games and the stored feature inputs for each board. All 52 archived side distributions and means reproduce to within 9e-16. This is arithmetic verification only. No new forecast, verified pair or authorization.
- **Registry.** No literal match for the two known composite prefixes, segment_router, v0.1 or v0_1 in CSV, Python, Markdown, log or JSON members of the three nested packages. Exact frozen definitions, endpoints and dispatch are missing. The frozen replay and dependent discovery stay blocked. No prospective outcomes opened. Next check November 24's separate chat snapshots, publisher fixture and one official game against the saved raw response, keeping synthetic schedules excluded.

## Evidence and reproduction

Reopened the [Gambling training conversations](2026-12-29-nhl-original-training-sources.md) and used [NHL Betsheet OLD](https://chatgpt.com/c/6afdbaed-7a00-83ea-98a5-12a8db688a02) items e5d33fb5, 5fc63896 and 65902b63. The private extract NHL_NOV21_23_LINEAGE_20261229T121402Z/messages.json has SHA-256 f9bac81f1d341c583ef05e9009b0a83897c1687213c91b0946000dee26a8b450. All nine V11 fixture board, results and comparison files match the original nested members byte for byte.

- [Official November 18–24 schedule](https://api-web.nhle.com/v1/schedule/2026-11-18) received December 29 11:49:52 UTC, SHA-256 51a8d692b23f282933eefce5d77aa0f253b07d6e4ed360810407c6f2b63f9a91.
- V11 SHA-256 9a07e822a91341d8a4f48825e48bba278ca67a7af401f8a69953f88c35ef879a. Embedded external.sqlite 6cca430cd1b8639b555df8c81481aabd4d89ee041151eb268d5ba0bc19966ac7. The [verifier](../reproduction/nhl-2026-12-04/nov_benchmark.py) pins all three source archives, the raw private history via the prior verifier and the message extract.
- [Physical games and coverage](../reproduction/nhl-2026-12-04/nov_benchmark_games.csv) · [All metrics and omissions](../reproduction/nhl-2026-12-04/nov_benchmark_metrics.csv) · [Cutoff comparison](../reproduction/nhl-2026-12-04/nov_benchmark_cutoff.csv) · [Six tests](../reproduction/nhl-2026-12-04/test_nov_benchmark.py)

From the verifier directory, use the private inputs of the preceding audits plus this run's extracts.

```powershell
python nov_benchmark.py "$HOME/Documents/ChatGPT/Gambling/outputs" "$HOME/Downloads" C:/Github/Sports-Betting/data
```

The first run correctly stopped because the receipt hash had been applied directly to the schedule body. The verifier now checks the receipt first and pins the body to its recorded hash. Two successful runs produced identical CSV hashes. No data edits.

From repository root, `python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py"` passed 296 tests and `python -m unittest discover -s scripts/research -p "test_nhl*.py"` passed 34. Staged scope, local links, pregame ledger and `git diff --cached --check` passed. Registry audit command `python -m unittest discover -s tests -p "test_nhl*registry*audit.py" -q` passed ten tests. Verification completed at 6:20 a.m. Central.
