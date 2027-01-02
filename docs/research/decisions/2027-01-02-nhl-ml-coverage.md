# January 2 pregame moneyline coverage

**All 14 games have four forecast sources and both main Bovada moneyline sides.** Day-0 and Week 8 supply [56 original selection records](../reproduction/nhl-2026-12-04/jan02_moneylines.csv) linked to 28 unique bookmaker sides. [PuckCast and MomentumNHL](../reproduction/nhl-2026-12-04/jan02_publishers.csv) supplied 14 pregame pairs each. The earliest scheduled game had 90 minutes and 44 whole seconds of lead after the latest forecast receipt.

## What was checked

January 2, 2027, 10:28–10:32 Central, PR #80 base 1fe613fd6c3bf52ad5ae19459fc34aa6d60302cc. Followed the [coverage plan](2027-01-02-nhl-ml-paste-coverage.md#next-step). Replayed the [original freeze](2026-12-29-nhl-prospective-watch.md#january-2-native-pair-freeze) and all 14 league identities. Verified open two-way full-game markets, both competitors, odds, market, outcome and price IDs against the raw response. Each model has two recorded selection vectors with zero pushes and complementary wins and losses within 1e-10. No inferred sides or newly scored predictions.

| Central start | Games | Time from latest forecast receipt |
|---|---:|---:|
| Noon | 1 | 1 h 30 m 44 s |
| 2:30 p.m. | 1 | 4 h 00 m 44 s |
| 6 p.m. | 7 | 7 h 30 m 44 s |
| 7 p.m. | 1 | 8 h 30 m 44 s |
| 8 p.m. | 1 | 9 h 30 m 44 s |
| 9 p.m. | 3 | 10 h 30 m 44 s |

## Timing and editions

- [Bovada](https://www.bovada.lv/services/sports/event/coupon/events/A/description/hockey/nhl?marketFilterId=def&preMatchOnly=true&eventsLimit=3744&lang=en) received at 15:44:44.353669 UTC, attempt 20270102T154439Z_d14bb1:0005, raw SHA-256 f537a63b5f655e887e8079abbbc0ffd2becdf59f940d64fbffaf4d271d80db2c. The latest publisher receipt was 44 minutes 30.878 seconds later. Price availability at that later time is unknown. Original SAVED_INPUT_UNVERIFIED and research-only labels remain unchanged.
- The [native source ledger](../reproduction/nhl-2026-12-04/jan02_native_sources.csv) records distinct file registrations and reads. Run registration 15:45:00.842687 UTC. The combined output was read at 15:59:08.982524 before both individual reads at 15:59:08.995708 and 15:59:09.028897. All three reads preceded the delivery check at 15:59:49.635901. File read order does not imply model execution order.
- NHL-ML-DAY0-V1-2026-10-25 reports frozen through 2025 with the unapproved coherence router. Week 8 Legacy SegmentChampion research reports both components fit through 2024. Feature cutoff January 2 exclusive. The ledger retains file and model digests. No new fit or change to the existing releases.
- [PuckCast](https://puckcast.ai/predictions) January 2 game-day probabilities arrived at 16:29:11.304049 UTC. Excluded preliminary forecasts. [MomentumNHL](https://www.renenunez.dev/nhl/games) displayed nhl-poisson-v2.2 pairs arrived at 16:29:15.232150 UTC. All 14 carry an as-of timestamp of January 1 at 17:00:24.666515 UTC. Publisher training cutoffs and initial publication clocks remain unverified.
- Matched earlier [PuckCast](https://github.com/jbergmann56/sports-betting/commit/d8cc5314063698068f33f2514bc3386e30b9fd82) and [MomentumNHL](https://github.com/jbergmann56/sports-betting/commit/8233c21c599b10ae103d805a011d4a22987b7f90) records on league ID, teams and start. All 14 PuckCast favorites agreed within 0.05 percentage points of the earlier displayed percentage. Both MomentumNHL displayed sides agreed exactly in all 14 games. This does not demonstrate that undisplayed precision or intermediate versions were unchanged. Keep the earlier observations separate.
- Reviewed the [three original research conversations](2026-12-29-nhl-original-training-sources.md). No historical training or holdout cohort was used here. No outcomes opened. These 14 games contribute no extra native totals enrollments. Performance, calibration, uncertainty estimates, multiple testing and model promotion are outside this coverage audit.

## Reproduction

Private publisher receipts under Gambling/outputs/NHL_WINDOW_CHECK_20270102T162835Z/publishers. The manifest pins both full pages and the [NHL status check](https://api-web.nhle.com/v1/score/2027-01-02?check=20270102T162910Z). From docs/research/reproduction/nhl-2026-12-04 run the following commands. All 10 focused tests passed. [Full check log](2026-12-29-nhl-prospective-watch.md#january-2-pregame-moneyline-coverage).

~~~powershell
python -m unittest -q test_jan02_moneylines test_jan02_native
python -c "from pathlib import Path; import jan02_moneylines as m; m.reproduce(Path.home()/'Documents/ChatGPT/Gambling/outputs',Path('C:/Github/Sports-Betting/data'))"
~~~

| File | SHA-256 |
|---|---|
| receipts.json | b81482a79bbcd49d6b15222f1a31e9386445a166475977e11f2e906ed59ab9a5 |
| [Publisher replay](../reproduction/nhl-2026-12-04/jan02_publishers.py) | 977e2264d87858894abceeef81c7d9913a20889151d01bf34558ceacb9fc6ac1 |
| jan02_publishers.csv | c6454c6796d26eafa68cc586f05d8b83718ad98738229fd58b046e90229112cd |
| [Moneyline replay](../reproduction/nhl-2026-12-04/jan02_moneylines.py) | c1d648f9668f17f5ab615973346d11e731f427fee80f854148f45923117203db |
| jan02_moneylines.csv | 64ecff1295eb2abfe73246c63062ca2eb039719a7a297bbbe4e701a19bffa8a3 |
| [Tests](../reproduction/nhl-2026-12-04/test_jan02_moneylines.py) | 889975da76c5f8e6380a375c1885c6849b6b80e2626586fbd0624734fe78ac84 |

## Next check

Compare the four January 2 moneyline sources with the same archived two-sided no-vig market reference. Report only pregame disagreement, timestamp limitations and game counts. Use one home probability per physical game. Do not infer returns or calibration, grade outcomes or change authority.
