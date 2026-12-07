# Migration roadmap — reproducibility before automation

# Current Plan B status — 2026-12-01

The NHL Plan B implementation is operational for frozen V11 scoring from manual pasted sportsbook lines. Full archived replay, partial-slate conservation/recovery, delivery publication, official NHL schedule capture, staged historical-results refresh, and PuckCast provenance validation are implemented and covered by passing CI. The daily historical-refresh wrapper is `gambling.betsheets.nhl.run_with_history`; it stages a read-only historical update before invoking the unchanged scorer and records hashes in `workflow_inputs.json`.

Open gates are certification gates: live PuckCast capture is certified with runtime `PUCKAPI_KEY`; completed-results coverage and full daily-run acceptance require additional live official evidence; cross-assistant parity and final PR review remain pending. Modeldata migration, calibration, model promotion, sportsbook automation in ChatGPT, and authorization changes remain out of scope.


## Plan B Windows reproduction — 2026-12-01 (local, unmerged)

Publication blocker resolved locally: shared NHL `publish_new` uses Windows no-replace rename, retaining POSIX hard-link publication. Excel, display JSON and staged result DB publication now pass. Added actual-filesystem existing-target and eight-writer concurrency regression tests. NHL suite: 71 tests passed in 2.508 seconds. Earlier failed run below is retained as diagnostic history. Official API certification remains blocked: direct urllib DNS failure and independent retrieval tool could not access the endpoint. Full-suite/audit/replay checks recorded separately in local logs; no live certification or merge claimed.

- Reconstructed PR #23 head 07a6cc679efbd5a42e4caab17743972f11b6f48c from the cached Git archive and 22 hash-verified GitHub files.
- Located Python 3.12.7 at C:/ProgramData/anaconda3/python.exe. Git synchronization is deferred; local work is permitted.
- Corrected results-updater test connection lifetime: SQLite transaction contexts do not close connections. Tests now explicitly close connections after commit/rollback, allowing Windows cleanup.
- Ran `python -m unittest discover -s tests -p 'test_nhl*.py' -v` with TEMP/TMP in the workspace: 69 tests, 65 passed, one failure and three errors. Remaining publication paths encounter Windows hard-link permission denial. No acceptance gate is waived, and this is not full delivery certification.
- Production scorers, parameters, model authorization, accounts and historical evidence unchanged. Full-suite verification and Git synchronization remain pending.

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
  - [x] 2026-11-25: ESPN scoreboard collector for all five sports (`gambling/results/espn.py`, migration `0007_espn_results`, `python -m gambling results fetch|conflicts|nba-history`). Raw responses are kept with URL, request date, retrieval time and SHA-256; every event is observed; finals are recorded once in `official_game_results` and never overwritten (differences go to `espn_result_conflicts`). NBA history feed writes base + ESPN finals to a new file and blocks on team names the base never used. 0007 verified on a copy of the real database (31 existing tables unchanged).
  - [x] Reconciliation: the user database's 15 NBA finals (Nov 8–9) agree with the manually transcribed R4 history; the one key mismatch is the Clippers name (below).
  - [x] First live fetch on the user PC (2026-11-25, NBA 2026-11-24): 3 events, 3 finals recorded, 0 conflicts. This applied 0006 + 0007 to the live `data/gambling.sqlite` (backup `data/archives/gambling.sqlite.pre-0006-0007.20261125.bak`). Migrations 0001–0007 are now frozen (`tests/test_migration_freeze.py`).
  - [x] 0008 `espn_result_retrievals`: a re-fetch that returns identical bytes records only the retrieval, not another full capture.
  - [ ] Daily scheduled fetch (all sports, previous day) on the user PC (user runs it manually for now).
- [x] 2026-11-25: reconciliation of recorded history (`gambling/reconcile/`, `python -m gambling reconcile`, `docs/reconciliation/2026-11-25-recorded-history.md`): NHL 552/552 Day-0 rows exact; NBA 138/138 FIVE_SPORT rows exact with two documented history explanations, 60/60 R4_R3 decisions exact. Findings for ChatGPT: Nov 8 Pelicans @ Clippers renamed in the frozen NBA history after the Nov 9–11 runs; Nov 7 preview on pre-Nov 6 history.
- [ ] NFL / NCAAFB / NCAABB reconciliation: needs the capture→board converter (NFL) and the recorded runs' daily feature inputs (NCAAFB/NCAABB).
  - [ ] Data-quality finding for ChatGPT review: the frozen NBA history uses both "Los Angeles Clippers" (through 2026-11-08) and "LA Clippers" (2026-10-28 onward, 6 rows), so V27 features split the team. Not changed (frozen evidence).
- Immutable odds snapshots; append game result events; calculate hypothetical
  market outcomes but never equate them to money won or lost.
- [x] 2026-11-25: pre-import profile of the Bovada exports (`python -m gambling accounts profile`, `docs/accounts/README.md`): coverage from complete runs only, NOT_COVERED gaps (never zero), counts, duplicates and changed versions, balance chain, P&L baseline reconciliation. Read-only.
- [x] Profile run on the user PC (2026-11-26): 2,233 transactions, Sep 20 – Nov 24 covered without gaps; one shared balance chain holds; 574/683 baseline wagers matched, none missing in covered time; Sep 2–20 NOT_COVERED (31-day API limit). Zero-page failed runs reported as failed attempts (701984a).
- [x] Cross-platform test fixes: NHL adapter tests and regression sheet compare with the golden 1e-9 tolerance (Day-0 math differs in the last digit between Linux and Windows C libraries); Excel test closes its workbook; CI runs on every PR, including stacked ones.
- [x] Raw import into the separate `data/accounts/accounts.sqlite` (`python -m gambling accounts import`): files, pages, every transaction version and sighting, coverage windows, verbatim P&L baseline; gated, atomic, idempotent, append-only. Verified on synthetic exports and the real baseline (16 tables identical).
- [x] DQ-01…DQ-12 cleanse (`python -m gambling accounts cleanse`, accounts migration `0002_cleanse`): rule log in `dq_issues`, canonical rows only when all hard gates pass, append-only, deterministic. Gates pass to the cent on the real baseline.
  - [ ] Data-quality finding for review: 166 "New"-cohort evidence links imply placements exactly +6 h after the baseline UTC time; the real raw import decides whether the baseline times are Chicago local time labelled UTC.
- [x] Run import + cleanse on the user PC against the real exports (2026-11-26: DQ run 1 PASSED, 15/15 gates, 199 links).
  - [x] +6 h finding resolved: "New"-cohort baseline placement and settlement times are Chicago local time labelled UTC (raw transactions); DQ-05 corrects placement and settlement times from raw.
- [x] DQ-13 raw ticket ledger (`gambling/accounts/ledger.py`, accounts migration `0003_raw_tickets`): one row per bet reference from raw PL/ST/US/VD transactions; gates require raw = baseline P&L and stake to the cent (184/184 on the real data); `tickets_after_baseline` view.
- [x] Re-run `accounts cleanse` on the user PC (applied 0003; run 2 PASSED, 18/18 gates, 924 raw tickets).
- [x] DQ-14 raw non-sports ledger (`gambling/accounts/nonsports.py`, accounts migration `0004_raw_non_sports`): treatment per raw category learned from baseline rows with raw ids; gates require no conflicts and every matched row reproduced to the cent; analogy/unclassified flagged, never zero.
- [ ] User sign-off on the learned non-sports rules (PC run evidence) before post-baseline totals become account P&L; decide BN-FT non-zero rows (bonus forfeits).
- [x] PC run 3 (2026-11-27) FAILED the two DQ-14 gates: 5 categories with zero-P&L label changes in the baseline (46 rows). Fixed: label-only disagreements on zero-P&L rows are logged, not gate failures; money disagreements still fail.
- [ ] Re-run `accounts cleanse` on the user PC (run 4).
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

## Claude Code model and bet-sheet integration — proposed revision 2026-12-07

**Full cross-workstream plan:** `docs/migration/CLAUDE_CODE_MODEL_BETSHEET_INTEGRATION_2026-12-07.md`. This documentation-only update reflects newer work on separate development branches and **does not** assert that it is merged to `main` or approved for production.

- [x] Reconcile GitHub branch/PR status across core integration and NBA/NHL/NFL/NCAAFB/NCAABB research; identify recent recovered NBA R3 challenger, NHL V11 manual runner and NCAABB V5 frozen replay evidence.
- [x] Specify a common versioned input, model-run and all-row export contract for manual pasted Bovada lines, automated captures, CLI, Excel and future UI.
- [ ] Merge/verify the golden fixtures, Adapter v2, SQLite `md_*` store, frozen sport adapters, results and account branches in dependency order; do not merge research authority by implication.
- [ ] Integrate newer sport branch work and data provenance with frozen golden parity and per-market production/research authority intact.
- [ ] Complete validated manual-board ingestion, cash P&L linkage and per-sport dual-run acceptance; record independent cutover decision for each sport.
- [ ] Build a new Streamlit frontend over the shared APIs; optional cloud deployment remains a separate future decision.

No frozen scorer, price, tier, Kelly method, betting authorization, actual wager record or data migration was changed by this documentation update.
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
- [x] NBA R4 (V27) frozen adapter with golden parity on Nov 12: 12/12 archived rows (tier, P, EV, Full Kelly, shadow portfolio Adjusted Kelly) unchanged; rerun identical within 1e-9; scorer quote JSON rebuilt byte-identically from the capture; R3 challenger BLOCKED (artifacts missing); 48-row sheet, 2 PRODUCTION_QUALIFIED spreads.
- [x] NCAABB V4 frozen adapter with golden parity on Nov 1: 35/35 archived rows (P, push, EV, Full Kelly, evidence-factor Adjusted Kelly) unchanged; full rerun identical and preparer block reason recovered; 76-row sheet, 9 PRODUCTION_QUALIFIED from recorded `stake_eligible` (7 tier Lean, 2 tier B) — eligibility mapping flagged for ChatGPT/user review.
- [x] All five sports have frozen-replay adapters and complete bet sheets (NFL, NHL, NCAAFB, NBA, NCAABB).
- [ ] NCAABB live use: daily preparer on new captures (SportsDataverse schedule refresh, ESPN mapping), master results builder for the 76 master-only columns, V5 shadow adapter, reconcile Nov 6–10 user-database batches.
- [ ] NBA live use: automated completed-results source (scorer rejects history >7 days stale; Nov 6–11 finals were manual), R3 artifacts or retirement decision, Oct 29 pipeline (research Q1); reconcile Nov 6–11 user-database NBA batches.
- [ ] NCAAFB live use: weekly pregame features, posterior/quadrature refresh decision, published SRS gate source, results ingestion; reconcile Nov 6–10 `model_scores` batches in the user database against this adapter.
- [ ] NHL live use: control-file refresh decision (frozen through 2025), V15/PL V1 inputs, ChatGPT evaluation of Day-0 edge.
- [ ] NFL live pipeline: current schedule/results source and capture-to-board converter.
- [ ] Still missing: NBA R3, NHL ML V3/PL V1/V15, Grand Salami release evidence.
- [x] NBA daily pipeline (2026-11-27): `python -m gambling daily NBA --date D` — capture → frozen R4 scorer (history = frozen base + ESPN finals) → complete sheet + hashed manifest in a new run folder. `UNVALIDATED_GENERALIZED_WRAPPER`; golden Nov 12 reproduced through the pipeline.
- [x] NHL daily pipeline (2026-11-27): `python -m gambling daily NHL --date D` — slate rows of the capture → frozen Day-0 scorer on frozen controls → research-only sheet; recorded like NBA. Golden Nov 12 reproduced byte for byte.
  - [x] Record daily runs in `gambling.sqlite` (migration 0009 `pipeline_runs` / `pipeline_sheet_rows`, append-only, hash-verified).
  - [ ] Dual-run period (M3) and validation decision (M4).
  - [x] 2026-11-27 PC run: ESPN NBA finals Nov 12–25 recorded (115 total); migrations 0008–0009 applied to the live database after backup. Windows fixes: LF-byte scorer inputs/manifest (a22faea); real-scorer test compares within 1e-9 (unpinned numpy/scipy differ by 2e-17); Excel test tolerates a transient file lock.
- [x] NFL live pipeline (2026-11-28): nflverse `games.csv` identified as the frozen schedule source; capture→`board.json` converter; week driver (frozen `score.py`, only Week-10 literals parameterized); `daily NFL`. Week 10 reproduced. `UNVALIDATED_GENERALIZED_WRAPPER`.
- [ ] Still missing: NCAABB V5 freeze parameters, NBA R3, NHL ML V3/PL V1/V15, Grand Salami release evidence.

No model was refit, re-tiered or promoted; no wager authorization changed.

## NHL standalone betsheet continuation (2026-11-28)

- [x] Parse complete pasted Bovada main lines and optional six Grand Salami sides with exact market mapping, schedule match and source hashes.
- [x] Replay Nov 28 with frozen V11 and existing state inputs: 13 games, 84 contracts, 240 rows, 43 positive research rows; parity to archived outputs.
- [x] Render 18-sheet workbook with inline positive/all rows, baseline EV, actual/paper P&L and GS scope; ZIP/row/error-cell checks passed.
- [x] Commit one-command wrapper and regression tests independent of database migration.
- [ ] Confirm clean-checkout wrapper and CI tests; authenticated native capture, safe partial-market handling, original GS totals/spread validation, adjusted Kelly recovery and prospective monitoring remain pending.
- Database synchronization/migration is explicitly deferred to its separate workstream.

### NHL standalone acceptance and partial-slate intake

- [x] Initial PR 23 GitHub CI passed; execute exact committed wrapper in local CSV mode, byte-identical Nov 28 score ledger.
- [x] Optional partial-board mode: isolate complete games, retain blocked model slots and disable Grand Salami on missing coverage.
- [x] Replay fault-injected board: 198 native rows exactly matched, 42 blocked, 240 conserved; partial Excel renderer verification passed.
- [ ] Confirm updated CI and complete one-command Excel acceptance in target environment. Within-game partial markets, native live retrieval, model-specific calibration/GS and adjusted Kelly remain separate gates.
- SQLite integration remains deferred.

### NHL market-level independence

- [x] Prior partial-slate CI run 47 passed.
- [x] Audit Day-0 market dependencies; support independently complete ML/OU pairs and PL with required ML pair.
- [x] Fault-test 39 archived scenarios: 130 recovered model records with exact frozen probability, EV, Kelly, tier, baseline and historical P&L parity.
- [x] Integrated wrapper CSV acceptance: 198 native + 2 recovered + 40 blocked = 240 conserved; 35 positive research records.
- [ ] Confirm updated CI, validate V15 and Week 8 partial-market dependencies, native live quote capture and Excel end-to-end acceptance.
- SQLite integration remains deferred.

### NHL standalone Excel delivery isolation

- [x] CI runs 54 and 57 passed for challenger partial-market and public-feed intake changes.
- [x] Separate scoring receipt, pinned delivery manifest, bounded renderer retry and atomic publication; initial CI run 61 passed.
- [x] Verify 23 actual archived delivery inputs and all 240 derived rows; forced timeout preserved scoring acceptance.
- [x] Correct recovered-row audit count and cross-check normalized board digest; add regression.
- [ ] Verify current CI and real one-command Excel success in target runtime (notebook renderer still failed); live Bovada HTTP verification, automated Grand Salami, original GS/adjusted Kelly remain outstanding.
- SQLite integration deferred.

### Grand Salami capture automation

- [x] Prior NHL delivery CI run 66 passed.
- [x] Commit strict raw aggregate capture adapter using selected shared capture attempt, explicit official-time rule, six paired main sides, source checksum and freshness.
- [x] Add six synthetic regression tests, including actual shared parser placeholder round trip and full-slate gate.
- [ ] Confirm current CI; obtain real pre-tipoff raw aggregate response and certify actual source rule/schema (not available in current archive); retain pasted fallback.
- [ ] Recover original aggregate spread/total authority and test parity separately; no model promotion, SQLite integration deferred.

### Original Grand Salami authority recovery

- [x] Capture CI run 73 passed.
- [x] Recover original V14 ZIP and authority workbook; verify nested and standalone copies identical.
- [x] Reproduce all five original bucket statistics and October 10 probabilities; exact numerical parity on the documented method, not certified settlement.
- [x] Recompute V11 margin PMFs from 2,621 rows, reproduce November 4 aggregate-winner checkpoint within 6e-17; compare two archived totals slates with V15.
- [x] Commit original-method replay and four synthetic tests; explicitly flag impossible half-line pushes.
- [ ] Confirm current CI, locate original V13 paired training source and independent spread checkpoint, evaluate coherent-lattice totals challenger with chronological holdout and actual paired quote coverage. No promotion or database migration.

### Grand Salami coherent totals lattice research

- [x] Correct V14 central authority documentation gate; golden replay already passed.
- [x] Develop integer-split and parity-matched distributions separately; test on 728 season-forward slates and compare original V14 plus market-sum Poisson proxy. Zero impossible pushes in both corrected challengers, no proven advantage over proxy.
- [x] Commit distribution, reproduction driver and three synthetic invariants; archive comparison probabilities against V15 on two saved slates.
- [ ] Confirm current CI and committed driver acceptance. Recover matched historical V15 pregame prediction evidence and direct GS paired price history; review calibration before any integration/promotion. SQLite remains deferred.

### Grand Salami matched V15 clone research and original V13 source

- [x] CI run 85 passed.
- [x] Recover exact original October 27 rollout/V13 training source; verify all 2621 game IDs, bin PMF and November 4 checkpoint.
- [x] Recover historical V15 clone and reconcile 536 full slates/3911 games; 49 fully observed-input slates, no advantage over market-sum Poisson established.
- [x] Commit pinned matched-evaluation driver and evidence; no model change.
- [ ] Execute committed driver and current CI, recover exact historical V15 and original spread checkpoints; investigate strictly chronological recency weighting and genuine direct aggregate quote evidence. SQLite deferred.

### Betsheet implementation focus reset

- [x] CI run 88 passed; recover real archived Excel retry (18 worksheets; 240 rows; 37 positive; 34 blocked; 35 fields).
- [x] Independently verify all 10,010 primary-view cells; commit schema and cell parity gate and regression tests.
- [ ] Confirm integrated gate CI/real delivery; full one-command score + workbook acceptance; certify native timestamped Bovada and Grand Salami live feed; recover existing validated adjusted Kelly only; cross-assistant parity and final review.
- Model research (including recency/seasonal calibration/new challengers) and SQLite/account migration are separate workstreams and not blockers for the existing frozen compatibility output.

### NHL archived one-command acceptance

- [x] CI run 93 passed; verify eight exact Git source blobs and integrated output gate.
- [x] Full archived one-command run returned 0 in 33.79s, 240 rows/43 positives, 18 sheets, 10,220 cells; exact reference CSV.
- [x] Partial 240-row CSV exact; independent Excel retry returned 0 in 19.78s, 10,010 cells. Outer execution timeout interrupted initial render; durable attempt-start evidence added.
- [ ] Current CI, uninterrupted partial execution on target runtime, actual timestamped Bovada and aggregate capture acceptance; existing validated Adjusted Kelly recovery; cross-assistant parity and merge review. Model research and SQLite remain separate.


### Approved cross-sport interactive betsheet delivery (2026-11-29)

- [x] Document user-approved shared interactive presentation requirements in `docs/betsheets/shared-contract.md`.
- [ ] Implement and test filters, confirmed-new logic, sorting, null display and distinct-contract counts across sport views; preserve full exports and evidence labels.
- [ ] Verify independent Grand Salami paired market intake with absent unrelated spread, and integrated November 29 NHL replay/export parity. Native output is a reference, not integrated certification.

### NHL display runner integration (Plan B)

- [x] CI run 123 and actual November 29 reference display/workbook parity recorded.
- [x] Add manifest-verified display sidecar publication to NHL daily runner; add regression tests for immutable output, counts and checksum failure.
- [ ] Verify integration CI and complete/partial archived one-command display delivery; then certify live baseline and Bovada retrieval. Statistical research remains separate.

### NHL Plan B native replay and omitted spread intake

- [x] CI run 137 passed both integration regression jobs.
- [x] Fresh frozen November 29 native replay (427 historical games, 40 scored records, 8 positives, 12 PuckCast comparisons); all reference native fields match within numeric tolerance.
- [x] Patch strict and partial intake to accept omitted Grand Salami spread with complete ML/totals; add four regression tests.
- [ ] Confirm new CI; execute one-command wrapper including display JSON and Excel against replay reference; continue automated feed acceptance.

### NHL Plan B strict one-command acceptance

- [x] CI run 143 passed; eight exact executable Git blobs verified.
- [x] November 29 strict one-command replay returned 0 in 23.04s; 40 scored rows, 8 positives, 4 GS contracts, display JSON, 18-sheet Excel with 1,925 primary-view cells verified. Reference parity except expected provenance labels. Input DB hashes unchanged.
- [ ] Certify partial-run display delivery, automated PuckCast/Bovada/GS capture, independent schedule provenance, persistent data integration and cross-assistant acceptance. No calibration in Plan B.

### ChatGPT manual sportsbook intake scope (2026-11-29)

User decision: sportsbook lines are always pasted by the user when operating through ChatGPT, including NHL Grand Salami. Automated Bovada and Grand Salami retrieval are excluded from ChatGPT acceptance requirements and deferred to the standalone scoring application. Earlier live sportsbook capture milestones are superseded for this interface only; retain existing capture code and manual intake validation. Automated official schedules, completed results and external forecast baselines remain in scope. Continue partial-slate delivery acceptance, baseline ingestion, modeldata integration and reproducibility; no statistical calibration or model promotion.

### Plan B official schedule evidence integration

- [x] Add official NHL date-score capture and strict pregame normalization, preserved official IDs and raw digest; offline regression fixtures including UTC rollover and tampering.
- [x] Integrate exact raw/normalized evidence verification before daily scoring, pin raw schedule in delivery manifests, retain compatibility game IDs.
- [ ] Verify current CI and genuine official raw response acceptance; support later-day partial slates safely, then implement completed-results ingestion. Container direct NHL API attempt failed DNS; no live certification. Manual schedule fallback remains explicitly caller-attested.

### Plan B historical results orchestration

- [x] Official schedule CI 165 passed.
- [x] Reuse frozen V11 sync_state.py through a staged, read-only-source SQLite backup, explicit date range, exclusive cutoff and per-day evidence; reject pending dates and failed imports before publication. Add five orchestration tests.
- [ ] Confirm CI and actual archive integration; verify live official response coverage, daily-run integration and persistent modeldata handoff. No automated sportsbook retrieval or calibration.


Verification follow-up: full `python -m unittest discover -s tests -v` completed 174 tests in 92.784 seconds, OK (skipped=1). NHL targeted suite: 71 passed. `python -m gambling audit` reported integrity ok and zero foreign-key errors; `python -m gambling replay --date 2026-11-11` completed. Publication fix synchronized to PR #23 at d7c3839a39e8c7afee334ba5c30ef3be980287b6. New remote CI remains unverified; no merge or live API certification claimed.


### Official API certification runner (2026-12-01)

CI run 197 passed the Windows-publication fix on the GitHub Linux runner. Added a separate official-schedule certification workflow for PRs changing its workflow file and manual dispatch. It fetches tomorrow's Central-date official schedule, saves raw bytes, retrieval time, URL, hash and a terminal receipt even on normalization failure; successful capture must pass the existing strict normalizer and raw-evidence verifier. Artifacts are retained for 30 days. No sportsbook retrieval, private state, model change or claim of completed-results coverage. Actual network acceptance remains pending execution.


Certification execution: standard CI run 198 passed. Official capture run 2 (46694816995) reached api-web.nhle.com from GitHub Actions but received HTTP 403 Forbidden for /v1/score/2026-12-02. Terminal BLOCKED receipt retained in artifact nhl-official-schedule-evidence (ID 15513181768; artifact digest sha256:926154dfbdfee6286422f11564400a77b95ac78e1ac11dc7e55c80fa2c4eae12). No successful raw game response or schedule certification. Local DNS and remote HTTP rejection are separate observed failures. No authentication or access-control workaround attempted. Existing manual schedule fallback remains caller-attested.


Official API certification resolved (2026-12-01): browser-compatible request headers (User-Agent, Accept application/json, NHL referer) allow GitHub Actions to fetch the official NHL score endpoint. Certification run 6 (workflow 46752448614) successfully fetched and normalized the next Central-date slate, verified raw response against normalized schedule, and uploaded raw JSON, normalized schedule and receipt as artifact 15543491006 (3578 bytes; digest sha256:fa5e65bcefe649f332bb7346e05b10f763106706d8780114ce835aec819e3e22; retained through 2026-12-31). Standard CI run 205 also passed. The endpoint is now certified for schedule capture under this request contract; completed-results coverage and integration into daily scoring remain separate gates. No sportsbook, model, account, or authorization changes.


PuckCast automated capture adapter (2026-12-01): `gambling.betsheets.nhl.puckcast` calls the documented PuckAPI `POST https://mcp.puckapi.com/v1/get_predictions` endpoint using `PUCKAPI_KEY` supplied at runtime. It retains raw response, normalized predictions and a redacted provenance receipt (endpoint, response URL, HTTP status, request/capture times, raw SHA-256, generated time, model version and row count). Validation rejects missing metadata, future or timezone-less timestamps, duplicates, invalid probabilities/grades and count mismatches. It does not alter frozen V11 scoring or automatically promote PuckCast values. Four synthetic tests pass; live capture requires a user-provided API key and remains unexecuted.


### PuckCast live capture diagnostic — 2026-12-02

The repository secret is available to GitHub Actions: the credential-check step passed in runs 4–6. The documented REST request reached PuckAPI, but the returned JSON did not contain the required `games` array, so validation correctly blocked publication. The adapter now preserves the raw response and writes a redacted `BLOCKED_VALIDATION` receipt even on schema failure. Run 6 artifact `nhl-puckcast-certification-46795149617` was uploaded (digest `sha256:bcadaaa54000a873c4053d5c1f06298090ba224eb0f3c4a5370d1ab340ea46d1`). Live forecast certification remains blocked pending interpretation/resolution of the provider response; no forecast values were ingested or promoted.


### PuckCast live capture certified (2026-12-02)

GitHub Actions run 9 (46796168397) successfully captured the live forecast after the adapter accepted the provider's `data` envelope. HTTP 200 response, model version `v2.0`, generated timestamp `2026-12-01T19:17:25.631683Z`, and 9 normalized games were recorded. Raw response SHA-256: `25cff07228b5de44b6f5bcfdf6b0ec3db7cebef09e71778314cdfc622315a6e8`. The redacted receipt and raw/normalized evidence were uploaded. Run 10 (46796183620) independently passed the same capture and adapter test suite. Standard Verify run 224 and official API certification run 21 also passed. PuckCast forecast ingestion is now certified at the capture/provenance boundary; downstream modeldata integration remains a separate approved task. No frozen model, tier, wager authorization, or account data changed.


### Plan B operational release boundary (2026-12-03)

The user approved treating Plan B as the operational NHL betsheet release. PuckCast capture/provenance and official NHL schedule capture are certified; the verification workflow now runs on pushes to `feature/nhl-pasted-betsheet` so partial-slate scoring, delivery, and frozen-regression tests are re-executed on the operational branch. Authoritative modeldata migration, automated completed-results ingestion, and cross-assistant replay are explicitly deferred follow-up work and do not block the manual daily betsheet. No model, tier, authorization, or account-boundary changes are permitted in this release.


### NHL modeldata follow-up — PuckCast evidence ledger (2026-12-03)

Follow-up PR #35 adds migration `0006_external_forecast_evidence.sql` and `gambling.db.puckcast.import_capture`. A successful, checksum-validated PuckCast capture is stored in append-only `external_forecast_captures` and `external_forecast_rows` tables. The importer is idempotent, rejects blocked or tampered captures, and deliberately does not write `model_scores`, release authority, wager records, or the separate actual-account database. This is provenance/modeldata integration only; it does not promote PuckCast or change frozen V11 scoring.


### NHL completed-results follow-up — official score evidence (2026-12-03)

Follow-up branch `feature/nhl-completed-results` adds strict normalization and provenance-backed import for completed NHL score API responses. Only `FINAL`/`OFF` games with valid IDs, teams, timestamps, and integer scores are accepted. Capture and row evidence is stored append-only in `official_result_captures` and `official_result_rows`; duplicate replay is idempotent, tampered evidence is rejected, and frozen scoring/history inputs are not overwritten.
## Model-input store (SQLite) — 2026-11-25

MySQL/Azure dropped by user decision ("we are using sqlite in the project").

- [x] M0: migration `0006_model_data` in `gambling/db/migrations`, applied by the existing migrator into `data/gambling.sqlite`. `md_*` tables reuse `model_releases` (no second registry), link runs to `capture_batches` / `quote_cohorts` / `model_scores`, carry `game_key` on rows. Importer for CSV/CSV.gz/Parquet/JSON/blob, time-safe retrieval, run pins, account/wager column guard, snapshot with SHA-256, CLI. All five golden fixtures replay identically from inputs materialized from a copy of the history database; the 19 pre-existing tables are byte-for-byte unchanged (`docs/model-data/README.md`).
- [x] Growing masters: `ncaabb/master` (base FULL + APPEND chain keyed by `game_id`, `produced_by_run`, supersede-by-key, as-of reads); the master stays in the live database per user decision. `append_run_to_master` (NCAABB adapter) appends a run's pregame inputs keyed by ESPN `game_id`; verified on the real master (29,008 + 13; rerun appends 0). It runs automatically once a daily NCAABB pipeline exists.
- [x] M1a: 0006 + master + golden import verified on a copy of the real `data/gambling.sqlite` (SHA-256 `ef84f3a0…`; 32 / 10,158 / 10,173); 18 existing tables unchanged; 5/5 PASSED (`docs/model-data/M1-verification-2026-11-25.md`).
- [ ] M1b: migrate the live file on the PC after a verified offline backup.
- [ ] M2: read-only import of capture history, ESPN finals and recovered feature inputs, keyed by `game_key`.
- [ ] M3: dual-run period: frozen outputs remain authoritative.
- [ ] M4: independent validation and recorded authority decision.

## NCAABB November 28 research betsheet replay

- [x] Recover V5 freeze parameters and execute historical research scorer (private transfer archive; local installation and live scorer invocation remain pending).
- [x] Reproduce features, V4/V5 forecasts, T-Rank ML and all-contract workbook from clean directory; 680 EV checks, 24,155 worksheet cells matched, zero authorized rows.
- [x] Commit replay orchestrator, historical tier enrichment, XML validator and replay report under `scripts/research/ncaabb/` and `docs/research/implementations/`.
- [ ] Run repository CI and independent replay on developer machine with the verified private handoff archive and pinned dependencies. Research fixture only; not generalized daily scoring. Quote times, exact actual segment P&L and V5 Adjusted Kelly remain unavailable. Database integration is a separate plan. No promotion.

## NCAABB daily shadow adapter — 2026-11-28

- [x] Output mapping and 16 synthetic unit tests committed; user-supplied Claude Code log reports 16/16 PASS in 0.002 s at `9c4a42c` in detached `origin/sport/ncaabb` worktree (PR #13).
- [x] Strengthen invalid odds, missing lines and scoring timestamp gates; run expanded tests (25/25 focused operational tests passed; merged PR #34).
- [ ] Install checksum-verified private freeze artifacts, replay historical outputs through application adapter with explicit timing limitations, integrate scorer invocation and run full suite. No V5 authorization or database changes.

## NCAABB operational betsheet workflow — 2026-12-02

- [x] Synchronize the manual Bovada parser, cash-manifest validator, pregame gate, same-date replay/export interfaces, workflow documentation, acceptance record, and focused regression tests into `sport/ncaabb` (merged PR #33).
- [x] Verify the synchronized operational suite: 21/21 focused tests passed; NCAABB repository checks 5/5 passed; Python compilation passed.
- [x] Verify the existing December 1 research workbook: 51 games, 612 contract rows, V4/V5 research outputs, T-Rank baseline, cash attribution, and provenance limitations retained.
- [ ] Refresh newer ledger/provenance evidence, fresh-date feature acquisition, and T-Rank capture freshness before any live-use claim.
- [ ] Do not promote V5, authorize wagers, or treat quote timing as verified.

## NCAABB input-gate hardening — 2026-12-02

- [x] Reject empty parsed boards and invalid tip dates.
- [x] Validate required start timestamps and optional scoring timestamps as ISO-8601 values.
- [x] Add missing-total-price and timestamp regression cases; focused operational suite now passes 25/25.
- [ ] Fresh-date feature acquisition and quote-time verification remain open; this hardening does not authorize production wagering.
