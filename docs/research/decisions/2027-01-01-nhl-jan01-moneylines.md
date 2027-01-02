# January 1 pregame moneyline coverage

**All five games have Day-0, Week 8, PuckCast and MomentumNHL forecasts.** The [native archive](../reproduction/nhl-2026-12-04/jan01_moneylines.csv) contains 20 selections, with a separately recorded home and away row for each of two native releases per game. The [publisher archive](../reproduction/nhl-2026-12-04/jan01_publishers.csv) supplies two additional forecast pairs per game. No missing sides, changed games or duplicated selections were found. Neither archive adds a game to the native totals holdout.

## Timing

This follows the [coverage and timing plan](2027-01-01-nhl-ml-omissions.md#next-comparison) at c7ae4f1460b4ba56030a77a44f81d058d6316d3f. The native run was registered at 13:10:16.769831 UTC. The independent native file reads preceded the publisher captures by 4 hours 31 minutes and 12–16 seconds. The time when each publisher first issued its forecast is unknown. The common lead below is the time from the last of the four forecast receipts to scheduled start, rounded down to whole seconds.

| NHL game | Central start | Native sides | Publisher pairs | Common lead |
|---|---|---:|---:|---:|
| 2026020650 Florida at Nashville | 1 p.m. | 4 | 2 | 1h 04m 21s |
| 2026020651 Boston at Chicago | 2 p.m. | 4 | 2 | 2h 04m 21s |
| 2026020652 New Jersey at Anaheim | 3 p.m. | 4 | 2 | 3h 04m 21s |
| 2026020653 Philadelphia at San Jose | 3 p.m. | 4 | 2 | 3h 04m 21s |
| 2026020654 Minnesota at Pittsburgh | 5 p.m. | 4 | 2 | 5h 04m 21s |

| Evidence | January 1 UTC | SHA-256 |
|---|---|---|
| Day-0 ML V1 file read | 13:24:22.165498 | 9fafd238c29dbd9842b9d10e1492f679270df59d706c99d7221eb0d964505ba3 |
| Week 8 file read | 13:24:22.167818 | 3e22408d315f4da3b41fdf0a7196fada5808510578029b383cd22ee73dbfcea7 |
| Combined scored file read | 13:24:22.168815 | c9d4ef87817bb7a0c4ca818d0905106d121476f5ab119a039f404e7cff8f6ab3 |
| Delivery check completed | 13:24:42.546169 | d5171b883b5acb4ddde51ffaabce9e594c1c4ddbe29628ed9c8f234afa64ccf8 |
| [PuckCast](2027-01-01-nhl-ml-omissions.md#january-1-pregame-captures) | 17:55:34.721678 | e467f29ed3300abe4bcf03deb5a2a87008218e4c867783302bf6453254439f75 |
| [MomentumNHL](2027-01-01-nhl-ml-omissions.md#january-1-pregame-captures) | 17:55:38.594737 | 42c1c224b5b4d4c1f992953115656d1be49433d31e80210935baa839746cb824 |

## Evidence and limits

Replayed the [original pregame records](2026-12-29-nhl-prospective-watch.md#january-1-morning-forecast-freeze) from SQLite run NHL_V11_RESEARCH_2027-01-01_b491b06ab0d5, catalog release NHL_V11_BETSHEET_AUTHORITY_20261128. Verified file hashes, the original raw Bovada response, event and main game moneyline, participant, side, outcome and price IDs, and matched the displayed price and model probabilities to the combined file. The [original native ledger](../reproduction/nhl-2026-12-04/jan01_native_pairs.csv) retains the response URL, time, hash and attempt by event. The quoted prices retain SAVED_INPUT_UNVERIFIED status. No new odds were fetched.

- Day-0 uses NHL-ML-DAY0-V1-2026-10-25. The record identifies the 2025 freeze and unapproved coherence router revision 1. Excluded NHL ML V3.
- Week 8 Structural uses Legacy SegmentChampion (research), whose base and segment fit-through fields both say 2024. Excluded GradientResidual and OffsetLinear shadows. Used the recorded December 31 feature date, with January 1 excluded and team histories through December 28–31. The earlier state contains 649 prior games. Only dates were checked. Fit-through labels do not establish exact fit timestamps.
- PuckCast uses its game-day page and MomentumNHL uses displayed nhl-poisson-v2.2 values. Exact publisher fitting cutoffs and equivalent information horizons remain unverified. This is a current coverage audit, with no historical cohort change, performance inference, statistical tests or selection. No results were opened. No retrospective enrollment, tier, sizing, cash, authority or daily app changes. v0.1 and dependent discovery stay blocked.

## Verification

From docs/research/reproduction/nhl-2026-12-04 run `python jan01_moneylines.py OUTPUTS DATA`, using Gambling/outputs and the main data folder. This requires the original read receipts and local capture files. A first replay incorrectly equated the combined file read and the later delivery check. The corrected replay verifies them separately in chronological order. [Run log and scoped checks](2026-12-29-nhl-prospective-watch.md#january-1-pregame-moneyline-comparison) include tests for late and out-of-order receipts, missing or inconsistent opposite sides and a non-main period.

| File | SHA-256 with LF line endings |
|---|---|
| jan01_moneylines.py | 96e256733d8b6e7bafcff00449bb7f522091c3fd8a99ae39f0f5cb3e895ee847 |
| test_jan01_moneylines.py | 1405f1daca553db09c724bbc2dd7344221b138e998c8b4b30d17a1b7c201bc42 |
| jan01_moneylines.csv | 6f279b0df86190c06a62ae51255fbb3b3e18f79b2d462133fac47dd94b5980f2 |

## Next check

Verify remote timestamps for the two moneyline archives against the exact files and each start. Refresh the official status and current native receipts before Florida at Nashville. Preserve first and last pregame observations, then verify actual starts independently while leaving results sealed.
