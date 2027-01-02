# R3 timestamp and ingestion preflight — December17,2026

Objective: test R3 timestamp semantics and whether database history candidates were observed before selected run start. Baseline9e67070a763555120be8fd18105bbfa9b2cb60cf. Immutable producing commit32fcbd0a2783e46eb5bcb0baad3761b6e6581e00 legacy_models/nba_r3/nba.py line39 assigns Frozen_UTC=datetime.now(timezone.utc) AFTER scoring_core returns market_rows, like R4. Thus both saved timestamps represent locally recorded post-core generation, not fixed manifest completion. This is source evidence for one producing version; independent clock authenticity and other producing versions remain unverified.

Private Dec14 modeldata SHA25615c4ef5a8140896148eeddf22aa146b50d8799dbe834639fed63e806e2c7568d opened read-only. Each selected manifest hash verified. Inspect only official_game_results game_date and observed_utc, no scores read: sportNBA, source_file espn:%, game_date after base-history last2026-11-11 and through each manifest history.last_date. Compare timezone-aware observed_utc against started_utc. This is a candidate-row metadata preflight, NOT an exact join to pinned history rows.

| Selected run | Candidate final rows | Missing observed time | Observed after run start |
| --- | ---: | ---: | ---: |
| Dec8 15:55:41 / Dec8 |159|0|0|
| Dec9 18:13:11 / Dec10 |172|0|0|
| Dec9 18:13:26 / Dec11 |172|0|0|
| Dec10 04:31:45 / Dec10 |172|0|0|
| Dec12 13:02:55 / Dec12 |186|0|0|
| Dec13 13:03:00 / Dec13 |194|0|0|

Rows overlap between runs; never sum as independent games. All candidates have recorded observation timestamps before run start, but exact row identity/content linkage, base-history provenance, any fallback inputs and append-only source authenticity still need certification. No evaluation outcomes consulted. This narrows availability uncertainty without claiming resolved OOS eligibility.

Population unchanged59 paired captures/28 unique games Dec8,10–13 after31 repeats removed by earliest recorded chronology without outcomes/prices. Prior216full-board contract matches unchanged/not rerun. Zero new certified OOS games. Frozen NBA_R3_20261029,NBA_R4_V27_20261030,NBA_V3_FULL_MARKET_20261122 unchanged. MAE/Brier/logloss/calibration/EV/returns/Kelly/actual cash unavailable/not computed. Checkpoint1 retrospective; no prospective performance.

Validation: stdlib manifest SHA assertions, metadata-only SQL and timezone-aware timestamp comparisons exited0; direct pinned source inspection. No fit/operational suite. Raw/private/account data outsideGit. Next bounded task exact private history-key reconciliation against observed timestamps and remaining producing-version source checks; then training/selection provenance. No user action needed.

Full Plan B:MOD-01 in progress/admission and profitability pending;FEAT-01 partial;EXT-01–10,MOD-02–09,FEAT-02–11,SIZE-01–09 pending. Reporting contract already persisted. PR60 draft;no promotion or Plan A/scoring/roles/tiers/sizing change.
