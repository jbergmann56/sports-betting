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

## NFL Plan B research registration (2026-11-29)

- [x] Record the user's 14 ordered workstreams and exact statuses in [Plan B](docs/research/nfl/PLAN_B.md).
- [x] Link existing NFL adapter, checkpoint and shared-modeldata branches and archived research through [SOURCE_INDEX.json](docs/research/nfl/SOURCE_INDEX.json), with import and verification gaps explicit.
- [x] Register a source-limited cohort inventory and research-only paired-forecast admission protocol with synthetic tests (draft PR; no real cohort admitted).
- [ ] Complete prospective Champion/Challenger paired-cohort evaluation and subsequent research workstreams using the existing shared store.
- [x] Pin the checkpoint 47 Kelly identity defects and test a research-only keyed input guard; optimizer correction and actual sizing remain pending.
- [ ] Register any newly validated research improvement as a distinct release before integration into Plan A.

This draft includes research-only admission and Kelly input-guard code with evidence inventories. No source-data migration, operational scorer change, completed prospective evaluation, model promotion, new allocation or actual cash-P&L refresh is marked complete.


## NFL Plan B priority 1 manifest preflight (2026-12-04)

- [x] Add a research-only manifest preflight and synthetic tests for the next
  immutable modeldata export.
- [ ] Obtain and reconcile the immutable export, independent source evidence,
  and outcome manifest; no real cohort is admitted yet.
- [ ] Compute chronological Champion/Challenger performance only after the
  admitted export passes the existing gate.
- [ ] Preserve the draft PR and keep all operational scoring, releases,
  probabilities, tiers, Kelly allocations and actual cash P&L unchanged.

    
## NFL Plan B priority 1 linkage and temporal guards (2026-12-04)

- [x] Add cross-manifest identity, explicit verification, and outcome-after-
  kickoff checks to the research-only export preflight.
- [ ] Obtain and reconcile the immutable export and independent source evidence.
- [ ] Admit no real cohort and compute no performance metric until the export
  passes the existing gate.


## NFL Plan B priority 7 source-boundary review (2026-12-04)

- [x] Inspect and pin the committed legacy joint-Kelly boundary without
  treating it as the recovered optimizer.
- [x] Record that the checkpoint audit archive and exact recovered source remain
  unavailable in the repository run.
- [ ] Recover the exact optimizer, reproduce both reported identity failures,
  and validate a new research-only correction before any release decision.


## NFL Plan B priority 10 nfelo boundary (2026-12-04)

- [x] Add a research-only nfelo input boundary and synthetic chronology/
  identity tests.
- [ ] Obtain and authenticate the nfelo export and paired internal forecasts.
- [ ] Compute no comparative performance until exact quote identities, release
  links, chronology, and outcomes are reconciled.


## NFL Plan B priority 2 calibration boundary (2026-12-04)

- [x] Add a research-only calibration-input boundary and synthetic
  chronology/leakage tests.
- [ ] Obtain and authenticate the immutable calibration export and source rows.
- [ ] Compute no calibration metric or probability change until the export is
  reconciled and independently replayable.


## NFL Plan B priority 3 integer-spread push boundary (2026-12-04)

- [x] Add a research-only exact-integer push boundary and synthetic
  chronology/evidence tests.
- [ ] Obtain and authenticate the integer-spread observation archive.
- [ ] Compute no push calibration or probability change until source evidence is
  independently replayable.


## NFL Plan B priority 4 integer-total push boundary (2026-12-04)

- [x] Add a research-only exact-integer total boundary and synthetic
  chronology/evidence tests.
- [ ] Obtain and authenticate the integer-total observation archive.
- [ ] Compute no push calibration or probability change until source evidence is
  independently replayable.


## NFL Plan B priority 5 moneyline tie boundary (2026-12-04)

- [x] Add a research-only moneyline tie boundary and synthetic
  chronology/evidence tests.
- [ ] Obtain and authenticate the moneyline tie observation archive.
- [ ] Compute no tie calibration or probability change until source evidence is
  independently replayable.


## NFL Plan B priority 6 joint target boundary (2026-12-04)

- [x] Add a research-only target-vector compatibility boundary and
  synthetic chronology/mass tests.
- [x] Recover the exact target-vector archive, verify its manifest and source
  ledger identity, and reconstruct all 196 independent-calibration vectors.
- [ ] Reconcile target definitions and compute no joint distribution until
  the source evidence is independently replayable.


## NFL Plan B priority 8 uncertainty boundary (2026-12-04)

- [x] Add a research-only probability-uncertainty input boundary and
  synthetic chronology/interval tests.
- [ ] Obtain and authenticate calibrated uncertainty estimates and their
  supporting archive.
- [ ] Compute no uncertainty calibration or Kelly adjustment until the
  evidence is independently replayable and joint probabilities/exposure are
  validated.


## NFL Plan B constrained target projection experiment (2026-12-04)

- [x] Implement a separate fixed-push, frozen-support projection candidate.
- [x] Run seven algorithm tests and evaluate all 974 archived games.
- [x] Record paired proper losses, 2,000-draw week-block intervals and target movement.
- [x] Evaluate the fixed projection on market-adjusted/control branches.
- [ ] Establish incremental predictive value and prospective validation before promotion.

The candidate remains research only; the original scorer and release registry
are unchanged. See docs/research/nfl/2026-12-04-target-projection-review.md.


## NFL Plan B projection branch comparison (2026-12-04)

- [x] Evaluate V1 on all three branches and verify exact comparator contracts.
- [x] Record 974 games, 2,922 successful branch/game solves and season results.
- [x] Add comparison tests; ten targeted tests pass locally.
- [x] Decompose proper-loss changes into push/no-push and decisive terms.
- [ ] Establish predictive improvement and prospective validity before promotion.

Projected market-adjusted predictions do not establish an advantage over
projected market-only. Operational models and account results are unchanged.


## NFL V1 loss decomposition (2026-12-04)

- [x] Decompose all three branches' losses with explicit probability-floor accounting.
- [x] Reproduce prior metrics and verify component identities on every row.
- [x] Run fifteen targeted tests and compute paired component uncertainty.
- [x] Audit integer-spread, integer-total and moneyline push/tie calibration on eligible rows.

The independent spread gain is predominantly refund prediction. Numerical
coherence alone does not establish incremental directional prediction or
profitability. No operational model or account data changes.


## NFL eligible push/tie audit (2026-12-04)

- [x] Separate integer/half-point/moneyline populations and verify counts.
- [x] Compare original/repaired probabilities and earlier-season-only frequency reference.
- [x] Record proper losses, fixed-bin reliability and paired block uncertainty.
- [x] Run 21 targeted tests locally and preserve all historical source bytes.
- [ ] Prioritize real prospective export/quote/feature receipt verification (B01/B13).

No fitted calibrator, new production release, operational sizing or account
P&L change is authorized by the descriptive audit.


## NFL prospective evidence inventory (2026-12-04)

- [x] Inspect four archived SQLite copies read-only with before/after hashes.
- [x] Check original role/quote overlap and embedded probability vectors.
- [x] Review newer Plan A code/docs at a pinned commit without modifying that branch.
- [x] Run three provenance-inventory tests; no archive pair admitted.
- [ ] Locate and reconcile the current shared-store export and original quote/feature receipts.

Archive-scoped findings do not establish absence of prospective records in
unqueried sources. No predictive performance or model promotion is claimed.


## NFL Plan B current-store acquisition checkpoint (2026-12-04)

- [x] Follow pagination for five immediate connected-folder inventories and
  record source-specific metadata and limitations.
- [x] Distinguish PR #9/#20 reconstructed validation proofs from the unqueried
  working PC store; document the exact input/access blocker.
- [x] Record comprehensive analysis/full-plan reporting as the standing setting
  for manual and overnight model research in docs/handoff/MODEL_ANALYSIS_REPORTING.md.
- [ ] Obtain the existing private working modeldata snapshot, checksum and
  original quote/feature receipts, then apply existing B01/B13 admission gates.

See docs/research/nfl/2026-12-04-shared-store-acquisition-review.md. No live DB
query/import, new performance estimate, release or operational change occurred.


## NFL B07 exact defect reproduction and keyed candidate (2026-12-04)

- [x] Recover/checksum CP47 ZIP, audit and exact optimizer; identify byte parity
  with the already recovered November 22 source.
- [x] Rerun seven original tests and independently reproduce reversed-exposure
  and duplicate-contract-ID defects on synthetic cases.
- [x] Implement a separate keyed research optimizer with eleven mathematical
  regression cases and same-sample aligned-objective comparison.
- [x] Extend existing scientific CI discovery to include keyed Kelly tests.
- [ ] Integrate explicit research scenario/exposure identities and validate
  physical scenario lineage, joint predictive probabilities and uncertainty.
- [ ] Complete independent validation before any adoption/release decision.

See docs/research/nfl/2026-12-04-kelly-defect-review.md. The frozen optimizer,
operational sizing and actual cash P&L remain unchanged. B01/B13 still require
the current private modeldata snapshot and original receipt/feature evidence.


## NFL physical scenarios and same-game dependence (2026-12-04)

- [x] Build physical-score keyed contract returns and explicit research exposure,
  including unselected contracts and deliberate cross-game assumptions.
- [x] Pass thirteen integration/joint-scoring tests and exact one-/two-game references.
- [x] Audit 974 games / 2,922 branch cases / 8,766 pair cases without refits or stakes.
- [x] Reproduce marginal probabilities and prior proper-score means; measure
  paired joint scores, impossible independent mass, season stability and tails.
- [ ] Attribute zero/near-zero joint probabilities to prior support versus V1
  projection before defining a separately validated tail-support candidate.
- [ ] Validate joint uncertainty, real exposure, cross-game dependence and
  prospective evidence before optimizer adoption or promotion.

See docs/research/nfl/2026-12-04-scenario-dependence-review.md. No original
forecast, release, tier, actual allocation, operational scoring or cash P&L change.
