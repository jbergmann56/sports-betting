# NBA chronological admission audit — December 16, 2026

## Objective and hypothesis
Test whether the earliest recorded paired R3/R4 captures have internally consistent pregame chronology, without consulting outcomes. Hypothesis: quote snapshots precede scoring and both model forecasts precede physical-game tipoff. This is an admission diagnostic, not predictive validation.

## Source and population
GitHub baseline 0a39addb5e6876d0424b5f7a54476acda5ab312b; prior CAPTURE_SELECTION_20261215.md and QUOTE_SCHEMA_PREFLIGHT_20261215.md. Private December 14 modeldata SQLite SHA256 15c4ef5a8140896148eeddf22aa146b50d8799dbe834639fed63e806e2c7568d opened read-only. Reconstructed model-only pinned forecasts, manifests and capture CSVs; 47 distinct source hashes verified. No outcome/account/context blobs queried.

Intersect Date/Away/Home forecast keys, order captures by timezone-aware input_cutoff_utc then run_id, choose earliest recorded capture per game without prices/results. 59 paired game-capture observations yield 28 distinct games on Dec 8,10,11,12,13; remove 31 repeated observations only from research view. Match NBA, nonlive, physical-game quote description to Away @ Home; require unique start UTC. This selection is earliest recorded, not yet earliest valid. Two games remain missing pinned capture; no silent replacement or exclusion.

## Identity, method and evidence
Frozen NBA_R3_20261029 and NBA_R4_V27_20261030; V3 NBA_V3_FULL_MARKET_20261122 unchanged. Wrappers retain UNVALIDATED_GENERALIZED_WRAPPER and R3 SCORED_UNCERTIFIED. UTC-aware comparison: snapshot <= run start <= manifest finish < game start; separately require each R3/R4 Frozen_UTC between run start and tipoff, and then within manifest completion. History last_date must precede game Date. Attempt IDs are linked to fetch_attempts metadata and nonempty body hash/size; raw body bytes/authenticity are NOT verified by this audit.

| Selected run timestamp / slate | Games | Quote/run-finish/start order | Forecasts pregame | Forecasts within manifest finish | Attempt metadata linked |
| --- | ---: | ---: | ---: | ---: | ---: |
| Dec08 15:55:41 / Dec08 | 2 | unavailable | unavailable | unavailable | unavailable |
| Dec09 18:13:11 / Dec10 | 4 | 4 | 4 | 4 | 4 |
| Dec09 18:13:26 / Dec11 | 1 | 1 | 1 | 1 | 1 |
| Dec10 04:31:45 / Dec10 | 8 | 8 | 8 | 0 | 8 |
| Dec12 13:02:55 / Dec12 | 8 | 8 | 8 | 0 | 8 |
| Dec13 13:03:00 / Dec13 | 5 | 5 | 5 | 0 | 5 |
| Total | 28 | 26 | 26 | 5 | 26 |

All 28 history dates precede target game date. All 26 matched games link attempt metadata with nonempty body SHA and positive size; this does not prove raw bytes exist or authenticate receipt time.

New finding: three manifests set finished_utc exactly equal to started_utc while their saved forecast timestamps occur later:
- Dec10: start/finish 04:31:45.296644Z; R4 04:31:54.172373Z; R3 04:32:02.912087Z.
- Dec12: start/finish 13:02:55.121840Z; R4 13:02:59.391340Z; R3 13:03:03.645547Z.
- Dec13: start/finish 13:03:00.927736Z; R4 13:03:05.333874Z; R3 13:03:09.860910Z.

Thus 21/26 matched games fail completion containment despite pregame forecast timestamps. Do not interpret manifest finish as reliable scoring completion or call these games certified. Preserve original bytes.

## Validation and reproduction
scripts/research/nba_chronology_audit.py exposes audit(private_database_path), read-only with model-source whitelist. Standard-library Python execution passed: repeated real-data audit equality; timezone offset equivalence; rejection of naive timestamps; assertion of 26 pregame forecast games. No fits, operational parity suite or outcome-based metrics run. Safe aggregate JSON accompanies this report. Full repository CI not run locally.

## Decision, limitations and next task
Compared with prior schema-only audit, this run adds per-game matching, normalized chronology, 26 metadata joins and the 21-game completion inconsistency. Zero games newly certified OOS. MAE, Brier, log loss, calibration, simulated return, EV/Kelly and actual cash P&L unavailable/not computed. Checkpoint 1 remains retrospective; V27.1 replay reproduction is separate from frozen R3/R4. No prospective performance or cash evidence produced.

Exact next bounded task: inspect the producing code at saved code commits and retained raw attempt metadata/body evidence to explain completion timestamps; determine whether immutable forecast timestamps can establish an approved scoring cutoff without modifying originals. Recover Dec8 capture from known Drive capture folder 20261208T155507Z_11d83c, or evaluate next chronologically valid candidate using provenance only. Then validate feature availability and release training/selection cutoffs before outcomes. No user file-location action is currently required.

Full Plan B: MOD-01 in progress (chronological admission/profitability pending); FEAT-01 partial; EXT-01–10, MOD-02–09, FEAT-02–11, SIZE-01–09 pending. All 39 task statuses unchanged. Raw-body authentication, Dec8 quote linkage, 21-game completion provenance and training/selection provenance are open gates. Canonical engineering-policy reporting standard verified already persisted. No challenger promotion, release/scoring/tier/sizing/role or Plan A change. Keep PR #60 draft.
