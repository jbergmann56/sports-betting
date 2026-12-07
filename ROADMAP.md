# Migration roadmap — reproducibility before automation

## Phase 0 — complete in this export

- Carry forward the November 11 authoritative rolling-history snapshot.
- Import the original five-sport model source packages as *legacy reference*
  code, without promoting or silently refitting any model.
- Audit 28 capture batches, 1,156 events, 6,936 quotes, 10,173 scores, and 148
  matched settled games; reproduce November 11 production-score classification.
- Preserve the 88 hypothetical same-cohort parlays as research-only observations.
- Provide a CLI and automated audit regression tests.

## Phase 1 — stable price ingestion (core done 2026-11-11)

Done: date-independent Bovada client (`gambling/bovada/`), URL-variant ladder
for the CDN stale-cache failure, response classification, retries/backoff,
per-market parsing with explicit states, event-page recovery, append-only raw
captures with checksums, `Date − Age` snapshot times, `fetch --replay`, golden
tests against archived NFL/NBA payloads and fault-injection tests.

Also done: package cleanup into importable modules (`config`, `odds`,
`timeutil`, `history`, `db`, thin `cli`), and the persistent rolling SQLite
history — hashed numbered migrations, one-time verified import of the frozen
archive, `ingest` of capture JSON (raw bodies stay as files, verified by
sha256), append-only triggers, line-movement / latest-price / fetch-health
views, and point-in-time exports.

Remaining:
- Cross-check each board against an independent schedule (ESPN) so games the
  book never listed are labelled `NOT_LISTED_BY_BOOK` rather than invisible.
- Optional re-sweep to tighten cross-sport skew under the 120 s cohort rule.
- A versioned normalization view mapping legacy `side`/`game_key`/status
  conventions onto the current vocabulary (legacy rows stay as recorded).
- `legacy_ops/fetch_nov11_*.py` are kept as archived evidence; do not use them.

## Phase 2 — one model adapter at a time

Model registry done (2026-11-11): 18 releases registered with artifact hashes,
role/authority history and mappings for all 29 legacy labels; every archived
score is attributed. Releases marked `PARTIAL` / `ARTIFACTS_MISSING` keep their
archived predictions but cannot make new ones until rebuilt as a *new* release
that reproduces the archived outputs (NCAAFB V2 is likely rebuildable from
`authority.json`). NBA R3 and the NHL challengers are candidates for retirement.

For each NHL, NBA, NCAABB, NFL, and NCAAFB champion/challenger release:

1. Register the release and its artifact hashes; record feature cutoffs and train/validation boundaries.
2. Refactor the existing source into a uniform `score(game, odds, state)` contract.
3. Compare exact known-game Model P, tier, EV, and Full/Adjusted Kelly against
   golden outputs for several archived cohorts.
4. Fail closed on missing features; preserve Pass ledger and blocker reasons.
5. Only then enable daily scoring for that sport; no automatic refits/promotions.

## Phase 3 — results and accounts

- Daily ESPN finals imported separately from raw Bovada bets.
- Immutable odds snapshots; append game result events; calculate hypothetical
  market outcomes but never equate them to money won or lost.
- Import user-account wagers using unique transaction IDs, wager legs and
  settlements; reconcile cashback, casino/poker, and manual adjustments.
- Produce original tier as of recommendation and tier under current model
  separately, including unmatched and unverifiable recommendations.

## Phase 4 — independent parlay research and bonus ledger

Exact sportsbook multi-leg quote required. Same-day, distinct-game legs only.
Measure realized out-of-sample log growth and both bonus objectives after real
qualification and account rules have been verified. The model stays research
only until proper promotion criteria are satisfied.

## Phase 5 — optional interface

Only after the core CLI is reliable, add a lightweight local dashboard. A
Streamlit interface is a practical option; a server or cloud deployment is not
necessary for the initial workflow.

## Completion conditions

The migration replaces ChatGPT operational scoring when one reproducible
command performs: capture today's odds, score all available games with the
frozen champion and challenger, flag new vs previous bets, log passes and
missing inputs, attach yesterday's finals, update historical ledgers, calculate
research parlays, and export the chronological bet sheet—without manual data
repairs and without a chat history dependency.

## Phase R1 — repository/workstream reorganization (2026-11-24, in progress)

- [x] Preserve pre-reorganization migration plan in `docs/history/migration-roadmap-2026-11.md`.
- [x] Publish canonical engineering policy, package boundaries, branch strategy, model-authority and shared bet-sheet contract.
- [x] Publish separate NFL, NCAAFB, NBA, NHL, NCAABB and Streamlit specifications.
- [x] Scaffold sport model and bet-sheet packages and CI documentation gates.
- [x] Run offline tests and frozen-history audit in GitHub Actions (run 45529455524): documentation gate, unit tests, and frozen-history audit passed. Five-sport *live-model parity* remains a separate, outstanding certification.
- [ ] Merge validated `reorg/v1` to `main` only after checks.
- [x] Create six workstream branches provisionally at reorg/v1 head; synchronize them with validated main after integration.
- [ ] Verify separate offline/local backup before untracking any cleanup candidate.
- [ ] Inventory and integrate post-November-11 model and bet-sheet changes from their actual source.

This phase is structure and documentation only: no model promotion, recalibration, odds/pricing logic change, or wager settlement rewrite is authorized. The archived November 11 board is not necessarily the newest bet sheet.

## Research-to-development handoff — documentation package

- [x] Prepare a Claude Code-readable repository, model, bet-sheet, wagering/parlay/bonus and provenance brief in `docs/handoff/`.
- [x] Link Claude and agent entry instructions to the handoff, with a reusable research change-request template and implementation-report workflow.
- [ ] Complete five-sport latest-code/authoritative-release inventory, including out-of-repository files and uncommitted changes.
- [ ] Implement first independently approved research decision with paired frozen replay, documented release ID and golden tests.
- [ ] Build a continuously validated, all-rows chronological bet-sheet export per sport, then separate Streamlit UI integration.

Historical provenance, immutable original score/authorization and unknown account data limits remain in force. Handoff docs are **not** certification that these features already work.

## Five-sport transfer audit (2026-11-24)

- [x] Inspect all 18 seeded release artifact/authority statuses and code-dependency paths; document evidence and gaps in `docs/handoff/MODEL_TRANSFER_AUDIT_2026-11-24.md`.
- [x] Inspect six user-supplied NCAAFB file schemas/counts/hashes; **metadata only**, no raw data transfer to Git and no authority promotion; see `docs/handoff/LOCAL_INPUT_INVENTORY_2026-11-24.md`.
- [x] Publish Claude model-transfer runbook and startup instructions.
- [ ] Retrieve/verify missing (NHL controls: recovered — rebuilt exactly, SHA-256 `4b6119a0…`, in the NHL golden fixture), NCAABB V5 parameter freeze, NCAAFB Weeks8-10 posterior/inputs, NBA R3 challenger, and frozen NFL ZIP scorer members.
- [ ] Execute per-release historical parity and model checksum checks in Claude's development checkout; this ChatGPT audit inspected sources but did not execute five sport runners.
- [ ] Implement the certified shared scoring interface and first live adapter **without changing frozen model outputs**.
- [ ] Reconcile current-season chronology, exact quotes, original tiers, score statuses and all-rows bet-sheet exports.

## Executed transfer parity (2026-11-24, Claude Code)

See `docs/research/implementations/2026-11-24-model-transfer-readiness.md` and the companion `2026-11-24-release-readiness-inventory.csv`.

- [x] Run per-release frozen replays with unchanged scorers: NFL Nov 10 (in-repo), NBA R4 Nov 12, NCAAFB Nov 2, NCAABB V4 Nov 1 and NHL Day-0 Nov 12 reproduce archived outputs exactly; NBA Oct 29 reference does **not** match (research question Q1).
- [x] Identify environment pin: NCAABB V4 binary requires scikit-learn 1.8.0.
- [x] B2–B3: pinned model environment (`requirements-models.txt`, scikit-learn 1.8.0) and golden replay harness with five hashed fixtures (`docs/golden-fixtures.md`); all five PASS in the pinned environment; CI `golden-replay` job added (NCAABB skips without external inputs).
- [ ] B1: external-input storage — superseded by the model-input database design (`docs/model-data/`).
- [ ] B4: readiness CLI.
- [x] B5–B7: adapter contract v2 (conditional probabilities, push states, NOT_EVALUATED_BY_MODEL, labelled complements per PR #4 decisions 3–4), push-aware EV/Full Kelly, Adjusted Kelly pass-through with method/certification, all-rows chronological CSV + Excel bet sheets (`tests/test_scoring_v2.py`, 22 tests).
- [x] NFL frozen-replay adapter (REV2-CAL + W8) with golden parity and 72/72 archived-row match; complete 144-row bet sheet.
- [x] NHL Day-0 frozen adapter (ML/PL/OU champions + V3/PL V1/V15 challengers) with golden parity: 132/132 archived rows, original 81 PASS / 44 UNSCORED / 7 RESEARCH_POSITIVE_EV split, model push probability on integer totals; no release wager-authorized.
- [x] NCAAFB Week 8+ frozen adapter (spread PP-V2 champion / continuous-V1 challenger, shared ML rule, shared OU research rule) with golden parity on the Nov 2 board: 186/186 archived tiers, probabilities, EV and Full Kelly unchanged; fresh scorer rerun identical within 1e-9; 496-row sheet with 6 PRODUCTION_QUALIFIED (registry-authorized) rows.
- [ ] Remaining adapters in order NBA → NCAABB, each with golden parity.
- [ ] NCAAFB live use: weekly pregame features, posterior/quadrature refresh decision, published SRS gate source, results ingestion; reconcile Nov 6–10 `model_scores` batches in the user database against this adapter.
- [ ] NHL live use: control-file refresh decision (frozen through 2025), V15/PL V1 inputs, ChatGPT evaluation of Day-0 edge.
- [ ] NFL live pipeline: current schedule/results source and capture-to-board converter.
- [ ] Still missing: NCAABB V5 freeze parameters, NBA R3, NHL ML V3/PL V1/V15, Grand Salami release evidence.

No model was refit, re-tiered or promoted; no wager authorization changed.

## NCAAFB Plan A operational continuation (2026-12-01)

- [x] Connect configured EV-first sorting and same-quote negative and conditional EV comparisons to the daily interactive HTML and JSON projections.
- [x] Round-trip the standardized Excel export in the daily integration test. Require the NCAAFB golden replay to execute in CI.
- [x] Preserve a provenance-only Week 90 SP+ source capture with provider/model week separation and source timestamps.
- [x] Recover and SHA-verify the pinned R13 model-only archive; its untouched Week 11 replay reproduces 67 games / 201 market records and remains offline research-only.
- [ ] Recover standalone December 1 board and schedule evidence plus the original postseason executable/certification. Run exact committed Week 90 end-to-end scoring and reconcile the interactive view and workbook against those original inputs.
- [ ] Verify any applicable SP+ forecast and actual-cash cohort evidence before showing sourced benchmark EV or settled cash performance.

## NCAAFB Plan A operational completion — consolidated 2026-12-03

This section consolidates the existing NCAAFB Plan A continuation with the
approved operational completion request. It does not reopen completed work or
expand model research. Plan B statistical research remains separate.

- [x] Preserve frozen R13 authority, regular-season Champion, and approved
      postseason Challenger boundary.
- [x] Recover and SHA-verify the R13 model-only archive; keep it
      `OFFLINE_RESEARCH_ONLY` and never promote it automatically.
- [x] Verify the existing daily presentation, all-row ledger, negative and
      conditional EV comparisons, Excel/CSV/JSON export contracts, and fail-closed
      missing-data behavior.
- [x] Re-run the NCAAFB adapter, bridge, workbook, and daily integration tests.
- [x] Recover the surviving Dec. 1 Week 90 workbook and preserve its source,
      quote-timing, and research-only limitations.
- [x] Execute the integrated R13 research scorer against the latest supplied
      Dec. 5 board and project the 50-row ledger into dynamic HTML plus complete
      Excel, CSV, and JSON outputs. It is explicitly retrospective/research-only
      because the standalone schedule, results chronology, and quote timing are
      not verified; keep every missing field and reason intact.
- [x] Add the complete scored ledger to the committed daily interactive output,
      with a positive-EV view control; retain the chat summary as a separate view.
      Display Segment beside Model/Tier/Status; missing structural segments
      remain blank with their row reason available.
- [x] Label integer-line conditional Full Kelly as a single-bet diagnostic while
      preserving the frozen ledger and distinct adjusted-sizing authority.
- [x] Render the NCAAFB daily interactive chat and complete ledger as compact
      sortable tables with separate default views and mobile horizontal scrolling.
- [x] Carry a separately labeled retrospective SP+ moneyline EV estimate through
      the full export, interactive ledger, and numerical coverage receipt.
- [x] Surface all available model-specific EV comparisons side by side in the
      NCAAFB interactive all-record view, including negative/zero values and
      separately labeled conditional EV; keep unavailable comparisons blank
      with the source row status reason.
- [x] Exclude the unavailable postseason Champion from the current run at the
      user's direction. Use the available late-season regular-season models as
      research challengers only; keep production authorization `NO`.
- [ ] Finish numerical coverage where authenticated sources and quotes support it.
      Latest Dec. 5 research run: internal EV and Full Kelly 10/50; SP+ forecasts
      50/50 and retrospective SP+ ML EV 10/50; certified baseline EV and
      Adjusted Kelly 0/50. Keep every timing/release gap explicit.
- [x] Capture the exact published SP+ Week 14 forecasts for all five games on
      the Dec. 5 manual board from the identified `FBS Week 14` source sheet;
      retain the source URL, row identity, kickoff, source modification time,
      retrieval time, and unverified observation status. The existing 50-row
      ledger was then projected through the presentation renderer, populating
      separate retrospective SP+ ML EV for 10/50 records in the complete
      exports. This did not rerun R13 scoring; certified baseline EV remains
      empty and quote-timing reconciliation remains open.
- [x] Preserve record-level EV, Full Kelly, and Adjusted Kelly missing reasons
      in the complete NCAAFB export and interactive metadata. Existing reasons
      pass through; missing EV/Full Kelly reasons use the row's existing status
      reason; absent Adjusted Kelly defaults to `NOT_SUPPLIED_BY_RELEASE`. No
      missing value is converted to zero.
- [x] Reconcile the historical NCAAFB cash cohort from the Gambling P&L export:
      2 settled bets, $39.00 risk, −$39.00 P&L, and −$19.50 per bet. Keep it
      separate from the Dec. 1 Week 90 board because no verified pre-bet join
      exists.
- [ ] Reconcile the integrated outputs against a standalone, timestamped
      board/schedule; do not assign the historical cash cohort to current-board
      rows without a verified join. Postseason Champion scoring is deferred at
      the user's direction; late-season regular-season models remain research-only.
- [x] Synchronize the implementation and public-safe verification record to
      NCAAFB draft PR #29 without merging or promoting models.

Current blockers for an authenticated Dec. 5 run are the missing raw
Bovada response, quote IDs and capture timestamp; retrospective Week 13 results
retrieved after the board cutoff; unverified SP+ observation/quote chronology
(so certified baseline EV stays empty); no verified current-board wager join;
and no release-supported Adjusted Kelly for the current slate. The local shared
historical score store ends on Nov. 22 and does not fill these gaps. Postseason
Champion scoring is deferred at the user's direction. These limits do not block
the research-only late-season scorer or justify invented values.




## NCAAFB Scorecard Population Remediation — S20 verification (2026-12-05)

- [x] Re-run the targeted NCAAFB renderer, display, workbook, and SP+ tests: 42 passed, zero skipped.
- [x] Execute the archived `NCAAFB_20261102` golden replay with `--require-execution`: all eight output artifacts matched; no differing columns; maximum absolute numeric difference 2.08e-14.
- [x] Run full test discovery: 215 passed, zero failures, zero errors; one unrelated NCAABB golden fixture skipped because its external historical inputs are unavailable. Strict zero-skip validation remains red for that skip.
- [ ] Re-run the latest Dec. 5 manual board through the exact integrated scorer. It remains blocked by the missing authoritative Week 14 schedule.
- [ ] Populate certified SP+ EV only after quote/forecast timing is verified; current 10/50 retrospective SP+ ML values remain explicitly unverified.
- [ ] Recover Adjusted Kelly from an approved model-specific calibration; no calibration was inferred.
- [ ] Populate cash performance by score row only after verified pre-bet wager attribution; keep the reconciled historical cash cohort separate meanwhile.

Formal scorecard plan count is now 22/52 (42.3%) after reconciliation to the original task list: A 3/11, B 3/7, C 6/10, D 3/9, E 1/6, F 6/9. Newly counted complete: C6 supported retrospective SP+ ML EV comparisons; D9 reconciliation of the current NCAAFB cash cohort to the authoritative accounts export; F5 NHL-style interactive table; F7 cross-format export parity. The complete coverage boundaries and exact commands are in `docs/research/ncaafb-scoring-completeness-s20.md`. Frozen R13 and Plan B separation are unchanged; PR #29 remains draft and unmerged.


Latest Dec. 5 board scoring, exact R13 archive rehash, and historical-source
coverage audit are recorded in `docs/operational/ncaafb-plan-a-20261201.md`.
The formal 52-task count remains 22/52 until evidence is mapped to its task
ledger. The Dec. 5 R13 run remains retrospective and research-only.


## NCAAFB export compatibility — 2026-12-06

- [x] Give complete-export source columns distinct names when they collide with display headers under case-insensitive CSV readers; preserve every value and validate the schema with regression tests.


## NCAAFB scorecard delivery — S22 (2026-12-06)

- [x] Regenerate and read back the complete Dec. 5 scorecard package with portable case-insensitive CSV headers and a separate reconciled historical cash cohort export. Preserve zero score-row cash joins and all missing-value reasons.
- [x] Verify 50-row key and numeric parity against the latest integrated retrospective run, validate all export formats, and run the 46-test focused local suite with zero skips.
- [x] Populate the available cross-model comparison columns in the regenerated all-record view and exports, preserving negative values and missing reasons (F6).
- [x] Execute and reconcile the fully regenerated 50-row scorecard package across the integrated ledger, HTML, Excel, CSV and JSON (F8).
- [ ] Certify repeatable daily scoring from authenticated point-in-time board, schedule, benchmark and model inputs (F9); no missing values are estimated or promoted.

Formal 52-task progress is 24/52: A 3/11, B 3/7, C 6/10, D 3/9, E 1/6, F 8/9. See `docs/research/ncaafb-scoring-completeness-s22.md` for coverage, hashes, and remaining evidence limits.


## NCAAFB scorecard delivery — S23 control wager separation (2026-12-06)

- [x] Separate the reconciled $1 Tulsa control ticket from the $38 primary historical wager in append-only cash CSV/JSON outputs and the updated Dec. 5 Excel workbook. Keep both outside current score rows and original-model attribution.
- [x] Read back the cash labels and amounts, confirm the 50 score rows are unchanged, and scan the workbook for formula errors (zero matched).
- [x] Run full test discovery: 219 passed, 1 skipped, 0 failures, 0 errors. Strict zero-skip gate remains open for the unavailable external NCAABB historical input.
- [ ] Certify repeatable daily scoring from authenticated point-in-time board, schedule, benchmark and model inputs (F9). Two repeated saved-bundle runs match, but their board and features are not authenticated point-in-time evidence.

Formal progress is 25/52: A 3/11, B 3/7, C 6/10, D 4/9, E 1/6, F 8/9. Newly complete: D5, isolate the $1 control. See `docs/research/ncaafb-scoring-completeness-s23.md` for verification, hashes, and limits. The Dec. 5 run remains retrospective/research-only, production is NO, and PR #29 remains draft/open/unmerged.

## NCAAFB Scorecard Population Remediation — S24 (2026-12-06)

- [x] Reconstruct the missing pre-wager linkage for the primary historical ticket from the recovered workbook, its pre-placement NCAAFB Betsheet report, and the reconciled settlement source. The local audit records a shared match to two research-only signals; private ticket detail stays out of Git, both signals remain unauthorized, and their shared cash result is not added twice.
- [x] Preserve the Dec. 5 score ledger unchanged while adding a local historical signal-match view; no current score row receives cash P&L.
- [x] Verify the eight-output frozen NCAAFB golden replay; all outputs are IDENTICAL. Focused suite: 59 passed, zero skipped. Full suite: 219 passed, one unrelated NCAABB external-input skip.

Formal NCAAFB scorecard progress: **26/52 (50.0%)** — A 3/11, B 3/7, C 6/10, D 5/9, E 1/6, F 8/9. Remaining: A4–A11; B3, B5–B7; C7–C10; D3, D6–D8; E2–E6; F9. F9 remains open pending authenticated point-in-time inputs. The Dec. 5 run is research-only; PR #29 remains draft/open/unmerged. No model promotion or merge.


## NCAAFB Scorecard Population Remediation — S25 (2026-12-06)

- Progress: **27/52 tasks complete (51.9%)**. See the [S25 checkpoint](docs/research/ncaafb-scoring-completeness-s25.md) for the full task status and evidence.
- Newly completed: E2 (archive search for an NCAAFB Adjusted Kelly optimizer; no NCAAFB-specific executable optimizer or Champion posterior-node archive was found).
- Cash timing correction: later v10/v14 account-time review supersedes the early v7 interpretation. Of 36 exact-contract archive matches, 34 are post-bet; the remaining two account rows are not independently verified. D6–D8 remain open. The reconciled two-ticket cash cohort stays separate from model attribution.
- Remaining: A4–A11; B3, B5–B7; C7–C10; D3, D6–D8; E3–E6; F9.
- Dec. 5 output remains research-only; zero current score rows receive historical cash. Adjusted Kelly, verified structural segments and certified SP+ spread/total EV remain unavailable.
- PR #29 remains draft/open/unmerged. No model promotion or wager authorization changed.
