# Feature cutoff source inspection — December17,2026

Objective: establish what saved producing code guarantees about feature/history and forecast chronology. Baseline b1bc4cf6a609b8f88ee7a546fe7d0d381764e14a. Inspected immutable producing commit32fcbd0a2783e46eb5bcb0baad3761b6e6581e00, pipeline/nba.py, pipeline/nba_runtime.py, results/espn.py and legacy_models/nba_r4/nba.py. Source inspection only, no account/outcome data reads or live retrieval.

Findings: nba.py lines229–235 sets history through slate date minus1day and passes that date to nba_history_rows. Both R4 and R3 receive the same quote JSON/history at lines280,292–293. Feature snapshots are generated after scoring at296–298; snapshot helper calls frozen makefeature at slate date and checks structural predictions against saved scorer outputs. They are reproduction records, not independent pre-score availability receipts.

Frozen R4 launcher line39 assigns Frozen_UTC using datetime.now(timezone.utc) after scoring_core returns market rows. This supports interpreting saved R4 timestamps as locally recorded post-core generation time, unlike known fixed run-start manifest finished_utc. It does not independently authenticate clocks, establish R3 timestamp behavior or prove untouched-holdout selection. Do not apply offline nba_runtime.py scored_utc behavior to these daily pipeline manifests; it has a separate path.

nba_history_rows documentation/query filters game dates to through and recorded ESPN finals. Date filtering is not proof each underlying result was ingested before scoring; recorded-at availability still requires explicit audit. Prior result28/28 history-last dates before game dates remains descriptive metadata, not complete point-in-time certification.

Population unchanged59paired captures/28unique games Dec8,10–13 after31repetitions removed using earliest-recorded capture without outcomes/prices. Four full boards204/204contracts and Dec8 12/12 already verified; not rerun here. This iteration adds1producing-version source trace,2model paths shown sharing history/quotes,1R4 timestamp assignment. Zero newly certified OOS games.

Frozen NBA_R3_20261029,NBA_R4_V27_20261030,NBA_V3_FULL_MARKET_20261122 unchanged. MAE/Brier/logloss/calibration/EV/returns/Kelly/actual cash metrics unavailable, not computed. Retrospective checkpoint1 remains separate; no prospective performance. Validation: direct immutable GitHub source reads, no fits/tests or operational suite. Raw/private inputs unchanged; report only published.

Next bounded task trace R3 Frozen_UTC and history-final ingestion timestamps for selected runs without consulting evaluation outcomes; inspect retained feature hashes/cutoffs and release training/selection provenance. No user action needed. Full Plan B:MOD-01 in progress/admission and profitability pending;FEAT-01 partial;EXT-01–10,MOD-02–09,FEAT-02–11,SIZE-01–09 pending. Reporting standard already persisted. PR60 draft;no promotion, Plan A/scoring/roles/tiers/sizing change.
