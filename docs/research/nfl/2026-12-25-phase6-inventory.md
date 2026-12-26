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

After adding the timing and digest checks, 67 tests passed in 4.894 seconds with zero skips. All three published SHA-256 values matched the private source files. The offline format test checks length and syntax only.

## December 26 feature timing audit

This separate snapshot through 20261226T133107Z includes one more public run than the December 25 fixture. It adds 36 offered game-markets with no original pair, bringing the count to 1,169 across 34 public runs. Read-only audit against main 9d88fa7fcf198277de3f416ea2abf01cc77891e4. Only December slate inputs were checked. No December 26 outcomes were opened.

| Pipeline | Public runs | Slate input rows | Recorded cutoff week | Team features through |
|---|---:|---:|---|---|
| v3 | 15 | 1,020 | 9 | 13 or 14 |
| v4 | 16 | 1,056 | 14 or 15 | 14 or 15 |
| v5 | 3 | 258 | 15 | 15 |

The historical v3 driver assigned a literal 9. Recomputed the five input columns off, defense, rel, own and gap from the sealed team feature tables, sign, spread and total. All 11,670 values agreed within 1e-10. Preserve the archived labels as recorded. This tests input arithmetic only. No forecast was regenerated.

All 34 schedules agreed within each week on the prior regular-season game identities, dates, teams and scores. The weekly populations were 193, 208 and 224 games. Each slate had one distinct team feature file hash. For 30 runs an earlier public run had already finished and sealed identical feature bytes before the earliest quote. The first December 10 run was backfilled and excluded as a witness. The remaining exceptions were the next December 10 run and the first runs on December 15 and 22. An earlier copy provides timing evidence for the derived file only. It does not identify which file was used at score time or authenticate the availability of each upstream source.

The 40 schedule, slate feature and slate model-input pins had no dataset version ID. All seven NFL dataset versions lacked available_from_utc. Both release training cutoffs remained null. File registration time and timestamped filenames cannot replace missing source receipts. No new admission or change in frozen authority.

For the private audit, audit.json SHA-256 is c4664cb06064798fb0c504860d0b7bd5648751ac94be9f8f4ad67baccf3f036a and fields.json SHA-256 is 48bbff16a91ea4369a44ee4a9e6123f07911d44fde89b3cd9575633a337a34dd. Both snapshot tests passed with NFL_PHASE6_SNAPSHOT set using python -m unittest tests.test_nfl_phase6_inventory. The second test checks archived hashes, all five fields, legacy labels and the four timing exceptions.
