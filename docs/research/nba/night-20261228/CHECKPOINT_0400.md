# NBA Plan B — scheduled 4 AM checkpoint

**December 29, 2026, 4 AM Central · night 20261228.** The same December 28 10 PM plan continues across midnight. Resume the latest verified manual successor [composition review](../manual-20261228/MIXED_COMPOSITION_REVIEW.md) at e912cfd0a0dc67e8e0404125524247dc30244eaf, PLAN_B ba55a041a2f1d7250ea2faf04ee5b9531cdd054f, and the prior scheduled 3 AM checkpoint. The 2 AM scheduled slot remains unverified.

The live Page, its Agent Instructions (none present), PR #60 and current GitHub checkpoints were read first. [PLAN_0400.md](PLAN_0400.md), commit **f15ae526c7e6dd77401ea9c3553d8e10af959310**, was recorded before source refresh and analysis.

## Plan, objective, hypothesis and baseline

1. Refresh scoped target-source metadata.
2. With no new candidates identified, complete one prerequisite of the mixed-history producer: verify selected ESPN rows against the original whole-history artifact, without fabricating a subset CSV or history hash.
3. Test the new boundary, preserve the existing supported public behavior, save exact-source evidence and update the same Page/handoff.

Hypothesis: the scoreboard source checks can be reused on selected rows while every query stays bound to the full original history source. Foreign rows, rewritten subsets and incorrect selected-run pins must fail before raw body reads.

Statistical baseline remains frozen **NBA_PREVIOUS_PRODUCTION_R4_20261030**, challenger **NBA_AUTHORITATIVE_R3_20261029**, with **NBA_V3_FULL_MARKET_20261122** separate. For software compatibility, compare to the original history producer at commit **8b49d551e753de823c92840b665a739dfec57681**, SHA-256 **5fa1b98a34d194add48433ec0d68fd4bf1bde374348d9d09119100890b4db9f7**, 11,122 bytes.

**Plan refinement:** execution recovered at 03:57:54 Central. The earlier connected contract review remains manual work. This slot implements the bounded full-history-pin prerequisite (foundations for MC-01/MC-08), not the entire proposed 28-case mixed-producer suite.

## Fresh sources and eligible population

Fresh connected metadata, complete without cursors:
- 16 backup folders; latest **db_backup_20261228T160646Z**.
- 23 NBA run-date folders; latest **December 28**.
- 120 capture folders examined, including 117 date-named folders; latest date-named capture **20261228T130344Z_d2f4a2**; **zero newer date-named capture folders**.
- Latest model backup file metadata: **gambling.sqlite.xz**, 70,823,064 bytes, modified **2026-12-28T16:07:09.451Z**. No database was downloaded or queried in this slot.

A preliminary display compared compact capture names to a hyphenated date. That comparison was discarded; the final count above parses the actual YYYYMMDD date prefix and excludes three non-date names. It is the only count used in results/decisions.

No new target input was identified from this metadata. The earlier snapshot's **57 NBA LIVE manifests / zero December 29–January 25 target records** remain carried evidence, not a fresh snapshot scan. No target finals were queried.

New boundary tests use one fictional December 29 candidate, a three-row December 27–28 history with one unverified frozen-reference row and two supported ESPN rows, and one synthetic original capture for those two selected rows. Snapshot queries use opaque mock files and read-only/query-only connection contracts; no SQLite database fixtures or writes.

The relevant compatibility suites reuse their existing fictional fixtures: three history rows/two captures, and the combined flow's 21 prior synthetic rows/one fictional target. Four frozen reference byte hashes were checked before and after. The 8,909-entry correction master is reused as a fixed reconstruction dependency, not reopened as a model cohort or attribution analysis.

## Methods and change

Refactored only **scripts/research/nba_history_availability_report.py**:
- Common full-history parsing preserves exact pin/header/width, canonical identities/seasons, flag encoding, integer scores, uniqueness, prior slate and one-to-seven-day recency.
- The public producer still requires every row to have supported ESPN provenance, ESPN IDs and False/False builder flags.
- New **verify_scoreboard_subset** reparses the complete original history and requires each selected row to be an exact member of it, including all source/score/flag claims.
- It checks the immutable snapshot fingerprint, selected NBA LIVE run and exact whole-history input path/SHA before capture body queries, then executes the existing raw-body, parsed-observation and conflict checks only for selected rows.
- The helper returns **SELECTED_ESPN_SOURCE_CHECKS** with **produces_history_report=False**. Empty or partial source checks cannot become a full-history audit.
- The public mixed-history path remains UnsupportedHistory before database access. No new mixed-history report or admission is enabled.

The helper stays inside the already versioned history module. Existing flow version binding therefore includes this source change; no new unversioned production dependency was introduced.

## Numerical findings and validation

| Verification | Result |
|---|---:|
| New subset-boundary control groups | **24 passed** |
| New immutable-baseline byte-compatibility check | **1 passed** |
| Existing history regression groups, repeated for changed code | **81 passed** |
| Existing combined-flow groups, repeated for changed dependency | **47 passed** |
| Exact GitHub-source repeat | **22 modules + 1 immutable baseline reference** |
| Fictional full history / selected ESPN rows / verified capture | **3 / 2 / 1** |
| Full supported public report/proof/result bytes versus baseline | **Equal** |
| Actual new source cohorts audited / admissions / model evaluations | **0 / 0 / 0** |

The byte-equality result is for the pinned three-row supported fixture; the 81 regression groups cover additional supported/error boundaries. It is not a proof over every possible input.

New controls verify wrong row claims/score representations, duplicate/foreign rows, unverified base exclusion, original input path/hash, subset substitution, late receipt rejection before body reads, known/future conflicts, target-date contamination, determinism and runtime propagation. A forged candidate using the subset's recomputed hash still fails the stored full-history source-pin check before raw body access.

The unchanged combined flow still generates six synthetic reports/proofs in one context, reconstructs eight source artifacts once through five read-only mock connections, and leaves one fictional admitted game pending with zero grades. Those are regression fixtures, not actual admissions or new model evidence.

[Changed producer](https://github.com/jbergmann56/sports-betting/blob/79d08483f09799ab0ad5b85e2e72a253f0357bef/scripts/research/nba_history_availability_report.py), commit **79d08483f09799ab0ad5b85e2e72a253f0357bef**. [New tests](https://github.com/jbergmann56/sports-betting/blob/8baa5b0e0cf5b9bdd48afb60bb2d51046ece0105/scripts/research/test_nba_history_scoreboard_subset.py), commit **8baa5b0e0cf5b9bdd48afb60bb2d51046ece0105**. Both were read back from GitHub; 22 exact modules and the pinned prior producer were staged and repeated with identical results on **Python 3.12.16**. All four frozen reference hashes remained unchanged. [Safe results](RESULTS_0400.json), commit **abf08e7ca8cffdb88e5531d6efba31ce7fd8a206**.

Required research-path and repository-contract checks run on the final head. They are separate from the directly executed research tests; standard CI's tests-directory discovery alone is not proof that these new scripts ran.

## Decision, uncertainty and evidence classes

Close the **shared scoreboard verification / full-history-pin prerequisite**. Keep the complete mixed-source producer and actual source-availability gate open. The [acceptance manifest](../manual-20261228/MIXED_COMPOSITION_ACCEPTANCE.json), commit **04bfd11af16ef104f38ef06b93a159e3565e2117**, marks MC-01 and MC-08 **FOUNDATION_VERIFIED_COMPOSITION_PENDING**. **Zero full composition cases are claimed complete**; the remaining cases, including impossible reference chronology MC-14, remain unexecuted as composition tests.

Original fitting/selection execution, nested fold forecasts, historical availability and disjoint prospective admission remain unresolved. Original source/recorded clocks and independent archival authenticity remain separate; no new trusted-time requirement or stricter quote-input cutoff was added.

No new actual forecasts, features, quote values, calibration, MAE/RMSE, Brier/log loss, returns/ROI, Kelly or cash P&L were computed. These metrics are unavailable for a new eligible cohort. This is synthetic source-verifier engineering, not retrospective performance, untouched out-of-sample validation, prospective validation or actual cash evidence.

Preserve **2,632 historical pairs**, **154 graded retrospective captures** (65 earlier plus 89 December 15–27, unpooled), **four pending December 28 finals**, and **zero certified untouched pairs**. Earlier 10,295 base matches, 99 extension score pairs and 24 digest-bound receipt bodies remain verified once and were not re-audited.

## Manual reconciliation, full plan and next task

Before this slot, the manual connected review registered 28 proposed composition cases and identified whole-history pin, transitive-version and impossible-chronology requirements. It reported zero Python tests while execution was offline. That remains a dated manual record. The executor recovered at 03:57:54; this slot's tests are new execution, not retroactive passes for the earlier interruptions or the 2 AM slot.

Night plan: N28-01 discovery and N28-03 synthetic eligibility are complete substeps; N28-02 original execution is open; N28-04 source/prospective validation is in progress with this shared-helper substep complete; N28-05 reconciliation is due at 6 AM.

Full tracker: **39 tasks — 0 complete, 1 in progress, 7 partial, 31 pending**.
- MOD-01: in progress.
- MOD-02–05, MOD-07–08 and FEAT-01: partial.
- MOD-06, MOD-09, FEAT-02–11, EXT-01–10 and SIZE-01–09: pending.

**Exact next task:** implement the mixed-history producer using the new full-history-bound helper, approved base/archive reference policy and executed per-route checks. Bind reference policy and newly executed dependencies to candidate/verifier context, add consistent positive fixture clocks and the MC-14 negative chronology case, prove full row coverage, then execute the full MC-01–MC-28 composition suite and relevant changed-code regressions. Keep scope blocked without locks until verified.

At the next slot refresh scoped target metadata. Actual candidates require original/source/index/receipt/registration/history/features, normalization and binding before private admission locks and admitted unique finals. No immediate user input is required.

Update PR #60, PLAN_B, the active handoff and the same Page; read back both headings, last completed night, manual notes, 4 AM slot and all 39 tasks. Preserve frozen R3/R4/V3 and Plan A; no fit/refit, promotion, registry, runtime, capture, tier or sizing changes.
