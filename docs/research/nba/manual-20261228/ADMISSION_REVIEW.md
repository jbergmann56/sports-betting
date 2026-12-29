# MOD-01 / N28-04 • Prospective admission manifest ready for source-audited candidates

Manual December 28, 2026 Central continuation, same night 20261228 after the 11 PM scheduled slot. [Design](ADMISSION_DESIGN.md), [fixed future protocol](PROSPECTIVE_PROTOCOL.md), [preflight](ADMISSION_PREFLIGHT.json), [PR60](https://github.com/jbergmann56/sports-betting/pull/60).

## Result

The research admission assembler and tests are complete. It accepts normalized, independently source-audited candidate records and returns private per-game admission decisions plus public aggregate counts. It does not authenticate original artifacts merely from pass flags. Upstream original-provider, seal, feature and first-registration audit reports remain required. This separation prevents synthetic fixtures from becoming claimed real source evidence.

[Code](../../../../scripts/research/nba_prospective_admission.py) at 3865bc0536b72614070d75982dee3227b8abb0dc. [Tests](../../../../scripts/research/test_nba_prospective_admission.py) at 47e5774b7173cb2b016f93ea89c46b704fcce0ba. Standard-library Python 3.12.16. Import assemble, inventory and run_tests; no command entry point, operational integration, database write or data collector.

## Source and future cohort inventory

Snapshot SHA256 cc5c0384e97f20b293f0605986ec1574f509c1830a4845d107215337165a2056 from the December 28 16:06 UTC backup, same original source as previous checks. Open SQLite mode=ro and immutable=1, query_only enabled. Read only md_model_runs, md_run_inputs and md_source_file_chunks. All 57 NBA LIVE manifest digests verified. Zero manifest slate dates fall within December 29–January 25. No account tables, target final outcomes, grading or probability fields queried.

The inventory is a preflight on an earlier saved snapshot. It does not prove no later capture exists in any source. Use the latest pinned backup for each later check. No actual future game can be admitted from this snapshot. Empty target inventory, zero outcomes read, zero new validation pairs and zero real validation credit.

## Admission behavior

The earliest candidate by aware input cutoff and run ID is chosen before eligibility. Rejected first captures stay rejected, without replacement by later captures. Exact duplicate records collapse deterministically; conflicting records for the same game/run, missing ordering clocks or one physical ID assigned different teams/dates are quarantined.

The assembler checks exact frozen R3/R4 release IDs and core/config fingerprints, the future Central slate interval and scheduled-tip date, full paired clocks, prior history cutoff, nonlive physical identity, referenced source digests and separate passing audit-report digests. Prerequisites cover source bytes, seal, provider contracts, feature parity, first registration and historical availability. Missing, partial or failed upstream audit results reject admission. Extra outcome or account fields reject the candidate and are not carried into the private manifest output. Decisions retain only identity, selected run, source-record digest, evidence references, status/reasons and PENDING outcome state.

The implementation deliberately emits certified_untouched=0. Assembly alone cannot award original-model or clock certification. Reviewers can evaluate the prospective study using the recorded evidence and limits, without inventing a new time-signature requirement.

## Test evidence

47 check groups passed and six input permutations produced identical manifests. The test set includes:
* One valid fixture and specific failures for identity, live status, physical ID, releases and parameter changes.
* Missing evidence/report digests, each separate failed upstream prerequisite, malformed audit mappings.
* Missing/timezone-naive/late clocks, out-of-order receipt/scoring/freezes/registrations, registration at tip, stale or same-day history, Central tip-date mismatch.
* Target outcomes and nested account fields rejected.
* Rejected earlier candidate retained despite a later valid record, exact duplicate collapse, conflicting same-run captures, invalid ordering clock quarantine, physical-ID collision, both window boundaries, invalid teams and input immutability.
* No outcome or cash result is used to select a candidate.

The first 42-check pass was extended with five checks for the inclusive final date and locked-selection persistence. An appended extend_locked function preserves every earlier admission/rejection, flags changed sources without replacing a decision, rejects changed study windows, and avoids duplicate conflicts on repeated refresh. Resolve flagged conflicts explicitly before any evaluation. No source correction is silently accepted. The initial 42-check version passed both the in-memory run and an import-based run. The expanded 47-check version passed before publication, and final saved-file contents matched their tested strings on readback. A final repeat fetched from GitHub could not start because the executor transport disconnected and recovery timed out after 45 seconds. No additional repeat result is claimed. The independently executed preflight inventory verified 57 manifests and zero target-window records. This is synthetic and metadata evidence, not new predictive performance or financial validation. Existing source verification for 93 December pairs remains complete, not rerun.

## Current evidence and decision

R4 baseline and R3 challenger remain frozen. All eight original release-content files match November repository versions; original statistical fitting execution remains reconstructed. Existing 154 graded retrospective capture games stay separate from 2,632 historical pairs and four December 28 missing finals. Previous paper-return results remain hypothetical equal-risk calculations; actual cash P&L unavailable. No new Brier, calibration, MAE, return, ROI, Kelly or sizing analysis.

N28-01 and N28-03 complete. N28-02 release-content timing established, original fit/selection-history reconstruction open. N28-04 source coverage and prospective manifest implementation complete at substep level, actual future admission/evaluation pending. N28-05 6 AM reconciliation unchanged. Formal status 0 complete, MOD-01 in progress, MOD-02–05/MOD-07–08/FEAT-01 partial, MOD-06/MOD-09/EXT-01–10/FEAT-02–11/SIZE-01–09 pending.

Exact next task: inspect the latest connected model-data backup for candidate Central slate dates December 29 onward. Verify any new candidate's original provider/index/forecast inputs using the existing audits, derive the normalized evidence record, run assemble, and persist its private admission decision before querying target finals. Publish aggregate counts and exact rejected reasons only. If no target records exist yet, state the snapshot's actual coverage and advance independent eligible MOD-02–08 research without regrading examined cohorts or refitting frozen releases. No new capture pipeline is needed or authorized.

Keep the goal and existing overnight task active, preserve the same Page, manual follow-ups and all 39 tasks, and verify both summary headings after saving. No promotion, role, policy, runtime, tier or stake changes.
