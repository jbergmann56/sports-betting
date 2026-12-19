# NBA Clippers identity candidate and intraday verification — 2026-12-18 CT

Base cf907ac065be068a2307427005066a2d76fc53c2. Adapter commit 049bf75.
The local SQLite snapshot at inspection had SHA-256
7aa68345cf1bf4bbebdda24763a74c74ff57a919677e3ce2372ba547c0df39c7.
No migration, parameter, release, authority, prior forecast or settlement changed.

## Identity evidence

Hypothesis: treating the two historical Clippers names as one team changes structural
features even when every final is preserved. Use each sealed morning slate's pregame
history through the preceding day. Keep source game keys for correction lookups,
scores and dates. Reject key/date conflicts, ID contradictions and final disagreements.
Compare the frozen structural functions on the supplied spelling with the same functions
on a derived history. This compares inputs without measuring accuracy or using game outcomes.

Run `python -m gambling.pipeline.nba_identity SLATE_DIR --db data/gambling.sqlite --out NEW_DIR`
against the sealed per-date folders. The Dec 10, 13 and 16 slates came from the Drive
archive, Dec 18 from the local archive. Local sealed reports are under
`data/reports/nba-lac-identity/study-<run id>/comparison.json`, including full history and
release hashes, adapter hash, run time, mapping and both forecast sets. Derived files
are research inputs only. Never substitute them in daily scoring.

| Morning run ID | Games | History rows | Normalized rows | Source → derived SHA-256 prefixes |
|---|---:|---:|---:|---|
|20261210T135832Z|13|10566|18|edc3616883b3 → 383c49abdbd2|
|20261213T130300Z|6|10588|19|6ae846c50530 → d63957ea7ff4|
|20261216T130314Z|13|10607|20|fa0dfee537d2 → 2b0dbe115cd5|
|20261218T130307Z|12|10623|21|11a4de8b78cc → eead6adb4fdc|

Dec 18 covers 698 Los Angeles Clippers plus 21 LA Clippers games, with no duplicate
Clippers dates. All 16 overlapping finals agree, 15 with ESPN ID 12. Nov 8 has no
team ID. Older games lack independent ID confirmation in this database. Counts overlap
across snapshots and cannot be added.

| Date | Away @ home | R4 home margin split → unified | R3 home margin split → unified | Total both releases split → unified |
|---|---|---:|---:|---:|
|Dec 10|HOU @ LAC|−2.08 → −7.74|−1.90 → −7.91|230.18 → 223.45|
|Dec 13|LAC @ SAS|6.96 → 13.34|6.84 → 13.57|228.00 → 220.92|
|Dec 16|LAC @ CHA|−3.87 → 2.58|−4.07 → 2.74|224.27 → 216.95|
|Dec 18|LAC @ MIA|2.64 → 9.76|2.31 → 9.80|230.48 → 222.63|

R4 NBA_R4_V27_20261030 remains champion and R3 NBA_R3_20261029 remains challenger.
All four study seals verified. Maximum absolute margin difference on the other 40 games
was 0.0166 points or less. Changes extend beyond Clippers matchups. These four selected
slates cannot establish improved calibration or profitability. No hypothesis test, outcome
selection, new tier, EV, Kelly or promotion. Next gate is independent chronological
validation of the candidate, a versioned release and explicit approval. Keep the split block.

## Intraday

The noon and 5 PM CT task uses the existing capture, ingestion, scoring and pinning pipeline.
An isolated SQLite backup rehearsal replayed the Dec 18 morning feed at a simulated
13:05 UTC. It created 144 rows and 25 pins on that copy. All 144 duplicate observations
were correctly flagged STALE in the sealed changes report. No new evidence was inferred.
The test suite also exercises price versus line changes, mismatched bases, missing offers,
bad seals, manual baselines, failed fetches and duplicate identities.

## Local verification

- `python -m unittest tests.test_nba_intraday tests.test_nba_run tests.test_nba_runtime tests.test_nba_priorities tests.test_cli_morning`: 51 tests in 171.555s, 50 passed and one skipped.
- `python -m unittest tests.test_nba_intraday tests.test_nba_priorities tests.test_cli_morning`: 20 passed after adding official-score and ESPN identity mismatch coverage.
- `python -m gambling audit` and `python -m gambling replay --date 2026-11-11` exited 0.
- All four comparison archives returned INTACT. No edits to the 7 AM batch or independent research schedules.
