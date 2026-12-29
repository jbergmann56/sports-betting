# NBA Plan B — connected mixed-history composition review

December 29, 2026, manual continuation after the verified 03:36 Central source-map checkpoint; night **20261228**. Latest verified scheduled slot: **3 AM**. The **2 AM slot remains unverified**.

Resume [mixed-history review](MIXED_HISTORY_REVIEW.md) at d4ef353de7a298c3b18aad9ef86522fd05f03b3c and [transport note](MIXED_HISTORY_TRANSPORT_NOTE.md) at a67274f26b37e45c44668ef6c2dbc357a7826c18. The live Page and PR #60 were read first; no Page Agent Instructions were present. [This run's plan](MIXED_COMPOSITION_PLAN.md), commit 7e1b834d787f5e455e8f16044b15466b5211c492, was recorded before review.

## Objective, hypothesis and baseline

Specify the source checks and interfaces required for a full mixed-history producer. The hypothesis was that connected code review could resolve the implementation contract while execution was unavailable, without weakening existing source or chronology requirements.

The baseline is the tested 46-group partition helper. It returns **PARTITION_MAPPED_NOT_AUTHENTICATED** and creates no history audit or admission. Frozen R4 **NBA_PREVIOUS_PRODUCTION_R4_20261030** remains the model baseline; R3 **NBA_AUTHORITATIVE_R3_20261029** is the challenger, and V3 **NBA_V3_FULL_MARKET_20261122** stays separate. No model scoring, feature or quote refresh, fitting, promotion or Plan A change occurred.

## Sources, coverage and method

Reviewed nine source modules/scripts from GitHub: the history producer, partition helper and tests, binder, source/seal producer, registration producer, combined flow, frozen-base lineage checker and extension-receipt checker. The [composition specification](https://github.com/jbergmann56/sports-betting/blob/c022e589cb04cc455e529e8d66ca784b40480c25/docs/research/nba/manual-20261228/MIXED_COMPOSITION_SPEC.md) records their paths, interface requirements and approved reference pins.

Also read verify.yml on the research head and PR merge ref, plus decoded contract-job **162397992291** logs from successful workflow **52493704256**, head a67274f26b37e45c44668ef6c2dbc357a7826c18. These are code/schema/log sources, not an NBA sample.

No actual history rows, provider bodies, forecasts, prices, accounts, target finals or new source inventory were read. The only new numerical inspection was calendar-date subtraction in the existing fictional fixture: three prior rows dated December 27–28 for a fictional December 29 target.

The method was static inspection of source pins, function calls, report assertions, verifier versions and fixtures, followed by a registered acceptance matrix. No new Python execution result is claimed.

## New findings

1. **Preserve the original full-history pin.** The existing producer checks the selected snapshot's exact history path and SHA. Reusing scoreboard checks for an ESPN subset must not create a replacement CSV or invented history hash. The final checked union must cover the original full input exactly.
2. **Bind new dependencies and reference policy.** Current flow versions cover 14 executed modules. The new mixed producer and its partition, identity, base-lineage and receipt dependencies must participate in verifier-version binding. Approved reference policy must also be bound to the candidate context and proof.
3. **Routing fixtures are not source-eligibility fixtures.** The current positive routing fixture declares base availability on November 12 for a fictional December 27 score: **45 calendar days before the game date**. Its extension availability on December 21 precedes its December 28 score by **7 days**. This is acceptable for testing a non-authenticating mapper, which emits no audit. It cannot become a positive full-source-availability fixture. Composition must reject impossible chronology and use consistent post-game, pre-scoring times in positive eligibility fixtures.

These date gaps were calculated from the existing fictional values in connected JavaScript orchestration. They are not Python test passes, actual game evidence or a failure of the earlier mapper's explicitly limited contract.

The implementation sequence, raw payload, approved source authority, per-route evidence classes and **28 proposed acceptance cases, MC-01–MC-28**, are saved. Every case is **NOT_RUN** with no execution evidence in the [acceptance manifest](https://github.com/jbergmann56/sports-betting/blob/5ae2f6eb341f3368b653c1d26398ab0b4d95f009/docs/research/nba/manual-20261228/MIXED_COMPOSITION_ACCEPTANCE.json).

| New work in this continuation | Quantity |
|---|---:|
| Source modules/scripts reviewed | 9 |
| Integration requirements identified | 3 |
| Proposed acceptance cases | 28 |
| New Python cases executed / passed | **0 / 0** |
| Actual source rows / bodies rechecked | **0 / 0** |
| New history reports / admissions / model evaluations | **0 / 0 / 0** |
| Target results read / certified untouched pairs added | **0 / 0** |

## Execution blocker and CI boundary

The executor was last reported offline. A read-only pwd probe after a brief wait returned no result within ten seconds. No local command output, analysis, retry pass or interrupted analysis replay is claimed. Connected GitHub review advanced independently.

Green repository CI does not establish execution of these research scripts. The merged workflow and job log explicitly run **python -m unittest discover -s tests -v**; there is no explicit invocation of scripts/research/test_nba_history_source_partition.py. Its earlier 46-group local saved-source pass remains separate verified evidence. No workflow was changed.

No new implementation code was written or classified as tested. After implementation changes, the relevant 81-group history and 47-group flow regressions, new composition cases and exact GitHub-source repeat must run. Unchanged cohorts and unrelated completed suites must not be repeated without changed inputs or a new failure.

## Decision and uncertainty

Close only this connected implementation-contract review. The full mixed-history producer remains unimplemented and unverified. The existing UnsupportedHistory technical block remains; a complete partition cannot replace source checks. Unavailable execution creates no permanent candidate rejection or admission lock.

Recorded scoring-start criteria and external archival/clock limits are preserved. No new trusted-time requirement is introduced. Original fitting/selection execution, nested fold forecasts, historical availability and prospective admission remain open.

No new MAE, RMSE, Brier score, log loss, calibration, return, ROI, Kelly or actual cash P&L is available for a new eligible cohort. No accuracy, profitability or promotion decision changed.

Preserve **2,632 historical pairs**, **154 graded retrospective captures** (65 earlier plus 89 December 15–27, unpooled), **four pending December 28 finals**, and **zero certified untouched pairs**. Earlier 10,295 base matches, 99 extension score pairs and 24 digest-bound receipt bodies are carried evidence, not recomputed here.

The last actual source inventory remains scheduled 3 AM: 16 backups, latest Dec28T160646Z; 23 NBA date folders, latest December 28; zero newer captures. The earlier 57 LIVE manifests and zero target records are carried, not rescanned.

## Full plan status and exact next task

N28-01 discovery and N28-03 synthetic eligibility are complete substeps. N28-02 original execution is open. N28-04 source/prospective validation is in progress; partition and composition-specification preparation are complete. N28-05 reconciliation is due at 6 AM. This manual review does not create a 4 AM run or verify 2 AM.

Formal tracker: **39 tasks — 0 complete, 1 in progress, 7 partial, 31 pending**.

- MOD-01: in progress.
- MOD-02–05, MOD-07–08 and FEAT-01: partial.
- MOD-06, MOD-09, FEAT-02–11, EXT-01–10 and SIZE-01–09: pending.

**Next:** recheck the executor, implement the specified mixed-history composer and 28 acceptance cases, then run the relevant changed-code regressions and saved-source repeat. Retain the scope block until execution is verified. Connected contract work can continue if execution remains unavailable; no user input is needed for implementation once the connection recovers.

At the next scheduled slot refresh scoped target-source metadata. Actual candidates still require source/index/receipt/registration/history/features, normalization, binding and private admission locks before admitted unique finals.

Update PR #60, PLAN_B, the active handoff and the same Page. Preserve both Page headings, the last completed night, dated manual notes and all 39 tasks. Frozen releases and Plan A remain unchanged.
