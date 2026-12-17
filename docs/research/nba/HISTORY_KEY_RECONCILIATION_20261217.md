# History-key reconciliation — December17,2026

Objective: replace candidate-row ingestion preflight with exact pinned history-key reconciliation. Baseline7131c5e1367769c353de3b00480eb73b70030e03. Private Dec14 modeldata SHA25615c4ef5a8140896148eeddf22aa146b50d8799dbe834639fed63e806e2c7568d opened mode=ro. SHA verified each selected manifest and sole pinned inputs/nba_history_through_* file. Early manifest lacks history.file; initial lookup stopped with KeyError, corrected by enumerating pinned stage paths and requiring exactly one. No data silently substituted.

Method: for each saved history row with date>2026-11-11, exact date/away/home match to NBA official_game_results with espn:% source_file; require unique row and observed_utc<=manifest.started_utc using aware timestamps. No score fields queried or compared; this certifies keys/recorded observation metadata only, not exact result contents.

| Selected run/slate | Full pinned history rows | Post-base keys | Unique matches | Unmatched/ambiguous | Missing/late observed time |
| --- | ---: | ---: | ---: | ---: | ---: |
| Dec8/Dec8 |10553|159|159|0|0|
| Dec9/Dec10 |10566|172|172|0|0|
| Dec9/Dec11 |10566|172|172|0|0|
| Dec10/Dec10 |10566|172|172|0|0|
| Dec12/Dec12 |10580|186|186|0|0|
| Dec13/Dec13 |10588|194|194|0|0|

Rows overlap across runs; do not sum as independent games. New evidence:100% post-base keys uniquely match previously observed records for all6runs. Base-history rows on/beforeNov11 excluded from this incremental check; their provenance still open. Matching identity and observation metadata does not establish unchanged historical result contents or independent authenticity.

Cohort unchanged59paired captures/28unique games Dec8,10–13,31repetitions removed by earliest-recorded chronology without outcomes/prices. Prior216/216 board contracts unchanged/not rerun. Zero new OOS admissions. Frozen NBA_R3_20261029,NBA_R4_V27_20261030,NBA_V3_FULL_MARKET_20261122 unchanged. Timestamp code traces support local post-core generation at inspected version, not clock certification. MAE/Brier/logloss/calibration/EV/returns/Kelly/actual cash unavailable/not computed; no prospective performance, checkpoint1 retrospective.

Validation: stdlib pin SHA assertions, unique-history-path assertion, exact-key metadata SQL and timestamp comparisons exited0 after explicit schema correction. No evaluation outcomes/accounts read, no fits/operational suite. Raw files private. Next bounded task verify base-history identity/hash provenance and frozen training/selection boundaries; complete remaining producing-version checks. No user action required.

Full Plan B:MOD-01 in progress/admission and profitability pending;FEAT-01 partial;EXT-01–10,MOD-02–09,FEAT-02–11,SIZE-01–09 pending. Reporting contract already persisted. PR60 draft;no promotion or Plan A/scoring/roles/tiers/sizing change.
