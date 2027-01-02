# How much does the choice of moneyline input change the V13 aggregate forecast?

December 29, 2026, 1:48-1:52 a.m. Central. [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) base d96e48d1f47b5a15930bea3de32251daf63aff02, main a49a4a255f3df1a775e8b55cc466081980d8decd. [Protocol](2026-12-29-nhl-gs-bovada-protocol.md) SHA-256 a0c83b35c89474d205fbe5a42dda4f47c15724271f73ab20ceb986a90fa77ea9.

**No model change.** Bovada inputs improved average V13 loss relative to the original SportsbookReview (SBR) inputs on these 13 dates. The unconditioned pooled distribution scored better than either version on all three measures. This sample has seven calendar weeks and ten distinct primary responses. Withhold statistical tests, multiplicity adjustments and research tiers under the 12-week rule. The results cannot support a promotion or an inference about profitability.

## Model comparison

One observation per league date. [Losses](../reproduction/nhl-2026-12-04/gs_v13_bovada_losses.csv) use the [earlier scoring definitions](2026-12-29-nhl-gs-margin-protocol.md). Lower is better. No tied dates, so the conditional home log score includes all 13. Four home aggregate wins. Official results include the overtime and recorded shootout goals. Historical bookmaker grading terms remain unverified.

| Mean loss | Original SBR | Bovada | Pooled | Bovada minus SBR | Bovada minus pooled |
|---|---:|---:|---:|---:|---:|
| Ranked probability | 4.50037 | 4.36370 | 4.05761 | -0.13667 | +0.30609 |
| Three-way Brier | .66095 | .63172 | .57372 | -.02923 | +.05800 |
| Decisive log | .87644 | .84173 | .76610 | -.03471 | +.07563 |

The two V13 input editions gave identical forecasts on seven dates. On each score Bovada was better on five dates and worse on one. The [178-date study](2026-12-29-nhl-gs-margin-results.md) ranked the original V13 ahead of pooled on average. Restricting to this small subset already reverses that ordering with the original inputs. Changing source and observation time together cannot isolate a bookmaker effect.

## Magnitude and timing

[Paired dates](../reproduction/nhl-2026-12-04/gs_v13_bovada_dates.csv) report changes in all three probabilities, expected home margin, full-distribution total variation and per-date ranges over complete Bovada captures. The mean absolute change in home win probability was 1.40 percentage points. Mean signed changes were -0.434 points home, +0.085 tie and +0.349 away. The average expected margin fell by 0.087 goals with a mean absolute change of 0.266. Average total variation distance was 0.01517, maximum 0.06409.

| Date | Games | Bin changes | Editions | SBR home % | Latest complete Bovada home % | Bovada range % |
|---|---:|---:|---:|---:|---:|---:|
| 2024-10-04 | 1 | 0 | 3 | 41.28 | 41.28 | 41.28 |
| 2024-10-08 | 3 | 0 | 4 | 60.22 | 60.22 | 55.75-60.22 |
| 2024-10-09 | 5 | 0 | 3 | 47.35 | 47.35 | 47.35-51.98 |
| 2024-10-10 | 9 | 1 | 2 | 63.04 | 60.57 | 60.57-63.08 |
| 2024-10-11 | 4 | 1 | 2 | 71.61 | 67.10 | 67.10 |
| 2024-11-11 | 6 | 2 | 1 | 56.03 | 55.09 | 55.09 |
| 2024-11-14 | 10 | 1 | 1 | 77.62 | 75.67 | 75.67 |
| 2024-12-12 | 14 | 1 | 1 | 61.12 | 59.08 | 59.08 |
| 2024-12-15 | 5 | 0 | 1 | 51.98 | 51.98 | 51.98 |
| 2024-12-27 | 8 | 2 | 1 | 38.22 | 44.50 | 44.50 |
| 2025-01-16 | 13 | 0 | 1 | 78.04 | 78.04 | 78.04 |
| 2025-01-17 | 2 | 0 | 1 | 49.01 | 49.01 | 49.01 |
| 2025-04-14 | 6 | 0 | 1 | 62.35 | 62.35 | 62.35 |

**December 27 is sensitive to two cutoffs.** Minnesota at Dallas moved from exactly 35% to 34.930% away probability. Right insertion assigns the original value to the higher bin. For Colorado at Utah the complete 21:59:46 UTC capture gave 54.754% versus 56.204% in SBR. The later 22:20:26 UTC individual listing would exceed 55% and belongs to the [separate mixed-time selection](2026-12-29-nhl-club-clock.md). No later quote entered the complete-response reconstruction. These two changes raised the predicted home margin by 1.165 goals. No Bovada pair landed exactly on a boundary across all editions.

[All changed games and unchanged controls](../reproduction/nhl-2026-12-04/gs_v13_bovada_games.csv). Zero-based bin changes in chronological order were TOR-NJD 1 to 2, STL-VGK 0 to 1, MTL-BUF 0 to 1, LAK-CGY 3 to 2, WPG-TBL 1 to 2, FLA-VAN 2 to 3, MIN-DAL 1 to 0 and COL-UTA 3 to 2.

## Scope and reproducibility

Revisited the [Gambling cleanup, progress and archived model chats](2026-12-29-nhl-original-training-sources.md). Verified frozen V13 input SHA-256 ae2b264667e91ea1fc16e2b35ca9f840ff8624750cd6d84bc5f65ee10ae5df12. Rebuilt the original 2,621 eligible regular training games through April 18, 2024, excluding three missing moneylines. Used the fixed empirical distributions and 100 pooled observations per bin. No changes to fitted parameters. The already examined 2024-25 historical test contributes 86 of 1,312 games over 13 of 178 complete regular-season dates with the required archive coverage. Excluded 165 dates and 1,226 games without the required full response. Playoffs and estimation seasons excluded. No membership failures.

Reproduced the [source and schedule audit](2026-12-29-nhl-club-clock.md) and [residual checks](2026-12-29-nhl-gs-dependence-results.md). All six sides were required per physical game. The game ledger retains all 720 market sides across 120 game snapshots and links to the [response receipts](../reproduction/nhl-2026-12-04/alternate_bovada_sources.csv). The 13 latest complete editions use 516 sides. The [22 date and response combinations](../reproduction/nhl-2026-12-04/gs_v13_bovada_editions.csv) use 13 different bodies, with nine earlier editions used only to measure input sensitivity. The primary October 9-11 dates share 4ea3e9ef72f59f506489b07ba8a3d355aa8f28a3d3a0114b9acf2f407358d156. January 16-17 share ce2df5dd7d1d99c81d3bfab9da92f7329448a801a32621b48e44146f6101aa04. All hashes, including repeated alternate captures, and Monday-start week keys appear in the edition ledger.

[Independent integer-weight replay](../reproduction/nhl-2026-12-04/gs_v13_bovada_check.py) checked all 66 [reconstructed](../reproduction/nhl-2026-12-04/gs_v13_bovada.py) distributions and losses to 1e-11. Confirmed the four [earlier spread probabilities](2026-12-22-nhl-v13-archived-spread-replay.md) to their displayed precision on the identical source bodies. All [seven new tests](../reproduction/nhl-2026-12-04/test_gs_v13_bovada.py) passed. From docs/research/reproduction/nhl-2026-12-04, run the following with preserved inputs. [Combined test run and additional authority audit](2026-12-29-nhl-oct27-authority.md).

```text
python gs_v13_bovada_check.py "$HOME/Documents/ChatGPT/Gambling/outputs"
```

LF SHA-256 of games, editions, dates and losses in order.

```text
b359856f48ef29bba77beb911e2c760f11afaba6c6ccdc61a3fe8249ef48ff0f
42a439acb7873e4976954755ad31c5fb150529750dc1cc21476ac3b66366ff79
1a8aafd4e794bcbb43453dbae82732742b3006054eb1926fdc1bef9fd97083c9
7a8e8ca426428d2344b3c0b9edaa63a9f33344e17a95e99c785d6f8e03c35d44
```

The constituent prices do not establish timely V13 issuance, settlement rules or an aggregate betting edge. No prospective outcomes opened. All model, tier, authorization and sizing decisions remain unchanged.
