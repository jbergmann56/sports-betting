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
- [ ] Retrieve/verify missing NHL controls, NCAABB V5 parameter freeze, NCAAFB Weeks8-10 posterior/inputs, NBA R3 challenger, and frozen NFL ZIP scorer members.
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
- [ ] Remaining adapters in order NHL → NCAAFB → NBA → NCAABB, each with golden parity.
- [ ] NFL live pipeline: current schedule/results source and capture-to-board converter.
- [ ] Still missing: NCAABB V5 freeze parameters, NBA R3, NHL ML V3/PL V1/V15, Grand Salami release evidence.

No model was refit, re-tiered or promoted; no wager authorization changed.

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

## NFL Combined Plan Phase 3 checkpoint (2026-12-06)

Phase 3 parser and all-record status population were exercised against the saved 14-game manual board. The parser change keeps unmatched schedule blocks as explicit blocked contract rows; five new regression tests cover that behavior. The workbook now records 84 parsed contracts, 168 Champion/Challenger blocked rows, schedule and source-hash gaps, and separate historical cash/research data. The parser values reconcile to all 84 contracts in the existing audit. Workbook CSV/XLSX read-back, error scan and ZIP integrity passed. The configured full test suite ran 301 tests: 268 passed, 33 optional/external-input tests skipped, and zero failed; frozen NFL adapter parity passed 8 tests with one fresh-model dependency skip; `gambling audit` passed and the Nov. 11 replay exited 0. A read-only quote-database check found the latest NFL quote at 2026-11-12 13:39:03 UTC, with zero Dec. 1-or-later capture batches and zero Dec. 6-or-later market quotes. The official schedule independently verifies 13 dated kickoffs; KC–LA has no Dec. 6–7 schedule match. The 14-game source still lacks an exact quote receipt and run cutoff, so no current-board model values were scored. Full-plan count is 31/48 complete, 1 partial, 8 blocked and 8 pending. See [the Phase 3 full-plan checkpoint](docs/handoff/NFL_COMBINED_PLAN_PHASE3_2026-12-06.md). The workbook and account rows remain local-only.
