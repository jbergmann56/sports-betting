# NBA Plan B — original evidence recovered, December 15, 2026

## Objective and decision

Find original frozen R3/R4 predictions, histories, features, manifests and quote receipts in the usual project locations. Hypothesis: the previously reported missing-input gate reflects incomplete source discovery rather than absence of saved paired evidence. The search confirms that original paired evidence exists. Do not ask the user to locate these files again before following the recovery map below.

**File discovery is resolved for several candidate cohorts; chronological OOS certification remains open.** This is a source-integrity and population inventory, not a performance experiment or challenger promotion. Supersedes the broad missing-files description in prior reports, preserving their historical results and provenance qualifications.

GitHub research parent inspected: `b72bbb38e6a44d1fbfb668c9de3ae567329a8d4f`, draft PR #60. Current main, checkpoint branch, `feature/nba-r3-consolidated` and `sport/nba` trees inspected during recovery. Entry points and authoritative engineering policy rechecked; all-run reporting already exists there. Only research paths changed.

## Recovery map and immutable source identities

| Source/location | Contents and verification |
|---|---|
| Saved Gambling / Sports-Betting files: `NBA_AUTHORITATIVE_R3_20261029.zip` | Original release, coefficients, histories, scoring outputs and release manifests; 33 archive entries. Archive SHA-256 `4c1463c7a38b93c40af031bfa4ae6f1b8221b3c5b4adba8f32d5e6280b50dbb2`. |
| Saved Gambling files: `NBA_PREVIOUS_PRODUCTION_R4_20261030.zip` | R4 release plus `OCT30_PRODUCTION`, `OCT30_R3_CHALLENGER` and acceptance comparisons. October 30 comparison labels quotes `USER_BOVADA_UNTIMESTAMPED`; do not certify executable historical returns from it. |
| Saved Gambling files and Drive `Gambling/backup_files/NBA_V414_CONSOLIDATED_OFFLINE.zip` | Five original native R3/R4 run folders, pregame histories/features/quotes/predictions, raw Bovada responses and both scorers. SHA-256 `52ed64a11d1befbe8d85f662bac5581edc2cccde8e02dfa2c6e027fe97f76e65`; all 34 listed release pins verified. |
| Saved files: `NBA_NOV23_PAIRED_FORWARD_COHORT_20261123.zip` and `NBA_PAIRED_FORWARD_COHORT_20261122.zip` | Additional copies of native runs and V3-related challenger research. Labels like 'paired' must not be assumed to mean R3-versus-R4. Inspected alongside the consolidated archive; overlapping copies are not extra samples. |
| Drive `Gambling/db_backups/db_backup_20261214T130315Z/gambling.sqlite.xz` | Original path recorded by backup manifest: `C:\Github\Sports-Betting\data\gambling.sqlite`. Downloaded compressed copy SHA-256 `834048ff00c348b7fe714e376c3d7418c351dc8632dd41f8a01b13ca8a201bfc`; decompressed 241,905,664 bytes SHA-256 `15c4ef5a8140896148eeddf22aa146b50d8799dbe834639fed63e806e2c7568d`. Both match backup manifest; SQLite integrity_check = ok. Inspected locally with mode=ro. |
| Drive `Gambling/run_archive/daily/NBA/runs/2026-12-14/20261214T130253Z/slates/2026-12-14` | R4/R3 forecasts, both 28-feature files, capture quotes, history and manifest recovered. All six selected model/input file hashes match manifest. The source capture directory `Gambling/run_archive/captures/20261214T130250Z_e18352` also contains raw response bodies and metadata, located but not downloaded/verified in this iteration. |

Ten selected NBA ZIP files were inspected; saved-file discovery paginated through four NBA search pages, including historical validation packages. Google Drive backup/run/capture directories and GitHub main/legacy/research evidence were searched. Conversation-context search supplied older package references but no additional verified cohort. A direct Windows-disk or OneDrive scan was not available; the accessible Google Drive mirror supplied the model-data backup. Raw/private/account files are excluded from Git. Account/context source blobs were not inspected by the reusable inventory.

## New population and integrity findings

| Evidence | Population and inclusion rule | Result |
|---|---|---:|
| V4.14 native archives, November 22–23, 2026 | All five original run folders; all prediction rows retained for inventory | 443 rows |
| Same-batch R3/R4 Broad pairs | Pair exact contract ID and model within batch; original-tier rows excluded from this pair count | 216 pairs |
| Distinct native games | Deduplicate game key across all five captures | 17 games |
| Distinct native contract IDs | Deduplicate contract ID across captures; prices/lines can differ | 136 contracts |
| Recorded timing order | Receipt received <= scored < recorded start for both rows of pair | 216/216 pass |
| Native raw-response and history integrity | Raw body SHA matches manifest; each prediction history SHA matches saved HISTORY_ASOF | All five batches pass |
| Model-data backup NBA runs | All md_model_runs with sport NBA | 21 runs |
| Runs containing both forecast files | Explicit allowed-source reads only, validated against md_source_file_chunks hashes | 16 runs |
| Selected model-data pins rehashed | Forecasts, features, manifests, histories and capture CSVs; no account/context blobs | 125 pins pass |
| Distinct paired games in model-data backup | Date+away+home intersection of saved R4/R3 forecasts, deduplicated across runs | 28 games |
| December 14 Drive run | Paired forecast game keys; separate from the earlier backup's pinned run inventory | 11 games, 33 forecasts per model |

The 28 backup games occur December 8 (2), December 10 (12), December 11 (1), December 12 (8), December 13 (5). Five November 28 pins lack R3 forecasts **in those pinned records** and are excluded from this backup paired count. This is not evidence that every November 28 R3 output is missing: GitHub also contains November 28 paired golden/handoff fixtures.

The 17, 28 and 11 game groups have disjoint calendar-date windows: 56 candidate games in total. This is an inventory ceiling for these inspected groups, **not 56 certified OOS games**. Repeated captures must be reduced by a rule fixed without looking at outcomes. Neither 216 contracts nor hundreds of prediction rows are independent games.

## Release identity, chronology and limitations

Structural releases: frozen `NBA_R3_20261029` and `NBA_R4_V27_20261030`; V3 broad-probability mapping remains separately identified. Archived V4.14 Broad rows use `NBA_MODEL_AUTHORITY_V3_FULL_MARKET` with native R3/R4 structural inputs; do not call those pure frozen structural probabilities. All 34 archive release pins match. No frozen release, parameter, role, tier, probability, sizing or Plan A operational file changed.

November 22 histories end November 21; November 23 history ends November 22. Quote receipt times, scoring times and recorded starts pass local ordering for all paired Broad rows. Provider quote-creation timestamps remain absent. Integrity of saved bytes and local time order are not independent authentication of provider clocks or original training/selection boundaries.

December 14 quote cutoff is `2026-12-14T13:02:37+00:00`; run started `13:02:53.764276+00:00`; history ends December 13. Manifest code commit `32fcbd0a2783e46eb5bcb0baad3761b6e6581e00`. Forecast/feature/history/capture hashes verified; raw-body linkage and per-game tipoff checks remain for admission. The saved manifests explicitly retain R3 `SCORED_UNCERTIFIED` and wrapper `UNVALIDATED_GENERALIZED_WRAPPER`.

The backup contains 18 earlier `REPRODUCED` run-result records; these are recorded prior checks, not 18 new replays this run. The base registry R3 training_cutoff is null; older artifact-status rows must not be interpreted without append-only effective status. Original training/selection cutoff certification and prior examination of cohorts remain unresolved. Do not rename these recovered observations an untouched holdout or retrospective refits frozen R3/R4.

Calibration, forecast error, simulated return, EV, Kelly performance, confidence intervals and actual cash P&L are unavailable **in this recovery iteration** because no performance cohort has been admitted/evaluated. Prior 7,597-game V27.1 research reproduction remains separate historical evidence. No outcome selection, refitting, threshold tuning, wager attribution or cash analysis ran.

## Reproduction and tests

`scripts/research/nba_recovery_inventory.py` exposes read-only `inspect_v414(path)` and `inspect_pinned_runs(path)` functions; no CLI, DB write, network or scorer execution. Invoke by import with original private archive and restored snapshot paths. Safe aggregates are in `SOURCE_RECOVERY_20261215.json`.

Validation executed: real archive and snapshot inspection passed; second invocation matched the aggregate inventory exactly; before/after archive/database hashes unchanged; a temporary synthetic ZIP with an altered pinned source was rejected with ValueError; syntax compilation passed. Six selected December 14 model/input hashes matched their saved manifest and paired game-key sets matched 11/11. No repository-wide suite or frozen scorer replay claimed. Full training/quote chronology tests are the next gate, not waived by this inventory.

## Decision, full Plan B status and exact next task

MOD-01 remains in progress, with original paired evidence **recovered, eligibility audit pending**. FEAT-01 remains partial. EXT-01–10, MOD-02–09, FEAT-02–11 and SIZE-01–09 remain pending. No completion percentage inferred from recovery substeps. Existing reporting policy already meets the requested all-sport standard.

Next bounded iteration: recover/pin a private model-only cohort manifest for the 56 candidate games; select first valid pregame capture per game without inspecting outcomes; verify each frozen release/feature/history snapshot, raw-response IDs and timing, and report every exclusion. First assess December 8–13 modeldata pins (28 games), then separately assess November archive and December 14 additions. Only after admission join verified official outcomes and calculate paired structural errors/calibration; genuine same-price quote evidence is additionally required for simulated returns. Actual cash stays separate.

No user file-location action is currently required. The exact remaining blockers are **cohort admission, training/selection provenance and quote/feature chronology certification**, not absence of known saved predictions. Do not restart a generic missing-file loop on the next run. If the local copies expire, recover from the immutable locations/hashes above. Keep the PR draft; no merge or promotion.
