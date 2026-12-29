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
- [x] 2026-11-26: Odds API key quarantined (`docs/security/odds-api-key-quarantine.md`): literal removed from the tracked legacy script, which now refuses to run; CI secret scan (`tests/test_no_secrets.py`). User to regenerate the key; Git history not rewritten.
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

## NBA Plan B (November 29, 2026)

- Recorded the [39-task research plan](docs/research/nba/PLAN_B.md) independently of Plan A.
- Connected 526 NBA-named source artifacts and pinned R3/R4/V3, runtime and modeldata
  work through [the NBA index](docs/research/nba/README.md).
- Recorded 8,909-game/28-feature replay evidence; full original-V27/live certification is partial.
- Full source reconciliation/import into existing modeldata remains pending. No promotion
  or account import is implied by this documentation.

## Shared model-analysis reporting (2026-12-06)

- [x] Specify the per-run analysis report in `docs/engineering-policy.md` for every model workstream and overnight iteration, including blocked runs; preserve source and uncertainty distinctions. This changes reporting only, not scoring, model authority or actual cash P&L.

## Claude Code model and bet-sheet integration — proposed revision 2026-12-07

**Full cross-workstream plan:** `docs/migration/CLAUDE_CODE_MODEL_BETSHEET_INTEGRATION_2026-12-07.md`. This documentation-only update reflects newer work on separate development branches and **does not** assert that it is merged to `main` or approved for production.

- [x] Reconcile GitHub branch/PR status across core integration and NBA/NHL/NFL/NCAAFB/NCAABB research; identify recent recovered NBA R3 challenger, NHL V11 manual runner and NCAABB V5 frozen replay evidence.
- [x] Specify a common versioned input, model-run and all-row export contract for manual pasted Bovada lines, automated captures, CLI, Excel and future UI.
- [ ] Merge/verify the golden fixtures, Adapter v2, SQLite `md_*` store, frozen sport adapters, results and account branches in dependency order; do not merge research authority by implication.
- [ ] Integrate newer sport branch work and data provenance with frozen golden parity and per-market production/research authority intact.
- [ ] Complete validated manual-board ingestion, cash P&L linkage and per-sport dual-run acceptance; record independent cutover decision for each sport.
- [ ] Build a new Streamlit frontend over the shared APIs; optional cloud deployment remains a separate future decision.

No frozen scorer, price, tier, Kelly method, betting authorization, actual wager record or data migration was changed by this documentation update.
 
## Operational ownership and synchronization — 2026-12-07 (adopted 2026-12-08)

- [x] Document single operational owner, model research handoff, release/data checks and acknowledgement protocol in the existing migration plan.
- [x] User adopted the ownership change (2026-12-08: ChatGPT is not updated further; overnight jobs limited to research per `docs/research/JOB_SCOPE_RULES.md`). Claude acknowledged the transfer in `docs/migration/OPERATIONAL_TRANSFER_ACK_2026-12-07.md`.
- [ ] Reconcile actual operational PR dependencies and complete C0–C7, with research PRs kept separate.
- [ ] Verify implementation receipts, installed release and source snapshot manifests, per-sport cutover evidence and rollback.
- [ ] Establish recurring reconciliation report using existing decision records; verify any configured automation separately.

No runtime, schedule, source database, model authority or account data is changed by this amendment.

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
- [x] 2026-11-28: ChatGPT NBA V4.14 reconciliation (`docs/reconciliation/2026-11-28-chatgpt-v414-nba.md`): R4 package byte-identical; R3 challenger and V3 full-market layer recovered (`legacy_models/nba_r3`, `legacy_models/nba_v3_full_market`); `python -m gambling.pipeline.nba_fullmarket` builds the full-market workbook (Betsheet, All Scored, Current Lines, P&L Summary, Status, Line Changes); Nov 28 handoff regression reproduces tiers and Full Kelly exactly and push-aware EV within rounding. Next: registry migration for R3 artifact status, NBA_LIVE_LEDGER import into model-data, Dunks & Threes capture, accounts Nov 11+ import.
- [x] 2026-11-28: NBA R3 consolidation (`feature/nba-r3-consolidated`; `docs/reconciliation/2026-11-28-chatgpt-v414-nba.md` §6): ChatGPT's `feature/nba-r3-recovery` (R3 adapter, opt-in `daily NBA --r3-release-dir`, contract tests) cherry-picked onto the V4.14 reconciliation; its pinned manifest equals the recovered `legacy_models/nba_r3`; duplicate scorer launcher removed; real-evidence R3 tests added. One NBA development branch replaces both (draft PR #24; ChatGPT branch superseded, tag `superseded/nba-r3-recovery-69a56c2`).
- [x] 2026-11-28: unified daily NBA sheet: migration 0010 (R3 artifacts + effective artifact status `COMPLETE`, V3 registered SHADOW; no R4/R3 authority change); one pin-verifying launcher for R4/R3 in daily and workbook paths; R3 scored by default when it verifies (else BLOCKED with reason); primary EV push-aware via the frozen V3 push table, conditional EV kept; daily `fullmarket.csv`; golden fixture `tests/fixtures/nba_consolidated_20261128` (verified Nov 28 capture). Next: actual segment P&L (accounts import Nov 11+), Dunks & Threes capture, Adjusted Kelly validation, R3 keep-or-retire decision.
- [x] 2026-11-29: portable offline NBA package `NBA_SCORING_RUNTIME.zip` (`gambling/pipeline/nba_export.py`, runtime `nba_runtime.py`): frozen R4/R3/V3 bytes + pins, current history, NBA tests, pinned wheels, per-file SHA-256 manifest with source commit; manual quotes JSON or capture CSV in, standard full-market workbook out; verify/score/test commands; no databases, captures, account records or credentials. Runtime rows = daily golden full-market rows (1e-9). Wheels are Windows x64 / Python 3.11 only.
- [ ] Still missing: NCAABB V5 freeze parameters, NHL ML V3/PL V1/V15, Grand Salami release evidence. (NBA R3 recovered 2026-11-28; registry status migration pending.)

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

Follow-up PR #35 adds migration `0011_external_forecast_evidence.sql` and `gambling.db.puckcast.import_capture`. A successful, checksum-validated PuckCast capture is stored in append-only `external_forecast_captures` and `external_forecast_rows` tables. The importer is idempotent, rejects blocked or tampered captures, and deliberately does not write `model_scores`, release authority, wager records, or the separate actual-account database. This is provenance/modeldata integration only; it does not promote PuckCast or change frozen V11 scoring.


### NHL completed-results follow-up — official score evidence (2026-12-03)

Follow-up branch `feature/nhl-completed-results` adds strict normalization and provenance-backed import for completed NHL score API responses. Only `FINAL`/`OFF` games with valid IDs, teams, timestamps, and integer scores are accepted. Capture and row evidence is stored append-only in `official_result_captures` and `official_result_rows`; duplicate replay is idempotent, tampered evidence is rejected, and frozen scoring/history inputs are not overwritten.
## Model-input store (SQLite) — 2026-11-25

MySQL/Azure dropped by user decision ("we are using sqlite in the project").

- [x] M0: migration `0006_model_data` in `gambling/db/migrations`, applied by the existing migrator into `data/gambling.sqlite`. `md_*` tables reuse `model_releases` (no second registry), link runs to `capture_batches` / `quote_cohorts` / `model_scores`, carry `game_key` on rows. Importer for CSV/CSV.gz/Parquet/JSON/blob, time-safe retrieval, run pins, account/wager column guard, snapshot with SHA-256, CLI. All five golden fixtures replay identically from inputs materialized from a copy of the history database; the 19 pre-existing tables are byte-for-byte unchanged (`docs/model-data/README.md`).
- [x] Growing masters: `ncaabb/master` (base FULL + APPEND chain keyed by `game_id`, `produced_by_run`, supersede-by-key, as-of reads); the master stays in the live database per user decision. `append_run_to_master` (NCAABB adapter) appends a run's pregame inputs keyed by ESPN `game_id`; verified on the real master (29,008 + 13; rerun appends 0). It runs automatically once a daily NCAABB pipeline exists.
- [x] M1a: 0006 + master + golden import verified on a copy of the real `data/gambling.sqlite` (SHA-256 `ef84f3a0…`; 32 / 10,158 / 10,173); 18 existing tables unchanged; 5/5 PASSED (`docs/model-data/M1-verification-2026-11-25.md`).
- [x] M1b: live SQLite file migrated and NBA history master imported after a verified offline backup (December 3; see `docs/model-data/NBA-live-integration-2026-12-03.md`).
- [ ] M2: read-only import of capture history, ESPN finals and recovered feature inputs, keyed by `game_key`.
- [ ] M3: dual-run period: frozen outputs remain authoritative.
- [ ] M4: independent validation and recorded authority decision.

## NFL R2 shared-store integration (2026-11-28, draft)

- [x] Stage checksum-pinned NFL R2 candidate importer against the existing migration 0006 Store, with two RESEARCH run pins, STAGED dataset versions, transactional reconciliation and no authority changes.
- [x] Add regression tests for import, duplicate handling, materialization, bad checksum and rollback.
- [x] Execute four NFL importer tests from 32 hash-verified repository files; import actual R2 in a disposable migrated database, reconcile duplicates, and replay both slates from materialized inputs (276/276 scoring rows match).
- [ ] Validate on a verified populated history database copy and execute repository-wide tests/CI.
- [ ] Merge reviewed shared-store and NFL workstreams; integrate normalized live quotes and shared scoring output. Do not certify the candidate as production authority before all remaining gates pass.

## Cross-sport dataset synchronization (2026-11-28)

- [x] Verify existing architecture: SQLite, no configured MySQL target identified; account data separate.
- [x] Stage all 19 omitted research tables (35,638 typed records) from pinned rolling archive in populated SQLite copy; exact value checks, duplicate import, existing table preservation and integrity passed.
- [ ] Inventory and reconcile authoritative master/version coverage for every sport, including current external files, against the actual working database; document missing and conflicting inputs.
- [ ] Run reviewed imports on a backed-up local working database, verify checksums and refresh consistent private backups after each successful import. No release promotion; no public account data.
- [ ] Continue NFL capture bridge tests and production feature freshness certification; keep research rows outside authorized model_scores.

## NHL V11 source bridge (2026-11-28; draft)

- [x] Verify original V11 archive and 161 member hashes; match existing Day-0 scorer pin.
- [x] Add explicit private archive verifier, eight-model source import and shared-store readback, saved-board runner and public-safe regression tests on a dependent feature branch.
- [x] Independently replay Nov 23 with equivalent local staging: 126 individual rows exact, two Grand Salami rows, exit 0.
- [ ] Establish verified private remote artifact locator and import actual shared modeldata DB.
- [ ] Execute committed bridge tests and clean-clone parity; reconcile release IDs, shared chronology and accounts schema, all-row output contract and cross-assistant execution.
- [ ] Review/merge only after prerequisites and checks pass; no model promotion or live certification.

### NHL V11 continuation

- [x] Execute seven original bridge tests and five new runtime tests using Git-blob-verified local files.
- [x] Exercise content-addressed import/readback on a temporary SQLite source-table excerpt: 33 pinned runtime assets, repeat import no-op.
- [x] Remove full archive dependency from daily saved-board execution after registration; reconstruct only four needed nested members, exclude ledger rows.
- [x] Reproduce Nov 23 (126 individual + 2 GS) and Nov 24 (18 individual, PuckCast) from store-only runtime with zero frozen numerical differences.
- [ ] Full shared migrator regression and GitHub checks; actual operational DB import.
- [ ] Shared current-game chronology, forecast settlement and accounts-schema adapters; private archive backup accessible to both assistants; clean-checkout and cross-assistant validation.

### NHL research state compatibility checkpoint

- [x] Correct shared contract documentation gate.
- [x] CI confirmed all 13 V11 bridge/runtime tests including full-migrator registration; modeldata and golden-replay jobs passed.
- [x] Register and materialize explicit parent-linked NHL research state in the existing source store; repeat and row reconciliation checks.
- [x] Replay Nov 23 from derived state and store-only runtime (128 rows; identical scores and segment P&L).
- [x] Reconcile private test chronology to 414 games and paper history to 179 saved signals, preserve prior provenance.
- [x] Commit six state checkpoint regression tests; align legacy parity CI with pinned Python 3.13 after Python 3.11 last-bit failures (do not change fixtures).
- [ ] Confirm full CI at updated head; import actual shared operational DB and publish/reconcile release IDs.
- [ ] Implement normalized shared results and forecast data contracts, account-schema adapter, and cross-assistant parity. Keep draft until verified.

### Cross-sport authoritative dataset synchronization (2026-11-28)

- [x] Verify latest NHL PR #21 CI run 40 passed; no operational DB write.
- [x] Inventory current candidate source packages across all five sports and separate account sources; record blocked raw-byte access.
- [x] Verify 43 NFL research archive hashes; register two selected source CSVs in a temporary copy of the NHL source store (70,718 and 1,329 rows), verify byte readback and idempotence.
- [x] Commit explicit manifest-based atomic staged import/reconciliation command, NFL source pins and synthetic full-migrator tests.
- [ ] Confirm staged-import CI; run against backed-up actual shared local database. Complete reviewed imports for missing NBA, NCAABB, NCAAFB and rolling history sources.
- [ ] Profile/import/cleanse actual account exports in separate accounts DB; reconcile source coverage before integrating the NHL P&L adapter.
- [ ] Wire daily incremental updates for all five sports, verify parity, review and merge. No automatic promotion.

- [x] (2026-12-07) Search the full mounted workspace, Library, Shared with me, Google Drive and Gmail for current modeldata/accounts SQLite bytes and matching receipts. The workspace had no SQLite DB. The December 6 import receipt identifies the current PC database and verified backup, but both files remain outside this environment. A separate rolling archive passed CRC and embedded SQLite integrity checks and was not imported or substituted for the working DB. No account write occurred. See docs/model-data/dataset-sync-inventory-2026-11-28.md.
- [ ] Reconcile reviewed sources against a current consistent `data/gambling.sqlite` snapshot. The December 6 NCAABB import receipt identifies the PC database and pre-import backup. Access to either SQLite file is still pending.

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
NBA Plan A retains 33 milestones. The manual runtime now preserves ambiguous Clippers quotes as blocked while continuing to score the other games. Reconciliation of the split historical identity remains open.

Environment setup: `environments.txt` installs the active research package, pinned model scorer stack and optional Parquet input. `uv.lock` and the README document a reproducible uv workflow; the archived v1 Streamlit requirements remain isolated because their pandas/numpy pins conflict with the current scorer. This changes packaging only, not the 33 NBA milestones or model authorization.

Environment verification (2026-12-02, Python 3.12.7, uv 0.10.8): `uv lock`, `uv sync --locked --all-extras --python C:\ProgramData\anaconda3\python.exe`, `uv pip check --python .venv\Scripts\python.exe`, `uv pip install --python .venv\Scripts\python.exe --dry-run --offline -r environments.txt`, and `uv lock --check` passed. `python -m unittest discover -s tests -v` passed 297 tests with 4 expected skips after setting `TEMP`/`TMP` to a workspace path without `#` (the first run had 31 SQLite URI errors caused by Codex's temporary-folder name). Frozen archive audit passed integrity with zero foreign-key errors; November 11 replay retained 41 games, 269 Pass, 11 production-qualified and 9 research-positive rows. This packaging change does not alter historical score, EV, tier or actual cash P&L.

2026-12-02 historical reconciliation advance: on an isolated copy of the results/modeldata store, the existing ESPN collector captured the December 1 NBA scoreboard (8 events, 8 finals, 0 conflicts; URL `https://site.api.espn.com/apis/site/v2/sports/basketball/nba/scoreboard?dates=20261201`, retrieval `2026-12-02T15:59:52.081101+00:00`, raw SHA-256 `fecf70a1…`). The existing history builder appended eight distinct finals to the verified November 30 modeldata export: 10,535 rows through December 1, SHA-256 `8c94901a…`. Modeldata version 4 is published with explicit postgame availability and reproduces the derived CSV byte-for-byte; preliminary version 3 without availability was retracted through an append-only status event. At the original December 1 09:32 CT cutoff, this modeldata store returns no later version. The original morning replay and frozen evidence were not changed. Split Clippers history still blocks that matchup, so no milestone or model authorization is promoted; Plan A remains 24/33.

Reconciliation verification: ESPN response SHA-256 `fecf70a153cacf77ea91a1eb2ed3a0e56b3692de965019d644377fee89b260cb`; November 30 input SHA-256 `e061df1161e00d98dd81230c65a208f8549c71efcccb4b8c3648636fa0ccf161`; eight-row modeldata delta SHA-256 `b91dfc1496e29fc973a5300f3b8468521e3c5d373fbc80c13e3c476c78459fb9`; derived history and modeldata master SHA-256 `8c94901ac352a6e51b24c068ecce211b1d3dac9d25b83ce7fc8cc77f7438dd95`. `python -m unittest discover -s tests -v` passed 299 tests (four skips) with workspace `TEMP`/`TMP`; `python -m gambling audit` passed integrity and foreign-key checks; `python -m gambling replay --date 2026-11-11` retained 41 games, 269 Pass, 11 production-qualified and nine research-positive rows.

2026-12-03 historical reconciliation advance: the existing ESPN collector, on a new isolated copy of the results/modeldata store, captured the December 2 NBA scoreboard (11 events, 11 finals, 0 conflicts; URL `https://site.api.espn.com/apis/site/v2/sports/basketball/nba/scoreboard?dates=20261202`; retrieval `2026-12-04T04:00:58.483388+00:00`; raw SHA-256 `7057f28aaf88860e1be7ad7e7940eff2efc679141da23738c631e5d5368385ee`). The existing history builder appended 11 distinct finals to the December 1 history: 10,546 rows through December 2, SHA-256 `7291f54d8862f74d124c66bc7284838f7582ad2062ccdda1b9f86e7bc57c55ef`. Published modeldata version 5 stores only those 11 new rows, verifies losslessly, and exports a byte-identical master. At the December 3 16:20 UTC cutoff, version 4 remains selected (10,535 rows); after import, version 5 supplies 10,546. This is postgame history only, with no original December 1 or December 2 pregame score altered. Split Clippers identity and missing outside/account sources remain; Plan A stays 24/33. Validation: modeldata tests 28/28, ESPN results tests 11/11, NBA runtime tests 22/22 (one expected skip); modeldata version 5 lossless verification passed; derived and materialized master hashes match. No model P/EV/tier or real cash P&L changed.

2026-12-03 live SQLite integration: after a verified external SQLite backup and a copy-first proof, the existing modeldata importer published four NBA history versions into the user's local `data/gambling.sqlite`, through December 2 (10,546 rows, materialized SHA-256 `7291f54d…`). Migration 0010 applied without changing R4/R3 wagering roles. The live ESPN pipeline also added 41 November 28–December 2 NBA finals, zero conflicts. A fresh live-derived CSV differs from the earlier modeldata master only in 41 ESPN capture `source` identifiers; all 10,546 games, scores and model fields agree. Observed score, quote, batch, cohort and wager-link row hashes were unchanged by modeldata import. Full backup, source, timestamp and verification detail: `docs/model-data/NBA-live-integration-2026-12-03.md`. This advances existing historical/modeldata integration; split Clippers identity and remaining sources keep Plan A at 24/33.

2026-12-03 outside-forecast source audit: the official Dunks & Threes page listed December 4 games but exposed blank public upcoming `Win Prob.` and `pScore` fields; its game page states that boxscore predictions require a premium subscription. No time-aligned probability artifact was available. “Hoops” remains provider-ambiguous: local files have no capture or designated URL, and unrelated search results cannot be adopted under that label. The Forecast Card remains separately named research. No outside EV was fabricated; Dunks & Threes and Hoops milestones remain unfinished. Evidence: `docs/reconciliation/2026-12-04-outside-forecast-source-audit.md`.

2026-12-04 historical reconciliation advance: the existing ESPN collector fetched the December 3 NBA scoreboard (3 events, 3 finals recorded, 0 conflicts; retrieval `2026-12-04T06:07:50.488773+00:00`; raw SHA-256 `3b7f9f52f9753903d838ddba439b5cabdfaf4bad1f1ac24c179bebdfe53daa69`). The unchanged history builder appended the Washington–Miami, Cleveland–Chicago, and Utah–Portland finals to the December 2 history, producing 3 new rows through December 3 with output SHA-256 `2c3c1cc18468cd5895c66e28631ea973ba85f34ba0fe0d95c19b3b7ea6d86`. No unknown teams or duplicates were reported, and `python -m gambling results conflicts` returned no conflicts. This is postgame history for future cutoffs only; no December 1/2 point-in-time scoring, model P/EV/tier, quote, or cash P&L changed. Evidence: `docs/reconciliation/2026-12-04-historical-reconciliation.md`. Plan A remains 24/33 because the outside-forecast, strict tiered cash, and final operational certification milestones remain open.

2026-12-03 strict NBA cash attribution correction: the account cleanser records documented exact links as `PREBET_EXACT_CONTRACT_AND_PRICE`, but the workbook reader accepted only grades beginning `EXACT`. A regression using the real grade failed before the filter fix and passes after it. The reader now accepts that exact grade and legacy `EXACT`, while price-moved, missing-tier, ambiguous and post-bet score links stay excluded. A second golden case reproduced SQLite nearest-millisecond rounding of timestamps from the same linked capture; the reader now compares their common recorded millisecond and verifies the UTC second. On the actual accounts run 5, both NBA exact pre-bet wagers have NULL original frozen tier; the strict release/market/tier result remains empty. The two market-only wagers total -$110 and are not promoted to model cash P&L. No frozen model probability, EV, tier, or real ledger amount changed. Verification: the 299-test suite passed (four expected skips) after the exact-grade fix; after the timestamp refinement, all 17 full-market tests and 22 NBA runtime tests passed (one expected skip).

2026-12-03 open-exposure point-in-time correction: the workbook had used each ticket's latest `OPEN` flag for an older board. The December 1 09:32 CT replay consequently showed two tickets and $6 risk that were actually placed at 15:42 CT that day. Exposure now uses recorded placement/settlement times within a complete export coverage window. The morning board has zero open NBA tickets and $0 risk; December 2–3 boards remain `UNKNOWN_COVERAGE` because the account export ends December 1 at 20:06 CT. Missing potentially open placement times return `UNKNOWN_TICKET_TIME`. The user confirmed the separate recorded wager-tier requirement; the two exact-linked, tier-missing wagers' −$110 remains market-only cash evidence. Plan A remains 24/33.

Exposure verification: 39 NBA full-market/runtime tests passed (one expected skip), including a golden case where a now-settled ticket was open at the cutoff and a currently open ticket was placed later. The December 1 retrospective workbook `NBA_BETSHEET_2026-12-01_20261204T043454.xlsx` (SHA-256 `d3fad05b33fe24910e30ab3da74bee7d9849a112dcbea5d28bbe39c722ca148c`) uses the original supplied board and the Nov 30 history SHA-256 `e061df11…`. All 85 scoring rows retained the same Game, market, price, EV, tier, and production qualification as the preceding replay; only run metadata changed.

December 1 recheck record: `docs/reconciliation/2026-12-01-betsheet-recheck.md` preserves the 09:32 CT point-in-time boundary, the unavailable original workbook caveat, the user-supplied baseline signals, the corrected $0 morning exposure, and the separate Clippers identity-repair research replay. No post-cutoff result or outside forecast was substituted into the original morning score.

The December 1 comparison validated the manual-runtime change with the recovered 9:32 a.m. Central board. The existing ESPN collector recorded 22 finals for November 28–30 with no conflicts, and the local modeldata store verified both history versions losslessly. The direct CSV and modeldata export produced the same 85 scoring rows. Seven games scored, and all 48 prices remained visible, including the six blocked Clippers prices. This replay has no December 1 finals and no later baseline forecasts.

Verification: `python -m gambling audit` passed SQLite integrity and foreign-key checks. `python -m gambling replay --date 2026-11-11` reproduced 41 games with 269 Pass, 11 production-qualified and nine research-positive rows. The account attribution fixture now closes both SQLite handles before Windows removes the temporary files. The historical cash ledger, forecast feeds, and open exposure still need source coverage for operational certification.

The manual runtime can now attach reconciled historical USD P&L from a separate accounts database. It filters by settlement time at the earliest supplied quote, and reuses strict scoring links for release and tier attribution. The Nov 24–Dec 1 export was imported as accounts run 2 and DQ cleanse run 5 passed all hard gates. For the Dec 1 09:32 CT retrospective, strict attribution still has two market aggregates (Spread −$20, Total −$90) and no verified release/market/tier groups; point-in-time open exposure is covered at zero NBA tickets and $0 risk (corrected above). This is actual account evidence, not hypothetical quote settlement.

The updated workbook is `NBA_BETSHEET_2026-12-01_20261202T022936.xlsx` (SHA-256 `9ddadb0b7b54ea8cbdbf3b3b7b238b743774106c26d784a5736e4cb0fb7bd0ad`). It was scored explicitly offline against the verified history snapshot through Nov 30 because the live ESPN refresh was blocked by network/DNS failure; no Dec 1 result or later forecast was substituted. The run manifest records accounts run 5, `STRICT_PREBET_LINKS`, `OFFLINE_SNAPSHOT`, and `PROVISIONAL` verification.

The NBA cash-attribution cutoff and manual workbook regressions passed with `python -m unittest discover -s tests -p 'test_nba*.py' -k exact_prebet_cash -k split_clippers_blocks_only_affected_quotes -v` (2 passed). GitHub Actions run 46695261235 passed all four checks on the prior mixed-board fix.

The manual NBA workbook now reads open-ticket exposure from the separate account ledger when the export coverage reaches the quote time. It reports ticket count and risk only for covered windows and keeps exposure `UNKNOWN_COVERAGE` when the account export ends earlier.

The repository manual NBA command requires a history mode. Operational scoring checks ESPN from the last model history date through the day before the slate and blocks on discrepancies or unresolved results. Offline replay is explicit and the portable package remains offline by default.

The ESPN collector suite passed 11 tests and the two focused manual runtime regressions passed. An ESPN-backed December 1 replay retrieved seven November 30 finals and confirmed the modeldata export matched all of them. The replay had 85 scored rows and zero production qualifiers. The check used an isolated results database and stopped at November 30.

Branch validation after the exposure change: `python -m gambling audit` passed integrity and foreign-key checks; `python -m gambling replay --date 2026-11-11` reproduced the frozen 41-game result; NBA runtime/full-market regressions passed (6 tests); and modeldata store coverage passed (24 tests). The complete suite remains subject to the existing Windows temporary SQLite-handle behavior; no assertion failure was observed in the changed areas.

2026-12-04 NBA modeldata advance: after a verified off-repo SQLite backup and a copy-first proof, the existing append importer published the three reconciled December 3 ESPN finals as version 5 of the live NBA history master. All 10,546 earlier rows matched exactly; the new 10,549-row master is byte-identical to the independently derived history (SHA-256 `2c3c1cc1…`). Five versions verify losslessly, integrity/foreign keys pass, and observed score/quote/cohort/link tables are unchanged. The version was created after the December 4 board's quote time, so as-of retrieval for that board still selects 10,546 rows; its separately refreshed pregame ESPN history remains the correct point-in-time scoring input. The full suite passed 299 tests (four expected skips), audit passed, and the November 11 frozen replay retained its prior counts. See `docs/model-data/NBA-live-dec03-append-2026-12-04.md`. This advances the existing history/modeldata task without changing the frozen 24/33 Plan A certification or any model/cash output.

2026-12-05 NBA finals and manual-board rescore: official ESPN recorded Philadelphia 98–Atlanta 107 and San Antonio 129–Dallas 122, with two new finals and zero conflicts. A verified off-repo backup and copy-first proof preceded publishing the two-row December 4 modeldata append; the 10,551-row live master verifies losslessly (SHA-256 `545573c5…`). The saved December 5 manual lines were scored against separate pre- and post-December 4 histories. Both have the same two positive model rows on Detroit +4.5 −110 (R4 B qualified by frozen rule; R3 B research-only), EV +4.2146145%, with no tier or positive-EV change. The post-final forecast uses older saved prices and is research comparison only, not a current quote. Dunks & Threes and Hoops EV, actual model-tier cash P&L, and open exposure remain unavailable. Sequential focused tests passed after a disk-space failure in the first parallel attempt: modeldata 28, ESPN results 11, NBA runtime 22 (one expected skip). Audit and frozen November 11 replay passed. Evidence and point-in-time caveats: `docs/reconciliation/2026-12-05-dec04-finals-dec05-rescore.md`. Plan A remains 24/33.

2026-12-06 NBA results and modeldata advance: an approved network request restored access to the existing ESPN collector for this run. Boston 117–Detroit 103 and Memphis 102–Portland 88 matched the separately captured Basketball-Reference schedule. The two December 5 finals were published as live modeldata version 7 after copy-first verification. The 10,553-row master verifies losslessly, with zero result conflicts, and the December 5 as-of check still returns the earlier version. The December 6 Dunks & Threes capture had no public forecast values for its seven games. See `docs/reconciliation/2026-12-06-dec05-finals.md`. Plan A remains 24/33.

2026-12-06 Bovada source recheck: the November 24–December 1 export attached in the Gambling P&L project matches the source already stored in the separate accounts database byte for byte. All 32 stored files across 11 export records passed SHA checks; the original pages and run log were recovered from the database and the existing profile verified seven complete runs, 2,716 unique transactions, no changed transaction versions, and an unbroken USD balance chain. Accounts cleanse run 5 passed all 20 data gates. The Dec 1 09:32 CT cutoff has covered zero open tickets/$0 risk. The raw NBA ledger through that cutoff is −$454.12 across 123 settled tickets; this is actual market-level cash and not model attribution. The two exact-linked wagers remain −$110 at market level only because the wager records have no original tier. Dunks & Threes postgame values are visible after finals, but are not substituted for timestamped pregame forecasts; the Dec 6 pregame capture has null forecast fields. Hoops remains unidentified. Evidence: `docs/reconciliation/2026-12-06-account-source-recheck.md`. Plan A remains 24/33.

2026-12-06 outside-forecast source follow-up: Dunks & Threes' official methodology confirms game predictions include projected score, margin, and home win probability, with more frequent updates within 30 minutes of tip. It documents a paid API subscription; the terms permit personal/internal analysis with restrictions and require separate written authorization for certain commercial betting-decision uses. The blank public Dec 6 capture is therefore a time/access limitation, not proof that D&T has no forecasts. The viable next route is a user-authorized pre-tip capture with its own timestamp and hash, using the existing probability-file adapter; no credential or subscription was available in this workspace. “Hoops” remains provider-ambiguous, and no alternate product is relabeled. See `docs/reconciliation/2026-12-04-outside-forecast-source-audit.md`. No forecasts or EVs were fabricated; Plan A stays 24/33.

2026-12-06 live outside-source recheck: at 17:19Z, Dunks & Threes still had blank Dec. 6 win-probability/projected-score cells; a raw HTTP request at 17:22Z returned 403. HoopModel is a possible but unconfirmed match for the ambiguous “Hoops” label. Its public track record says forecasts are logged before tip, but the 17:22Z page capture had only Dec. 5 rows and no exact forecast timestamp. No source was substituted or marked complete. Evidence and captured page hash are recorded in `docs/reconciliation/2026-12-04-outside-forecast-source-audit.md`; Plan A remains 24/33.

2026-12-06 manual application replay: the existing runtime scored the user-entered Dec. 6 board against the Dec. 5 frozen history, producing 73 rows with zero native-tier mismatches; six matchups scored and the Clippers matchup remained blocked by the known split history. Four positive-EV rows and one R4 production qualifier were returned under unchanged releases. This was an offline, provisional replay, not live-refresh acceptance: account coverage ends Dec. 1 and open exposure is unknown. Reproducibility and output hashes are in `docs/reconciliation/2026-12-06-manual-runtime-replay.md`; Plan A remains 24/33.

2026-12-06 outside forecast source capture: a direct HTTP 200 capture of The Forecast Card's public Dec. 6 NBA page contains all seven games' team win probabilities and projected scores/totals. The page records its model update at 15:07:38Z, before the manual board's 16:56:52Z quote cutoff; raw response SHA-256 is `237e58e19159ee5b66528cf71fe5077f8d10513ac0c7d905b7758cfb299080f2`. This is a viable separately named research comparator for moneyline probabilities only; it is not Dunks & Threes or the unidentified “Hoops” provider, and its score projections do not define spread/total outcome distributions. No EV was inserted in the certified workbook, no source labels were substituted, and no model authorization changed. A separate 14-row moneyline-only research CSV recorded five positive source-comparison EV values; they are uncertified and use manual quote prices with no raw bookmaker response/quote IDs (details and hash in the source audit). Raw page/headers remain in ignored local `outputs/`; details: `docs/reconciliation/2026-12-04-outside-forecast-source-audit.md`. Verification: `python -m unittest discover -s tests -v` passed 299 tests (4 expected skips) with `TEMP`/`TMP` redirected to the workspace because the default temp path contains `#`; `python -m gambling audit` passed integrity and foreign-key checks; `python -m gambling replay --date 2026-11-11` reproduced 41 games (269 Pass, 11 production-qualified, 9 research-positive); `git diff --check` passed. Plan A stays 24/33. The user-linked Basketball-Reference season page was fetched at 18:01:48Z (HTTP 200, SHA-256 `9b3b6b3b51de958cca697389863c52e710dcbadfae6194c5dfa0b1204943a93a`) but contained only October 20–31 rows; the month-specific December schedule is the page that independently matched all 26 Dec. 1–5 games. ESPN remains primary because current records are ESPN-keyed; BRef is the independent score validator. See `docs/reconciliation/2026-12-06-dec05-finals.md`.

2026-12-06 NBA alternate results-source advance: added an explicit `--basketball-reference` manual-runtime path (runtime ID `/2`) alongside the unchanged ESPN `--results-db` path. The adapter fetches complete month-specific schedules, archives raw HTML with URL/retrieval-time/hash/byte-count provenance in the new run, requires every final through slate−1 and exact last-history-day matchup/score agreement, and writes BRef-keyed additions only into a new run-local history. It never writes BRef IDs into ESPN SQLite or modeldata records and does not rewrite frozen history. Tested the actual archived December page against history through Dec. 2: 11/11 overlap games matched, 11 rows were already present, seven Dec. 3–5 finals were appended, no unknown teams remained, and one Clippers spelling was normalized only in the derived append while the split is still reported. No user board was rescored and no model P/EV/tier, authorization, or real cash P&L changed. New parser/runtime tests passed; the repository suite completed with exit 0 (305 tests discovered), six focused BRef tests then passed against the final parser/runtime version, `python -m gambling audit` passed (integrity ok, zero foreign-key errors), `python -m gambling replay --date 2026-11-11` retained 41 games (269 Pass, 11 production-qualified, 9 research-positive), and `git diff --check` passed. The BRef route does not resolve the unavailable current Dunks & Threes/identified Hoops captures, newer account coverage, original wager-tier gaps, or split-team review. Plan A remains 24/33; no milestone is being reclassified as complete.

2026-12-06 expanded outside-source search: the official Dunks & Threes Dec. 7 public page was checked at 22:33:52Z; all four upcoming games still had blank win-probability, projected-score, and update-time fields. A mixed-date search snippet was rejected after the direct page showed its Miami values belonged to the Dec. 3 final. Connected ChatGPT Gambling project threads, the latest Gambling P&L attachment, and Drive Gambling/Data folders yielded no named Hoops provider, newer account export, or pregame forecast file. HoopModel remains unconfirmed and showed only Dec. 4 predictions without per-forecast timestamps; the already captured Forecast Card is a separately named Dec. 6, moneyline-only research route. No EVs were added, no provider was relabeled, and Plan A remains 24/33. Detailed search scope and source links are recorded in `docs/reconciliation/2026-12-04-outside-forecast-source-audit.md`.

2026-12-06 Dunks & Threes access-route correction: the official subscription page lists Basic ($24.95/year) with game win probabilities, boxscore predictions, and REST API access; the official API v2 announcement includes game predictions. Basic appears to provide the required access route, correcting the earlier Premium assumption. The API key is subscriber-specific and none is available in this workspace. Current API terms permit personal/internal use with restrictions and require separate written authorization for commercial use beyond internal research, including commercial betting decision systems. No purchase, API request, forecast, EV, or source substitution occurred. D&T remains open pending an authorized time-stamped capture; Hoops remains unidentified. Plan A stays 24/33. Evidence: `docs/reconciliation/2026-12-04-outside-forecast-source-audit.md`.

2026-12-06 Dunks & Threes browser access check: at `23:53:41Z`, the existing Chrome profile loaded the public Dec. 7 games page and showed a `LOGIN` link; all four upcoming games had blank public probability/projected-score fields. No login or credential use was attempted and no forecast was captured. The browser text is not a raw response, so no payload hash is claimed. This confirms the public-page route does not close the D&T gate; an authorized Basic/API account and a provenance-bearing capture are still needed. Plan A remains 24/33.


2026-12-06 extended NBA source audit (Dec. 7 UTC captures): project settings export confirms Dunks & Threes EPM as the named NBA outside baseline and does not name a Hoops provider. Direct D&T public page still showed login/locked forecast cells. The Hoop Ledger preserves dated live moneyline forecasts but has no Dec. 6 Milwaukee–Utah forecast and does not provide spread/total outcome probabilities; it remains a separately named, unapproved candidate, not a D&T/Hoops substitution. Local Gambling files and connected Drive/Gmail yielded no newer Bovada export than Nov. 24–Dec. 1. ESPN polled the Dec. 6 slate at 01:00Z: two already-recorded finals, five games still live or scheduled; no partial modeldata publication. Full tests passed 305 with 4 expected skips before these docs-only edits. No milestone advances; Plan A remains 24/33. Details: docs/reconciliation/2026-12-06-extended-source-audit.md.

2026-12-07 NBA source recapture: a second ESPN poll at 01:23Z still observed only the already-recorded PHX–HOU and MIL–UTA finals (zero new results/conflicts); the other five Dec. 6 games were in progress or scheduled. The 01:24Z Basketball-Reference month page was unchanged and still had null scores for all seven Dec. 6 games, so it has not independently confirmed the two finals. The separate accounts database passed a read-only integrity check and confirms the latest complete export remains Nov. 24–Dec. 1 (485 unique transactions). A read-only run of the existing Bovada exporter at 01:21Z failed HTTP 401 before page 1 because the saved browser session expired; no account rows were imported or modified. No partial history/modeldata append or scoring occurred. Existing 33 milestones remain 24 complete, 9 open; details and hashes: docs/reconciliation/2026-12-06-extended-source-audit.md.

2026-12-07 independent source retry: ESPN at 02:01:59Z had four Dec. 6 finals already recorded, zero new finals/conflicts, two games in progress and one scheduled. Basketball-Reference at 02:02Z still had null scores for all seven games; direct box-score requests returned 404, and the public NBA CDN feed returned 403. A late Drop Coverage capture still described the Dec. 6 slate after six games had started and lacked exact forecast-as-of times or spread/total probabilities; Machine Learning Ball’s current NBA page had no forecast. No result/modeldata append, score, provider substitution, or milestone change. Plan A remains 24/33. Evidence: `docs/reconciliation/2026-12-06-extended-source-audit.md`.

## Operational transfer and C1 integration — 2026-12-07 (Claude Code)

Record: `docs/migration/OPERATIONAL_TRANSFER_ACK_2026-12-07.md` (acknowledges the PR #45 ownership amendment).

- [x] Inventory and classify all 36 open PRs: C1 operational base, C2 follow-ons, competing (#32), security (#17), research, docs.
- [x] Integrate C1 (#5–#16, #18, #24) on `integration/c1-operational-20261207`; resolve the cross-branch migration collision (NHL 0006/0007 → 0011/0012; live 0001–0010 unchanged and now pinned in `tests/test_migration_freeze.py`).
- [x] Tests on the integrated tree: 411 unit (5 skipped), audit ok, golden + modeldata 36 (1 external skip).
- [x] Trial C2 (#21, #22, #20, #19, #29): no code conflicts; #19 carries 3 pre-existing test errors.
- [x] `gambling/sync`: `sync preflight`, `sync receipt`, `sync reconcile`; initial receipts from golden parity. No role changed.
- [x] Merge #17 (Odds API key removed from tracked files). User acknowledged the history exposure on 2026-12-08 and directed the removal without waiting for rotation.
- [ ] User: approve the C1 merge to `main`.
- [ ] C2 PRs rebased on the new `main`, one at a time; fix #19 tests; decide #32.
- [ ] One runtime per sport: fold NHL V11, NCAABB operational + Dec 1 package, NCAAFB R13 + Dec 1 package into `python -m gambling`; register V11 and recovered NHL ML V3/PL V1/V15 artifacts without role changes.
  - [x] NHL: `python -m gambling nhl <tool>` forwards to the 14 V11 research tools (`gambling/betsheets/nhl/commands.py`, tests `tests/test_nhl_cli_group.py`). `daily NHL` unchanged (Day-0). Artifact registration (ML V3/PL V1/V15) still open: needs the private archives.
  - [x] NFL: `python -m gambling nfl <tool>` forwards to the 11 standalone NFL tools (`gambling/betsheets/nfl/commands.py`, tests `tests/test_nfl_cli_group.py`, 8 tests). `daily NFL`, `morning NFL`, `reproduce` and `nfl-schedule` unchanged. NFL F9 data gate was already done (import applied live, runs pinned).
  - [x] NBA data gate (code): `gambling/modeldata/nba_runs.py` pins sealed slate runs (`md_model_runs`, `md_run_inputs`, `md_run_releases`) and `prove` reproduces them from the database alone; `daily NBA` / `morning NBA` pin each slate. Tests `tests/test_nba_data_gate.py`. Pinning existing runs and the Nov 12 / Nov 28 golden proof from pins: run on a copy of the live database, then apply (open).
  - [x] NHL V11 release and run pins (code): migration `0015_nhl_v11_challenger.sql` registers `NHL_V11_BETSHEET_AUTHORITY_20261128` as a CHALLENGER (no scoring authority, no wagering; user approval 2026-12-10) and `gambling/modeldata/nhl_runs.py` pins archived run folders as `RESEARCH` runs with account files excluded (name, CSV header and SQLite table guard; `pin --dry-run`); tests `tests/test_nhl_run_pins.py`. Open: register the Dec 5 research state (`v11_state`) on a copy, pin the Nov 23, Nov 28 and Dec 3-5 folders, store-only V11 replay, then the NHL gate.
  - [x] NHL recovered Dec 6-10 runs (code): `nhl_runs pin-recovered` verifies a ChatGPT recovery bundle against its SHA256SUMS and pins nine runs as `NHL_V11_RECOVERED_*` research runs with model-only score ledgers (7 account columns + `gs_pnl_scope` dropped); guard extended to workbooks and account-bearing JSON. Not replayable (original state, intake and logs missing). Reconstructed state not registered (paper/snapshots stop Nov 23). Open: apply to live on a copy first.
  - [x] NHL overnight rehearsal (code): `gambling/modeldata/nhl_overnight.py` + `scripts\nhl_overnight.bat` + `scripts\register_nhl_overnight_task.ps1`; copy-only, report with morning apply commands; tests `tests/test_nhl_overnight.py`. Open: NHL results dataset (gate NOT_STARTED), live apply of Dec 3-5 pins after review.
  - [x] NHL results candidate dataset (code): `gambling/modeldata/nhl_results.py` registers a results file as STAGED `NHL/GAME_RESULTS_CHATGPT_CANDIDATE` with a deterministic quarantine file and coverage report; tests `tests/test_nhl_results.py`. Rehearsal on a scratch database: Dec 10 file 498 rows, 494 imported, 4 quarantined; NHL gate PASS_WITHOUT_RUN_PINS there. Open: primary-source checks and per-day schedule counts from ChatGPT, live apply on the PC (single writer), publishing.
- [x] S2 data gate: `python -m gambling.modeldata gate` (`gambling/modeldata/gate.py`, tests `tests/test_modeldata_gate.py`) runs lossless, point-in-time, idempotent re-import, source, run-pin and authority checks on a private copy; NBA history on the Dec 7 backup: PASS_WITHOUT_RUN_PINS (no run pins yet). S0 Drive source search and S5 restore test done 2026-12-08 (reports kept privately in `data/catalog/20261208_drive/`).
- [x] S3 package exchange: `python -m gambling sync status|pull|push|verify` (`gambling/sync/exchange.py`, tests `tests/test_sync_exchange.py`, docs `docs/model-data/exchange.md`); exchange folder `G:\My Drive\Analytics\Gambling\exchange`. Four of five exchange acceptance tests pass on synthetic packages; the cross-assistant output-hash test and the first real package are open.
- [ ] NFL ASOF decision; C4 single manual-board intake; C5 dual-run (3 slates per sport); C6 per-sport cutover.

No frozen scorer, probability, tier, Kelly method, authorization, wager record or live database was changed.

## NBA runtime migration — N1 parity (2026-12-07)

- [x] Plan: `docs/migration/NBA_RUNTIME_MIGRATION_PLAN_2026-12-07.md` (one runtime: `daily NBA` + runtime features).
- [x] N1 `tests/test_nba_n1_parity.py`: pasted vs captured board identical on model fields; daily sheet vs runtime identical on all evaluated rows and coverage (60 contract × release pairs). Divergences D1–D4 recorded.
- [x] N2 `gambling/betsheets/contract.py` + `tests/test_betsheet_contract_v1.py` (23 tests): `betsheet_run_v1` row contract (54 shared + 18 additive columns + `nba_*` extension), 66-column runtime map, `validate_v1`, `positive_ev_view`, `merge_nba_runtime`. D1–D3 resolved in the contract (not-evaluated stays `NONE`; one Adjusted Kelly vocabulary + exposure status; broad V3 probability as `research_*`, never authorized); D4 start-time status carried, intake is N3. Runtime outputs and scorers unchanged; no sport writes v1 files yet (N4).
- [ ] N2 `betsheet_run_v1` contract resolving D1–D3 · N3 single intake (D4) · N4 single writer · N5 joins · N6 retire duplicates · N7 dual-run (3 slates) · N8 cutover.
## Repository consolidation — 2026-12-07

Plan: research jobs produce research only; one local checkout, one `main` line, one runtime per sport. ChatGPT is not developed further as a platform.

- [x] Owner pasted the job scope rules into every scheduled ChatGPT job; Odds API key rotated; branch protection on `main` (PR + `contracts-and-offline-tests` required, admins included, no force pushes) verified via the GitHub API.
- [x] Research path guard: `scripts/check_research_paths.py`, workflow `research-path-guard`, tests `tests/test_research_path_guard.py`, rules `docs/research/JOB_SCOPE_RULES.md`. Replaces the proposed CODEOWNERS file, which cannot separate research-job commits made under the owner's account.
- [x] Consistent backups of all five databases with integrity checks and manifest: `data/backups/20261207T174056Z` (gambling `ccf8948a…`, accounts `254d2c66…`, pnl baseline `98ddc573…`, bovada_lines legacy `ef84f3a0…`, history legacy `8f0a498f…`). Legacy reconciliation: 28 tables, 0 rows only in legacy, 0 conflicts.
- [ ] Copy the backup set to `C:\Backups\sports-betting` (outside the repo and outside Drive sync).
- [x] Checked and emptied the six local worktrees (`sb-accounts`, `sb-wt-chatgpt`, `sb-wt-claude`, `sb-wt-consolidated`, `sb-wt-ncaabb`, `sb-wt-verify-597bce6`): 0 unpushed commits; changes were CRLF-only except `sb-wt-ncaabb` (V5 `v5_shadow.py` +27/-5, new `v5_frozen.py`), preserved on `archive/sb-wt-ncaabb-20261207`; every `data/history.sqlite` copy identical to the main checkout (`55e8774b…`).
- [ ] Owner: remove the empty folders and run `git worktree prune` on Windows.
- [ ] Decide the three `.local_archive` NCAAFB Plan A worktrees (two hold uncommitted research changes).
- [x] C1 (#46) merged to `main` as `f7292ea` with owner approval; the 14 included PRs (#5–#16, #18, #24) closed after verifying each head is contained in `main`.
- [ ] Merge C2 (#21, #22, #20, #19, #29); fold duplicate runtimes per sport; retire merged branches.

No model, score, tier, Kelly method, authorization or account record changed.

## Morning command — 2026-12-08 (Claude Code)

- [x] `python -m gambling morning NBA` (results → Bovada capture → sheet) and `scripts\morning_nba.bat`, taken from the `morning-command` handoff commit `c248c10` onto current `main` without the unmerged NBA N6–N8 / NFL slate-cutoff work (no migration). The user chose this over PR #49 (`daily --fetch`), which is closed. See `docs/operations/morning-routine.md`.
- [x] Docs corrected for `main`: the sheet is `betsheet.xlsx` (the v1 sheet and the Basketball-Reference fallback are on the unmerged NBA migration branches); `.venv` setup via `uv sync --frozen --extra models`.
- [x] User task `Gambling NBA morning`, daily 07:00 local (Central), registered with the documented `schtasks` command.
- [x] Verification (`.venv`, Python 3.12.7, `uv.lock` versions): `python -m unittest tests.test_cli_morning -v` 2/2 OK; `python -m unittest discover -s tests` 454 run, OK (5 skipped).

No frozen scorer, probability, tier, EV/Kelly method, authorization, wager record or account P&L was changed.

## NFL recovery candidate transfer (2026-11-28)

- [x] Verify numerical EV coverage classification and expose it in the positive-only interactive payload. Detected and tested the empty partial-coverage case.
- [x] Run native nfelo ingestion against the genuine pinned CAR-TB source. The actual capture was after kickoff and was rejected. A time-eligible quote-level benchmark remains pending.
- Frozen archive unit recheck: `python -m unittest discover -v` from the verified V1 extraction. Initial import failed without SciPy. With the existing local SciPy 1.18.1 dependency directory, 44/44 passed, including analytical parity and push refunds. The runtime verifier still reported a version mismatch (Python 3.12.14 and installed artifact_tool_v2 2.8.148 versus verified Python 3.13.5 and artifact_tool_v2 2.8.66). This recheck did not execute a full scoring replay or change model authority.
- [x] Recover and execute the attached Phase Y public-page research package. Adapter tests passed 18/18. Phase Y repricing tests passed 9/9. The repricer produced 16 games, 96 contracts, 192 Champion/Challenger research rows and 52 positive research rows, with 25 Champion and 27 Slope challenger rows. Registry observation timestamps are 2026-11-24T23:29:14.389Z. The repricer execution generated a new manifest at 2026-12-02T00:32:35.673Z. Market timestamps remain `NOT_PUBLISHED` and the result remains research-only.
- [x] Repair the recovered workbook's invalid generated sheet title. The original ZIP was structurally intact but could not be reopened because one worksheet name contained `/`. Rebuilt [NFL_WEEK12_PHASE_Y_RECOVERED_RESEARCH_20261124.xlsx](<C:/Users/jberg/Documents/ChatGPT/Gambling/NFL_WEEK12_PHASE_Y_RECOVERED_RESEARCH_20261124.xlsx>) from the verified CSV and manifest. ZIP integrity, 192 model rows and zero spreadsheet error cells passed.
- [x] Add and test a portable recovered-Phase-Y exporter that does not depend on artifact_tool. The exporter uses safe worksheet names, preserves the research-only fields and verifies ZIP integrity and spreadsheet error cells. The regenerated portable workbook is [NFL_WEEK12_PHASE_Y_RECOVERED_RESEARCH_PORTABLE_20261124.xlsx](<C:/Users/jberg/Documents/ChatGPT/Gambling/NFL_WEEK12_PHASE_Y_RECOVERED_RESEARCH_PORTABLE_20261124.xlsx>).
- [x] Add a reproducible CLI wrapper for the portable exporter. Focused regression coverage is 2/2 with the bundled interpreter; the CLI accepts only the verified model CSV, observation CSV, manifest JSON and a new output path.
- [ ] Complete Nov 30 replay and Plan A operational acceptance/package refresh. The Windows runtime check is mismatched, including absent artifact_tool_v2, SciPy, scikit-learn and joblib. The Dec 6-7 source has no verified manual quote receipt, updated chronology inputs were unavailable, and frozen history puts Chiefs-Rams on Dec 3. Keep frozen authorization and unavailable sizing and cash values intact.
- Verification: Python 3.12.14, `python -m unittest discover -s tests -v` with the hash-verified V1 exporter as NFL_FROZEN_EXPORT, NFL test module path on PYTHONPATH and an SQLite-safe temporary directory. Ran 265 tests, 232 passed, 33 skipped for unavailable model dependencies/fixtures. Frozen V1 archive and all 83 members passed hash checks. The strict Week 13 command stopped on missing operational inputs before scoring. Historical score, EV, tier, model authority and actual cash P&L were unchanged.
- Latest branch recheck: 265/265 runnable tests passed with 33 dependency/fixture skips. `python -m gambling audit` and `python -m gambling replay --date 2026-11-11` both exited 0. No model authority or historical cash P&L changed.
- Post-change focused recheck: `tests.test_nfl_recovered_phase_y_export` 2/2 passed. A repository-wide rerun in this Windows session reached 224 tests with 33 skips but could not complete because the sandboxed temporary SQLite URI was not openable and top-level discovery lacks the historical `tests` package import context; this is an environment/fixture invocation failure, not a recovered-export assertion failure. The previously recorded 265-test configured run remains the last complete repository-wide result.
- Acceptance recheck: `python -m gambling audit` and `python -m gambling replay --date 2026-11-11` both exited 0. The Dec. 6-7 blocked workbook reopened with 4 sheets, 84 contracts, 168 model records and zero spreadsheet error cells. Its missing-quote, missing-kickoff and unavailable sizing/cash states remain explicit; no authority or P&L was changed.
- Frozen-package replay attempt: a disposable extraction verified the 83 payload files, then stopped at the first replay because the bundled Windows interpreter lacks SciPy (`ModuleNotFoundError: scipy`). The 64 recorded replay-output hashes therefore remain unverified in this runtime; no bundled evidence was modified.
- Evidence boundary recheck: the repository and attached transfer area contain no reconciled Bovada account export or wager-settlement file. NFL forecast material is limited to archived Nov. 18 inputs plus a CAR-TB schedule review with blank forecast values; no time-eligible current benchmark was admitted.
- Current-state nfelo recheck (retrieved 2026-12-01): ingestion report records `accepted: 0`; the Dec. 1 CAR-TB candidate is explicitly rejected as `NOT_OBSERVED_PREGAME`. No benchmark or production score was populated.
- Settlement evidence recovered from the Gambling P&L chat: attachment `bovada_transactions_2026-11-24_to_2026-12-01.json`, 485 transaction records, SHA-256 `f77dae0d962630ad4e35aee9ef87d86d6193a47c2afd57c5c8add767de9460ab`. The export contains 19 settled NFL wagers plus corresponding placement records. It supports separate actual-cash accounting, but does not contain verified model prediction IDs, so wager-to-model attribution remains unassigned.
- Receipt handling decision: when neither chat history nor settlement evidence contains a pregame quote receipt, exclude the affected quote/wager from eligible scoring and attribution as `MISSING_PREGAME_RECEIPT`; retain it audit-only rather than waiting indefinitely or inventing provenance.
- Weekly cash workflow: reuse the recovered Nov. 24–Dec. 1 reconciled settlement export as the standing cash authority for weekly NFL sheets until a newer export supersedes it. No duplicate P&L upload is required; model links remain explicit-only.
- [x] Add a read-only weekly settlement adapter and regression coverage. It emits transaction-level settlement facts and wallet components with source hash, `SOURCE_SETTLEMENT_FACTS_ONLY`, and `NOT_INFERRED` model-attribution statuses; focused tests passed 4/4 with the recovered workbook exporter.
- Real-source adapter validation: the recovered 485-record export produced 213 settled sportsbook rows and 19 settled NFL rows. All NFL rows retained `SOURCE_SETTLEMENT_FACTS_ONLY` and `NOT_INFERRED`; no model cash P&L was synthesized.
- NFL-focused regression recheck: 60 tests passed with 29 skips for unavailable optional dependencies/fixtures, using the authority exporter and repository-root import path. No frozen evidence or model authority changed.
- Frozen replay dependency progress: installed the pinned model stack (`numpy 2.5.5`, `pandas 3.1.1`, `scipy 1.18.1`, `scikit-learn 1.8.0`, `joblib 1.6.0`). The disposable scorer reached workbook export through a temporary `artifact_tool_v2` alias and UTF-8 mode, but the artifact RPC daemon timed out even with a 60-second startup window; deterministic replay hashes remain unverified.
- [x] Add a CLI to the weekly settlement adapter. Running it against the standing export with `--sport NFL` produced 19 audit rows; focused cash-reference tests passed 3/3.
- [x] Resolve the Windows replay-archive newline defect: `manual_run.py` now writes normalized `paste.txt` as UTF-8 bytes, preserving the hashed LF payload. The regression test passed, and a real 13-game Dec. 6–7 replay registered its append-only archive receipt successfully.
- [x] Re-run the frozen scorer with the recovered artifact runtime outside the restricted process context. The 13 valid-kickoff games produced 78 contracts and 156 model rows, all explicitly `AUDIT_ONLY_BLOCKED` (`TARGET_KICKOFF_NOT_INDEPENDENTLY_VERIFIED;MISSING_PRIOR_FINALS`), with 0 numerical EV and 0 positive records; workbook inspection found no Excel error cells.
- The full 14-game workbook remains the existing audit-only deliverable: the KC–LAR row has no pasted kickoff and frozen history places it on Dec. 3, so it remains retained but blocked rather than assigned a date. No model score, adjusted Kelly, nfelo value, cash P&L, or wagering authority was invented.
- Chronology overlay recheck: an append-only external overlay recorded the official Week 13 schedule (NFL.com) and cross-checked all 16 Week 12 final scores against two secondary score pages. Frozen evidence stayed unchanged. With the overlay, the 13 date-bearing games were admitted to the research path, but the scorer failed closed with `NO_EXACT_RUN_CUTOFF`, `PRIOR_FINAL_AVAILABILITY_UNVERIFIED`, and `MISSING_EXACT_QUOTE_TIMESTAMPS`; no model rows or EV were emitted. The overlay explicitly contains no raw final receipts and no quote receipts.
- Windows runtime recheck: the disposable replay now aliases the installed `artifact_tool_v2` API as `artifact_tool`, forces UTF-8 for the frozen child process, and requests a 120-second artifact-daemon startup window. Focused regression coverage passed 11/11. The replay reached workbook creation but the restricted session still timed out waiting for the artifact daemon; no scoring or provenance gates were bypassed and the run remains blocked.
- Full-context replay acceptance: after the parent presentation import fallback, the 13-game chronology-overlay replay completed and registered an append-only receipt (`2aa57dc809e1cbfbe8d9fb727d4a89ec8c25ca47de2929944324e1f97817dc42`). It produced 78 contracts/156 model rows, 11 numerical EV rows and one positive research record, with a valid XLSX ZIP and zero spreadsheet error markers. Status remains `RESEARCH_REPLAY_NOT_CERTIFIED`; production authority, wagering authorization, nfelo and cash attribution remain unavailable because the chronology/receipt blockers are still explicit.
- NFL-focused acceptance rerun: 63 tests passed and 28 optional dependency/fixture tests skipped with the repository-root import context and pinned exporter environment. No frozen evidence or model authority changed.
- Windows release-builder recheck after merging CP65: the pinned release package now uses an exclusive rename on Windows because hard-link publication failed with `WinError 5` in this environment. The seven release-builder regression tests passed after the change. The fixed builder does not change pinned source, frozen evidence, or research-only authority.
- Dec. 6-7 combined scorecard: a local research workbook retains the original 14-game audit (84 contracts/168 blocked records) and adds the completed 13-game replay as a separate 156-record source sheet. Source audit tables and paste were value-identical on readback; ZIP integrity and zero Excel error cells passed. Output SHA-256 `23791a1197a55c5d4cd68089f91a017d8e56462f4daec1f64ddd9bc83f548c51`. The private workbook is not committed; no production or wagering authorization was added.
- Scorecard follow-up (2026-12-05): verified the standing reconciled Gambling P&L export against SHA-256 `f77dae0d962630ad4e35aee9ef87d86d6193a47c2afd57c5c8add767de9460ab`. The adapter matched all 19 NFL placements to settlements through their exact shared wallet references, validating risk amounts, and preserved `SOURCE_SETTLEMENT_FACTS_ONLY` / `NOT_INFERRED` model status. Historical settled wallet net is $76.86 ($49.02 BonusFunds; $27.84 LockedFunds). This is separately shown from board/model outcomes; current-board ticket-to-model P&L remains blocked because no verified prediction links exist. The private combined workbook has a separate `Cash settlements` sheet with all 19 exact links. Workbook SHA-256 `4b30296cf5a0a6edb1e1bf4335f616d22c7e9662874b75c04ff11188b3be99e2`; 6 sheets, original 84/168 audit rows and 156 replay rows preserved, ZIP integrity passed, 0 spreadsheet error cells. The file and account rows remain local-only.
- Verification after disk space was cleared (2026-12-05): the isolated SQLite archive-export test passed; configured repository discovery `python -m unittest discover -s tests -v` passed 293 tests with 29 optional skips. NFL-specific discovery passed 71 tests with 28 optional skips. `python -m gambling audit` passed with integrity `ok` and zero FK errors; `python -m gambling replay --date 2026-11-11` exited 0. Replay output is the frozen Nov. 11 multi-sport historical batch and does not certify the Dec. 6–7 board.
- NFL Plan Part 4 execution (2026-12-06): tasks 4.4–4.9 are implemented and verified. The positive inline view exposes selected EV/basis, Champion/Challenger comparisons, original source action, current status/reason, authorization, and cash/paper coverage reasons. The combined research workbook preserves the original audit tabs and has separate replay, cash, and inline-display sheets. Rebuilt XLSX read-back matches the replay ledger, cash CSV (including exact ISO timestamps), and positive display CSV; JSON and CSV rows match; spreadsheet error search returned zero cells. The output remains `RESEARCH_REPLAY_NOT_CERTIFIED`, with production and wagering authority false. Manifest and workbook SHA-256: `06db3ad48ccdee0db04ff53b7b455045e3fe8b58f6a444bb883c18d6b4b3c4d2`. Repository verification: `python -m unittest discover -s tests -v` passed 296 tests with 29 optional skips; `python -m gambling audit` reported integrity `ok` and zero FK errors; `python -m gambling replay --date 2026-11-11` exited 0. Full combined-plan complete count is now 17/48 (35.4%); phases 1–3 and 5 retain their prior statuses. The private scorecard and account facts remain local-only.
- NFL Plan A Part 2 data checkpoint (2026-12-06): tasks 2.1–2.9 complete within the plan’s recoverable-data scope. The 2026 results database has 180 completed finals through Dec. 3: 122 archive-derived results, 14 exact existing matches, and 44 results parsed from retained official NFL page responses. All 272 schedule rows passed unique-ID, weekday/date, kickoff-time and team-week uniqueness checks. The frozen feature function produced a 32-team Week 13 pregame research snapshot through Week 12; target-week mutation invariance passed. All 180 result records have valid values and source references; historical availability is left explicitly unknown where no timestamp exists. Re-aggregated 77 Challenger paper segments across 24,248 candidate rows and six market-policy summaries across 4,938 rows. Champion performance is available at aggregate market-policy level; exact Champion rule attribution is unavailable. Champion and Challenger paper counts/P&L per bet are recorded separately from the reconciled $76.86 cash wallet net, with no ticket-to-model attribution. The package output verifier still reports missing `replay11/all_contracts.csv`. No model authority or cash attribution changed. Full plan: 26/48 complete (54.2%); see `docs/handoff/NFL_PLAN_A_PART2_2026-12-06.md`.
- Verification after Part 2 refresh: configured `python -m unittest discover -s tests -v` passed 296 tests with 34 optional/external-input skips; `python -m gambling audit` reported integrity `ok` and zero FK errors; `python -m gambling replay --date 2026-11-11` previously exited 0. These are repository/frozen replay checks, not current-board certification.
- NFL Combined Plan Phase 1 checkpoint (2026-12-06): tasks 1.1–1.10 complete. The recovered V1 authority package’s 83 source payload checksums pass and its regression suite passes 44/44. Its hash-verified validation record documents four archived R8 frozen-scoring runs, 16/16 deterministic output matches per board, valid XLSX integrity and zero spreadsheet errors. A fresh R8 invocation in the configured Python 3.12.14 runtime generated a 12-game/72-contract/144-model-row ledger, then stopped at workbook export because `artifact_tool` is unavailable. The package output verifier also finds `replay11/all_contracts.csv` missing, preventing a new local output-hash rerun. Archived runtime execution completes task 1.10; current-environment export reproduction remains limited. No model files or frozen evidence changed. Phase 1 is 10/10; combined plan is 28/48 (58.3%). Evidence: `docs/handoff/NFL_PHASE1_CHECKPOINT_2026-12-06.md`.


- [x] Register external recovery candidate and transfer to shared migration folder; see `docs/handoff/NFL_RECOVERY_CHECKPOINT_2026-11-28.md`.
- [x] Stage provisional Excel/Markdown ledger exporter and synthetic regression tests on draft NFL checkpoint branch.
- [x] Run second-slate replay from R2 candidate with verified hashes; numeric event-ID ingestion fixed, Week 12 ledger unchanged.
- [ ] Run repository-wide tests and independent historical score parity (distinct from execution coverage).
- [ ] Integrate into shared modeldata and scoring interfaces with real quote provenance and current features.
- [ ] Resolve calibration coverage, benchmark and sizing inputs; certify release before naming NFL_BETSHEET_AUTHORITY_V1.zip.

No promotion or cash-account data publication.

## NFL Week 13 display authority review (2026-12-04 CT)

- [x] Audit the saved 312-row Week 13 display against its display script and source-row status; document the positive proxy-EV MIA +17 authorization conflict in `docs/research/decisions/2026-12-04-nfl-week13-display-authorization-gate.md`.
- [ ] Implement and test a separate effective display-eligibility gate without rewriting archived `source_action`; preserve the full board and keep research proxy EV separate from exact model EV.
- [ ] Verify the saved research inputs, exact quote receipts, frozen release parity and runtime before any production scoring or wagering-authority claim. Default `python.exe` could not start in this session; this review made no code change or model promotion.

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

## Research PR consolidation — 2026-12-08

- [x] Imported research-only content (docs/research, scripts/research, research/, research tests and one fixture) from #26 (NCAAFB), #28 (NFL), #30 and #39 (NHL), #31 (parlays), #40 and #42 (NCAABB) in one PR per sport. Every imported test file passed on current `main`.
- [x] Dropped the platform edits those research branches carried (CLAUDE.md, AGENTS.md, CI workflows, policy, sport and model-authority docs, ROADMAP), per `docs/research/JOB_SCOPE_RULES.md`. Original branches are kept unchanged as the closed PRs' heads.
- No model, tier, authorization, frozen evidence or account data changed. Imported research does not promote any release.
## NBA master_betsheet_pos_ev — 2026-12-08 (Claude Code)

- [x] Every NBA run writes `master_betsheet_pos_ev.csv/.xlsx` with the user's requested columns, from the existing positive-EV rows. No score, EV, Kelly, tier, authorization or P&L changed.
- [x] Verification: `test_nba_master_view.py` 5/5; `test_nba_n6.py`, `test_nba_n7_dualrun.py`, `test_pipeline_nba.py` OK; `test_nba_n3_n5.py` 14 run with the known Windows-only temp-folder cleanup error. Live `gambling morning NBA` run `20261208T223311Z` wrote the sheet.
- [x] User change (2026-12-08): `master_betsheet_pos_ev` cash columns now show the labelled look-back figures; Bet status column removed. `test_nba_master_view.py` 5/5; `test_nba_n6.py` OK.
- [x] User change (2026-12-08): `gambling morning NBA` rebuilds the look-back cash report (`accounts/reports/retro-nba-<UTC>`) before the capture; failure is reported and the previous report is used. `test_cli_morning.py` 4/4; live run wrote report `retro-nba-20261208T231143Z` (accounts run 6) and the sheet read it.
- [ ] D&T EV / Hoops EV: no automated source. D&T needs a user subscription/API key and permission under its terms, and a research-approved margin-to-spread/total probability method; the "Hoops" provider is not identified.

## NBA betsheet authoritative fields — 2026-12-08 (Claude Code)

User-adopted requirements, shared with ChatGPT: `docs/betsheets/nba-authoritative-fields.md`. Evidence and findings: `docs/reconciliation/2026-12-08-nba-betsheet-requirements-audit.md`. No model, coefficient, tier, threshold or registry change.

- [x] `betsheet_v1` adds `nba_qualification`, `nba_bet_status` (actual wager status from the ledger, not attribution) and `nba_signal_status` (NEW/EXISTING/CHANGED/REMOVED); D&T and Hoops always carry a status. `test_nba_policy_fields.py` 13/13.
- [x] `master_betsheet_pos_ev` follows the required field list and adds an interactive HTML view. Actual pre-bet cash and look-back research cash are separate columns, superseding the earlier same-day look-back-only and no-Bet-status choices. `test_nba_master_view.py` 8/8. Real Dec 8 23:15Z rebuild: model columns unchanged.
- [x] `gambling morning` no longer captures Bovada; lines are supplied manually (`--board`). The 7 AM task prepares results and look-back cash only. `test_cli_morning.py` 6/6.
- [x] D&T history: 62 Nov 9–16 values, all retrospective (captured after tip); no pregame D&T ever captured. Forecast Card Dec 6 artifact verified (`237e58e1…`).
- [x] Hoops EV removed (user decision 2026-12-08); contract maps the runtime columns as `removed`; `daily --hoops-probabilities` withdrawn.
- [ ] D&T pregame source: the public page reveals a game's prediction only after it is final (live check Dec 9 ~04:45Z), so scraping cannot give pregame values; the subscription route awaits the user.
- [x] Hypothetical-unit backtest/paper columns removed from `betsheet_v1` (user decision 2026-12-08). `test_nba_policy_fields.py` 14/14; full suite 541 OK.
- [ ] Final certification after one week of clean daily runs with the new fields.

Full suite: 540 tests, OK (5 skipped).

## NBA morning run — 2026-12-09 (Claude Code)

- [x] User decision (2026-12-09): the 7 AM run records yesterday's results, refreshes look-back cash, captures Bovada lines, scores and writes the bet sheet. This supersedes the 2026-12-08 manual-only rule. `--board` still scores a pasted board instead. A failed capture stops the run. `test_cli_morning.py` 7/7.
- [x] The scheduled task registers with StartWhenAvailable and WakeToRun (`docs/operations/morning-routine.md`). The 12/9 7:00 start was missed and its next run had moved to 12/10.
- [x] Without `--date`, `morning` scores every slate in the capture from today onward. The 12/9 8:02 capture held only Dec 10 and Dec 11 games, and the old today-only run stopped `BLOCKED`. `test_cli_morning.py` 10/10.
- [x] `morning` runs `ingest --all` after the capture, so every capture reaches `quote_observations`/`line_movement`. They had last been fed on Nov 12; 13 captures were pending. Tested on a copy of the live database: 2 real Dec 8–9 captures ingested (48 NBA quotes). `test_cli_morning.py` 11/11.
- [x] Reproduction record per NBA run: `features_r4.csv` / `features_r3.csv` hold the 28 model inputs per game from the frozen core at the slate date, checked against the scorer. The run also keeps a copy of the capture and records the history file name, uncommitted code changes and the library versions. `python -m gambling reproduce RUN_DIR` re-scores a run and compares the results. Real Dec 8 23:15Z run: inputs hash-match; R4/R3 forecasts within 1e-9 (2 values differ by ~3e-17 across numpy/scipy builds); features not stored, since that run predates the change. `test_nba_reproduction.py` 4/4.
- [x] Rolling run archive (user decision 2026-12-09). Every NBA run stores the context outside the model/tier calculation: the accounts import and tickets behind cash, bet status and exposure; the look-back report; registry roles at quote time; the previous run's signals. It then seals the folder (`run_archive.json`). `archive verify` checks a seal; `archive backfill` seals older runs without overwriting anything. The morning task mirrors `data\daily` and `data\captures` to Google Drive. `test_nba_reproduction.py` 6/6.
- [x] Nightly database snapshot to Google Drive (user decision 2026-12-09). `db backup` uses the SQLite backup API, an integrity check, xz and SHA-256 manifests, and keeps 14. It runs from the 7 AM task. The repository and live data stay local, because SQLite and `.git` must not run from a synced folder. `test_db_backup.py` 2/2.

## NBA sheet shape — 2026-12-09 (Claude Code)

- [x] One sheet per run (`gambling/pipeline/nba_run.py`). `daily NBA` (no `--date`) scores every date in the capture from today into `data/daily/NBA/runs/<run date>/<run id>/` and writes one combined sheet; per-date records go under `slates/<date>`; the whole run is sealed. Signal Status compares each date with the latest earlier run that scored it. `test_nba_run.py` 6/6.
- [x] Research (broad V3) signals are shown once per contract under the V3 release with role Research. Segment/Tier lists the frozen releases' own tiers (previously mislabelled "broad V3 Pass").
- [x] Adjusted Kelly on every positive row with an `Adjusted Kelly Basis` column. Release values are kept; signals without one get an uncalibrated 1/4 x Full Kelly shadow until ChatGPT's calibrated V3 shrinkage is approved. `test_nba_master_view.py` 9/9. Full suite 561 OK.
- [x] Attribution workstream (spec `docs/betsheets/attribution-spec.md`, D1–D5 approved 2026-12-09): ticket → sealed sheet-row linker (`accounts link`), Actual Cash P&L and Bet Status from the links, broad V3 research look-back by EV bucket, weekly P&L package (`accounts weekly-report`). First real link: accounts import 6 reconciled; 1 signal (price difference) and 2 against-model NBA tickets; 20 NBA tickets fall in the Nov 29–Dec 7 run-archive gap. Tests: `test_sheet_links.py`, `test_weekly_report.py`, `test_nba_policy_fields.py`.
- [x] ChatGPT reviewed the weekly package format (2026-12-09): approved with adjustments, built (spec §10): reason codes, auditable links, EV bucket keys incl. negative/unavailable, CT Monday–Sunday weeks plus to date, expected P&L and calibration sums, reconciliation by ticket ID, stake and P&L. Open: ChatGPT to confirm `retrospective_shadow` and the unused `derived_complement`.
- [x] NBA sheet: "P&L Current To" column after Historical Bet Count: the last weekly P&L summary's cutoff, Central time (Berg 2026-12-09). Fixed 2026-12-10: the per-run sheet showed a dash because the date was read off the saved rows; it now comes from the run's archived accounts context.
- [ ] NFL adopts the attribution columns with the bet-sheet standard (linker already covers NFL runs).
- [x] The NBA sheet is the standard for all bet-sheet migrations (user decision 2026-12-09): `docs/betsheets/betsheet-standard.md`, with a per-sport adoption checklist.

## NFL model-data import (F9) — 2026-12-09 (Claude Code)

- [x] Stage `NFL_BETSHEET_AUTHORITY_V1` in the model-data store and replay its four boards from database pins: 157/157 exact. Applied to the live database after a verified backup.
- [x] Register the nflverse schedule and the pinned nfelo file as content-versioned datasets. Live import added 2 versions with no conflicts; `sync reconcile` lists no issues. Parameter files were already registered as release artifacts.
- [x] `daily NFL` pins each recorded run's inputs and outputs.
- [x] Pin a live NFL run: Week 14 run `20261210T142515Z`, 6 pins.
- [x] F8 part 2 (2026-12-10): NFL runs are sealed; `archive verify`, `reproduce` and `archive backfill --sport NFL` work on them. On copies of the two real Week 14 runs every bet-sheet probability, EV, Kelly and tier was identical, and backfill changed no existing file. `test_nfl_archive.py` 9/9.
- [x] NFL schedule: `scripts/register_nfl_task.ps1` registers daily and pre-kickoff runs through Week 18.
- [ ] Certify NFL after a week of clean scheduled runs (each `INTACT` and `REPRODUCED`).

No model role, tier, probability, sizing, recorded score or P&L changed. Details: `docs/model-data/README.md`.

## Authoritative project rules (2026-11-29)

- Reaffirmed the existing AGENTS.md rules as mandatory settings in `docs/engineering-policy.md`, with explicit authority links in both assistant entry points.
- Made provenance, pregame scope, parlay validation, immutable evidence, testing, and research/development workflow requirements explicit in the canonical contract.
- Added regression coverage for authority links and required workflow documents. No model outputs, tiers, EV/Kelly, frozen evidence, account records, or real P&L changed.
- Local verification: `python --version` failed because the WindowsApps executable is inaccessible. Local tests, audit, and replay remain unverified; GitHub CI and review are required before merge. See PR for actual whitespace-check and CI results.

## NHL history reconciliation (2026-11-28)

- [x] Reconcile the rebuilt NHL master against official 2020–21 through 2024–25 finals. See the [November 28 research decision](docs/research/decisions/2026-11-28-nhl-history-and-segment-readiness.md).
- [ ] Recover the frozen NHL v0.1 registry and provenance-complete historical ML/PL/OU pairs for the unchanged replay and subsequent chronological discovery.

## NCAABB Plan B cash-source checkpoint (2026-12-05 CT)

- [x] Compare the Dec. 4-5 research betsheet's Nov. 24 cash label with the prior Dec. 1 cash refresh and inspect the local accounts schema read-only. Record evidence and the schema mismatch in `docs/research/decisions/2026-12-05-ncaabb-plan-b-cash-freshness.md`.
- [x] Locate the Dec. 1 export in the local schema-4 accounts DB. The `wagers` view is the old 84-row baseline; `tickets_after_baseline` holds 194 later settled NCAABB rows. Three baseline rows lack Bovada references; their source-transaction lineages were independently matched while the missing references remain explicit.
- [x] In the local worktree, execute the read-only schema-aware baseline-plus-later cash manifest and add a synthetic schema-4 regression fixture. Open/void exclusions, source hash, backup, settled cutoff, IDs, integer cents, and market controls passed. No raw account ledger or database was added to Git.
- [x] Validate the saved Dec. 6 artifacts: all 336 JSON contracts match the Excel `All contracts` sheet exactly; the 22 positive rows match across JSON, CSV, and Excel exactly. Confirmed five worksheets and 28 matchups.
- [x] Audit original V4 score links against raw wager placement timestamps. Four later-settled singles pass exact quote, score-completion, placement, and segment checks across 3 groups; 21 baseline matches are excluded (11 scores after placement, 10 with file-modification time only). The remaining baseline-open match settled as a two-leg ticket and is outside the single-market cohort.
- [x] Join the verified subset to the private schema-aware cash export and reconcile coverage against 278 settled singles. Verified segment cash is [amount held privately] risk and [amount held privately] P&L; other wagers remain unattributed pending original prebet evidence.
- [x] Recover the Dec. 3 original paste/reference archive and the Dec. 5 102-game pasted board with all 55 embedded feature fields. The exact Dec. 5 paste matches all 1,122 team/line/price fields; frozen V4/V5 replay passes 5,100 checks. See `docs/research/implementations/2026-12-06-ncaabb-plan-b-input-recovery.md`. A new Dec. 7 paste is not needed for this archival research work.
- [x] Refresh the recovered Dec. 5 research board with the reconciled Dec. 1 settled-cash export. Verified 1,224 contracts, 90 positive signals, and five workbook tabs; Excel round-trip and JSON/CSV row parity passed. Added an interactive in-chat display for all 90 signals. Frozen replay and archival quote-timing limits remain explicit.
- [ ] Remaining Plan B gates: B5-B7 historical attribution coverage, B14 fresh feature-input certification, and B15 generalized fresh-date adapter certification. B18 display and B19 workbook generation are complete for the recovered Dec. 5 archive. Plan B stands at 34/39 provisionally complete (87.2%). See the input-recovery report and `docs/research/implementations/2026-12-07-ncaabb-plan-b-cash-export.md` for gate-by-gate status.
- [x] Adopt detailed reporting for every scheduled model-work run across all sports; policy and both assistant entry points updated. NBA/NHL automation prompts updated; NHL remains paused.
- [x] NHL Plan A recovered the pinned V14 archive and reproduced the original checkpoint and four season-forward benchmark scores. The fresh output digest and remaining registry gate are recorded in [the research package](docs/research/decisions/nhl-plan-a-research-package-v2.md#v14-source-recovery-and-fresh-executable-replay).
- [x] NHL Grand Salami retrospective forecast comparison across eight direct regular-season lines and five methods/benchmarks, with prior-season cutoffs and source-linked rows. See the [forecast ledger](docs/research/reproduction/nhl-2026-12-04/gs_direct_forecast_comparison.csv).
- [x] Trace the failed NHL segment workbook export to its originating message and distinguish the linked prospective registry using both original archive member hashes. See the [registry recovery record](docs/research/decisions/nhl-plan-a-research-package-v2.md#december-18-2026-2051-utc--original-registry-export-and-successor-identity).
- [x] Verify final scores for all 1,009 pre-2023 market-gap games against pinned NHL club schedules. [Per-game evidence](docs/research/reproduction/nhl-2026-12-04/pre2023_official_result_audit.csv).
- [x] Trace the single-sided 2020–21 totals export to its upstream conversion and map 941 secondary-source counterpart prices with explicit provenance limits. [Research evidence](docs/research/reproduction/nhl-2026-12-04/season_end_2021_secondary_totals.csv).
- [x] Recover both SBRO publisher workbooks and pin the original Excel cells for the 1,009 pre-2023 gap games. [Publisher row map](docs/research/reproduction/nhl-2026-12-04/sbro_publisher_gap.csv).
- [x] Locate Bovada rendered price boards in 30 Common Crawl indexes and screen 603 coupon observations against nominal event time. [Timing ledger](docs/research/reproduction/nhl-2026-12-04/cc_nhl_rendered_coupon_timing.csv).
- [x] Match archived rendered Bovada game coupons to league starts and audit side identifiers. [400-observation audit](docs/research/reproduction/nhl-2026-12-04/cc_nhl_schedule_audit.csv).
- [x] Verify all 63 archived companion requests and check the Bovada event index on all 54 rendered-board dates. [Same-day evidence](docs/research/reproduction/nhl-2026-12-04/cc_nhl_bovada_companion_index.json).
- [x] Reconcile the 78-date manual NHL Grand Salami research handoff to exact game IDs, final goals, V14 inputs and independently captured direct lines. [Date-level comparison](docs/research/reproduction/nhl-2026-12-04/gs_manual_handoff_audit.csv).
- [x] Reproduce all four historical Grand Salami handoff outputs from both original workbooks and the pinned V13/V14 inputs. [Source replay manifest](docs/research/reproduction/nhl-2026-12-04/gs_manual_source_replay.json).
- [x] Stratify 728 existing season-forward NHL Grand Salami evaluations by provenance of constituent totals, with season-level results and paired calendar-week intervals. [Scores](docs/research/reproduction/nhl-2026-12-04/gs_provenance_performance.csv).
- [x] Fingerprint private NHL HTML snapshots and audit capture/side metadata and selected companion evidence. [392-file inventory](docs/research/reproduction/nhl-2026-12-04/private_nhl_html_inventory.csv).
- [x] Compare the private Bovada pages with both historical workbooks at the individual market-field level, preserving ambiguous rows and source versions. [Comparison ledger](docs/research/reproduction/nhl-2026-12-04/private_nhl_workbook_comparison.csv).
- [x] Consolidate verified NHL historical coverage, model results and remaining research gates in the [Plan A package](docs/research/decisions/nhl-plan-a-research-package-v2.md).
- [x] Compare signed Day-0 and PuckCast home-win calibration on three matched December slates. [Research report](docs/research/decisions/2026-12-18-2133-nhl-day0-puckcast-home-calibration.md).
- [x] Score the three matched Day-0 puck-line and totals slates with explicit push outcomes. [Results](docs/research/decisions/2026-12-18-2236-nhl-day0-pl-ou.md).
- [x] Test the direction of the December Day-0 puck-line finding on a later archived board. [Second-week comparison](docs/research/decisions/2026-12-18-2331-nhl-day0-pl-second-week.md).
- [x] Compare V15 and Day-0 totals on 15 matched December games and decompose the log-loss difference. [Dated report](docs/research/decisions/2026-12-19-0036-nhl-v15-december-totals.md).
- [x] Evaluate Day-0 and V15 push forecasts across two archived weeks, separating integer and half-goal totals. [Paired audit](docs/research/decisions/2026-12-19-0137-nhl-push-calibration.md).
- [x] Evaluate full three-outcome totals forecasts across 43 matched December games. [Two-week comparison](docs/research/decisions/2026-12-19-nhl-two-week-totals.md).
- [x] Verify Week 8 home ML output identity and compare 43 games with Day-0. [Research report](docs/research/decisions/2026-12-19-nhl-week8-paired-ml.md).
- [x] Verify Week 8 PL and OU sides, push handling and paired outcome scores on 43 games. [Results](docs/research/decisions/2026-12-19-nhl-week8-pl-ou.md).
- [x] Verify pregame availability of three PuckCast ML forecasts against GitHub artifact creation and NHL starts. [Report](docs/research/decisions/2026-12-19-nhl-puckcast-dec01-ci.md).
- [x] Check native SQLite forecasts for the three December 1 PuckCast games and identify the private snapshot registry. [Source audit](docs/research/decisions/2026-12-19-nhl-dec01-sqlite-forecast-coverage.md).
- [x] Trace the SQLite registry citation and independently reconcile 25 November external-benchmark game outcomes. [Source report](docs/research/decisions/2026-12-19-nhl-migration-chat-november-baselines.md).
- [x] Recover both November four-model packages and independently reproduce the 25 paired external moneyline comparisons. [Report](docs/research/decisions/2026-12-19-nhl-november-external-paired-ml.md).
- [x] Reconstruct November 14 external totals from the archived goal means and evaluate the paired Day-0/V15 outcomes. [Report](docs/research/decisions/2026-12-19-nhl-nov14-derived-totals.md).
- [x] Verify publication chronology and 13 printed pregame probabilities on the November 17 NHL slate. [Evidence](docs/research/decisions/2026-12-19-nhl-nov17-forecast-clock.md).
- [x] Check public November PuckCast capture availability and target-season historical odds provenance. [Source eligibility](docs/research/decisions/2026-12-19-nhl-public-archive-eligibility.md).
- [x] Check the November 6.5-goal calibration hypothesis on later paired December forecasts. [Results](docs/research/decisions/2026-12-19-nhl-65-goal-followup.md).
- [x] Predeclare an eight-week 6.5-goal calibration study and record a separate pre-start totals snapshot. [Prospective protocol](docs/research/decisions/2026-12-19-nhl-prospective-totals-cohort.md).
- [x] Quantify complete historical NHL slates and first-start capture coverage across 678 league dates. [Date-level audit](docs/research/decisions/2026-12-19-nhl-v4-slate-coverage.md).
- [x] Find complete alternate Bovada boards captured before the first game on each league date. [Provenance audit](docs/research/decisions/2026-12-19-nhl-first-start-alternates.md).
- [x] Measure calendar-block and season-phase coverage of the three-season NHL quote cohort. [Coverage limits](docs/research/decisions/2026-12-19-nhl-weekly-quote-coverage.md).
- [x] Identify the recovered November comparator and quantify physical-game overlap with its archived training controls. [Release and overlap audit](docs/research/decisions/2026-12-19-nhl-november-rollout-training-overlap.md).
- [x] Verify membership and market coverage of the retrospective 2025 Day-0 research fold against the historical Bovada cohort. [Fold audit](docs/research/decisions/2026-12-19-nhl-day0-2025-fold-coverage.md).
- [x] Publish the consolidated three-season historical NHL market-side reconstruction with individual quote provenance. [Ledger](docs/research/reproduction/nhl-2026-12-04/wayback_v4_selected_sides.csv).
- [x] Reconcile all 1,218 selected historical NHL side records to the 33 retained bookmaker response bodies. [Offline parity audit](docs/research/decisions/2026-12-19-nhl-v4-raw-body-parity.md).
- [x] Verify raw NHL main-period/open flags and team orientation for the selected three-season quote ledger. [Evidence](docs/research/decisions/2026-12-19-nhl-raw-market-eligibility.md).
- [x] Verify all earlier NHL quote sides against retained responses, both team schedules and the pre-2023 gap evidence. [Audit](docs/research/decisions/2026-12-19-nhl-pre2023-raw-schedule-parity.md).
- [x] Reconcile the [Plan A package summary](docs/research/decisions/nhl-plan-a-research-package-v2.md) with verified quote coverage, training overlap and paired model results through ba5470f.
- [x] Attribute the December paired moneyline Brier difference to favorite agreement. [Analysis](docs/research/decisions/2026-12-19-nhl-ml-favorite-agreement.md).
- [x] Check date and week sensitivity of paired NHL moneyline Brier scores. [Results](docs/research/decisions/2026-12-19-nhl-ml-date-sensitivity.md).
- [x] Decompose integer-line totals log loss into push and conditional direction. [Run report](docs/research/decisions/2026-12-19-nhl-integer-total-log-loss.md).
- [x] Verify remote pre-start timestamp and grade NYI–VGK 6.0 against the official final. [Report](docs/research/decisions/2026-12-19-nhl-nyi-vgk-pregame-grade.md).
- [x] Compare Grand Salami integer split and Poisson using paired ordered totals scores across four seasons. [Run report](docs/research/decisions/2026-12-19-nhl-gs-ordered-totals.md).
- [x] Audit Grand Salami push calibration across four season-forward integer-line cohorts. [Run report](docs/research/decisions/2026-12-19-nhl-gs-integer-push.md).
- [x] Quantify the V14 push-mass log-loss cost on direct half-goal Grand Salami totals. [Run report](docs/research/decisions/2026-12-19-nhl-gs-direct-push-cost.md).
- [x] Compare frozen December puck-line forecasts with earlier-window cover rates by signed line. [Run report](docs/research/decisions/2026-12-19-nhl-pl-earlier-cover-baseline.md).
- [x] Test prior-season scoring-rate carryover on Grand Salami Poisson totals. [Run report](docs/research/decisions/2026-12-19-nhl-gs-prior-season-rate.md).
- [x] Check season-forward Grand Salami scoring-rate shifts within constituent source classes. [Run report](docs/research/decisions/2026-12-19-nhl-gs-rate-source-composition.md).
- [x] Test expanding current-season weekly rates against the Grand Salami Poisson benchmark. [Run report](docs/research/decisions/2026-12-19-nhl-gs-current-season-weekly-rate.md).
- [x] Attribute weekly Grand Salami scoring-rate errors to opening and later weeks. [Run report](docs/research/decisions/2026-12-19-nhl-gs-weekly-opening-loss.md).
- [x] Enroll all nine December 19 PuckCast moneyline forecasts before first start. [Run report](docs/research/decisions/2026-12-19-nhl-puckcast-nine-pregame.md).
- [x] Enroll paired MomentumNHL forecasts for the nine December 19 PuckCast games. [Run report](docs/research/decisions/2026-12-19-nhl-momentum-pregame-paired.md).
- [x] Freeze December 19 paired external total-goal projections before first puck drop. [Run report](docs/research/decisions/2026-12-19-nhl-external-goal-projections.md).
- [x] Verify final-only grading and missing projection handling for the prospective December 19 cohort. [Report](docs/research/decisions/2026-12-19-nhl-external-grading-check.md).
- [x] Enroll nine day-ahead PuckCast forecasts for the December 20 horizon comparison. [Report](docs/research/decisions/2026-12-19-nhl-dec20-preliminary-ml.md).
- [x] Grade the first final from the paired December 19 publisher cohort. [Report](docs/research/decisions/2026-12-19-nhl-external-first-final.md).
- [x] Grade the Florida final and reconcile the two completed paired publisher games. [Report](docs/research/decisions/2026-12-19-nhl-external-second-final.md).
- [x] Bound the paired nine-game publisher score differences conditional on the first two finals. [Report](docs/research/decisions/2026-12-19-nhl-external-unresolved-score-range.md).
- [x] Verify ML/PL probability nesting on 43 paired Day-0 and Week 8 games. [Report](docs/research/decisions/2026-12-19-nhl-ml-pl-nesting.md).
- [x] Grade the Edmonton final against frozen publisher forecasts. [Report](docs/research/decisions/2026-12-20-nhl-external-third-final.md).
- [x] Score the three-outcome winning margin implied by paired frozen ML and PL forecasts. [Report](docs/research/decisions/2026-12-20-nhl-three-margin-scores.md).
- [x] Verify common publisher totals samples across all partial completion orders by subset. [Report](docs/research/decisions/2026-12-20-nhl-external-paired-denominators.md).
- [x] Grade five new December 19 finals and verify the nine-game ML ranking under either remaining winner. [Report](docs/research/decisions/2026-12-20-nhl-external-eight-finals.md).
- [x] Compare pregame publisher moneylines to their projected goals under independent Poisson scoring. [Report](docs/research/decisions/2026-12-20-nhl-publisher-goals-ml-consistency.md).
- [x] Score the aggregate home-away SRS challenger at fixed spread thresholds across four seasons. [Run report](docs/research/decisions/2026-12-20-nhl-gs-aggregate-spread-srs.md).
- [x] Complete the prospective December 19 external ML and total-goal comparison. [Report](docs/research/decisions/2026-12-20-nhl-dec19-external-final.md).
- [x] Compare aggregate spread model probabilities at eight directly archived bookmaker handicaps. [Report](docs/research/decisions/2026-12-20-nhl-gs-direct-spread-probabilities.md).
- [x] Freeze the full December 20 game-day PuckCast and MomentumNHL forecasts before the first start. [Report](docs/research/decisions/2026-12-20-nhl-pregame-horizon-pair.md).
- [x] Enroll December 20 publisher goal projections and a prior-slate benchmark before first start. [Report](docs/research/decisions/2026-12-20-nhl-dec20-external-goal-enrollment.md).
- [x] Compare conditional aggregate moneyline probabilities on eight direct pregame boards. [Report](docs/research/decisions/2026-12-20-nhl-gs-direct-conditional-ml.md).
- [x] Match historical Bovada glossary and hockey rules to eight archived aggregate boards. [Report](docs/research/decisions/2026-12-20-nhl-gs-historical-settlement-sources.md).
- [x] Publish the first NHL regulation-completion audit for 84 aggregate slate members (56 verified, 28 pending). [Report](docs/research/decisions/2026-12-20-nhl-gs-member-completion.md).
- [x] Complete the official-time audit for all 84 members of the eight regular-season Grand Salami boards. [Report](docs/research/decisions/2026-12-20-nhl-gs-member-completion-final.md).
- [x] Measure within-slate cross-game errors in aggregate home-away margins across four seasons. [Report](docs/research/decisions/2026-12-20-nhl-gs-margin-residual-dependence.md).
- [x] Check season-forward coverage and width of aggregate margin prediction intervals. [Report](docs/research/decisions/2026-12-20-nhl-gs-margin-interval-coverage.md).
- [x] Grade the first December 20 game against both PuckCast horizons and the fixed external benchmarks. [Report](docs/research/decisions/2026-12-20-nhl-ott-chi-prospective-grade.md).
- [x] Verify 609 historical two-sided NHL market pairs for market-relative calibration inputs. [Report](docs/research/decisions/2026-12-20-nhl-historical-paired-price-readiness.md).
- [x] Confirm both native totals forecasts for all four remaining December 21 games against official pregame status. [Report](docs/research/decisions/2026-12-21-nhl-four-pregame-pairs.md).
- [x] Reconcile the recovered Washington–Toronto totals pair to official actual start. [Report](docs/research/decisions/2026-12-21-nhl-wsh-tor-start.md).
- [x] Measure December 21 moneyline probability agreement across both native models and both publishers. [Report](docs/research/decisions/2026-12-21-nhl-ml-pregame-agreement.md).
- [x] Quantify home-win calibration on two matched native and external moneyline slates. [Report](docs/research/decisions/2026-12-21-nhl-matched-home-ml-calibration.md).
- [x] Reconcile the first December 21 final and grade paired moneyline and puck-line forecasts. [Report](docs/research/decisions/2026-12-21-nhl-first-final-ml-pl.md).
- [x] Test single-game sensitivity of the December 20 paired puck-line comparison. [Report](docs/research/decisions/2026-12-21-nhl-dec20-puck-line-sensitivity.md).
- [x] Compare paired NHL puck-line Brier scores across the December 19 and 20 slates. [Report](docs/research/decisions/2026-12-21-nhl-two-date-puck-line.md).
- [x] Grade the two archived publisher goal projections against the first December 21 final and registered benchmark. [Report](docs/research/decisions/2026-12-21-nhl-first-final-publisher-goals.md).
- [x] Check nested moneyline and puck-line events for both native models across five December 21 games. [Report](docs/research/decisions/2026-12-21-nhl-native-margin-consistency.md).
- [x] Reconcile both December 21 eastern evening starts against the frozen NHL totals pairs. [Report](docs/research/decisions/2026-12-22-nhl-eastern-starts.md).
- [x] Quantify push eligibility in the 203 verified historical NHL total-price pairs. [Report](docs/research/decisions/2026-12-22-nhl-historical-totals-push-coverage.md).
- [x] Audit historical NHL price capture horizons relative to scheduled league starts. [Report](docs/research/decisions/2026-12-22-nhl-historical-price-horizons.md).
- [x] Measure capture-date concentration in the 203-game historical NHL quote sample. [Report](docs/research/decisions/2026-12-22-nhl-historical-capture-date-coverage.md).
- [x] Verify Utah–Vancouver puck drop against the frozen native totals pair using the official venue offset. [Report](docs/research/decisions/2026-12-22-nhl-utah-vancouver-start.md).
- [x] Verify Columbus–Philadelphia overtime settlement and grade paired ML and PL forecasts. [Report](docs/research/decisions/2026-12-22-nhl-columbus-philadelphia-final.md).
- [x] Confirm the fifth native pregame start and grade St. Louis–Florida. [Report](docs/research/decisions/2026-12-22-nhl-vegas-start-stl-final.md).
- [x] Grade publisher goal projections against three December 21 finals and the registered benchmark. [Report](docs/research/decisions/2026-12-22-nhl-three-final-publisher-goals.md).
- [x] Reconcile bookmaker and league scheduled starts against historical capture times for 203 NHL games. [Report](docs/research/decisions/2026-12-22-nhl-historical-dual-clock.md).
- [x] Verify the recovered challenger registry rows and their chronology against the historical v0.1 target. [Report](docs/research/decisions/2026-12-22-nhl-registry-candidate-chronology.md).
- [x] Pin the six original quote sides per game across 27 complete historical NHL dates. [Manifest and reproduction](docs/research/decisions/2026-12-22-nhl-complete-slate-manifest.md).
- [x] Identify missing game boards and exact UTC capture deadlines on all 18 partially recovered NHL dates. [Recovery targets](docs/research/decisions/2026-12-22-nhl-partial-slate-targets.md).
- [x] Check the October 21, 2022 recovery targets against the dated Bovada event-path index and full pregame coupon. [Evidence](docs/research/decisions/2026-12-22-nhl-oct21-targeted-recovery.md).
- [x] Recover the complete April 14, 2025 six-game Bovada slate, including two previously missing game boards. [Evidence and supplement](docs/research/decisions/2026-12-22-nhl-april14-complete-recovery.md).
- [x] Recover and verify full January 10 and November 14, 2024 Bovada NHL slates from the hockey-wide endpoint. [Report](docs/research/decisions/2026-12-22-nhl-hockey-wide-season-recovery.md).
- [x] Reconcile 16 archived hockey URL variants to exact verified capture identities and record unresolved query windows. [Report](docs/research/decisions/2026-12-22-nhl-hockey-prefix-audit.md).
- [x] Resolve the May–June 2024 Bovada hockey-path archive query gap and reconcile both eligible bodies. [Report](docs/research/decisions/2026-12-22-nhl-may-june-index-resolution.md).
- [x] Reconcile all verified historical NHL quote supplements by season and first-start eligibility in the authoritative research package. [December 22 checkpoint](docs/research/decisions/nhl-plan-a-research-package-v2.md#december-22-historical-market-recovery-checkpoint).
- [x] Reconcile the fourth December 21 official NHL settlement and grade the frozen Utah–Vancouver ML and PL forecasts. [Report](docs/research/decisions/2026-12-22-nhl-utah-vancouver-final.md).
- [x] Search known multisport pregame URLs across target seasons and preserve unverified archive leads. [Report](docs/research/decisions/2026-12-22-nhl-multisport-cross-season.md).
- [x] Recover two earlier Bovada editions for four October 2024 games and reconcile all five previously unresolved multisport requests. [Report](docs/research/decisions/2026-12-22-nhl-early-multisport-editions.md).
- [x] Inspect Drive revision availability and current model-tab headers for the older NHL database workbooks. [Evidence](docs/research/decisions/2026-12-22-nhl-drive-revision-leads.md).
- [x] Screen retrievable dated NHL workbook revisions for original registry markers and record rate-limited checks. [Audit](docs/research/decisions/2026-12-22-nhl-workbook-revision-markers.md).
- [x] Complete all 17 listed historical workbook CSV revision marker checks after retrying the six unavailable exports. [Results](docs/research/decisions/2026-12-22-nhl-workbook-revision-markers.md#six-outstanding-csv-marker-checks-completed).
- [x] Check the legacy v2 NHL and all-sports event paths across three seasons and reconcile the only pregame NHL coupon. [Report](docs/research/decisions/2026-12-22-nhl-legacy-v2-endpoint.md).
- [x] Reconcile early and later price editions, contract changes and bookmaker event IDs on four historical opening games. [Report](docs/research/decisions/2026-12-22-nhl-opening-price-contract-changes.md).
- [x] Replay the entire selected historical NHL quote cohort and its verified supplements against the original bookmaker responses. [Reproduction](docs/research/decisions/2026-12-22-nhl-combined-quote-raw-replay.md).
- [x] Check all recovered historical book event IDs against observed SQLite NHL score records and identify the embedded registry revision. [Report](docs/research/decisions/2026-12-22-nhl-sqlite-cohort-linkage.md).
- [x] Check dated NHL betsheet SQLite copies for distinct historical forecast snapshots and observation timestamps. [Inventory](docs/research/decisions/2026-12-22-nhl-betsheet-sqlite-linkage.md).
- [x] Compare the first four official December 21 finals on a matched ML/PL panel. [Interim research](docs/research/decisions/2026-12-22-nhl-four-final-paired-loss.md).
- [x] Materialize paired market references and push eligibility for all 696 recovered market editions. [Ledger and method](docs/research/decisions/2026-12-22-nhl-all-edition-market-references.md).
- [x] Freeze the 28-date prospective totals schedule and its unplayed denominator. [Schedule and provenance](docs/research/decisions/2026-12-22-nhl-prospective-window-schedule.md).
- [x] Reconcile all five December 21 official finals and score the full paired ML/PL slate. [Research report](docs/research/decisions/2026-12-22-nhl-full-slate-paired-loss.md).
- [x] Screen the existing timestamped coupon cache against 119 partial-slate targets and identify in-play-only matches. [Report](docs/research/decisions/2026-12-22-nhl-partial-slate-cache-hits.md).
- [x] Check seven-day pre-cutoff archive windows for every partial historical NHL slate. [Receipts and results](docs/research/decisions/2026-12-22-nhl-seven-day-partial-index.md).
- [x] Verify the project settings export and trace both NHL registry entries to their source conversation. [Provenance audit](docs/research/decisions/2026-12-22-nhl-settings-export-provenance.md).
- [x] Recover the November 17 and 18 comparison packages and replay all 11 official finals with a separate forecast timing gate. [Report](docs/research/decisions/2026-12-22-nhl-nov17-recovered-replay.md).
- [x] Match November 17 pregame probability displays to recovered ledger values and document publisher timing gaps. [Evidence](docs/research/decisions/2026-12-22-nhl-nov17-pregame-displays.md).
- [x] Identify the structural champion registry and match its historical replay population against the recovered 218-game quote cohort. [Audit](docs/research/decisions/2026-12-22-nhl-structural-registry-overlap.md).
- [x] Reconcile the 28 overlapping historical structural price tracks against all retained Bovada editions. [Price and contract parity](docs/research/decisions/2026-12-22-nhl-structural-price-parity.md).
- [x] Trace ten exact historical totals through the structural ledger to raw workbook cells and verify the missing time fields. [Source evidence](docs/research/decisions/2026-12-22-nhl-ten-total-source-rows.md).
- [x] Cross-check all pre-2023 missing moneylines against direct V3 observation and repair records. [Targets and findings](docs/research/decisions/2026-12-22-nhl-pre2023-ml-repair-overlap.md).
- [x] Check seven-day pregame Bovada API windows for each missing pre-2023 moneyline. [Query and body audit](docs/research/decisions/2026-12-22-nhl-ten-ml-window-recovery.md).
- [x] Verify archived public NHL pages for ten missing moneylines and distinguish the January Seattle listing from the February rescheduled game. [Report](docs/research/decisions/2026-12-22-nhl-public-page-postponement.md).
- [x] Verify the November 14 MomentumNHL and native benchmark against all 14 official finals. [Outcome replay](docs/research/decisions/2026-12-22-nhl-nov14-official-replay.md).
- [x] Match 16 November 14 pregame displays and trace the slate-level V15 forecast to the recovered game means. [Evidence](docs/research/decisions/2026-12-22-nhl-nov14-pregame-displays.md).
- [x] Reconcile the V14 illustrative direct lines and archive-backed Bovada direct-line cohort by date and push eligibility. [Findings](docs/research/decisions/2026-12-22-nhl-grand-salami-direct-cohorts.md).
- [x] Reproduce the November 14 aggregate margin forecast and spread displays from original V13 training rows. [Numerical replay](docs/research/decisions/2026-12-22-nhl-nov14-margin-replay.md).
- [x] Preserve the 11 early December 22 PuckCast ML forecasts before the first start. [Enrollment](docs/research/decisions/2026-12-22-nhl-dec22-early-puckcast.md).
- [x] Verify MomentumNHL final-page probability revisions against the five frozen December 21 pregame observations. [Edition audit](docs/research/decisions/2026-12-22-nhl-momentum-final-page-edition.md).
- [x] Audit Downloads and recursively screen NHL archive contents for original v0.1 composite and router references. [Report](docs/research/decisions/2026-12-22-nhl-downloads-registry-scan.md).
- [x] Freeze the prior-slate and seven-day goal forecasts for all 11 December 22 matchups. [Inputs and protocol](docs/research/decisions/2026-12-22-nhl-dec22-pregame-goal-baselines.md).
- [x] Verify ten V14 Grand Salami example outcomes against 75 distinct official finals. [Source reconciliation](docs/research/decisions/2026-12-22-nhl-v14-direct-official-finals.md).
- [x] Check the intact local members of the damaged November 7 multisport snapshot for original registry evidence. [Source audit](docs/research/decisions/2026-12-22-nhl-nov7-damaged-archive.md).
- [x] Verify same-capture constituent moneyline coverage and V13 training chronology on ten archived Grand Salami boards. [Input audit](docs/research/decisions/2026-12-22-nhl-gs-v13-market-inputs.md).
- [x] Replay reconstructed V13 at the four post-training archived Grand Salami spread lines. [Probability comparison](docs/research/decisions/2026-12-22-nhl-v13-archived-spread-replay.md).
- [x] Bound the effect of post-regulation scoring conventions on the four historical V13 spread boards. [Source replay](docs/research/decisions/2026-12-22-nhl-gs-post-regulation-scope.md).
- [x] Trace opening and closing publisher cells for all ten original missing-moneyline games. [Source reconciliation](docs/research/decisions/2026-12-22-nhl-ten-gap-publisher-ml.md).
- [x] Reconcile all twelve pre-2023 puck-line gaps to the archived publisher cells and flag invalid prices. [Source audit](docs/research/decisions/2026-12-22-nhl-gap-pl-publisher.md).
- [x] Classify the original sources for 1,005 missing Over prices and check six Workbook pointers through raw cells. [Source audit](docs/research/decisions/2026-12-22-nhl-gap-workbook-ou-cells.md).
- [x] Compare opening and closing publisher snapshots for all 990 archive-labeled missing Over prices. [Reproduction and counts](docs/research/decisions/2026-12-22-nhl-gap-publisher-open-close.md).
- [x] Consolidate pre-2023 source evidence and verify the original publisher worksheet header layout. [Research package](docs/research/decisions/nhl-plan-a-research-package-v2.md).
- [x] Identify display-complete historical NHL dates and cross-check the 119 partial-slate targets against archived HTML. [Recovery screen](docs/research/decisions/2026-12-22-nhl-rendered-slate-screen.md).
- [x] Probe archived event-service responses on all four display-complete dates with ten or more games. [Source receipts](docs/research/decisions/2026-12-22-nhl-large-rendered-cdx.md).
- [x] Screen event-service windows for the remaining 40 display-complete dates and distinguish failed queries from valid results. [Archive audit](docs/research/decisions/2026-12-22-nhl-rendered-40-cdx.md).
- [x] Resolve all sixteen failed rendered-date CDX windows using six verified residual intervals. [Coverage reconciliation](docs/research/decisions/2026-12-22-nhl-rendered-window-retry.md).
- [x] Determine raw quote and structural price-track overlap for all 162 games on display-complete dates. [Cohort cross-check](docs/research/decisions/2026-12-22-nhl-rendered-structural-overlap.md).
- [x] Verify the manifest and evidence-gate origin of the twelve-row structural challenger registry. [Lineage audit](docs/research/decisions/2026-12-22-nhl-registry-generator-lineage.md).
- [x] Pin the two original chat proposals to their turn timestamps, stated branch conditions and surfaced attachment. [Source record](docs/research/decisions/2026-12-22-nhl-original-chat-rule-evidence.md).
- [x] Publish one source disposition per original missing NHL field and reconcile before/after counts. [Field-level ledger and replay](docs/research/decisions/2026-12-22-nhl-original-field-disposition.md).
- [x] Verify alternate-host March 2023 bookmaker responses and separate NHL navigation from game prices. [Archive receipts](docs/research/decisions/2026-12-22-nhl-alternate-host-march25.md).
- [x] Verify alternate sports-event host index coverage and NHL navigation payloads across all three target seasons. [Three-season audit](docs/research/decisions/2026-12-22-nhl-services-event-coverage.md).
- [x] Replay all nineteen pregame-filtered bookmaker requests found by hockey path ID across the target seasons. [Archive audit](docs/research/decisions/2026-12-22-nhl-league-id-coupon-replay.md).
- [x] Resolve pre-2023 path-ID archive hits against the original gap ledger and document two schedule conflicts. [Source audit](docs/research/decisions/2026-12-22-nhl-pre2023-path-id-replay.md).
- [x] Inspect repository issue/PR descriptions and comments for recoverable original NHL registry attachments. [GitHub source audit](docs/research/decisions/2026-12-22-nhl-github-registry-discussions.md).
- [x] Assemble all 30 complete historical NHL slates into a verified two-sided three-market price ledger. [Prices and replay](docs/research/decisions/2026-12-22-nhl-30-complete-market-slates.md).
- [x] Re-fetch all 26 archive bodies backing the complete historical slate ledger with independent per-request receipts. [Full retrieval audit](docs/research/decisions/2026-12-22-nhl-complete-slate-retrieval-receipts.md).
- [x] Re-fetch the remaining twelve bookmaker responses and verify all 1,392 sides against freshly retrieved bodies. [All-edition replay](docs/research/decisions/2026-12-22-nhl-all-edition-fresh-replay.md).
- [x] Verify previous-game completion at capture time for both clubs on all 232 archived NHL game editions. [Timing audit](docs/research/decisions/2026-12-22-nhl-all-edition-team-history-clock.md).
- [x] Match archived structural forecast history dates to the 464 historical quote-side clocks. [Forecast eligibility findings](docs/research/decisions/2026-12-22-nhl-structural-history-at-quote.md).
- [x] Audit archived issuance evidence for the 220 NHL quote editions passing the history check. [Forecast timestamp coverage](docs/research/decisions/2026-12-22-nhl-forecast-issuance.md).
- [x] Compare dated historical forecast delivery candidates with the NHL quote cohort. [Workbook revision and delivery coverage](docs/research/decisions/2026-12-22-nhl-historical-delivery-overlap.md).
- [x] Verify structural history coverage across complete historical NHL market dates and finish the 17-revision issuance check. [Complete-slate audit](docs/research/decisions/2026-12-22-nhl-complete-slate-history-coverage.md).
- [x] Match structural outcome targets to exact archived sides and lines across the 25 history-eligible complete dates. [Contract coverage](docs/research/decisions/2026-12-22-nhl-structural-contract-coverage.md).
- [x] Trace archived price-specific NHL forecasts across 135 different-line contracts. [Two exact price leads and source rows](docs/research/decisions/2026-12-22-nhl-price-track-contract-recovery.md).
- [x] Inspect original Excel cells, workbook links and dated staging inputs for the two price-specific NHL totals leads. [Source findings](docs/research/decisions/2026-12-22-nhl-two-original-excel-totals.md).
- [x] Reconcile the overnight NHL coverage counts and workstream decisions into the [Plan A research package](docs/research/decisions/nhl-plan-a-research-package-v2.md#december-22-overnight-evidence-and-decisions-by-workstream).
- [x] Trace the original NHL model conversation attachment and named ZIP to actual bytes. [Source identity audit](docs/research/decisions/2026-12-22-nhl-original-thread-attachment.md).
- [x] Quantify Grand Salami totals agreement with direct prices by season and with each slate omitted. [Season sensitivity](docs/research/decisions/2026-12-22-nhl-gs-season-market-distance.md).
- [x] Compare historical team and postseason coverage by market against full league schedules. [Coverage ledger and replay](docs/research/decisions/2026-12-22-nhl-team-phase-coverage.md).
- [x] Trace every archived playoff total to its structural and price-specific forecast tracks, including partial slates. [All-edition audit](docs/research/decisions/2026-12-22-nhl-all-playoff-total-contracts.md).
- [x] Record the remaining original-release and forecast evidence needed for NHL frozen replay in the [research package](docs/research/decisions/nhl-plan-a-research-package-v2.md#december-22-follow-up-on-the-frozen-replay).
- [x] Check which December 21 ML and PL comparisons survive omitting each physical game. [Paired Brier sensitivity](docs/research/decisions/2026-12-22-nhl-five-game-influence.md).
- [x] Reconcile the December 22–26 prospective NHL totals schedule and record verified forecast enrollment before the December 26 slate. [Enrollment audit](docs/research/decisions/2026-12-26-nhl-prospective-enrollment.md).
- [x] Verify the mounted shared-exchange SQLite snapshot and check NHL run, quote and forecast coverage. [Snapshot audit](docs/research/decisions/2026-12-26-nhl-shared-exchange-coverage.md).
- [x] Reconcile live local NHL score and run tables with the shared snapshot. [Seven historical V11 registrations](docs/research/decisions/2026-12-26-nhl-local-run-registrations.md).
- [x] Publish the [current NHL Plan A progress view](docs/research/decisions/nhl-plan-a-current-progress.md) with the December 26 enrollment and release gates.
- [x] Recover native V11 run receipt timestamps and distinguish superseded editions. [Attempt-level chronology](docs/research/decisions/2026-12-26-nhl-v11-native-receipt-chronology.md).
- [x] Reconcile the December 22 morning delivery and verify the registry inventory referenced by the other NHL research PR. [Evidence](docs/research/decisions/2026-12-26-nhl-morning-delivery-evidence.md).
- [x] Verify archived V11 forecast bytes and measure changes between delivered-labeled and superseded editions. [Forecast identity audit](docs/research/decisions/2026-12-26-nhl-v11-output-identities.md).
- [x] Evaluate the verified V11 totals forecasts across five additional December dates with paired game scores and calendar-date sensitivity. [Retrospective results](docs/research/decisions/2026-12-26-nhl-v11-retrospective-totals.md).
- [x] Measure Day-0/V15 score sensitivity to forecast refreshes on identical December 16–17 contracts. [Paired edition results](docs/research/decisions/2026-12-26-nhl-v11-same-line-revisions.md).
- [x] Reconcile the two disjoint totals fixtures and assess weighting and temporal sensitivity across nine consecutive dates. [Nine-date replay](docs/research/decisions/2026-12-26-nhl-nine-date-totals.md).
- [x] Compare Week 8 and Day-0 across 105 matched game-market pairs on December 14–18. [Five-date scorer evaluation](docs/research/decisions/2026-12-26-nhl-week8-three-market-loss.md).
- [x] Hash-verify and search the expanded local NHL source catalog for the original segment identifiers. [Source coverage](docs/research/decisions/2026-12-26-nhl-live-catalog-registry-search.md).
- [x] Check push support and calibration on 35 archived native NHL totals. [Whole-line analysis](docs/research/decisions/2026-12-26-nhl-native-push-calibration.md).
- [x] Enroll all eleven December 26 PuckCast moneyline forecasts before puck drop. [Source receipts and ledger](docs/research/decisions/2026-12-26-nhl-puckcast-pregame-enrollment.md).
- [x] Reconcile four native and external ML forecasts on 22 games and check December 26 MomentumNHL enrollment. [Three-date comparison](docs/research/decisions/2026-12-26-nhl-three-date-external-ml.md).
- [x] Resolve the remaining two NHL SQLite source identities against the original archive and finish the bounded registry marker search. [Catalog reconciliation](docs/research/decisions/2026-12-26-nhl-complete-catalog-marker-scope.md).
- [x] Grade 11 frozen Dec 26 PuckCast ML forecasts and audit native enrollment. [Analysis](docs/research/decisions/2026-12-28-nhl-dec26-forecast-review.md).
- [x] Resume the prospective NHL watch through the January 17 slate and report the previous night after each run. [December 28 pregame check](docs/research/decisions/2026-12-28-nhl-prospective-watch.md).
- [x] Reconcile December 28 pregame scoring delivery with the live NHL run catalog. [Run evidence](docs/research/decisions/2026-12-28-nhl-prospective-watch.md).
- [x] Check December 28 NHL delivery references and refresh the seven pregame dispositions. [Checkpoint](docs/research/decisions/2026-12-28-nhl-prospective-watch.md).
- [x] Check native source registrations for the December 28 NHL watch. [Coverage and ledger](docs/research/decisions/2026-12-28-nhl-prospective-watch.md).
- [x] Freeze the complete December 28 PuckCast moneyline slate before play. [Run evidence](docs/research/decisions/2026-12-28-nhl-prospective-watch.md).
- [x] Pair seven MomentumNHL and PuckCast forecasts before December 28 play. [Analysis](docs/research/decisions/2026-12-28-nhl-prospective-watch.md).
- [x] Verify all seven NHL enrollment cutoffs ahead of the December 28 afternoon start. [Latest check](docs/research/decisions/2026-12-28-nhl-prospective-watch.md).
- [x] Check original NHL forecast delivery immediately ahead of the Vegas–Minnesota scheduled start. [Pregame evidence](docs/research/decisions/2026-12-28-nhl-prospective-watch.md).
- [x] Record the Vegas–Minnesota native totals cutoff and six remaining December 28 enrollment windows. [Cutoff analysis](docs/research/decisions/2026-12-28-nhl-prospective-watch.md).
- [x] Confirm six evening NHL enrollment windows and preserve the afternoon cutoff. [Coverage ledger](docs/research/decisions/2026-12-28-nhl-prospective-watch.md).
- [x] Recheck the six open NHL totals windows at the December 28 afternoon checkpoint. [Run analysis](docs/research/decisions/2026-12-28-nhl-prospective-watch.md).
- [x] Refresh NHL evening pregame source coverage at the 20:53 UTC checkpoint. [Run record](docs/research/decisions/2026-12-28-nhl-prospective-watch.md).
- [x] Check recently modified NHL native export and receipt filenames independent of date naming. [Run evidence](docs/research/decisions/2026-12-28-nhl-prospective-watch.md).
- [x] Verify December 28 evening NHL enrollment status at the 21:53 UTC check. [Evidence](docs/research/decisions/2026-12-28-nhl-prospective-watch.md).
- [x] Check the six remaining NHL forecast windows at 22:23 UTC. [December 28 evidence](docs/research/decisions/2026-12-28-nhl-prospective-watch.md).
- [x] Verify the six NHL evening forecast windows at the 22:53 UTC checkpoint. [Run evidence](docs/research/decisions/2026-12-28-nhl-prospective-watch.md).
- [x] Verify the five 6 p.m. NHL starts and late game at the 23:23 UTC checkpoint. [Run evidence](docs/research/decisions/2026-12-28-nhl-prospective-watch.md).
- [x] Record the final scheduled pregame check before five December 28 evening starts. [Run evidence](docs/research/decisions/2026-12-28-nhl-prospective-watch.md).
- [x] Record the five confirmed evening NHL cutoffs and the remaining Los Angeles–Vancouver enrollment window. [Run evidence](docs/research/decisions/2026-12-28-nhl-prospective-watch.md).
- [x] Recheck the late NHL enrollment window at 00:53 UTC and preserve the six earlier cutoffs. [Run evidence](docs/research/decisions/2026-12-28-nhl-prospective-watch.md).
- [x] Recheck Los Angeles–Vancouver before its December 28 evening start. [01:23 UTC run evidence](docs/research/decisions/2026-12-28-nhl-prospective-watch.md).
- [x] Recheck the late NHL forecast delivery ahead of the final scheduled pregame check. [December 28 run evidence](docs/research/decisions/2026-12-28-nhl-prospective-watch.md).
- [x] Record the final scheduled pregame check for Los Angeles–Vancouver. [December 28 run evidence](docs/research/decisions/2026-12-28-nhl-prospective-watch.md).
- [x] Close December 28 prospective NHL enrollment and verify the opening December 29 slate. [Run evidence](docs/research/decisions/2026-12-28-nhl-prospective-watch.md).
- [x] Freeze the 11 December 29 pregame PuckCast moneyline forecasts and refresh the native enrollment watch. [Run evidence](docs/research/decisions/2026-12-29-nhl-prospective-watch.md).
- [x] Check December 29 MomentumNHL availability and refresh native enrollment for all eleven games. [Run evidence](docs/research/decisions/2026-12-29-nhl-prospective-watch.md).
- [x] Reconcile 1,008 historical NHL side observations to full receipt identities across editions. [Audit](docs/research/decisions/2026-12-29-nhl-historical-quote-identity.md).
- [x] Verify same-edition ML/PL/OU capture timing for 50 games on 17 incomplete NHL dates. [Timing audit](docs/research/decisions/2026-12-29-nhl-partial-date-quote-timing.md).
- [x] Match structural forecast contracts to 50 partial-date NHL games and verify both team history clocks. [Audit](docs/research/decisions/2026-12-29-nhl-partial-date-forecast-contracts.md).
- [x] Audit all 56 partial-date structural line mismatches for price-specific NHL forecasts and original timing evidence. [Results](docs/research/decisions/2026-12-29-nhl-partial-date-price-tracks.md).
- [x] Complete structural contract and history-clock coverage for all 218 recovered NHL games. [Reconciliation](docs/research/decisions/2026-12-29-nhl-five-excluded-date-contracts.md).
- [x] Reconcile all 28 price-specific forecasts to selected historical NHL quotes and isolate four time-evidence leads. [Audit](docs/research/decisions/2026-12-29-nhl-all-price-track-reconciliation.md).
- [x] Verify original Excel cells and search for dated delivery evidence for the four historical NHL totals leads. [Audit](docs/research/decisions/2026-12-29-nhl-four-workbook-delivery-leads.md).
- [x] Recompute prior-season goal rates and verify strength input selection for four historical NHL totals candidates. [Audit](docs/research/decisions/2026-12-29-nhl-four-total-initialization.md).
- [x] Reconstruct the full league's 2024–25 early-season SRS inputs from prior-season results. [Independent replay](docs/research/decisions/2026-12-29-nhl-early-season-srs-replay.md).
- [x] Trace the October 6 challenger registry delivery and distinguish it from the October 7 composite proposal. [Chronology](docs/research/decisions/2026-12-29-nhl-october-registry-delivery.md).
- [x] Consolidate and raw-verify the selected six-side bookmaker boards for all 218 recovered NHL games. [Ledger](docs/research/decisions/2026-12-29-nhl-selected-game-boards.md).
- [x] Reconcile both discrepant secondary publisher finals with official club scores and ending periods. [Audit](docs/research/decisions/2026-12-29-nhl-pre2023-final-discrepancies.md).
- [x] Consolidate the current NHL evidence and replay gates in [research package v3](docs/research/decisions/nhl-plan-a-research-package-v3.md) with pinned ledger identities.

NHL historical market calibration, December 28 overnight: [two-sided market margin and integer-total audit](docs/research/decisions/nhl-plan-a-current-progress.md).

NHL training provenance: [Gambling project sources and historical cohort overlap](docs/research/decisions/2026-12-29-nhl-original-training-sources.md).
