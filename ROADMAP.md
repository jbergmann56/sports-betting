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
- [x] Reconcile the rebuilt NHL master against official 2020–21 through 2024–25 finals. See the [November 28 audit](docs/research/decisions/2026-11-28-nhl-history-and-segment-readiness.md).
- [ ] Execute [NHL Plan A](docs/research/decisions/2026-11-29-nhl-plan-a.md) independently of the daily betsheet. Recover the frozen v0.1 segment registry and qualify historical market cohorts before replay.
- [ ] Execute per-release historical parity and model checksum checks in Claude's development checkout; this ChatGPT audit inspected sources but did not execute five sport runners.
- [ ] Implement the certified shared scoring interface and first live adapter **without changing frozen model outputs**.
- [ ] Reconcile current-season chronology, exact quotes, original tiers, score statuses and all-rows bet-sheet exports.

- [x] NHL Plan A checkpoint (2026-11-29): independently reproduce regular-season Grand Salami market-sum proxy forecasts (2022–25); documented historical recency drift and no-promotion decision in `docs/research/decisions/2026-11-29-nhl-grand-salami-market-sum-proxy.md`. Actual GS quotes and frozen V13/V14 parity remain open; daily betsheet unblocked.

## NHL Plan A GS research checkpoint (2026-12-03)

- [x] Recover frozen V14 GS statistical package and reproduce all five regular-season daily-residual bucket statistics from 850 slates; archived bundle remains outside Git.
- [x] Test a separately versioned, coherent integer-lattice proxy against the sumline Poisson benchmark on the chronological 2022–25 slates, including legal half-point push behavior. No promotion supported.
- [ ] Recover executable exact V14 score calculation (archived half-line example reports impossible push mass), frozen v0.1 segment registry and matched contemporaneous GS bookmaker lines/prices; never rewrite original observations.
- [ ] Test market-specific aggregate home/away ML and goal-spread distributions using full game-level joins and verified quote coverage.
- [ ] Certify probability uncertainty and joint Adjusted Kelly with actual exposure and drawdown evidence. **None of these research tasks block the daily NHL betsheet application.**

- [x] Execute first aggregate GS home/away-goal proxy with game-level join, season-forward SRS margin calibration and 113-block paired bootstrap; four positive annual Brier improvements, but no direct GS bookmaker EV/ROI.
- [x] Complete chronology-aware GS research-tier audit: SRS aggregate home/away remains Lean for further quote acquisition only; integer-lattice and residual/recency proxies are Pass for promotion; quote-ineligible aggregate wagering segments remain BLOCKED/Unrated.
- [ ] Obtain historical aggregate GS home/away book odds and handicap lines at a contemporaneous cutoff; compare new structural candidate to frozen V13/V14 spread/moneyline authority and independently certify wagering tiers.
- [x] Audit the recovered November 10 NHL segment-performance workbook. Positive rows remain descriptive because exact segment definitions, score links, quote provenance, and distinct reconciled ticket identities are unresolved.
- [ ] Recover the immutable v0.1 segment registry and quote-linked rows before replay or any authority qualification.
- [x] Audit the later November 23 directional authority overlay. It supplies source cohorts and preserves Day-0, Week 8, and V15 boundaries, but it is not the frozen v0.1 registry.
- [x] Extend the NHL registry search to all local Git refs/object-retained commits and bounded prior research chats. No exact v0.1 registry keys, quote IDs, or executable segment export were recovered; the replay gate remains open.
- [x] Audit the synchronized SQLite authority boundary. It is provenance-complete for seven Nov 6–11, 2026 NHL cohorts, but contains no 2022–25 quote layer and cannot substitute for the historical v0.1 registry.
- [x] Recover and audit the later Unified V9/ML V3/PL V1/OU V2 Drive packages. ML direct observations cover 4,195 of 4,198 target 2022–25 physical games with package-level provenance; raw page snapshots, three ML rows, and verified PL/OU timing remain missing, so v0.1 replay and discovery stay gated. See `docs/research/decisions/2026-12-03-nhl-authority-overlay-audit.md`.
- [x] Add and test a deterministic external-package coverage runner. It records the three missing ML IDs and separates PL recorded-source-week coverage from timing-unverified OU prices without altering production data.
- [x] Extend the NHL package audit to a season-keyed ML/PL/OU slate map: 4,198 target games; PL/OU exports cover only 2024–25, PL has no price fields, and all 59 OU priced rows are timing-unverified; earlier PL/OU seasons remain `BLOCKED`.
- [x] Run the independent chronological ML segment-discovery gate on the later walk-forward ledger: 175 predeclared hypotheses, week-clustered Brier tests, Holm/BH correction, minimum raw p=0.015842 but minimum Holm=1.0/BH=0.997939, zero holdout selections and all research tiers `Pass`; no production promotion.
- [x] Audit later ML chronology and calibration by season, fixed probability bins, SRS input regime and deterministic week-block bootstrap: MarketAnchor leads 2023, MarketPlatt's 2024 edge and OffsetLinear's 2025 edge both have CIs crossing zero; no calibration or feature-regime promotion.
- [x] Audit later 2025 PL/OU calibration independently: PL Offset and OU Adaptive/Poisson challenger Brier differences are small with week-block CIs crossing zero; PL has no price fields and all 59 OU prices are timing-unverified, so all remain research `Pass`.
- [x] Audit the later ML V3 Champion-independent diagnostics: 132 retrospective nominations, three pre-2025 shadow candidates, and no production tier promotion; exact v0.1 physical-game/calendar-block rows remain unrecovered.
- [x] Audit later explicit ML V3 and OU V2 registry exports: MarketAnchor is the sole later ML probability authority, OU value rows remain Lean/Pass with unavailable 2024 validation, and no production promotion is present; these are not the missing v0.1 registry.
- [x] Audit ML V3 manifest provenance: 14 delivered analytical members are hash-pinned, but the declared raw/script hashes have no matching extracted file and no source `.py` member is present; offline scorer/source recovery remains incomplete.
- [x] Audit ML V3 population coverage: 6,545 unique rows overall and 4,195 direct-selected target-season rows, with 4,174 pregame-consistent and 21 opening-fallback snapshots, zero unknown timing in the target, and no inferred outcomes or wager IDs; three target games and raw pages remain missing.
- [x] Audit later ML discovery controls: chronology covers 2022–25, clustered intervals cover only 2024–25 (38/37 week clusters), and no explicit Holm/FDR/adjusted-p-value field is present; 132 nominations remain retrospective shadow-only, so the full declared discovery gate is not met.
- [x] Fetch and audit all remote NHL branches and the rolling authority archive. Only a reference-only `NHL_PROSPECTIVE_CHALLENGER_REGISTRY.xlsx` mention was found; no registry file or 2022–25 quote cohort was recovered.
- [x] Rerun the current frozen NHL operational role boundary read-only: 558 score rows, 494 quote-linked, 96 `UNSCORED`, and zero production-authorized rows; historical v0.1 replay remains separately gated.
- [x] Verify the frozen Day-0 authority hash and current release counts: ML/OU/PL Day-0 remain the 92-row-per-market champions; ML V3/PL V1/V15 remain challengers; no authority or probability change.
- [x] Close the pre-2023 results audit: all 2,937 games match official NHL API results with provenance; retain the unresolved 293 ML and 292 total quote gaps as `BLOCKED` rather than substitute prices.
- [x] Audit the Dec 3–4 external NHL provisional exports read-only: 72-row Dec 4 CSVs retain explicit champion/challenger roles, all quotes are unverified, stakes are zero, and Adjusted Kelly is blank; no production boundary change.
- [x] Inventory later ML/PL/OU sizing-governance fields without certification: ML has no Kelly/stake/exposure/dependence fields, PL recommended Kelly is zero-only, and OU Full Kelly is present without Adjusted Kelly, uncertainty, exposure or dependence; all remain research-only sizing blocked.
- [x] Recover and audit the separately versioned October 27 V15 prospective package: 10 official games, 140 model-only contracts, artifact/source hashes, zero authorized stake, no account P&L, and all exploratory paired intervals crossing zero; V15 remains research-only and the historical v0.1 registry gate remains open.
- [x] Audit external NHL baselines: saved PuckCast provides only unauthenticated ML research inputs (24 joined Dec 3 EV rows; no PL/OU), while MomentumNHL has zero verified probability rows; no external baseline promotion or production comparison is authorized.
- [x] Gate external-baseline outcome scoring on final official results: the Dec 3 NHL snapshot has 12 games but zero final states (`LIVE/PRE/FUT`), so PuckCast performance remains unscored pending a final provenance-complete result source.
- [x] Recheck external-baseline finality on 2026-12-04: the saved Dec 3 snapshot remains 12 games with zero final states, and the fresh official-score retry failed DNS resolution; outcome scoring and promotion remain blocked with the snapshot hash and retry error pinned.
- [x] Score the now-final Dec. 3 PuckCast research baseline without promotion: six exact ML forecasts join to official `OFF` results (accuracy 0.6667, Brier 0.236560, log loss 0.666592); the rendered-text source remains unauthenticated and MomentumNHL remains unverified.
- [x] Compare the six exact PuckCast forecasts with the frozen same-slate Day-0 ML export: Day-0 accuracy 0.8333/Brier 0.206701 versus PuckCast accuracy 0.6667/Brier 0.236560; this is descriptive research only, with no quote, EV, P&L, or production inference.
- [x] Reconcile the fuller Dec. 3 PuckCast capture: 12 forecasts and 12 exact final joins produce Day-0 accuracy 0.7500/Brier 0.238307 versus PuckCast accuracy 0.6667/Brier 0.246616; receipt and row-level source hashes are recorded separately, with the hash variant kept research-only.
- [x] Add a reusable external-baseline provenance hash gate: capture/receipt/row-source variants are detected deterministically and remain research-only rather than being silently reconciled.
- [x] Audit persisted NHL SQLite quote provenance: 354 current pregame rows (118 ML/118 PL/118 OU) have quote/event/cohort IDs, timestamps and source hashes, but no source URL, explicit bookmaker, full raw response or market-side quote-ID schema fields; dates are Nov. 6–11, 2026, so the historical target cohort remains blocked.
- [x] Recheck daily export safety after research-only updates: Dec. 3 has 222 rows and Dec. 4 provisional has 72 rows, both with zero authorized stake and zero Adjusted Kelly; quote statuses remain unverified and production authority is unchanged.
- [x] Normalize read-only SQLite audit URIs for Windows and rerun the NHL-focused suite: 88/88 tests pass locally; frozen audit integrity and replay counts remain unchanged.
- [x] Recheck frozen-v0.1 registry recovery across both the repository and external Gambling workspace (Dec. 5): zero exact payload files and nine reference-only mentions; required segment keys and quote-linked provenance remain blocked, with no authority change.
- [x] Publish the authoritative NHL Plan A package index in `docs/research/decisions/2026-12-04-nhl-plan-a-authoritative-package.md`, mapping each research gate to evidence, status, tier and exact next evidence requirement; no production authority changed.
- [x] Run the overnight continuation checkpoint: exact registry filename recovery returned zero payload files, connected Drive returned no exact registry match, and read-only `audit`/Nov 11 replay remained green with the frozen SQLite hash unchanged; registry and historical quote gates remain explicitly blocked.
- [x] Add the deterministic `registry_recovery_audit.py` and offline tests so exact frozen-v0.1 payload recovery, reference-only mentions, hashes and missing evidence are reproducible without synthesizing a registry.
- [x] Verify the recovery-audit update: 109 repository tests passed and GitHub Actions run 328 succeeded; no production authority or daily-betsheet behavior changed.
- [x] Audit a connected 2023-03-11 Bovada NHL HTML snapshot: four event IDs, 24 rendered prices, and Spread/Win/Total sections are reproducible, but missing retrieval time and market-side quote IDs keep it research-only and out of the provenance-complete cohort.
- [x] Verify the historical HTML snapshot audit: 111 repository tests passed and GitHub Actions run 331 succeeded; no production authority or daily-betsheet behavior changed.
- [x] Inventory historical Bovada HTML titles in Drive: 91 results/46 unique 2022-23 snapshot dates (2022-10-10 through 2023-04-08), with no focused 2023-24 or 2024-25 Bovada HTML matches; partial evidence remains provenance-blocked.
- [x] Verify the historical snapshot inventory update: 111 repository tests passed and GitHub Actions run 333 succeeded.
- [x] Compare duplicate historical HTML copies: 2023-03-11 and 2023-04-08 pairs are byte-identical with differing Drive-created metadata, so identical copies collapse to one snapshot and cannot inflate sample size.
- [x] Re-run exact connected-Drive registry metadata queries (`NHL_PROSPECTIVE_CHALLENGER_REGISTRY.xlsx/.csv`, `NHL_SEGMENT_REGISTRY.xlsx`, and `NHL` + `registry` names): all returned zero non-trashed files; no later registry or text-search false positive was substituted.
- [x] Inspect the archived Day-0 three-market parameter artifact (SHA-256 `32461fb1adf0e3dfa8ede4e2109522f6b00465bd7f2c94b8bc2a181c28e42437`): 22 keys, training through 2025, all resolved counts bounded by quotes, and conditional projection explicitly research-unvalidated; it does not substitute for v0.1 registry recovery.
- [x] Audit V15 historical coverage separation: observed/proxy rows are 1,262/50 (2022), 301/1,011 (2023), 13/1,299 (2024), and 59/1,253 (2025); retrospective proxy rows remain zero quote-eligible under the committed audit.
- [x] Separate cash and paper P&L evidence: the external receipt reconciles 233 cash-ledger rows, $7,626.90 stake and -$61.05 P&L, but 90 rows use proxy/unverified model evidence and only 58 have settlement transaction IDs; model attribution remains blocked.
- [x] Recheck missing ML IDs `2022020485`, `2023020691`, and `2023021164`: official result/target-slate rows exist but remain explicitly blocked for missing paired pregame bookmaker quotes; exact Drive/GitHub searches returned zero matches.
- [x] Search connected Drive by the missing-game dates (`2022-12-17`, `2024-01-18`, `2024-03-29`) and NHL/Bovada title variants: zero dated historical snapshot files returned; no quote substitution authorized.
- [x] Audit current Grand Salami presentation boundary: 12-game user-pasted, timestamp-unknown GS spec; six research-only reconstructed rows; zero authorized stake/Adjusted Kelly; original CDF remains not certified and V13/V14 quote gate stays open.
- [x] Record public historical-odds acquisition leads (The Odds API and PuckAPI) without ingesting unverified data; credentials, raw responses, retrieval timestamps, bookmaker event IDs, and market-side quote IDs remain missing, so the quote gate stays blocked.
- [x] Refine the PuckAPI lead from its official `get_odds` documentation: season/game opening/closing snapshots expose game IDs, bookmaker-filtered ML/PL/OU prices/points and `capturedAt`; credit-billed access, missing credentials/raw responses, variable book/market coverage and unproven Bovada identity keep it a non-ingested, non-substitutive research lead.
- [x] Verify the official The Odds API V4 historical schema as a future lead: paid snapshots from 2020-06-06, 10-minute/5-minute cadence boundary, event IDs, bookmaker/market keys, snapshot timestamps, `last_update`, price and point fields. No credentials or raw responses are available, and no provider/bookmaker substitution was authorized.
- [x] Verify the official PuckAPI `get_odds` lead: season/game opening/closing snapshots expose game IDs, bookmaker filters, ML/PL/OU prices/points and `capturedAt`; credit-billed access, variable coverage, missing credentials/raw responses and unproven Bovada identity keep it non-ingested and non-substitutive. Commit `ef6a79a` is pushed; GitHub Actions run 361 succeeded.
- [x] Audit PuckAPI's official timing/rights documentation: opening is not necessarily first-posted, closing is recorded once the game starts, the provider publishes no per-dataset source list, and record revisions/revision IDs are not retained. Added `puckapi_provenance_audit.json` and three offline tests; strict pregame quote eligibility remains blocked and no rows were ingested.
- [x] Inspect the pinned public sportsbookreview.com archive scraper lead (NHL coverage through 2023): normalized opening/closing market fields are advertised, but its schema/source omits retrieval timestamps, bookmaker event IDs, and market-side quote IDs; no rows were ingested and the quote gate remains blocked.
- [x] Re-run the frozen registry boundary and hash-pinned ML/PL/OU research gates: 175 ML hypotheses selected none (all `Pass`), ML calibration used 500 block-bootstrap replicates, PL/OU quote eligibility remained zero, and production promotion remained false.
- [x] Extend the Drive HTML inventory with the 2023-05-10 three-copy snapshot: five event IDs and 32 rendered Spread/Win/Total prices are reproducible, but missing retrieval time and market-side quote IDs keep the deduplicated snapshot `RESEARCH_ONLY_BLOCKED`; GitHub Actions run 351 passed.
- [x] Audit six connected-Drive NHL XLSX leads: readable exports contain derived ML/PL/OU, model-estimate, score and ledger fields but no source URL, bookmaker, retrieval timestamp, event ID or market-side quote ID. Native inspection also resolved `NHL_DB_Gamble2.xlsx` as an NFL workbook (SHA-256 `9cc985b3a93c20be6ac20f8f8ae3fd680b1ce2e7fb356729262db923d0631ed8`), not an NHL evidence source. All remain `RESEARCH_ONLY_DERIVED_WORKBOOK_BLOCKED`; zero rows were ingested and frozen authority was unchanged.
- [x] Broaden the connected-Drive inventory beyond Bovada HTML: Hockey-Reference result snapshots exist for representative 2022-23, 2023-24 and 2024-25 dates but expose no bookmaker/quote provenance, while `NHL_DB_Gamble81.xlsx` and its Tableau logs remain derived/no-quote evidence (native SHA-256 `A75388D022A58623AEC6BDE686785038B77C157CDD393A789C2CC6A12AF06F11`). No rows were ingested and the historical ML/PL/OU gates remain unchanged.
- [x] Run targeted Drive keyword searches for `NHL quote`, `NHL market`, `NHL odds`, and `NHL registry`; results were limited to known rendered/derived artifacts and false positives, with no raw JSON/CSV quote capture or registry payload discovered.
- [x] Inspect the native `NHL_DB_Gamble_Excel.xlsx` workbook for hidden provenance sheets: eight visible sheets, no hidden tabs, and zero source/book/event/quote/retrieval headers (SHA-256 `45bc1d96c10951493c0f2c221720e2009a1f801dd62720d18882c69313760526`). It remains derived and quote-ineligible.
- [x] Inspect native `NHL_DB_Gamble_Excel2.xlsx` and `NHL_DB_Gamble.xlsx` variants: nine and eight visible sheets respectively, no hidden tabs, and no provenance headers in any sheet (SHA-256 `ec08985f77faf4e1354c96bc58d87071b0a8f4f961fcc6cc40eb118978a919c2` and `abdb68642365c95a67066fc307a4d0b443bae8b560993917617df416fafff484`). All remain derived/quote-ineligible.
- [x] Add the hash-pinned `drive_workbook_provenance_audit.json` companion and regression test; it enforces zero ingested/quote-eligible rows and keeps the NFL workbook classified separately.
- [x] Consolidate the historical ML/PL/OU cohort gate in `historical_quote_cohort_gate.json`: ML direct package provenance is 4,195/4,198 but quote eligibility is zero; PL has 1,398 outcome-only rows with no prices; OU has 59 prices, all timing-unverified; frozen v0.1 replay and promotion gates remain false. Added three offline regression tests.
- [x] Audit the newly surfaced `NHL_DB_CLEAN_REBUILT_2025.xlsx` read-only: 6,551 rows, including 1,395 ML/1,396 total rows in season-end 2022 and 301 ML/total rows in season-end 2023, but archive book unspecified and no retrieval/event/quote IDs. Added a hash-pinned provenance audit and three tests; zero rows ingested.
- [x] Verify the rebuilt workbook's separate `Source_Records` tab: 2,654 rows with no provenance headers (URL, bookmaker, retrieval time, event ID, or quote ID). The derived-workbook gate remains blocked.
- [x] Crosswalk the rebuilt workbook to the 4,198-game target slate: 301 market-like rows overlap 2022-23, none overlap 2023-24, and 59 overlap 2024-25 (360 total); all remain `RESEARCH_ONLY_NO_PROVENANCE`.
- [x] Rerun and hash-pin the current frozen operational boundary before any historical discovery: SQLite SHA `55e8774b...`, 558 score rows, 494 quote-linked, 441 `PASS`, 21 research-positive, 96 `UNSCORED`, zero production-authorized; historical v0.1 registry remains unavailable and production authority is unchanged.
- [x] Scan nine known NHL-related remote branch trees at pinned heads for registry/quote evidence: trees complete; only the known Day-0 fixture and Grand Salami code/docs were found, with no exact frozen v0.1 registry or provenance-complete historical ML/PL/OU cohort; production authority unchanged.
- [x] Recover the Gambling project's October 6 prospective registry and protocol, original pre-2023 gap audit and direct ML reconstruction ZIP. Verify 12 matching registry rows, post-2025 activation, 1,009 gap-game results and 12 ZIP member hashes. The historical v0.1 replay and contemporaneous historical quote gates remain open. Full local suite passed 152 tests.
- [x] Verify the live SQLite capture links and four NHL betsheet/model archives. All 174 linked Nov. 11–12, 2026 quote rows trace to hash-matched Bovada response files. The recovered 156-row segment registry belongs to the 2025 evaluation stage. The examined databases and archives provide no independently timestamped 2022–25 quote cohort.
- [x] Recover `NHL_ANALYSIS_AND_AUDIT_BUNDLE.zip` and `NHL_MODEL_VALIDATION_AND_REPRODUCTION.zip` from the October 2026 NHL cleanup chat; verify both archive CRCs and their 35-member manifests. The SBR-named odds JSON has 2,809 game-level rows through season-start 2021, but lacks quote timestamps, book/source/event/quote IDs, raw response bodies, and market-side row structure. The companion is a pooled 2025 research model (fit 2021–23, calibrated 2024, holdout 2025), with no segment registry/router member. Neither package contains the historical frozen v0.1 registry or a qualifying 2022–25 market-side quote cohort. A reproducible audit and four offline tests keep these gates distinct; source archives remain outside Git and no model authority changed.
- [x] Verify the added NHL archive provenance audit: four targeted tests and 156 repository tests passed; `python -m gambling audit` returned integrity OK with zero foreign-key errors. No production scoring, quote ingestion, tier, sizing, authorization, P&L or daily betsheet behavior changed.
- [x] Cross-check the pre-2023 market-gap export's outcomes against the archived NHL schedule by exact game ID and exact home/away teams: all 1,009 gap rows have final scores (952 season-end 2021; 57 season-end 2022). Added a read-only reproduction script and four tests. This confirms result coverage only; SBR odds remain quote-ineligible due to missing book, quote-time, event/market/side identifiers, raw response, and paired total-side price evidence. No price or production behavior changed.
- [x] Expand the frozen v0.1 recovery audit across direct files, supported archives and workbook sheet names in the repository and Gambling roots: 143 archive containers (139 readable)/4,456 members, zero historical payloads, and only later NHL registry leads. Record archive-size and malformed-archive limits; historical ML/PL/OU quote eligibility remains zero and no model/betsheet authority changed.


## December 6 — Adjusted Kelly method recovery (partial)

- [x] Hash-pin the V13 method specification and the later V15 reference optimizer; record the log-growth objective, joint scenario return convention, minimum draw count, and slate budget in [the recovery decision](docs/research/decisions/2026-12-06-nhl-adjusted-kelly-method-recovery.md).
- [ ] Recover the original approval and solver evidence, calibrated joint posterior draw generator, probability uncertainty, and within-/across-game dependence assumptions. The V15 acceptance record still marks posterior Kelly calibration and production stake authorization false. No sizing or production authority changed.

- [x] Record December 6 independent historical feature/base-fold parity and exploratory SRS blend/recency evidence in docs/research/decisions/2026-12-06-nhl-feature-parity-and-weighting.md. All annual blend intervals cross zero; no promotion, quote substitution or production change. External runner integration/tests and independent validation remain open.

- [x] Integrate the optional hash-pinned later-NHL base-fold replay command and two evidence-guard tests. Verified five-fold numerical parity; 165 local repository tests passed, frozen audit integrity OK with zero foreign-key errors, and whitespace checks passed. Optional numerical dependencies remain external; no production changes.
- [x] Estimate within-slate Grand Salami residual dependence on the hash-pinned V13 authority data (6,116 regular-season games, 435 playoffs excluded). All annual and pooled date-block intervals cross zero; this is descriptive outcome evidence only, with no quote, pricing, or model change. Add the reproducer and focused regression tests; the historical V14 scorer, v0.1 registry, and contemporaneous price gates remain open. See docs/research/decisions/2026-12-07-nhl-grand-salami-slate-dependence.md.

- [x] Adopt the user-requested detailed per-run reporting setting for all sports/model work in docs/engineering-policy.md; update both assistant entry points and existing NBA/NHL schedules. Preserve existing execution states; NHL remains paused.
