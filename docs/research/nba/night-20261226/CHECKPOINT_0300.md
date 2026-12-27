# NBA Plan B checkpoint • December 27, 2026, 3 AM Central

Night 20261226. Original [PLAN.md](PLAN.md) unchanged. Resume ec6945d1ca9d625b188a2610e4d4a860cc08319b with both workflow checks passed. [Draft PR #60](https://github.com/jbergmann56/sports-betting/pull/60).

## N26-04 objective and scope

Test whether the recovered frozen package contains explicit training cutoff, final-fit execution or selection metadata tied to the exact coefficient/core fingerprints. [Protocol](PROVENANCE_PROTOCOL_0300.md), 14ae64e375ac1a4f12cee8d49ef5770113c7b8c1, preceded inspection. A release/effective date or history maximum alone is insufficient to establish fitting chronology.

Source NBA_PREVIOUS_PRODUCTION_R4_20261030.zip, 6,394,350 bytes, SHA-256 41ba946be54fc4b6203df0f799b891ebd3a6164014bf070a713e187ce00193d6, includes the nested R3 archive. Shared coefficient hash df214c5ce427f4d39a86afd2fa301f3498e5eef77617a55e9b9e7b37f8d04771. R3 core d416e0652cab1f25d3ff2b5cee2a4b52268f72b814d80d66a49eeb47343f376e; R4 core 774d6be233793179e86b8c818108ef0d2bdeb155d96eea0a2b0acde1d1c08864.

Inspect selected coefficient authority/model metadata and ACTIVE_RELEASE revision/date/history fields. Verify RELEASE_HASHES and available MANIFEST_SHA256 links to the actual core/coefficients. Hash selected README and restoration QA without treating operational text as a fit record. Inventory names containing fit/train/select, excluding decision, qualification, portfolio and Kelly artifacts. No archived code execution, fitting, new outcome evaluation, database or account access.

An initial metadata preview was broader than the final reproducible audit and surfaced adjacent frozen policy sections. Those values are excluded from the audit result; no account data was read. The final code excludes production rules, sizing, market benchmarks, performance aggregates and individual parameter rows from the provenance-field scan.

## Findings and numerical metadata

Both copies of the coefficient file are byte-identical. Both lane release-hash files correctly identify their actual scorer core and coefficient bytes.

| Metadata item | R3 | R4 |
|---|---|---|
| Stored revision | NBA_AUTHORITATIVE_R3_20261029 | NBA_PREVIOUS_PRODUCTION_R4_20261030 |
| Release effective date | 2026-10-29 | 2026-10-30 |
| Bundled default history last date | 2026-10-28 | 2026-10-29 |
| Coefficient authority effective date | 2026-10-07 | 2026-10-07 |
| Moneyline / spread / total feature slots | 11 / 11 / 18 | 11 / 11 / 18 |
| Distinct feature names | 28 | 28 |
| Declared development games | 7,588 | 7,588 |
| Declared chronological OOS games | 6,276 | 6,276 |
| Declared holdout games | 1,321 | 1,321 |

These are artifact declarations, not newly verified training splits or validation samples. Development plus holdout declarations sum to 8,909. The OOS count is not added to that sum or to this workstream's certified OOS count.

Coefficient authority names NBA_DB_MASTER_RECONSTRUCTED_V27_AUTHORITATIVE.csv with SHA-256 f55989eca558908e6eb7d9075921a17a2fdc9853e0298a14c4b3c36353270485. That exact fingerprint matches the R4 package's production/data/previous_historical_master.csv bytes and its outer manifest. This establishes a concrete dataset-byte identity link. Dataset rows were not parsed or refitted.

The shared coefficient authority model version is NBA_MODEL_AUTHORITY_V2_V27. The effective-date declaration precedes the wrapper release dates but is not a fit timestamp or immutable execution receipt.

## Explicit missing fields and evidence boundary

Across both selected metadata views, zero of fourteen exact provenance-field categories are present. Missing categories are training_cutoff, training_end, trained_through, fit_started_utc, fit_completed_utc, fit_timestamp, fit_record, final_fit, selection_record, selection_timestamp, selected_utc, training_game_ids, holdout_game_ids and split_membership. No other train/fit/select/cutoff key path was found in these selected views.

The only fit/train/select-named member in each lane is fit_dependence.py. Its name alone is not a final-fit record for the three structural models. It was not executed or used as evidence of structural fitting chronology. README descriptions preserve coefficient/release context but are not an original final-fit execution record.

This is a bounded metadata audit, not proof of absence across all saved sources or semantically different field names. It does not verify original row membership, training dates, chosen hyperparameter selection procedure, final-fit code/version/time or absence of later selection. Explicit original training and selection records tied to the coefficients and source row identities are still required.

## Change and decision

This iteration establishes an exact link from the coefficient-declared dataset hash to packaged previous-master bytes and records the limits of existing timing declarations. No original final-fit/selection record was recovered from the examined sources. The original chronology/OOS gate remains blocked.

Next bounded task is to trace the now-identified coefficient and dataset fingerprints through retained source-file metadata and archive parent/Library pointers, seeking an original V27 authority/fit artifact. Query df214c5ce427f4d39a86afd2fa301f3498e5eef77617a55e9b9e7b37f8d04771 and f55989eca558908e6eb7d9075921a17a2fdc9853e0298a14c4b3c36353270485 and the explicit dataset authority name. Read provenance metadata only, excluding accounts, environment and notes. Recover only a clearly identified relevant source on a later step. This uses a concrete new lineage target and does not repeat the prior missing-history filename search.

## Earlier quantitative evidence and unavailable metrics

No new evaluated games, forecasts, feature checks or fitted models. Retrospective totals remain 65 distinct games in separate 9/17/28/11-game cohorts, 390 reproduced forecasts and 3,640 independently checked features. Certified untouched OOS remains zero.

Earlier nine-game November 6 R3/R4 margin MAE is 11.880177156/13.195627491, RMSE 16.837697697/17.916613865, Brier 0.111675976/0.144720890 and log loss 0.398529641/0.473441168. All four R3 rankings survived nine single-game deletions at 2 AM. Identical total forecasts have MAE 12.803358189 and RMSE 18.650835193 for both. These are prior retrospective results, not new results from this provenance audit.

Processed histories cover October 16, 2018 through November 5, 2026. November 6 recorded quote captures span 21:57:05.950647–22:04:41.160960 UTC, with R4/R3 freezes 22:11:50.257752/22:11:53.081143 UTC. All forecast quote-source fields remain USER_BOVADA_UNTIMESTAMPED. Original feature/quote availability remains uncertified. The official final body was newly retrieved December 27, not an original November receipt.

No new error, calibration, confidence interval, prospective validation, return, Kelly, portfolio or actual cash-P&L estimate is produced. The 6,276 declared OOS count does not substitute for certified untouched OOS evidence here.

## Tests and artifacts

Function scripts/research/nba_frozen_fit_provenance.py, SHA-256 8305d4fd34c6a3cdbde3366e15a3abf96e49bba61741aed201baaa6760cee1ab.
Aggregate FIT_PROVENANCE_0300.json, SHA-256 6abf8eecaa5f2195ad565c4a44d381cd42d73e3573b288a02a37a90e17b25003.

Call validate(original_R4_archive_path); serialize sorted keys, indent 2 and trailing newline. Deterministic replay, unchanged source hash and two positive/two negative metadata fixtures pass. Fixtures recognize explicit fit fields and nested selection records while refusing to treat release/history dates, dataset fingerprints or excluded operational sections as fitting records. Core, coefficient, dataset and manifest links are checked on each replay. Public readbacks passed. Research-path review and CI checked after publication.

## Full plan status

N26-01 frozen replay complete for scope. N26-02 independent processed-reference feature parity complete for scope. N26-03 official sources, first comparison and deletion sensitivity complete for scope; original chronology/untouched-OOS certification remains blocked. N26-04 this frozen metadata audit complete, source-lineage tracing next. N26-05 pending 6 AM December 27 close. Original nightly plan unchanged.

Formal Plan B remains MOD-01 in progress, FEAT-01 partial; EXT-01–10, MOD-02–09, FEAT-02–11 and SIZE-01–09 pending. Zero of 39 formal tasks complete, one in progress, one partial, 37 pending. Blockers remain original input/provider receipts, final-fit/selection records, historical clocks, zero-day/transition validation, 33 bridge exact-key gaps and original receipts for 47 bridge inputs. No immediate user input required for source-lineage tracing.

Frozen R3, R4, V3, Plan A scoring, roles, tiers and sizing preserved. No promotion, merge, runtime, account, database or frozen artifact changes. Public writes only under docs/research and scripts/research. Raw/private/account bytes remain outside public Git. Standing reporting requirements persist in docs/engineering-policy.md.
