# NFL Phase 6 · December 25 coverage inventory

Checked December 26, 2026 CT against main `4d7b33758e6a7263c4f712efbe2c491f52ffc197`. Question for the [paired export request](../decisions/2026-12-18-nfl-phase6-paired-export.md) — can the December champion and challenger be compared on the same original pregame contract?

**No qualifying pair.** Preserve NFL_REV2_CAL_SLATE_20261208 as champion and NFL_W8_FULL_SLOPE_SLATE_20261208 as challenger. No model, stake, trial, schedule or permission changes.

## Coverage before outcomes

Read the private SQLite pipeline run and sheet ledgers for Weeks 14–16 from December 10 through `20261225T133107Z`. Verified 34 sealed archives and compared each sheet hash and every CSV row with SQLite. Excluded one nonpublic board. Verified captured CSV digests on the remaining 33. For each game and market in each public run, use only original offered pregame rows in the two December roles. Require matching side, teams, quote identity, line, price and timestamps under [december_coverage](../../../scripts/research/nfl_phase6.py). Ignore shadow and derived probabilities. A comparison requires both originals.

| Market | Neither | REV2 only | W8 only | Opposite | Matched | Total |
|---|---:|---:|---:|---:|---:|---:|
| Moneyline | 350 | 9 | 18 | 0 | 0 | 377 |
| Spread | 221 | 28 | 127 | 1 | 0 | 377 |
| Total | 332 | 47 | 0 | 0 | 0 | 379 |
| All | 903 | 84 | 145 | 1 | 0 | 1,133 |

Week 14 contributes 375 observations, Week 15 contributes 573 and Week 16 contributes 185. The [opposite spread selections](../decisions/2026-12-18-nfl-phase6-paired-export.md) cannot be treated as a matched pair. Runs `20261220T170325Z` and `20261220T170354Z` share the same capture digest. Keeping only the first run per digest leaves 32 captures, 1,094 observations and zero matches. The full inventory has 141 distinct event and market combinations. Repeated offers do not establish independent games.

| Week 16 run UTC | Offered game-markets | Treatment |
|---|---:|---|
| 20261222T133110Z | 44 | Incomplete board. Two games had totals only. Coverage only |
| 20261223T133107Z | 48 | Strict replay reproduced, 7 pins |
| 20261224T133106Z | 48 | Strict replay reproduced, 17 pins |
| 20261225T133107Z | 45 | Strict replay reproduced, 17 pins |

December 23–25 quote times were 13:27:44, 13:29:29 and 13:29:12 UTC respectively. These three runs added 141 repeated observations to the previous 992. This incremental count happens to equal the distinct event-market count for the whole period.

## Decision and remaining evidence

- With no pairs there is no paired Brier or log loss estimate, uncertainty interval or basis to select a different calibration. Both registry training cutoffs remained null. Require authenticated original training membership and feature availability times before each quote. Keep the [293 reconstructed selections](2026-12-21-phase6-training.md) outside the prospective test.
- All 21 previously reviewed game scores agreed with the December 23–25 nflverse snapshots. These are repeated checks of one source. Keep the [22 originals, 15 joint games and five nfelo comparisons](2026-12-21-phase6-outcomes.md) separate and provisional. No new holdout results were opened. One tie and no pushes in four eligible spreads and five totals leave refund validation unresolved. Require applicable historical rules, independently dated results and correction records.
- Continue input checks on new original pairs. Send matched evidence to the separate NFL modeling session for prospective validation before any refinement. Do not count coverage checks toward Phase 5 operational certification.

## Reproduction

Set NFL_PHASE6_SNAPSHOT and GAMBLING_DATA_DIR to the private data root. The snapshot test uses read-only SQLite and skips without explicit opt-in. It verifies the inventory, market counts and capture sensitivity. Strict replay and result correction checks were separate. Private December 26 inventory SHA-256 `8bcbf27705c2e6e14dc4150d33bab13ab4a561a561ed28fc86ac4ba5705213ef`.

~~~text
python -m unittest tests.test_nfl_phase6_inventory scripts.research.test_nfl_phase6_training scripts.research.test_nfl_phase6_overlap scripts.research.test_nfl_phase6_refunds tests.test_nfl_phase6 tests.test_nfl_phase6_grades tests.test_nfl_phase9 tests.test_nfl_phase10 tests.test_nfl_phase5
~~~

65 tests passed in 4.487 seconds with zero skips.
