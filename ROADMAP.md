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
- [x] NBA R4 (V27) frozen adapter with golden parity on Nov 12: 12/12 archived rows (tier, P, EV, Full Kelly, shadow portfolio Adjusted Kelly) unchanged; rerun identical within 1e-9; scorer quote JSON rebuilt byte-identically from the capture; R3 challenger BLOCKED (artifacts missing); 48-row sheet, 2 PRODUCTION_QUALIFIED spreads.
- [x] NCAABB V4 frozen adapter with golden parity on Nov 1: 35/35 archived rows (P, push, EV, Full Kelly, evidence-factor Adjusted Kelly) unchanged; full rerun identical and preparer block reason recovered; 76-row sheet, 9 PRODUCTION_QUALIFIED from recorded `stake_eligible` (7 tier Lean, 2 tier B) — eligibility mapping flagged for ChatGPT/user review.
- [x] All five sports have frozen-replay adapters and complete bet sheets (NFL, NHL, NCAAFB, NBA, NCAABB).
- [ ] NCAABB live use: daily preparer on new captures (SportsDataverse schedule refresh, ESPN mapping), master results builder for the 76 master-only columns, V5 shadow adapter, reconcile Nov 6–10 user-database batches.
- [ ] NBA live use: automated completed-results source (scorer rejects history >7 days stale; Nov 6–11 finals were manual), R3 artifacts or retirement decision, Oct 29 pipeline (research Q1); reconcile Nov 6–11 user-database NBA batches.
- [ ] NCAAFB live use: weekly pregame features, posterior/quadrature refresh decision, published SRS gate source, results ingestion; reconcile Nov 6–10 `model_scores` batches in the user database against this adapter.
- [ ] NHL live use: control-file refresh decision (frozen through 2025), V15/PL V1 inputs, ChatGPT evaluation of Day-0 edge.
- [ ] NFL live pipeline: current schedule/results source and capture-to-board converter.
- [ ] Still missing: NBA R3, NHL ML V3/PL V1/V15, Grand Salami release evidence.

No model was refit, re-tiered or promoted; no wager authorization changed.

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

## NCAABB Kelly-field coverage — 2026-12-13

- [x] Audit 94 paired Nov 8–10 ML games: V4 selected rows have Full/Adjusted Kelly 94/94 but explicitly legacy evidence-factor, not joint portfolio certified; V5 has Full Kelly 94/94 and Adjusted Kelly 0/94 with pending joint-portfolio status. See `docs/research/implementations/2026-12-13-ncaabb-kelly-coverage-boundary.md`.
- [ ] A14 methodology validation requires calibrated uncertainty, exposure/dependence, contemporaneous prices, bankroll policy and separately reconciled actual bets. Do not treat field presence as sizing approval.

## NCAABB T-Rank baseline gate — 2026-12-13

- [x] Inventory repository, pinned archive and connected Drive metadata for a point-in-time T-Rank forecast covering the Nov 8–10 94-game paired ML cohort. No eligible raw forecast was verified; the documented Nov 26 `run28/trank_baseline.csv` belongs to a later 58-game board. See `docs/research/implementations/2026-12-13-ncaabb-trank-baseline-availability.md`.
- [ ] A15: recover/hash a dated same-game pre-tip T-Rank snapshot, or use a separately named later cohort with paired frozen V4/V5 and quote evidence. Do not backfill the later forecast into Nov 8–10.

## NCAABB V4 moneyline segment density — 2026-12-13

- [x] Count original selected-side V4 core/full segments across the 94 paired Nov 8–10 ML games and compare descriptive Brier within four V4-defined core segments. There are 59 distinct full segments; 37 occur once, 12 appear on multiple dates, and only one has at least five games. See `docs/research/implementations/2026-12-13-ncaabb-ml-segment-density.md`.
- [ ] A10 segment stability and actual-cash profitability require more independent dates, certified timing, and separately reconciled wager/account links. No tier, Kelly or promotion inference from this three-date table.

## NCAABB selected-side and cash boundary — 2026-12-13

- [x] Reconcile V4 original selected-side attribution on 94 paired ML games: 20 Away / 74 Home, with 94/94 selected rows carrying V4 core/full segments. The 65 opposite Away rows on Nov 9–10 used for binary probability scoring match selected-side complements within 2.5e-16 but have null original tiers. V5 matched-side segment IDs cover 2/94. See `docs/research/implementations/2026-12-13-ncaabb-ml-segment-cash-boundary.md`.
- [ ] A10 actual-cash segment profitability remains blocked: embedded wager_links has 0 rows and the three pregame batches have no settlements. Obtain separately reconciled account evidence; do not infer cash from quote outcomes.

## NCAABB three-date paired ML sensitivity — 2026-12-12

- [x] Audit the embedded SQLite Nov 8 cohort read-only: 14/16 moneyline-eligible games with three away wins; V4 selected-side probability oriented to away, V5 Away row, and same-quote no-vig Brier 0.208126/0.201215/0.204588. V5 leads on Nov 8, reversing the Nov 9–10 direction; pooled three-date Brier 0.114996/0.115504/0.116283 is descriptive only. See `docs/research/implementations/2026-12-12-ncaabb-nov8-10-ml-three-date.md`.
- [x] Pin Nov 8 orientation and archive/SQLite hashes in the read-only runner with a third regression check.
- [ ] Obtain more independent dates and certified feature/quote cutoffs before any stability or promotion claim.

## NCAABB two-date paired ML comparison — 2026-12-12

- [x] Extend the same-game away-ML retrospective comparison to the November 9 pregame cohort: 29/34 eligible games, four away wins; V4/V5/no-vig Brier 0.077935/0.080626/0.080097. With November 10, 80 games across only two date blocks yield pooled descriptive Brier 0.098699/0.100505/0.100830. The V5 improvement hypothesis is unsupported on these cohorts, with no temporal promotion inference. See `docs/research/implementations/2026-12-12-ncaabb-nov9-10-ml-two-date.md`.
- [x] Add Nov 9 to the hash-pinned runner and regression fixture; both named date checks pass.
- [ ] Acquire further independent dates and verified feature/quote cutoffs before calibration or challenger stability claims.

## NCAABB paired ML reproduction gate — 2026-12-12

- [x] Add hash-pinned, read-only `scripts/research/ncaabb/nov10_ml_paired.py` and one focused regression test. The runner reproduces the fixed 51-game one-date V4/V5/no-vig probability table, enforces pregame quote/score order and rejects altered coverage. It does not create wagers or certify temporal calibration.

## NCAABB Plan A paired ML diagnostic — 2026-12-12

- [x] Retrospective, one-date paired away-ML scoring on 51/56 Nov 10 games with V4, V5, same-quote no-vig market and final score: Brier 0.110505 / 0.111809 / 0.112619; log loss 0.332949 / 0.340253 / 0.348511. V5 does not improve this fixed cohort; no date-cluster uncertainty or promotion inference is available. See `docs/research/implementations/2026-12-12-ncaabb-nov10-ml-paired-diagnostic.md`.
- [ ] A11/A12: lock per-game reproducible pair/grade artifact and extend to independent dates with verified cutoffs; keep spread/total push and segment/cash questions separate.

## NCAABB Plan A outcome-join coverage — 2026-12-12

- [x] Join all 56 November 10 pregame board ESPN IDs to final away/home scores in the later archived result export (56/56). Both result CSVs are serializations of the same `NCAABB_espn_nov10.json` observation at 2026-11-11 06:50:08.952166 UTC, not independent outcome sources. The pregame board contains zero populated outcomes and its canonical batch has zero settlements. See `docs/research/implementations/2026-12-12-ncaabb-nov10-result-join-audit.md`.
- [ ] A10/A11: define one capture-specific model/market/side pairing per physical game; verify quote and score chronology, push grading, then calculate retrospective calibration/segment diagnostics with one-date uncertainty. Account cash P&L remains separately gated.

## NCAABB Plan A week-boundary sensitivity — 2026-12-11

- [x] Controlled 56-row November 10 archive sensitivity: changing current rating fields left frozen V4 Spread/ML/Total feature tables unchanged at synthetic week 7 (0/56) and changed all 56 at synthetic week 8; spread core/full segments changed 55/56 at week 8. This verifies only the frozen branch response, not original week chronology or historical parity. See `docs/research/implementations/2026-12-11-ncaabb-week-boundary-sensitivity.md`.
- [ ] A9 certification: recover original WEEK source and independent, dated week-7/week-8 feature snapshots. A6–A8 source gates remain open; no release or authorization change.

## NCAABB Plan A early-slope sensitivity — 2026-12-11

- [x] On the named 56-game November 10 week-2 cohort, synthetic ±1000 slope perturbation left all three frozen V4 feature tables and tested spread structural fields exactly equal. The early branch masks `slope_gap`; this is conditional synthetic invariance, not original slope reconstruction or week-8 certification. See `docs/research/implementations/2026-12-11-ncaabb-early-slope-invariance.md`.
- [ ] A8/A9: recover the original WEEK source and dated later-season pregame snapshots; independently test slope construction and the week-8 transition. No authorization change.

## NCAABB Plan A SRS provenance — 2026-12-09

- [x] Audit all three November 10 embedded boards: 56/56 away and home pregame SRS values equal prior SRS per cohort; all 56 event IDs join across captures with zero differences in rating fields or games-before counts. Recorded rating as-of is 2026-10-31 and maximum result date is 2026-04-07. See `docs/research/implementations/2026-12-09-ncaabb-srs-provenance-audit.md`.
- [ ] A7: recover original ridge source/master and dated 2026-27 results; independently reconstruct current-season SRS at pregame cutoffs. The archive equality is descriptive, not algorithm parity or current-season certification. A6/A8/A9 remain limited.

## NCAABB Plan A research checkpoint — 2026-12-08

The A6 original season-week certification remains blocked by the absent original WEEK source. The frozen boundary script also requires two external CSVs absent from this checkout. The archived November 10 `season_week=2` is explicitly inferred; three captures repeat 56 event rows rather than adding independent games. A9 boundary code can be inspected but its archived fixture cannot be executed here. Next: recover and hash the original week source and dated feature inputs, then compare event-level cutoffs before generalizing replay parity. No model or authorization change.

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

- [x] Search the local ZIP inventory for November 15 model inputs; only a later ESPN schedule/result snapshot was found, so no substitute was promoted.
- [x] Correct the November 10 V4 replay preprocessing by restoring the required moneyline no-vig anchor: 168/168 selected-side keys matched, max probability difference 1.1e-16, and 0 tier differences. The initial incomplete attempt remains as an audit trail; see `docs/research/implementations/2026-12-04-ncaabb-v4-replay-correction.md`. No production authorization changed.
- [x] Replay the November 10 V5 shadow cohort: 326/326 saved selected-side probabilities, tiers, and structural segment IDs matched (max probability difference 1.1e-16); V5 remains research-only and Adjusted Kelly is pending. See `docs/research/implementations/2026-12-04-ncaabb-nov10-v5-replay.md`.
- [x] Extend corrected V4/V5 replay across all three November 10 cohorts: each cohort has 168/168 selected-side V4 matches and 326/326 V5 probability/tier/segment matches. Additional non-selected V4 rows remain outside the certification gate. See `docs/research/implementations/2026-12-04-ncaabb-nov10-all-cohorts-replay.md`.
