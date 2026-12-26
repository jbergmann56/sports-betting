# NBA Plan B checkpoint • December 26, 2026, 3 AM Central

Night 20261225. [Plan](PLAN.md) unchanged. Resume e66200ba60f118cd95f841e6c79e055fdd115912 with both CI checks passing. Six checkpoints now recorded through the 3 AM slot. [Draft PR #60](https://github.com/jbergmann56/sports-betting/pull/60).

## N25-02 objective, sources and method

Test whether the known November 7 saved archive retains the missing November 6 original history or an explicit provenance link. [Protocol](NOV07_PROTOCOL_0300.md), a63c589b44b086323556d4c651fa80582f266b5e, preceded inspection.

Recovered BOVADA_FIVE_SPORT_NOV7_RETRY_QUOTE_AND_SCORING_SNAPSHOT.zip, Library libfile_6e1b925328e48191933bbaeace270213 version 0, 1,648,827 bytes. SHA-256 058914eb28849cedc4a376c1872622fd0b57bcb2864635d66691f76889ea7f2c. SOURCE_MANIFEST records packaging at November 7 06:04:20.777430 UTC. Compare selected history exports with the original R4 package at 1 AM, archive SHA-256 41ba946be54fc4b6203df0f799b891ebd3a6164014bf070a713e187ce00193d6.

Include both NBA forecast exports for hash verification and release-row counts, both NBA run manifests and output-hash manifests, both exported history files, the NBA adapter as text and the R4 base history. No archived code execution, probabilities, EV, tiers, recommendations, accounts or other-sport contents. Historical date checks reject any row on or after November 6 before score analysis. Include all earlier history records without filtering by outcomes or performance. Compare exact keys, identity fields and numeric scores, treating 90 and 90.0 as equal.

## Numerical findings

Both forecast exports match the 11 PM ledger pins. R4 has 21 rows labelled NBA_PREVIOUS_PRODUCTION_R4_20261030, hash 6807e1dc2753611f87df14313358eca7a2e2abd242ed17663cb8ab879bfcdea0. R3 has 21 rows labelled NBA_AUTHORITATIVE_R3_20261029, hash 47dd4e4db6b801a059162203d3457f6ee31f4b91acb463829c86e6adc8c0d58a. These 42 rows belong to the later November 7 scoring batch and add no evaluated games.

| Exported history | Rows | Actual date coverage | 2026–27 rows |
|---|---:|---|---:|
| R4 production | 10,347 | 2018-10-16–2026-11-05 | 123 |
| R3 challenger | 10,347 | 2018-10-16–2026-11-05 | 123 |

Both are named NBA_HISTORY_THROUGH_OCT28.csv inside their lane directories, despite their actual last date of November 5. Their output hashes match OUTPUT_HASHES.json.

R4 exported history SHA-256 f6be177725c5e5899fb53622b84781ac1604c47932871ab6455598537cc3bf3d.
R3 exported history SHA-256 682aef95d8b77438fdc178b6c3ca26c606a43fdc6e1eab6e9085a49966dcf499.

R4 retains all 10,295 base keys with zero identity or numeric score differences and adds 52 games. The R3/R4 exports share all 10,347 keys, with zero identity differences and 82 numeric score differences. Thus two exports are present for the same underlying historical keys. Do not double-count them.

The 52 added historical games occur October 30 (10), October 31 (7), November 1 (4), November 2 (15), November 4 (14) and November 5 (2). These are history-extension counts, not newly admitted evaluation games or confirmed official schedule coverage.

## Original input and chronology limits

Both run manifests record the same original input hash ff540ad573c71f04d05a7d18a32b8dd00747959080349522f53a4f4d9afe0700 and history_last November 5. The archived NBA adapter explicitly supplies NBA_R4_history_through_20261105.csv to both production and challenger history overrides. The original filename is absent as an archive member. Neither history export matches that original input fingerprint.

A static check of the already pinned production code shows the run manifest hashes H.read_bytes(), while scoring_core writes the processed hist records to NBA_HISTORY_THROUGH_OCT28.csv. This supports treating the retained files as scorer exports. It does not prove the original November 6 bytes or original source availability. The November 7 manifest cannot independently authenticate which history the November 6 run used.

Using the new original-input fingerprint, two read-only parameterized count queries against the pinned December 15 snapshot found zero md_source_files registrations where sha256 equals that fingerprint, and zero md_source_file_chunks entries. No payload was read. Reproduce those counts with SELECT count(*) FROM each named table WHERE sha256=? using the fingerprint above and mode=ro/query_only.

Next task is a preregistered source reconstruction and serialization audit. Use the original October 29 R4 base bytes, the 52 exported additions, and the saved November 6 adapter's documented extension logic. First compare candidate serialization against the known original fingerprint. Preserve candidate reconstruction separately. Even an exact match to the November 7 original-input hash would still require a November 6 provenance link and historical availability checks. If byte recovery fails, explicitly retain reconstructed-input status before any feature replay.

## What changed and what remains unavailable

This iteration recovers retained historical contents through November 5 and an original-input fingerprint. It replaces a filename-only recovery lead with two pinned processed exports. Original input bytes and November 6 identity remain unverified.

New forecasts reproduced 0, new games admitted 0, new outcomes evaluated 0. The midnight November 6 candidates remain nine games and 54 forecasts. Recorded quote captures were November 6 21:57:05.950647–22:04:41.160960 UTC, with R4/R3 freezes at 22:11:50.257752/22:11:53.081143. All forecast quote-source fields say USER_BOVADA_UNTIMESTAMPED. Original feature and quote cutoffs, process identity and prior-team counts remain uncertified.

No new MAE, RMSE, calibration, Brier/log loss, confidence intervals, prospective evidence, returns, portfolio/Kelly or actual cash P&L. Previous retrospective totals remain 56 games in separate 17/28/11 game samples, 336 reproduced forecasts and 3,136 features. December 14 R3/R4 n=11 margin MAE remains 10.7453/10.8561 and Brier 0.19660/0.22421. Certified untouched OOS remains zero.

## Tests and artifacts

Function scripts/research/nba_nov07_history_recovery.py, commit d4a92c53ee661ac31d0340db8cd768e2ff38e68f, SHA-256 c8effb325f50b6fe9b1ba999d36e2c7bb3b82239ab52fde076b1d3d5b8be126d.

Aggregate NOV07_HISTORY_0300.json, commit ff09a476cfb03db398b12e7a7866d1f5ef514950, SHA-256 6c9a874efb23131822e7e131034277c1d4c343fb706d128ef7f7b5ebeb8ff8e7.

Call validate(November7_archive_path, original_R4_archive_path). Serialize with sorted keys, indentation 2 and final newline. Deterministic replay, both unchanged archive hashes, output hash checks, two positive fixtures and four rejection fixtures passed. Tests distinguish numeric formatting from changed scores and reject duplicate/mismatched keys, nonfinite scores and candidate-date outcomes. Exact public readbacks passed. Final branch path review and CI checked after publication.

## Full plan status

N25-01 catalog complete; N25-02 partial with processed history exports recovered; N25-03 awaits original-input/provenance checks before preregistered feature replay; N25-04 ledger discovery complete for the current step; N25-05 awaits 6 AM close.

Formal Plan B remains MOD-01 in progress and FEAT-01 partial. EXT-01–10, MOD-02–09, FEAT-02–11 and SIZE-01–09 pending. Zero of 39 formal tasks complete, one in progress, one partial, 37 pending. Other blockers remain final-fit/selection records, original clock/input availability, representative first-ten coverage, 33 exact bridge-key gaps and original receipts for 47 bridge inputs.

No user action needed for the reconstruction audit. Preserve frozen R3, R4, V3 and Plan A scoring, roles, tiers and sizing. No promotion, merge, runtime or database writes. Public changes only under docs/research and scripts/research. Raw/private/account data remain outside Git. Reporting requirements already persist in docs/engineering-policy.md.
