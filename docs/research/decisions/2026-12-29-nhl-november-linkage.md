# Can the November 6–11 history supply issued Day-0 and V15 pairs?

December 29, 2026, from 5:21:33 a.m. Central. Research only. [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) at fc6702fec78077ff1dc61c4006f2ea0132eb5d8a, main a49a4a255f3df1a775e8b55cc466081980d8decd. [Pregame watch and receipt times](2026-12-29-nhl-prospective-watch.md).

**Zero verified pairs.** The original records support a much stronger account of what was quoted than what both models issued. In particular the same 72 main market sides appeared at distinct times. Equal prices cannot identify a capture. No new historical eligibility or model authority follows.

## Reconciliation

Use all seven NHL batches in the rolling SQLite export. Read-only comparison against the working gambling.sqlite FIVE_SPORT batches matched every original field on all 60 events, 360 quotes and 558 scores as row multisets. The working database's additional market, outcome, price and receipt fields were empty on these 360 quotes. Exclude the one Grand Salami and its six sides from individual games.

- [Official game crosswalk](../reproduction/nhl-2026-12-04/november_receipts_games.csv) matches 59 pregame boards, 354 sides and 24 distinct capture times to 37 distinct games. Match ordered full team names, allowing the Montréal accent, require one book event per league ID and verify both starts. Ten observations had a bookmaker start eight minutes later than the league start. All captures preceded the earlier time. Twenty-five games appeared once, two twice and ten three times. Count physical games once for coverage.
- [Score links](../reproduction/nhl-2026-12-04/november_linkage_links.csv) independently require batch, event, cohort, actual capture time, full-game market, exact selection including signed spread, line and price. All 494 stored links agreed. For November 8, 9 and 10, respectively 24, 12 and 28 missing puck-line links resolved to unique candidates. This covers 32 quote sides, each with one populated champion and one unscored challenger. No database repairs. All quote hashes matched the source index. For November 11, 72 scores reference a file hash absent from the source index. Absence from the index does not prove loss.
- Score clocks are file modification for 288, run completion for 72, missing for 198. None independently establish paired forecast delivery. [Batch summary](../reproduction/nhl-2026-12-04/november_linkage_summary.csv) separates the six November 6 carry-forward records from 552 regular model rows on 46 boards. Validate probability presence and value against original row JSON, including explicit missing-feature statuses.

| November 7–11 regular rows | Day-0 V1 populated | Challenger populated |
|---|---:|---:|
| Moneyline | 92/92 | ML V3 92/92 |
| Puck line | 92/92 | PL V1 0/92 |
| Totals | 92/92 | V15 Conditional Count 0/92 |

## Chat history and initial build

Consulted the [Gambling training source register](2026-12-29-nhl-original-training-sources.md), including Cleanup NHL Dataset Modeling, Continue NHL Model Progress and the separately archived NHL Model. For this window, compare the [Gambling Model overview](https://chatgpt.com/c/6adfd6ea-a168-83ea-97ca-49b504cbeaa4) displayed terms to the [archived board by matchup](../reproduction/nhl-2026-12-04/november_receipts_chat.csv). Message completion is a reporting time. It does not establish a quote receipt, feature snapshot or native run.

1. Message 9b1a8cd1-14dd-598f-b6be-7c3d26976a17 completed November 6 at 13:46:33.529 UTC. Its three displayed V15 Under 6.5 probabilities match the morning values carried into the later ledger with 13:38 UTC as-of. Columbus–Buffalo 58.20%, San Jose–Minnesota 59.34%, Anaheim–Calgary 55.45%. The morning prices of -117, -125 and -120 became -120, -110 and -110 by 21:57:04.862622 UTC. The three Day-0 entries are approximations from rounded EV and are excluded. No imputation or re-pricing. The reported 167 plus 94 games through November 5 agree in count with [198 verified through October 27](2026-12-29-nhl-oct28-seasonal.md) plus 63 distinct completed league games through November 5. This does not verify the training rows, priors or exact V15 release used that morning.
2. Message f790e469-bd4f-5c35-8ab4-9af54028da8f completed November 7 at 06:20:36.432 UTC. Against each earlier snapshot, 12/12 totals lines, 10/12 two-sided total prices and 7/12 two-sided ML prices agreed. Both markets differed for Utah–Ottawa and San Jose–Dallas. Only ML differed for Vancouver–Edmonton, Tampa Bay–Minnesota and Pittsburgh–Los Angeles. Puck prices absent in the comparison table. Do not reverse-engineer probabilities from EV. The native score files mark all 48 V15 rows across the two captures unscored.

## Source receipts

[Member verification](../reproduction/nhl-2026-12-04/november_receipts_files.csv) checks archived hashes, source manifests, all pregame board fields and all 288 score records against SQLite for both captures. The [original damaged archive check](../results/2026-12-22-nhl-nov7-damaged-archive.json) independently identifies the six recovered NHL data members. No archived scorer executed.

- The early [league request](https://www.bovada.lv/services/sports/event/v2/events/A/description/hockey/nhl) at 03:10:31.415890 UTC returned an empty object. Preserve 12 distinct later event timestamps. The recovered copy lacks 12 expected event payloads, the fallback manifest and a script. None of those 14 expected digests or the November 11 score digest 8f089e621158460a37e78e80a9e23c0b3942de0530cc89eacb1d9b9e767fce84 matched the working source_files or md_source_files catalogs.
- The [retry endpoint](https://www.bovada.lv/services/sports/event/v2/events/A/description/hockey/nhl?lang=en) at 05:59:41.179098 UTC supplied 1,350,054 bytes and 14 events. Exclude two live games. Verify 12 unstarted game events, competitors, starts, open main markets, periods, outcomes and exact prices against SQLite. [72 side identities](../reproduction/nhl-2026-12-04/november_receipts_sides.csv) cover 36 market IDs, 72 outcome IDs and 72 price IDs. Keep these IDs specific to the retry, even where all terms agree with the earlier capture.
- Official [October 28](https://api-web.nhle.com/v1/schedule/2026-10-28), [November 4](https://api-web.nhle.com/v1/schedule/2026-11-04) and [November 11](https://api-web.nhle.com/v1/schedule/2026-11-11) schedules received December 29 at 11:26:51.386764, 11:26:52.256637 and 11:26:52.805200 UTC. First response SHA-256 b8a6900da9fe088f2535d7e3f05aa93eb2dbb0aeced0790456d72a9cc51d1e94. Other two in the game crosswalk. Use only schedule identities, clocks and prior game completion status.

## Decision and reproduction

This is a deterministic coverage audit. No outcome tests, fitted model, holdout inspection, clustering inference, multiple comparisons, calibration, return, cash, tier or Kelly conclusions. Day-0 remains unchanged. Preserve original authorization, frozen releases, daily app and five sealed prospective pairs. No v0.1 dispatch rules recovered. Replay and dependent segment discovery stay blocked. Next check issued OU V1 and V15 Conditional Count V6 pairs before December 29 starts at 6 p.m. Central. Seek the November 6 feature snapshot and November 11 source file by digest. Continue independent historical comparisons using the original cohort roles.

From docs/research/reproduction/nhl-2026-12-04 run `python november_linkage.py DATA` and `python november_receipts.py DATA OUTPUTS RETRY_ZIP` with assertions on. DATA contains history.sqlite (byte-identical to GAMBLING_ROLLING_SCORING_HISTORY.sqlite in the tracked ZIP). OUTPUTS is Gambling/outputs with NHL_NOVEMBER_LINEAGE_20261229T112650Z and NCAABB_Nov07_recovery_20261220. RETRY_ZIP is the original BOVADA_FIVE_SPORT_NOV7_RETRY_QUOTE_AND_SCORING_SNAPSHOT.zip. Private receipts required for the second command. Both analyses reproduced twice. Six focused tests passed via `python -m unittest test_november_linkage -v`. Tests replay the tracked repository fixture without requiring personal files.

| Input or LF output | SHA-256 |
|---|---|
| Rolling ZIP | a6ab7b0a36a0bedf6c55a769396034208b1fc98fe83edf4e6ced00b81effa9e1 |
| history.sqlite | 55e8774b2c286df6d9f80c12b6afd81b2960ae8d37a63366df666a4868773577 |
| Day-0 source | ae1f9c5bf3b26deb5b421a235c14bbb28a259429edfa198db422f05265107579 |
| Schedule receipts | d4bfaef45cd437f3bc403dfbca8e0da565ff9637375d40d32ff8c83da6455335 |
| Retry response | 692d78b587e8fda22901590eee4268ca3b59beb2b4184abbc0f0539f7acd91e1 |
| November 6 chat item text, UTF-8 | 8a7c59295c57f9024a77be30705e828b0ec8d498176871a0bbe3009ef374bbb9 |
| November 7 chat item text, UTF-8 | ff50f9e1a416523fdf31b87c385fb6d4bbae530a34d3cdab9f2cefba02701cee |
| Links | c3d006740389410d636e71183e18775013f5ef9375b01f5735d5f951876513e9 |
| Summary | e259356e48d0e7e7e495b075bd0822cd5af7d5e0ac9f6916edc35b41b0d9469a |
| Games | 374b6fa35b74abf6c32347ff4ac7fa83f73383f5b18590f8798ea9a67bc5e1b6 |
| Files | f89e962a91fac1e32c6eb2fb46e0bf81ecd9fe5d3eff22e346445ab6e0890e45 |
| Sides | 619c869d360b25f0c0c837225e5f03061ee3f6629c8e1130a740e16621a49257 |
| Chat | f7ae5a293986e6c39c6d84de76dd95d9511f8d9dddacdb697d9fb2fc4db0a61a |

From repository root, `python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py"` passed 274 tests and `python -m unittest discover -s scripts/research -p "test_nhl*.py"` passed 34. Staged scope, local links, pregame ledger and `git diff --cached --check` passed. The registry audit suite passed 10 tests via `python -m unittest discover -s tests -p "test_nhl*registry*audit.py" -q`. The first name comparison left four observations unmatched due to the Montreal accent. Verified the single alias against the official schedule. No test failures. Verification completed at 5:35 a.m. Central.
