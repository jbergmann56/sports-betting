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

## NCAAFB Plan B — standalone statistical research (2026-11-29)

- [x] Record the user-supplied [B1–B7 research plan](docs/research/ncaafb/PLAN_B.md) and preserve its Pending/Partial baseline statuses.
- [x] B1 priority 1: inventory conference championship candidates and neutral-site labels in the supplied 2023 snapshot; [documented audit](docs/research/ncaafb/CHAMPIONSHIP_COVERAGE_20261129.md). The [authoritative archive coverage check](docs/research/ncaafb/AUTHORITATIVE_ARCHIVE_COVERAGE_20261203.md) confirms no 2023 NCAAFB event/quote records, so evaluation cohort remains blocked.
- [x] Reproduce the Nov. 17 Week 12 Champion/Challenger snapshot and score its two qualified spread outcomes; [paired check](docs/research/ncaafb/WEEK12_PAIRED_SPREAD_CHECK_20261203.md). The result remains descriptive and has no Shadow V3 cohort.
- [x] Compare the same seven Week 12 SRS-gated underdog ML probabilities to the no-vig anchor; [documented score check](docs/research/ncaafb/WEEK12_ML_UPLIFT_CHECK_20261203.md). One-week selected sample only; no uplift change authorized.
- [ ] Evaluate whether championship, bowl and CFP populations need separate models, adjustments or shared parameters. Source audits now cover conference championships, bowls and CFPs; all remain blocked for timestamped probability comparison.
- [x] Audit neutral-site field coverage and classify known official cohorts; [documented audit](docs/research/ncaafb/NEUTRAL_SITE_SOURCE_AUDIT_20261204.md). The archive has no broad venue/neutral field, so no adjustment was estimated.
- [x] Audit early-season versus established-season feature coverage; [documented audit](docs/research/ncaafb/EARLY_SEASON_ESTABLISHED_SOURCE_AUDIT_20261204.md). Weeks 1–4 have 0/841 complete slope pairs versus 1,103/2,245 in weeks 5–12, so no early-season recalibration was estimated.
- [x] Audit FBS versus FCS field coverage; [documented audit](docs/research/ncaafb/FBS_FCS_SOURCE_AUDIT_20261204.md). The archive has 238 raw team labels but no division or stable team-ID mapping, so no division-specific calibration was estimated.
- [ ] Complete B2–B6 comparisons and calibration/portfolio studies, with evidence and uncertainty recorded per experiment.
- [ ] B7: independent validation, frozen-Champion comparison, prospective evaluation, documented promotion criteria and explicit approval before operational authority changes.

This research workstream is non-blocking for the daily betsheet. No model, registry, original tier, forecast, sizing method or actual cash P&L is changed by recording it. Shared modeldata and separate accounts boundaries remain in force.


## NCAAFB comprehensive probability and eligibility research (2026-12-03)

- [x] Add the eight-priority model-coverage workstream to [NCAAFB Plan B](docs/research/ncaafb/PLAN_B.md).
- [x] Audit archived Week 12 probability coverage, strategy gates, frozen model identities and score-source provenance; [documented findings](docs/research/ncaafb/PROBABILITY_ELIGIBILITY_AUDIT_20261203.md).
- [x] Define the research-only probability output contract separated from wager eligibility; [contract](docs/research/ncaafb/PROBABILITY_OUTPUT_CONTRACT.md). Implementation and historical backfill remain open, with frozen releases unchanged.
- [ ] Recover authoritative source/artifact mapping for Challenger 1, Challenger 2 and Shadow V3.
- [ ] Evaluate spread challengers on the same supported and full-population chronological out-of-sample cohorts. The Nov. 26–30 exploratory Continuous V1 extension (1/67 games within its frozen gate; 61 decisive out-of-gate equation values scored worse than a 50% baseline) supports retaining the gate until a properly trained and prospectively timestamped broader model is evaluated.
- [ ] Recover or develop broad ML and totals probability models; retain current selective strategies as eligibility policies. The Nov. 26–30 replay has one shared ML probability (Akron +255) and one totals row with a 54/99 decisive-only value but no push probability.
- [ ] Compare all available model families on identical events, exact quotes and settlement conventions with uncertainty. Current shared spread coverage is one game/side across Champion V2, Continuous V1 and Shadow V3, and all three estimates lost that side.

The Week 12 archive found saved probabilities for 2/66 spreads, 7/66 moneylines and 2/66 totals. A separate Nov. 26–30 replay found Shadow V3 probabilities for 63/67 spreads, with four unscored for missing features. A Challenger 1 equation extension scored 0.2804 Brier/0.7550 log loss on 61 decisive out-of-gate values (one push excluded) versus a 0.50 baseline's 0.2500/0.6931; the diagnostic argues against dropping the gate, but it is not validation. Both analyses have quote-time limitations and missing source artifacts. They are not promotion evidence. No model, production score, release, betsheet or eligibility authority changed.

B1 follow-up: inspected sampled Drive `NCAAFB_DB_Gamble` and newer `NCAAFB_DB_Excel` game tables. They contain 2018, 2020–2022, 2024, and (in the newer workbook) 2025 rows, but no 2023 rows; their historical lines also lack verified quote timestamps. Findings and a season-coverage chart are in [the conference-championship audit](docs/research/ncaafb/CHAMPIONSHIP_COVERAGE_20261129.md). No rows were imported.

## NCAAFB Shadow V3 recovery checkpoint (2026-12-04)

- [x] Recover the four original manifest-referenced files from persistent project artifacts and verify every SHA-256; [source identities and replay evidence](docs/research/ncaafb/SHADOW_V3_ARTIFACT_RECOVERY_20261204.md).
- [x] Reproduce the frozen beta and all 61 saved three-outcome spread predictions exactly (122 sides, 35 integer lines); read-only parity verifier and aggregate receipt committed. No source file was rewritten.
- [ ] Join independently verified Week 12 outcomes to those 61 game IDs, preserve eligibility and missing probability coverage, and compare supported paired cohorts with uncertainty.
- [ ] Verify historical feature chronology: 0/762 training rows have quote or feature timestamps. Numerical replay does not resolve this limitation.

This checkpoint supersedes the earlier artifact-unavailable claim for this specific Shadow release. Sources remain outside public Git; modeldata import has not been performed. Champion, Challenger, Shadow authorization, operational scoring and actual cash P&L are unchanged.

## NCAAFB recovered Shadow outcome check (2026-12-04)

- [x] Match all 61 frozen games to 61-row settlement and 66-row identity-audit archives, preserving alias-controlled home/away identity; zero score conflicts.
- [x] Verify the two original Challenger finals against official school box scores and compare market, Shadow, Challenger and stored Champion probabilities on identical selected sides. Champion eligibility remains Pass.
- [x] Calculate provisional full-cohort three-category scores and game-bootstrap uncertainty; [report](docs/research/ncaafb/SHADOW_V3_OUTCOME_COMPARISON_20261204.md). Shadow mean log-loss gain 0.007491 has 95% interval [-0.000786, 0.015329], including zero. No performance superiority is established.
- [x] Pass five local golden/corrupt-input checks; commit reproducible research evaluator, check harness and aggregate evidence.
- [ ] Recover primary final-score evidence for remaining 59 games; secondary archive agreement is not independent official verification.
- [ ] Resolve historical feature chronology and extend multiweek supported common-model validation. B8 priority 8 advances only to Partial.

No promotion, operational scorer change, modeldata import, account settlement or actual cash P&L inference occurred.

## NCAAFB primary finals follow-up (2026-12-04)

- [x] Verify eight more selected-game finals against school sources, with zero archived-score conflicts; [checkpoint](docs/research/ncaafb/SHADOW_PRIMARY_FINALS_CHECKPOINT_20261204.md).
- [x] Check all eight mapped IDs/scores and recompute the complete positive-selection record: 7 wins, 3 losses, no pushes. Primary evidence now covers all 10 selected games and 10/61 total games.
- [ ] Verify the remaining 51 nonselected games. Prior two-primary-source summary/evaluator is retained as historical evidence; combine its two rows with the incremental eight-row ledger for current coverage.

The selected verification population is not a representative model-evaluation subset. Full-cohort point estimates and uncertainty are unchanged; no model promotion or modeldata import occurred.

## NCAAFB nonselected primary finals, batch 1 (2026-12-04)

- [x] Verify twenty additional games in chronological order, with no score conflicts; [checkpoint and exact remaining roster](docs/research/ncaafb/SHADOW_NONSELECTED_FINALS_BATCH1_20261204.md).
- [x] Check unique IDs, archived scores, nonselected membership and disjoint prior ledgers; primary evidence now covers 30/61 games.
- [ ] Verify remaining 31 games, starting Missouri State–Jacksonville State (401871079). Historical training chronology and broader validation remain open.

Frozen metrics, original model authority and cash-account evidence remain unchanged. No shared modeldata import receipt was created.

## NCAAFB all-61 primary final verification complete (2026-12-04)

- [x] Verify the last 31 finals on official school sources, with zero score conflicts; [full-cohort checkpoint](docs/research/ncaafb/SHADOW_ALL61_FINALS_VERIFIED_20261204.md).
- [x] Consolidate a unique 61-game primary verification ledger and confirm 26 away covers, 31 home covers and 4 pushes. Full-cohort statistical results remain unchanged.
- [ ] Make the research evaluator consume the external verification ledger, replacing its historical hard-coded two-game coverage and testing missing/conflicting evidence.
- [ ] Establish historical feature chronology and broader multiweek supported-model comparisons. The final-source gate is complete; B2/B5/B8 remain Partial and promotion remains pending.

No application code, operational model, quote, probability, tier, sizing or cash-account result changed. No shared modeldata import receipt was produced.

## NCAAFB evaluator verification ledger integration completed

- [x] Replace the research evaluator's hard-coded primary-source pair with validated external ledger input and optional complete-coverage mode; [implementation and evidence](docs/research/ncaafb/VERIFICATION_LEDGER_EVALUATOR.md).
- [x] Pass 12 unit tests and five external-data checks. Replay all 61 games with zero secondary-only rows and exact prior metric/interval parity; preserve original summary and frozen sources.
- [ ] Audit historical training/feature chronology and independent timing evidence, then extend multiweek supported-model comparison.

Research CLI and test changes only. No operational probability, tier, sizing, modeldata import or actual cash P&L change.

## NCAAFB historical chronology audit (2026-12-04)

- [x] Recover original clean historical source and rolling archive; reproduce 904 retained training/holdout rows, preserving 11 conflict exclusions.
- [x] Recover Week 12 source manifest, match all 61 frozen features, verify 8/8 raw source hashes and distinguish feature-build time from quote time; [audit](docs/research/ncaafb/CHRONOLOGY_AUDIT_20261204.md).
- [x] Establish that all 67 Week 11 kickoffs precede Shadow V3 freeze; do not count them as prospective V3 evidence.
- [ ] Recover historical rating/slope generation and as-of source snapshots; verify per-game result exclusion and model-selection chronology.
- [ ] Audit full Week 12 daily_features dependencies and identify supported later-week comparison cohorts with separate quote/feature/release timing.

Documentation and aggregate evidence only. No operational code, model, tier, eligibility, sizing, P&L or modeldata-import change. Earlier final-verification and evaluator-integration checkboxes are historical; both gates are complete.

## NCAAFB recovered 2026 feature implementation (2026-12-04)

- [x] Recover original daily_features implementation and source loader from saved bundles; match the 761-row frozen base to the original Week 11 source schedule.
- [x] Replay 241 golden and 307 full feature rows; test five current/future-result invariance scenarios with a prior-result positive control. [Evidence and reproducible verifier](docs/research/ncaafb/FEATURE_IMPLEMENTATION_AUDIT_20261204.md).
- [x] Repeat complete external-data acceptance replay deterministically and reject three independently corrupted source bundles.
- [ ] Inventory exact Week 13 release/quote/feature timestamps before admitting another week to supported comparisons.
- [ ] Recover actual pre-2026 historical training/holdout feature generator and as-of snapshots. The recovered 2023/2025/2026 implementation does not certify those older values.

Research verifier only; operational models, tiers, eligibility, sizing and daily betsheet authority unchanged. No modeldata import or actual cash P&L inference.

## NCAAFB Week 13 source inventory and replay (2026-12-04)

- [x] Recover exact saved 50-game board, 65-game slope table and 69-game model roster; reconcile numerical coverage and six explicit aliases.
- [x] Reproduce all 100 saved Shadow side probabilities, EVs, lines/odds and slopes exactly using frozen V3, without fitting or rechecking Week12 finals; [audit and receipt](docs/research/ncaafb/WEEK13_SOURCE_AUDIT_20261204.md).
- [x] Repeat numerical replay deterministically and reject three independently corrupted dependencies.
- [ ] Recover exact native capture/source manifests for the 50-game board and feature-build/cutoff evidence. Existing metadata supports a saved pregame checkpoint but not per-price/feature certification.
- [ ] Inspect complete saved platform/source bundles for the missing provenance and historical training generator; retain this week as retrospective until supported timing is established.

No prospective sample expansion, model promotion, operational scorer/tier/eligibility/sizing change, actual cash P&L inference or modeldata import.

## NCAAFB bounded export recovery (2026-12-05)

- [x] Search complete platform, core intake and settings exports and nested rolling snapshot for exact Week13 quote, feature and build-script targets; [scope and results](docs/research/ncaafb/EXPORT_PROVENANCE_RECOVERY_20261205.md).
- [x] Verify all 36 indexed NCAAFB Python source hashes; inspect generic older-year staging provenance without changing prior exclusions.
- [x] Recover previously omitted original-authorities ZIP after transient HTTP503; verify original NCAAFB archive hash and six byte-identical prior-source members.
- [x] Implement research-only Week12 probability-contract adapter, preserving both Shadow sides, selective-model support/eligibility and unknown feature timestamp states; see the acceptance checkpoint below.
- [ ] Resolve older historical feature timing/generation and exact Week13 quote/build provenance before verified multiweek conclusions.

Source inventory only; no executable repository code or model/operational authority change. The bounded source search is complete, not a claim that every possible connected source was exhausted.

## NCAAFB fixed-cohort probability contract (2026-12-05)

- [x] Emit 488 records across 61 games, both spread sides and four labels, preserving missing Challenger2 identity without fabricating a release.
- [x] Preserve 122 Shadow side vectors exactly; keep half-point selective estimates and integer conditional-only estimates distinct, without expanding the original model gate.
- [x] Retain unknown exact feature cutoff, source quote/score times, original selected-side tiers and research-only authorization. [Implementation and acceptance](docs/research/ncaafb/PROBABILITY_CONTRACT_ADAPTER_20261205.md).
- [x] Pass 14 unit tests, three real-source corruption checks and deterministic chronological full-output acceptance replay.
- [x] Inventory exact Week12 ML/totals outputs for the same probability contract; broader backfill and prospective validation remain open.

No frozen/operational score, tier, eligibility, sizing, release registry, source archive or actual cash P&L changed. No modeldata import.

## NCAAFB shared ML/totals input inventory (2026-12-05)

- [x] Match all 488 source side-role records in frozen61 to strategy-row checksums, identities and exact quoted prices/lines; [inventory](docs/research/ncaafb/ML_TOTAL_COMPONENT_INVENTORY_20261205.md).
- [x] Identify five selected ML and two half-point totals estimates; verify mirrored roles are the same shared components and preserve the seven-versus-five ML population distinction.
- [x] Reproduce the five unchanged ML-rule probabilities exactly and record the SRS batch-observation/quote timing gap, without outcome scoring or new calibration claims.
- [x] Implement a 244-record shared-component probability projection with mirrored-role deduplication, selective-domain boundaries and preserved timing/authorization; see the checkpoint below.

Documentation and aggregate source evidence only. No frozen scorer, operational authority, actual cash P&L or modeldata import changed.

## NCAAFB fixed61 shared-component projection (2026-12-05)

- [x] Emit 244 ML/totals component records from 488 mirrored source role-side rows; preserve seven selected probability values and 237 unsupported sides exactly.
- [x] Keep original per-side Pass/Lean labels, source component identity, SRS observation claim, null feature cutoff and zero wager authorization. [Implementation and acceptance](docs/research/ncaafb/SHARED_COMPONENT_CONTRACT_20261205.md).
- [x] Pass 14 new tests (28 combined), three real-source corruption checks, exact probability-copy and deterministic chronological acceptance; confirm 732 unique combined records over61 games.
- [x] Evaluate the five ML/two half-point totals estimates against market baselines using the already verified61 finals ledger, with selected-population and small-sample limits.

Research-only projection. No frozen model/scorer, operational policy, sizing, source artifact, actual cash P&L or modeldata import changes.

## NCAAFB selected component score comparison (2026-12-05)

- [x] Score five ML and two half-point totals estimates against paired no-vig market baselines using the existing verified ledger; [results and limitations](docs/research/ncaafb/SHARED_COMPONENT_OUTCOME_COMPARISON_20261205.md).
- [x] Preserve237 unsupported records as exclusions, avoid mirrored-role/opposite-side duplication, and report exact empirical paired resampling plus broad hit-rate reference limits.
- [x] Pass12 new tests (40 combined), independent point-metric checks, deterministic replay and altered-ledger checksum rejection. No source verification or ledger integration repeated.
- [x] Run descriptive spread-dependent diagnostics on the61 Shadow/market games using bins fixed here: absolute line <=3, (3,7], (7,14], >14; integer/half-point coverage separate. Preserve pushes and one canonical side per game.

ML scores slightly worse; two totals wins score better but do not validate an edge. No model, operational tier/eligibility/sizing, actual cash P&L or modeldata-import change follows.

## NCAAFB fixed61 spread segmentation (2026-12-05)

- [x] Apply four previously defined size bins and integer/half-point partitions, with61 canonical away observations and all four pushes; [report and per-game CSV](docs/research/ncaafb/SPREAD_SEGMENT_DIAGNOSTICS_20261205.md).
- [x] Preserve full-cohort point-score parity and prior overall intervals; report pointwise slice uncertainty and small cross-cell coverage without selecting a new tier.
- [x] Pass12 new tests (52 combined), deterministic replay, weighted partition reconciliation and two changed-reference checksum rejection cases.
- [x] Investigate the four integer-line pushes versus approximately1.15 predicted: exploratory Poisson-binomial push-count diagnostic, no fitting or model adjustment, with dependence/multiplicity limits.

Spread-dependent segmentation is Partial overall. No operational model, source archive, tier, eligibility, sizing, actual cash P&L or modeldata import changed.

## NCAAFB push-count research checkpoint (2026-12-05)

[Exact post-hoc push-count calculation](docs/research/ncaafb/PUSH_COUNT_DIAGNOSTIC_20261205.md) completed: independent tail2.6624%, predictive range0–4, dependence/multiplicity sensitivity retained. Eight new/60 combined tests and deterministic replay passed. No model adjustment. Next: independently resolve four missing Week13 roster event IDs; exact quote/feature chronology remains a separate blocker. B2/B5/B8 Partial; B6/B7 Pending.

## NCAAFB Week13 identity supplement (2026-12-06)

- [x] Corroborate4 missing-ID physical matchups/date/orientation against official school sources; preserve40 unsupported rows and primary-provider crosswalk limits in [the identity audit](docs/research/ncaafb/WEEK13_IDENTITY_AUDIT_20261206.md).
- [ ] Confirm4 candidate numeric ESPN crosswalks when readable provider-owned evidence is available; current challenge/API-reader failures do not authorize secondary-ID promotion.
- [x] Project Week13's69 roster games into the research probability contract, copying100 saved Shadow vectors on50 games and retaining19 missing-quote games separately, null timing and zero authorization. No new scoring or model changes.

## NCAAFB Week13 probability contract (2026-12-06)

[The research projection](docs/research/ncaafb/WEEK13_PROBABILITY_CONTRACT_20261206.md) retains828 records over69 games,103 supported vectors and1 conditional-only total; all100 Shadow vectors copy exactly. All rows remain unauthorized. Workbook/board event clocks conflict on50 quoted games; feature/board event clocks differ on31. Exact quote/cutoff/score timestamps remain null. Seventeen new/77 combined tests, deterministic replay and4 source-corruption checks passed. Next: Week12/13 shared supported-population and timing-readiness comparison, without pooled outcomes or prospective claims. B2/B5/B8 Partial; B6/B7 Pending.

## NCAAFB multiweek readiness (2026-12-06)

- [x] [Inventory exact Week12/13 support and timing gates](docs/research/ncaafb/MULTIWEEK_READINESS_20261206.md):130 roster entries,1560 records,234 supported sides;111 Shadow game entries,2 selected three-model common contracts, zero independently timed games.
- [x] Pass12 new/89 combined tests, deterministic output and8 input-corruption checks; retain all unsupported/conditional/null-ID states.
- [x] Inspect Week13 raw XLSX serialization/styles and retained source schedule clocks; explain50 six-hour workbook discrepancies and31 feature-clock conflicts without modifying frozen sources or treating kickoff as capture timing.

Multiweek statistical validation remains blocked by exact quote/feature/training chronology. No operational or model authority changes.

## NCAAFB raw clock lineage (2026-12-06)

[Raw OOXML and retained schedule evidence](docs/research/ncaafb/WEEK13_CLOCK_LINEAGE_20261206.md) shows50 quoted serials match board UTC numeric values under a CT header;65 feature clocks match the old schedule exactly. The31 quoted feature conflicts split29 TBD and2 non-TBD, not31 placeholders. Ten new/99 combined tests, deterministic audit and4 changed-input checks passed. No old projection or source is edited; independent timing readiness stays zero.

- [x] Verify official pregame timing sources for Air Force–New Mexico (24-hour date conflict) and Massachusetts–Bowling Green (3½-hour clock conflict), without importing outcomes or treating kickoff as capture time.

## NCAAFB official scheduled-time corroboration (2026-12-06)

[Both non-TBD conflicts](docs/research/ncaafb/WEEK13_OFFICIAL_SCHEDULE_20261206.md) now have official pregame sources supporting the saved board, with explicit versus geographically inferred timezone bases separated. Original clocks/projections remain unchanged; no quote/feature capture or prospective gate is cleared.

- [x] Compare65 Nov25 feature values and stored normalization to original Nov24 recovery-package outputs, retaining exact ID/hash lineage and execution-cutoff limits; do not fit or replay a scorer.

## NCAAFB feature-value lineage (2026-12-06)

[The65-game audit](docs/research/ncaafb/WEEK13_FEATURE_LINEAGE_20261206.md) finds raw slope agreement within2.90e-14 and PFPA consistency within printed rounding. The normalization population differs:307+65 matches Nov25's2.426039318496 divisor;307+69 matches the older writer/rounded2.416120205 reference. No reference is selected as a replacement. Twelve new/111 combined tests, deterministic output and4 corruption checks passed; no timing gate cleared.

- [x] Read frozen Champion/Continuous release/scorer normalization declarations and compare required reference populations/cutoffs with the two observed paths; no model, gate, probability or sizing recalculation.

## NCAAFB normalization source contract (2026-12-06)

[The source audit](docs/research/ncaafb/NORMALIZATION_CONTRACT_AUDIT_20261206.md) identifies4 cumulative within-season Week8+ sample-SD implementations and3 stored-Z scorer contexts. No fixed divisor is declared. Exact65/69 membership/cutoff authority remains open; no scaler/model/gate change or prospective admission.

- [x] Inspect existing calibration receipts, then recover/inventory the original45-contract Champion calibration ledger and reference-feature/cutoff metadata from retained/connected sources. Keep Champion2023–25+Week8 and Shadow2018–2024 cohorts distinct; no refitting or reconstructed-ledger substitution.


## NCAAFB Champion calibration membership (2026-12-06)

[Recovered41+4 membership](docs/research/ncaafb/CHAMPION_CALIBRATION_MEMBERSHIP_20261206.md) matches original source hashes and V2 group counts exactly:45 decisive,25W20L. Native capture/historical feature chronology remains open; no new prospective games or model changes. Standing [analysis reporting](docs/handoff/MODEL_ANALYSIS_REPORTING.md) now persists the user requirement for every run.

- [x] Crosswalk exact41 original identities/slope/Z to retained closure/support feature and reference-population frames; separately audit observation cutoffs without replacing frozen membership or prices.


## NCAAFB Champion feature/reference lineage (2026-12-08)

[Original41 crosswalk](docs/research/ncaafb/CHAMPION_FEATURE_REFERENCE_CROSSWALK_20261208.md) matches all IDs/features and16 cumulative reference sets;41 provider58 close records match frozen lines/prices. Preserve32 intermediate-line differences. Source timestamps remain absent; no prospective/model/operational change. Source assertions and deterministic replay pass; documentation/evidence only.

- [x] Match1158 primary-season reference rows to retained schedules/week/date fields and screen declared prior-week result sets. The2023 original external-source hash and independent observation/execution receipts remain unverified.


## NCAAFB reference schedule/cutoff structure (2026-12-08)

[The1158-row schedule audit](docs/research/ncaafb/REFERENCE_SCHEDULE_CUTOFF_AUDIT_20261208.md) has zero source-field/date conflicts and zero target/later-start inclusions across604398 repeated pairs. Saved2023 dependency recovered; its original external-source hash and all independent observation/execution clocks remain uncertified. No model/probability/operational change.

- [x] Inspect original calibration/validation packages for ID-linked timing receipts. Recover exact2023 dependency hash; retain independent observation/execution chronology as blocked within reviewed sources.


## NCAAFB original support-package receipts (2026-12-08)

[Receipt audit](docs/research/ncaafb/ORIGINAL_CALIBRATION_RECEIPTS_20261208.md): original validation receipt authenticates the recovered2023 schedule bytes; nested closure and frozen41 hashes match. Four original register rows remain blank/unverified; no historical cutoff or prospective admission. Three packages/56 members/27 CSVs inventoried; no source/model/probability changes.

- [x] Audit original outer/prequential fold denominators, training/test season disjointness and training-only selection boundaries as independent B5 work; preserve retrospective status and avoid repeating outcome scores or fitting probabilities.


## NCAAFB original comparison fold integrity (2026-12-11)

[Fold audit](docs/research/ncaafb/ORIGINAL_FOLD_INTEGRITY_20261211.md):26 outer test games/78 candidate rows,31 inner games/138 rows;zero same-fold overlap and two training-only saved choices reconciled. Repeated-fold/candidate counts are explicit; original retrospective and timestamp limits persist. No model/scorer/operational change.

- [x] Assess descriptive calibration slope/intercept identifiability from original26-game common outer forecasts: distinct values, season/week clusters and outcome support first; diagnostic estimates must not refit or replace operational probabilities.


## NCAAFB calibration identifiability (2026-12-12)

[Design inventory](docs/research/ncaafb/CALIBRATION_IDENTIFIABILITY_20261212.md):26 games/10 week clusters,2/4/26 candidate forecast levels. Pooled slope is season-confounded; independent identity-reference sensitivity is weak even for Continuous. No fitted calibration coefficient or source probability change. B5 slope/intercept Partial; estimation remains open.

- [x] Estimate descriptive calibration-in-the-large and assess centered-logit free-slope diagnostics with likelihood and limited-cluster sensitivity on the fixed26-game population; keep diagnostic fitting separate from forecast/model recalibration.


## NCAAFB fixed26 calibration diagnostic fits (2026-12-12)

[Offsets/slopes and sensitivity](docs/research/ncaafb/CALIBRATION_DIAGNOSTICS_20261212.md) are research diagnostics only. Seven new tests and deterministic external replay pass. Nominal intervals are independent-likelihood approximations, not cluster-robust calibration authority; Pooled season confounding and a Partial pooling season-deletion separation remain explicit. No operational forecasts or modeldata changes.

- [x] Audit original41 Moderate/Strong segment support/stability by season, separating calibration from the26 original outer-test games and retaining small-cell uncertainty; no operational season-effect refit.


## NCAAFB original segment season support (2026-12-12)

[Original41 diagnostic](docs/research/ncaafb/SEGMENT_SEASON_STABILITY_20261212.md) finds a positive Strong–Moderate rate difference in3/3 seasons but tiny6/2/5 Strong cells; nominal binomial/Fisher and season-deletion uncertainty are explicit. The26-game slice is not independent additional evidence. Six focused tests and deterministic external replay pass; no model/operational change. B5 season stability Partial.

- [x] Inspect existing SP+ reports and original fixed61 benchmark fields, forecast units, game coverage and publication/observation timing before paired margin evaluation; retain unsupported probability states and original sources.


## NCAAFB SP+ source support (2026-12-12)

[Fixed61 source audit](docs/research/ncaafb/SPPLUS_SOURCE_SUPPORT_20261212.md):61/61 forecast values/IDs match original workbook,all in retained FBS reference;home-margin sign and precise total transformation established. One225-minute kickoff conflict and missing independent capture/publication/training clocks remain. Original observed time is derived from file mtime and follows quotes by13.620hours. No later-snapshot substitution,new outcome metrics or prospective admission. Source assertions and deterministic replay pass;B5 benchmark Partial.

- [x] Evaluate paired margin errors for original61 SP+/market/Shadow forecasts against existing primary ledger using a hash-pinned research-only evaluator,with explicit sign convention,clock-conflict flag and retrospective paired uncertainty;no probability conversion or operational changes.


## NCAAFB fixed61 paired margin evaluation (2026-12-12)

[Research-only margin CLI/results](docs/research/ncaafb/PAIRED_MARGIN_20261212.md):SP+/market/Shadow MAE11.798/11.246/11.090;all paired MAE/RMSE intervals include zero. Known60-game clock-conflict sensitivity remains descriptive. Eight focused tests,independent formula/sign replay,deterministic repeat and3 changed-input rejections pass. No frozen source,model,probability,tier,eligibility,sizing,cash P&L or modeldata change;B5 Partial.

- [x] Score original fixed61 rounded SP+ML versus paired no-vig market probabilities after recording endpoint/rounding and exact quote coverage;explicit clipping,paired uncertainty,retrospective status,no Kelly/refit or new authority.


## NCAAFB fixed61 SP+ ML scoring (2026-12-12)

[Research ML benchmark](docs/research/ncaafb/SPPLUS_ML_20261212.md):all61 paired games,including56 Pass. SP+ Brier/log loss.181011/.545235 versus market.172648/.526929;both paired difference intervals include zero. Endpoint,clipping,rounding envelope and60-game clock-conflict sensitivity remain descriptive. Eight focused tests,independent replay,deterministic repeat and2 input-corruption rejections pass. No source/model/operational or prospective change;B5 Partial.

- [x] Inventory original fixed61 favorite/underdog and exact odds-range support using original market-price-only selection,one observation per physical game,explicit balanced-price cases,Pass rows,endpoints and timing states;no threshold optimization or probability refit.


## NCAAFB fixed61 ML roles and odds support (2026-12-12)

[Source inventory](docs/research/ncaafb/ML_ROLE_ODDS_SUPPORT_20261212.md):61 games/122 paired side rows;33 home/28 away favorites,4 negative-price underdogs,zero balanced games. Favorite bands have9/22/23/7 games. Complementary binary losses are identical per game,so paired roles are not independent comparison populations. Source assertions,independent replay,deterministic repeat and changed-input rejection pass;no outcome metric or code change. B3 favorite/underdog Partial;odds optimization Pending.

- [x] Evaluate descriptive favorite-price-band reliability and paired SP+/market losses with fixed9/22/23/7-game bands,one observation per game,uncertainty and dependent complementary-side interpretation;no optimized thresholds,refit or prospective claim.


## NCAAFB fixed favorite-price diagnostics (2026-12-12)

[Band reliability and paired losses](docs/research/ncaafb/ML_PRICE_BAND_DIAGNOSTICS_20261212.md):favorite wins8/9,18/22,16/23,4/7;all8 paired loss-difference intervals include zero. Eight focused tests,independent replay,deterministic repeat,prior-score reconciliation and2 changed-input rejections pass. B3 Partial;odds optimization Pending. No refit,threshold,operational or prospective change.

- [x] Recover/inventory saved week14_updated_betsheet(1).xlsx and NCAAFB_20261209_postseason_research(1).json for release/vector/input hashes and native quote/feature/build chronology before any supported multiweek/postseason admission;do not substitute later outputs for pregame evidence.


## NCAAFB newer source recovery (2026-12-13)

[Nine-artifact audit](docs/research/ncaafb/NEWER_SOURCE_RECOVERY_20261213.md) excludes the NFL workbook/audit,recovers correctly named9/10-game NCAAFB Week14 source versions and41-matchup December9 external-baseline contracts. Native timing remains unverified;zero new performance/prospective admissions. Source assertions and exact repeat pass;documentation/allowlisted evidence only,no private financial values or operational changes.

- [ ] Native Week14 ledger8fb519760acbe3a471fca99bc4c465b60a99e77475fd4da9be13337b036fcf40 remains blocked pending read-only original/historical bytes and matching run/input artifacts. R13 writer/packages and parent lineage are recovered;do not restore current sources or reconstruct a replacement.


## NCAAFB R13 lineage and native-output rejection (2026-12-13)

[R13/R12 byte lineage](docs/research/ncaafb/R13_SOURCE_LINEAGE_20261213.md):352 manifest rows pass;exact parent and39 identical Python files verified. Target8fb519… ledger is absent from reviewed package members. Current all.csv v17(100 rows,d20acb…) and Nov28 run receipt(expected26d06…) are not the requested90-row ledger or a matching execution pair. Read-only assertions and exact repeat pass;no runtime/import or source-history write.

- [x] Next unblocked B4:inventory PFPA offense/defense feature definitions,coverage and release domain from recovered R13 code/original nested rule and feature tables;no scorer execution or fitting.


## NCAAFB PFPA source/domain inventory (2026-12-13)

[Original PFPA definition/coverage](docs/research/ncaafb/PFPA_SOURCE_INVENTORY_20261213.md):fixed prior PF/PA averaging,scalar-only exports,241/376 historical/reconstruction rows and65/67 snapshot coverage. Separate offense/defense effects are not identifiable from the sum alone. Source assertions and deterministic repeat pass;no scorer,probability or operational change. B4 offense/defense Partial;four other B4 tasks Pending.

- [x] Derive an explicitly retrospective research-only PF/PA component ledger for original376 feature IDs from the retained765-row schedule;strict prior nominal-week/FBS/regular inputs,record denominators and reconcile existing PFPA only. Do not replace originals,fill missing snapshot values,replay SRS/Z or claim native-ledger/causal availability.

## PFPA component checkpoint — 2026-12-14

Derived retrospective376-row component ledger reconciled to stored PFPA within1.42e-14;no originals or probabilities changed. Next:component variation/identifiability audit without outcome fitting. See docs/research/ncaafb/PFPA_COMPONENT_LEDGER_20261214.md.


## PFPA component feature geometry (2026-12-13 America/Chicago)

[Design audit](docs/research/ncaafb/PFPA_COMPONENT_IDENTIFIABILITY_20261213.md):376 rows,six weeks,full-rank O/D or T/S designs,but exact redundancy when T,O,D are all included. No response fitting. Numerical assertions and exact repeat pass;no model/operational change.

- [x] Audit team and prior-history reuse across candidate chronological week splits from the retained schedule,including307 weeks8–12/69 week13 IDs;source coverage only,no new finals review,outcome fitting or timing-qualified holdout claim.


## PFPA chronological split input reuse — 2026-12-13 America/Chicago

[Five candidate split inventories](docs/research/ncaafb/PFPA_SPLIT_REUSE_20261213.md) retain disjoint target IDs but repeated teams/history. For307/69 rows:138 shared team labels,628 shared history games,all307 earlier targets in later history;source snapshot week13 scores0/69. Independent376 denominator-pair reconciliation and exact repeat pass. No outcome fit,prospective admission or operational change;all broad Plan B statuses unchanged.

- [x] Inventory exact69 Week13 target outcome coverage and receipt chronology in saved original project artifacts,using existing identity/verification evidence and exact date/orientation/ID keys;separate source presence,primary verification and probability/timing qualification. No fixed61 finals repetition,outcome fitting or untouched/prospective claim.


## Week13 original outcome-source recovery — 2026-12-14

[Saved-artifact inventory](docs/research/ncaafb/WEEK13_OUTCOME_COVERAGE_20261214.md) recovers original week13_finals.csv (a3d0d315…fc9b3),69/69 exact target IDs and valid score pairs,zero name/orientation conflicts. All69 cite one secondary On3 URL;no outcome dates,observation timestamps or raw receipt are stored. Retain65 numeric/4 LOCAL_REVIEW IDs. New primary/performance/prospective admissions all zero. Saved50-game Shadow and67-game retrospective-feature sources have50/67 matching outcome IDs respectively,coverage only. Generic official_finals_reconciliation.csv is NFL and excluded.

Checksum/schema/identity assertions,independent SQLite69-row exact-name join and byte-identical repeat pass;documentation/evidence only. Old schedule0/69 remains immutable;source recovery is complete but independent outcome/date and forecast chronology remain open. No model,probability,tier,eligibility,sizing,cash P&L or modeldata import;all broad statuses unchanged.

- [x] Recover a dated producer/raw-response receipt for exact week13_finals.csv SHA256 a3d0d31574f4df54d8024b9b016f2f53e2f56e799248f17cf7c16c9d4d8fc9b3 from saved artifacts;otherwise document the bounded receipt search and begin bounded primary-source Week13 date/orientation/final review,preserving4 LOCAL_REVIEW provider gaps and independent forecast-timing gates. No fixed61 repetition,unverified-ledger integration or model fitting.


## Week13 receipt search and primary batch1 — 2026-12-14

[Bounded receipt/primary review](docs/research/ncaafb/WEEK13_PRIMARY_BATCH1_20261214.md):13 local NCAAFB ZIPs/707 eligible text members and saved-file queries find no exact producer receipt in reviewed scope. First3 chronological targets have3 primary final-score matches,zero score conflicts;2 retained CT dates agree,Miami@WMU has a preserved TBD date conflict(Nov23 CT versus officialNov24). All original sources stay unchanged. This new supplement covers3/69,with66 not yet reviewed there;no forecast-timing,performance or prospective admissions and no evaluator-ledger integration.

Checksum/membership/date/score assertions pass;manual opened primary pages supply corroboration. Documentation/evidence only;all broad Plan B statuses and original receipt/native-ledger/provider/forecast-timing blockers remain unchanged. No model/probability/tier/eligibility/sizing,cash P&L or modeldata import.

- [x] Week13 primary outcome batch2:review next3 retained rows401862837 Florida Atlantic@East Carolina,401862838 Temple@Memphis,401862839 Tulane@South Florida against official date/orientation/final sources;append cumulative review IDs/conflicts,do not repeat batch1/fixed61 or clear independent forecast-timing gates.


## Week13 primary batch2 — 2026-12-14

[Next3 primary outcome reviews](docs/research/ncaafb/WEEK13_PRIMARY_BATCH2_20261214.md) agree on all3 recovered finals,with3 preserved TBD CT-date conflicts. Cumulative supplement coverage6/69:6 score matches,zero score conflicts,2 date-concordant/4 date-conflicting rows;63 not yet reviewed there. USF Oct12/Tulane Nov16 primary schedule announcements corroborate Tulane's Nov28 date/time separately from feature/quote capture. No original source repair or forecast-timing admission.

Recovered2 pruned originals from saved artifacts with exact hashes. Source/membership/name/score/Central-date/cumulative-ID checks pass;documentation/evidence only. No model/probability/tier/eligibility/sizing,cash P&L or modeldata import;all broad statuses and receipt/native-ledger/provider/forecast-chronology blockers unchanged.

- [x] Week13 primary outcome batch3:review next3 retained rows401856762 Mississippi State@Ole Miss,401858536 Nebraska@Iowa,401866472 Buffalo@Akron against official date/orientation/final sources;append cumulative IDs/conflicts excluding prior6,retain original clocks and independent forecast-timing gates. No fixed61 repetition,evaluator-ledger replacement or model fitting.


## Week13 primary batch3 — 2026-12-14

[Next3 official final/date reviews](docs/research/ncaafb/WEEK13_PRIMARY_BATCH3_20261214.md) agree with all3 recovered scores and all3 retained non-TBD Central dates. Cumulative supplement coverage9/69:9 score matches,zero score conflicts,5 date-concordant/4 date-conflicting rows;60 not yet reviewed there. Prior4 conflicts and all original sources remain unchanged;event-date concordance does not certify quote/feature/training chronology.

Two original hashes,planned membership/excluded priorIDs,exact name/orientation/score/date,cumulative9-ID/count and next3 checks pass. Documentation/evidence only,no performance/prospective admissions,model/probability/tier/eligibility/sizing,cash P&L or modeldata import. All broad statuses and receipt/native-ledger/provider/forecast-chronology blockers unchanged.

- [x] Week13 primary outcome batch4:review next3 retained rows401866473 Toledo@Ohio,401869930 App State@South Alabama,401856759 Florida@Florida State against official date/orientation/final sources;append cumulative IDs/conflicts excluding prior9,retain original clocks and independent forecast-timing gates. No fixed61 repetition,evaluator-ledger replacement or model fitting.


## Week13 primary batch4 — 2026-12-14

[Next3 official final/date reviews](docs/research/ncaafb/WEEK13_PRIMARY_BATCH4_20261214.md) agree with all3 recovered scores and non-TBD CT dates. Cumulative supplement coverage12/69:12 score matches,zero score conflicts,8 date-concordant/4 date-conflicting rows;57 not yet reviewed there. Ohio recap's explicit noonET display matches retained Toledo scheduled UTC,but postgame event information does not certify pregame capture. All originals/prior conflicts unchanged.

Two hashes,planned membership/excluded prior9,exact name/orientation/score/date,cumulative12-ID/count,Toledo scheduled conversion and next3 checks pass. Documentation/evidence only,no timing-qualified/performance/prospective admissions,model/probability/tier/eligibility/sizing,cash P&L or modeldata import. All broad statuses and receipt/native-ledger/provider/forecast-chronology blockers unchanged.

- [x] Week13 primary outcome batch5:review next3 retained rows401864549 North Dakota State@San José State,401856756 Texas@Texas A&M,401858544 Minnesota@Wisconsin against official date/orientation/final sources;append cumulative IDs/conflicts excluding prior12,retain original clocks/source classification provenance and independent forecast-timing gates. No fixed61 repetition,evaluator-ledger replacement or model fitting.


## Week13 primary batch5 — 2026-12-14

[Next3 official final/date reviews](docs/research/ncaafb/WEEK13_PRIMARY_BATCH5_20261214.md) agree with all three recovered scores and non-TBD Central dates. Cumulative supplement coverage15/69:15 score matches,zero score conflicts,11 date-concordant/four date-conflicting rows;54 not yet reviewed there. Texas/Wisconsin explicit6:30PM CT displays agree with retained scheduled UTC,without certifying pregame capture. Source division labels remain provenance,not a new classification/domain authority. Originals/prior conflicts unchanged.

Two hashes,planned membership/excluded prior12,exact identity/orientation/score/date,cumulative15-ID/count,two scheduled conversions,classification preservation and next3 checks pass. Documentation/evidence only,no timing-qualified/performance/prospective admissions,model/probability/tier/eligibility/sizing,cash P&L or modeldata import. All broad statuses and receipt/native-ledger/provider/forecast-chronology blockers unchanged.

- [x] Week13 primary outcome batch6:review next3 retained rows401856880 West Virginia@Utah,401856757 Auburn@Alabama,401856758 LSU@Arkansas against official date/orientation/final sources;append cumulative IDs/conflicts excluding prior15,retain original clocks/source classification provenance and independent forecast-timing gates. No fixed61 repetition,evaluator-ledger replacement or model fitting.


## Week13 primary batch6 — 2026-12-15

[Next3 official final/date reviews](docs/research/ncaafb/WEEK13_PRIMARY_BATCH6_20261215.md) corroborate all three recovered scores. Utah's Nov27 date agrees; Auburn@Alabama and LSU@Arkansas official Nov28 dates conflict with retained TBD Nov27 Central dates. Cumulative supplement coverage18/69:18 score matches,zero score conflicts,12 date-concordant/six conflicting rows;51 not yet reviewed here. Alabama's explicit scheduled6:30PM CT converts to Nov29 00:30UTC; unlabelled actual kickoff is kept separate. No original clocks or prior conflicts repaired.

Original/member/prior hashes,planned exclusion/order,exact identities/scores,Central dates,cumulative18-ID/counts,scheduled conversion and next3 checks pass. Documentation/evidence only;zero timing-qualified/performance/prospective admissions or model/operational/import changes. All broad statuses and independent forecast-chronology/outcome-receipt/native-ledger/provider/Challenger2 blockers remain unchanged.

- [x] Week13 primary outcome batch7:review next3 retained rows401856760 Georgia Tech@Georgia,401856761 Louisville@Kentucky,401856763 Oklahoma@Missouri against official date/orientation/final sources;append cumulative IDs/conflicts excluding prior18,retain original clocks/source classification provenance and independent forecast-timing gates. No fixed61 repetition,evaluator-ledger replacement or model fitting.


## Week13 primary batch7 — 2026-12-15

[Next3 official final/date reviews](docs/research/ncaafb/WEEK13_PRIMARY_BATCH7_20261215.md) corroborate all three saved scores and identify three TBD Central-date conflicts:Georgia Tech@Georgia,Louisville@Kentucky and Oklahoma@Missouri officialNov28 versus retainedNov27CT. Cumulative supplement coverage21/69:21 score matches,zero score conflicts,12 date-concordant/nine conflicting rows;48 not yet reviewed. Oklahoma's explicit scheduled3:15PM CT converts to Nov28 21:15UTC; no authenticated pregame capture follows.

Original/member/prior hashes,planned exclusion/order,exact identities/scores,Central dates,cumulative21-ID/counts,scheduled conversion and next3 checks pass. Documentation/evidence only;zero timing-qualified/performance/prospective admissions or model/operational/import changes. Broad statuses and independent forecast-chronology/outcome-receipt/native-ledger/provider/Challenger2 blockers unchanged.

- [x] Week13 primary outcome batch8:review next3 retained rows401856764 South Carolina@Clemson,401856765 Tennessee@Vanderbilt,401856873 Arizona State@Arizona against official date/orientation/final sources;append cumulative IDs/conflicts excluding prior21,retain original clocks/source classification provenance and independent forecast-timing gates. No fixed61 repetition,evaluator-ledger replacement or model fitting.


## Week13 primary batch8 — 2026-12-16

[Next3 official final/date reviews](docs/research/ncaafb/WEEK13_PRIMARY_BATCH8_20261216.md) corroborate all3 saved scores and identify3 TBD Central-date conflicts:South Carolina@Clemson,Tennessee@Vanderbilt,Arizona State@Arizona officialNov28 versus retainedNov27CT. Cumulative supplement coverage24/69:24 score matches,zero score conflicts,12 date-concordant/12 conflicting rows;45 not yet reviewed. Explicit Tennessee7PM ET and Arizona7PM MST scheduled displays convert to Nov29 00:00/02:00UTC without authenticating original pregame capture.

Original/member/prior hashes,planned exclusion/order,exact identities/scores,Central dates,cumulative24-ID/counts,two scheduled conversions and next3 checks pass. Documentation/evidence only;zero timing-qualified/performance/prospective admissions or model/operational/import changes. Broad statuses and independent forecast-chronology/outcome-receipt/native-ledger/provider/Challenger2 blockers unchanged.

- [x] Week13 primary outcome batch9:review next3 retained rows401856874 Baylor@Houston,401856875 UCF@Colorado,401856876 Cincinnati@BYU against official date/orientation/final sources;append cumulative IDs/conflicts excluding prior24,retain original clocks/source classification provenance and independent forecast-timing gates. No fixed61 repetition,evaluator-ledger replacement or model fitting.


## Week13 primary batch9 — 2026-12-16

[Next3 official final/date reviews](docs/research/ncaafb/WEEK13_PRIMARY_BATCH9_20261216.md) corroborate all3 saved scores and identify3 TBD Central-date conflicts:Baylor@Houston,UCF@Colorado,Cincinnati@BYU officialNov28 versus retainedNov27CT. Cumulative supplement coverage27/69:27 score matches,zero score conflicts,12 date-concordant/15 conflicting rows;42 not yet reviewed. Houston recap publication/BYU PDF storage path dates are kept separate from explicit event dates;selected kickoff displays do not authenticate zoned actual kickoff or pregame capture.

Original/member/prior hashes,planned exclusion/order,exact identities/scores,Central dates,cumulative27-ID/counts and next3 checks pass. Documentation/evidence only;zero timing-qualified/performance/prospective admissions or model/operational/import changes. Broad statuses and independent forecast-chronology/outcome-receipt/native-ledger/provider/Challenger2 blockers unchanged.

- [x] Week13 primary outcome batch10:review next3 retained rows401856877 Kansas@Oklahoma State,401856878 Kansas State@Iowa State,401858311 Boston College@Miami against official date/orientation/final sources;append cumulative IDs/conflicts excluding prior27,retain original clocks/source classification provenance and independent forecast-timing gates. No fixed61 repetition,evaluator-ledger replacement or model fitting.


## Week13 primary batch10 — 2026-12-16

[Next3 official final/date reviews](docs/research/ncaafb/WEEK13_PRIMARY_BATCH10_20261216.md) corroborate all3 saved scores,including Kansas@Oklahoma State47–49 after2OT,and identify3 TBD Central-date conflicts:officialNov28 versus retainedNov27CT. Cumulative supplement coverage30/69:30 score matches,zero score conflicts,12 date-concordant/18 conflicting rows;39 not yet reviewed. Explicit Kansas scheduled5:15PM CT converts to Nov28 23:15UTC without certifying original pregame capture;BC's location-display discrepancy is retained without new venue certification.

Original/member/prior hashes,planned exclusion/order,exact identities/scores,Central dates,cumulative30-ID/counts,scheduled conversion and next3 checks pass. Documentation/evidence only;zero timing-qualified/performance/prospective admissions or model/operational/import changes. Broad statuses and independent forecast-chronology/outcome-receipt/native-ledger/provider/Challenger2 blockers unchanged.

- [x] Week13 primary outcome batch11:review next3 retained rows401858312 Duke@Wake Forest,401858313 NC State@North Carolina,401858314 Notre Dame@Syracuse against official date/orientation/final sources;append cumulative IDs/conflicts excluding prior30,retain original clocks/source classification provenance and independent forecast-timing gates. No fixed61 repetition,evaluator-ledger replacement or model fitting.


## Week13 primary batch11 — 2026-12-16

[Next3 official final/date reviews](docs/research/ncaafb/WEEK13_PRIMARY_BATCH11_20261216.md) corroborate all3 saved scores and identify3 TBD Central-date conflicts:Duke@Wake Forest,NC State@North Carolina,Notre Dame@Syracuse officialNov28 versus retainedNov27CT. Cumulative supplement coverage33/69:33 score matches,zero score conflicts,12 date-concordant/21 conflicting rows;36 not yet reviewed. Selected clock displays lack explicit zones;no pregame capture or UTC kickoff is authenticated. Other season-record inconsistencies are not certified by this outcome/date review.

Original/member/prior hashes,planned exclusion/order,exact identities/scores,Central dates,cumulative33-ID/counts and next3 checks pass. Documentation/evidence only;zero timing-qualified/performance/prospective admissions or model/operational/import changes. Broad statuses and independent forecast-chronology/outcome-receipt/native-ledger/provider/Challenger2 blockers unchanged.

- [x] Week13 primary outcome batch12:review next3 retained rows401858315 Pittsburgh@California,401858316 SMU@Stanford,401858317 Virginia@Virginia Tech against official date/orientation/final sources;append cumulative IDs/conflicts excluding prior33,retain original clocks/source classification provenance and independent forecast-timing gates. No fixed61 repetition,evaluator-ledger replacement or model fitting.


## Week13 primary batch12 — 2026-12-16

[Next3 official final/date reviews](docs/research/ncaafb/WEEK13_PRIMARY_BATCH12_20261216.md) corroborate all3 saved scores and identify3 TBD Central-date conflicts:Pittsburgh@California,SMU@Stanford,Virginia@Virginia Tech officialNov28 versus retainedNov27CT. Cumulative supplement coverage36/69:36 score matches,zero score conflicts,12 date-concordant/24 conflicting rows;33 not yet reviewed. Explicit Cal4:30PM PT and SMU2:30PM CT schedules convert to Nov29 00:30/Nov28 20:30UTC;current postgame displays do not authenticate original pregame capture.

Original/member/prior hashes,planned exclusion/order,exact identities/scores,Central dates,cumulative36-ID/counts,two scheduled conversions and next3 checks pass. Documentation/evidence only;zero timing-qualified/performance/prospective admissions or model/operational/import changes. Broad statuses and independent forecast-chronology/outcome-receipt/native-ledger/provider/Challenger2 blockers unchanged.

- [x] Week13 primary outcome batch13:review next3 retained rows401858537 Illinois@Northwestern,401858538 Purdue@Indiana,401858539 Penn State@Maryland against official date/orientation/final sources;append cumulative IDs/conflicts excluding prior36,retain original clocks/source classification provenance and independent forecast-timing gates. No fixed61 repetition,evaluator-ledger replacement or model fitting.


## Week13 primary batch13 — 2026-12-17

[Next3 official final/date reviews](docs/research/ncaafb/WEEK13_PRIMARY_BATCH13_20261217.md) corroborate all3 saved scores and identify3 TBD Central-date conflicts:Illinois@Northwestern,Purdue@Indiana,Penn State@Maryland officialNov28 versus retainedNov27CT. Cumulative supplement coverage39/69:39 score matches,zero score conflicts,12 date-concordant/27 conflicting rows;30 not yet reviewed. Illinois' explicit scheduled11:30AM CT converts to Nov28 17:30UTC;current postgame displays do not authenticate original pregame capture.

Original/member/prior hashes,planned exclusion/order,exact identities/scores,Central dates,cumulative39-ID/counts,scheduled conversion and next3 checks pass. Documentation/evidence only;zero timing-qualified/performance/prospective admissions or model/operational/import changes. Broad statuses and independent forecast-chronology/outcome-receipt/native-ledger/provider/Challenger2 blockers unchanged.

- [x] Week13 primary outcome batch14:review next3 retained rows401858541 Washington@Oregon,401858542 Michigan State@Rutgers,401858543 USC@UCLA against official date/orientation/final sources;append cumulative IDs/conflicts excluding prior39,retain original clocks/source classification provenance and independent forecast-timing gates. No fixed61 repetition,evaluator-ledger replacement or model fitting.


## Week13 primary batch14 — 2026-12-17

[Next3 official final/date reviews](docs/research/ncaafb/WEEK13_PRIMARY_BATCH14_20261217.md) corroborate all3 saved scores,including Washington@Oregon33–27 after2OT,and identify3 TBD Central-date conflicts:officialNov28 versus retainedNov27CT. Cumulative supplement coverage42/69:42 score matches,zero score conflicts,12 date-concordant/30 conflicting rows;27 not yet reviewed. Selected clock displays lack explicit zones;postgame event evidence does not authenticate original pregame capture.

Original/member/prior hashes,planned exclusion/order,exact identities/scores,Central dates,cumulative42-ID/counts and next3 checks pass. Documentation/evidence only;zero timing-qualified/performance/prospective admissions or model/operational/import changes. Broad statuses and independent forecast-chronology/outcome-receipt/native-ledger/provider/Challenger2 blockers unchanged.

- [x] Week13 primary outcome batch15:review next3 retained rows401861969 UConn@Wyoming,401862840 Tulsa@UTSA,401862841 Army@Rice against official date/orientation/final sources;append cumulative IDs/conflicts excluding prior42,retain original clocks/source classification provenance and independent forecast-timing gates. No fixed61 repetition,evaluator-ledger replacement or model fitting.


## Week13 primary batch15 — 2026-12-17

[Next3 official final/date reviews](docs/research/ncaafb/WEEK13_PRIMARY_BATCH15_20261217.md) corroborate all3 saved scores. Tulsa@UTSA officialNov27 agrees with retained TBD Nov27CT; UConn@Wyoming and Army@Rice officialNov28 conflict with retainedNov27CT. Cumulative supplement coverage45/69:45 score matches,zero score conflicts,13 date-concordant/32 conflicting rows;24 not yet reviewed. Army's explicit scheduled2PM ET converts to Nov28 19:00UTC; current postgame displays do not authenticate original pregame capture. Tulsa recap's December5 championship clock is not assigned to this game.

Original/member/prior hashes,planned exclusion/order,exact identities/scores,Central dates,cumulative45-ID/counts,scheduled conversion and next3 checks pass. Documentation/evidence only;zero timing-qualified/performance/prospective admissions or model/operational/import changes. Broad statuses and independent forecast-chronology/outcome-receipt/native-ledger/provider/Challenger2 blockers unchanged. Standing all-model detailed run reporting remains present in docs/handoff/MODEL_ANALYSIS_REPORTING.md.

- [x] Week13 primary outcome batch16:review next3 retained rows401862842 Navy@Charlotte,401862843 UAB@North Texas,401864550 UTEP@Northern Illinois against official date/orientation/final sources;append cumulative IDs/conflicts excluding prior45,retain original clocks/source classification provenance and independent forecast-timing gates. No fixed61 repetition,evaluator-ledger replacement or model fitting.


## Week13 primary batch16 — 2026-12-17

[Next3 official final/date reviews](docs/research/ncaafb/WEEK13_PRIMARY_BATCH16_20261217.md) corroborate all3 saved scores and identify3 TBD Central-date conflicts:Navy@Charlotte,UAB@North Texas,UTEP@Northern Illinois officialNov28 versus retainedNov27CT. Cumulative supplement coverage48/69:48 score matches,zero score conflicts,13 date-concordant/35 conflicting rows;21 not yet reviewed. Navy's official preview datedNov23 explicitly schedules noonET onNov28 (17:00UTC);a current read does not authenticate historical capture or feature/quote timing. Unlabelled actual clocks remain unconverted.

Original/member/prior hashes,planned exclusion/order,exact identities/scores,Central dates,cumulative48-ID/counts,scheduled conversion and next3 checks pass. Documentation/evidence only;zero timing-qualified/performance/prospective admissions or model/operational/import changes. Broad statuses and independent forecast-chronology/outcome-receipt/native-ledger/provider/Challenger2 blockers unchanged. Standing all-model detailed run reporting remains present in docs/handoff/MODEL_ANALYSIS_REPORTING.md.

- [x] Week13 primary outcome batch17:review next3 retained rows401869947 Coastal Carolina@James Madison,401869954 Louisiana Tech@Georgia Southern,401869959 Louisiana@Georgia State against official date/orientation/final sources;append cumulative IDs/conflicts excluding prior48,retain original clocks/source classification provenance and independent forecast-timing gates. No fixed61 repetition,evaluator-ledger replacement or model fitting.


## Week13 primary batch17 — 2026-12-17

[Next3 official final/date reviews](docs/research/ncaafb/WEEK13_PRIMARY_BATCH17_20261217.md) corroborate all3 saved scores and identify3 TBD Central-date conflicts:Coastal Carolina@James Madison,Louisiana Tech@Georgia Southern,Louisiana@Georgia State officialNov28 versus retainedNov27CT. Cumulative supplement coverage51/69:51 score matches,zero score conflicts,13 date-concordant/38 conflicting rows;18 not yet reviewed. Louisiana's explicit1PM CT/2PM ET schedule agrees with Georgia State's preview datedNov23 and converts to Nov28 19:00UTC;current pages do not authenticate historical capture or original feature/quote timing. Unlabelled actual clocks remain unconverted.

Original/member/prior hashes,planned exclusion/order,exact identities/scores,Central dates,cumulative51-ID/counts,two scheduled-zone conversions and next3 checks pass. Documentation/evidence only;zero timing-qualified/performance/prospective admissions or model/operational/import changes. Broad statuses and independent forecast-chronology/outcome-receipt/native-ledger/provider/Challenger2 blockers unchanged. Standing all-model detailed run reporting remains present in docs/handoff/MODEL_ANALYSIS_REPORTING.md.

- [x] Week13 primary outcome batch18:review next3 retained rows401871102 Marshall@UL Monroe,401871103 Southern Miss@Old Dominion,401858540 Michigan@Ohio State against official date/orientation/final sources;append cumulative IDs/conflicts excluding prior51,retain original clocks/source classification provenance and independent forecast-timing gates. No fixed61 repetition,evaluator-ledger replacement or model fitting.


## Week13 primary batch18 — 2026-12-17

[Next3 official final/date reviews](docs/research/ncaafb/WEEK13_PRIMARY_BATCH18_20261217.md) corroborate all3 saved scores. Marshall@UL Monroe and Southern Miss@Old Dominion officialNov28 conflict with retained TBD Nov27CT;Michigan@Ohio State agrees with retained non-TBD Nov28CT. Cumulative supplement coverage54/69:54 score matches,zero score conflicts,14 date-concordant/40 conflicting rows;15 not yet reviewed. Marshall's explicit1PM ET/noonCT and Southern Miss's noonCT schedules convert to Nov28 18:00UTC;current earlier-dated previews do not authenticate historical capture or original feature/quote timing. Southern Miss's official-hosted AP recap is syndicated corroboration,not a second independent primary report.

Original/member/prior hashes,planned exclusion/order,exact identities/scores,Central dates,cumulative54-ID/counts,scheduled-zone conversions and next3 checks pass. Documentation/evidence only;zero timing-qualified/performance/prospective admissions or model/operational/import changes. Broad statuses and independent forecast-chronology/outcome-receipt/native-ledger/provider/Challenger2 blockers unchanged. Standing all-model detailed run reporting remains present in docs/handoff/MODEL_ANALYSIS_REPORTING.md.

- [x] Week13 primary outcome batch19:review next3 retained rows401866474 Central Michigan@Ball State,401866475 Massachusetts@Bowling Green,401870804 Kennesaw State@Western Kentucky against official date/orientation/final sources;append cumulative IDs/conflicts excluding prior54,retain original clocks/source classification provenance and independent forecast-timing gates. No fixed61 repetition,evaluator-ledger replacement or model fitting.


## Week13 primary batch19 — 2026-12-17

[Next3 official final/date reviews](docs/research/ncaafb/WEEK13_PRIMARY_BATCH19_20261217.md) corroborate all3 saved scores and retained non-TBD Nov28CT dates:Central Michigan@Ball State,Massachusetts@Bowling Green,Kennesaw State@Western Kentucky. Cumulative supplement coverage57/69:57 score matches,zero score conflicts,17 date-concordant/40 conflicting rows;12 not yet reviewed. Ball State's explicit noonET and WKU's noonCT scheduled conversions match retained17:00/18:00UTC. Massachusetts source3:30PM schedule/3:32PM actual displays lack zones;retained17:00UTC remains unchanged and exact clock concordance unresolved. Current earlier-dated pages authenticate no historical feature/quote capture.

Original/member/prior hashes,planned exclusion/order,exact identities/scores,Central dates,cumulative57-ID/counts,scheduled conversions/equality and next3 checks pass. Documentation/evidence only;zero timing-qualified/performance/prospective admissions or model/operational/import changes. Broad statuses and independent forecast-chronology/outcome-receipt/native-ledger/provider/Challenger2 blockers unchanged. Standing all-model detailed run reporting remains present in docs/handoff/MODEL_ANALYSIS_REPORTING.md.

- [x] Week13 primary outcome batch20:review next3 retained rows401871063 Liberty@Missouri State,401871082 Sam Houston@Florida International,401871083 New Mexico State@Middle Tennessee against official date/orientation/final sources;append cumulative IDs/conflicts excluding prior57,retain original clocks/source classification provenance and independent forecast-timing gates. No fixed61 repetition,evaluator-ledger replacement or model fitting.

## December 18, 2026 — Week 13 completed and first paired two-week diagnostic

[Evidence and methods](docs/research/ncaafb/TWO_WEEK_REVIEW_20261218.md). Batches 20–23 completed together, excluding the first 57. All 69 scores match official sources. 41 schedule dates conflict (40 TBD), but all 50 quoted board dates match. Week 12 plus Week 13 now have 130 reviewed finals. No new timing-qualified games.

Shadow V3 versus the paired key-aware market on 111 games has three-way log gain +0.00296 (95% within-week game bootstrap −0.00267 to +0.00853). Week 13 reversed Week 12. Positive research sides went 9–6. No promotion or operational change. B1–B5 and B8 remain partial, B6 and B7 pending. Ten focused tests and deterministic replay passed. The overnight task now follows the live branch.

- [x] All 50 Week 13 Shadow vectors reproduced from raw slopes and paired prices. The [historical push support audit](docs/research/ncaafb/TWO_WEEK_REVIEW_20261218.md#whole-number-spreads) found two pushes in 66 whole lines in the original 142-game holdout, both at 3 or 7. Zero holdout quote, scoring or start clocks. Twelve focused tests now pass.
- [ ] Check the next scheduled report and screen new pregame evidence. If none is admissible, follow up the separate Dec 18 postseason research receipt and archived prediction ledger on the bowl branch. Verify whether any original timestamped forecasts, paired benchmarks and outcome-only records can be joined within their own release domain. Keep these separate from regular-season V3. If inputs remain unavailable, report exact missing paths and preserve the frozen release.


## Night beginning December 18 — opening checkpoint

[Nightly plan](docs/research/ncaafb/NIGHT_20261218.md) recorded before analysis. [Postseason recovery and reproduced audit](docs/research/ncaafb/POSTSEASON_RECOVERY_20261218.md) completes N18-1 and N18-2a. Original Drive receipt/parameters/training/holdout/schedules match declared hashes. All119 test predictions and outcomes match, with zero maximum error. Three tests/four rejection scenarios pass. Candidate margin MAE13.1868 vs13.5321, total14.0693 vs13.8962, win Brier.243390 vs.244856. Expected55.64 away wins vs46 actual. Descriptive high-probability band has6/16 wins vs10.61 expected. No prospective games or operational change. All broad B1–B5/B8 statuses remain Partial, B6/B7 Pending.

- [x] N18-1 Recover original postseason receipt, held-out predictions and pinned outputs.
- [x] N18-2a Reproduce119 predictions/outcomes and season calibration diagnostics.
- [ ] N18-2b Recover .local_archive/NCAAFB_R13_MODEL_ONLY_GITHUB_IMPORT.zip (01d618…247) plus source response/receipt pairs and independently reproduce the archived feature inputs without fitting. If unavailable, advance declared season calibration uncertainty. Keep N18-3 pregame screening open.


## December 18, 23:00 Central — N18-2b source and feature parity

[Full evidence](docs/research/ncaafb/POSTSEASON_FEATURE_PARITY_20261218.md). Exact model-only R13 archive recovered and hash verified. All160 original source response/receipt pairs validated. Ten regenerated schedules are field-identical to saved Windows CSVs (CRLF/LF byte distinction retained). All393 inputs match:274 training/119 holdout, maximum feature error1.60e−13. No candidate fitting or new evaluation games. Four focused tests pass, full result JSON byte-identical on replay. Independent historical capture remains unresolved. B1–B5/B8 Partial, B6/B7 Pending.

- [x] N18-2b Recover and validate exact source-to-feature chain.
- [ ] N18-2c Quantify the original win calibration gap by held-out season, with uncertainty and leave-one-season-out sensitivity. Preserve all119 games and original bins, no optimized thresholds or refit. Keep N18-3 pregame screening open.


## December19 midnight — N18-2c calibration uncertainty

Continuing the night beginning December18. [Evidence and methods](docs/research/ncaafb/POSTSEASON_CALIBRATION_UNCERTAINTY_20261219.md). On119 original held-out games, overprediction remains+8.10pp, with within-season paired bootstrap95%[−.64,+16.69]pp. All three seasons have positive point gaps. Leaving out2025 reverses Brier gain to−.006515 over80 games. The original high band has1/6,3/7,2/3 wins by season. No refit or prospective admission. Five tests and deterministic replay passed. Broad statuses unchanged.

- [x] N18-2c Season calibration uncertainty, preserved bins and leave-one-season-out sensitivity.
- [ ] N18-2d Audit neutral-site and homeAway metadata and matchup composition for the same119 original postseason events, establishing classification coverage before segmented calibration. Preserve unknowns, outcomes and fixed bins. No threshold optimization or refit. Continue N18-3 pregame screening.


## December19,01:00 Central — N18-2d site/orientation composition

Continuing the December18 night plan. [Full evidence](docs/research/ncaafb/POSTSEASON_SITE_COMPOSITION_20261219.md). All119 source/schedule homeAway and neutral flags agree.108 neutral games have candidate/base Brier.251525/.245449;11 non-neutral games.163520/.239040. The non-neutral stratum carries the pooled Brier point gain. All16 high-probability forecasts are source-neutral. Two source-site/venue correspondences retained as review cases; no labels corrected. Six tests and exact replay pass, zero new prospective admissions. Broad statuses unchanged.

- [x] N18-2d Site metadata/orientation coverage and descriptive segment calibration.
- [ ] N18-2e Audit site and nominal orientation composition in274 original training games against119 holdout games, using fixed source metadata and parameters to assess baseline population shift. No refit or chronological calibration claim. Continue N18-3 pregame screening.


## December19,02:00 Central — N18-2e training/holdout composition

Continuing December18 night. [Full evidence](docs/research/ncaafb/POSTSEASON_TRAIN_HOLDOUT_COMPOSITION_20261219.md). All393 source/schedule site and orientation matches verified. Neutral share falls96.35% to90.76%. Training-rate standardization reference47.01% vs47.45% training/38.66% observed holdout. Mix contribution−.432pp, within-site−8.358pp; both conditional intervals include zero. Non-neutral mean away SRS difference changes−2.18 to−9.37. Fixed holdout AUC.5435 neutral/.9167 non-neutral (11 games/3 wins), descriptive. No new training predictions or fit. Six tests/exact replay passed. Broad statuses unchanged.

- [x] N18-2e Observed training/holdout site composition and baseline standardization.
- [ ] N18-2f Quantify uncertainty/season sensitivity for fixed neutral-site win discrimination and compare with archived SRS ordering as an outcome-only benchmark. No tuning or refit. Continue N18-3 pregame screening.


## December19,03:00 Central — N18-2f neutral discrimination

Same December18 night. [Full evidence](docs/research/ncaafb/POSTSEASON_NEUTRAL_DISCRIMINATION_20261219.md). On108 neutral held-out games (43 wins/65 losses), fixed candidate AUC.543470 [.432916,.651887], SRS.541682, paired gain+.001789 [−.003220,+.007156]. Candidate improves10 and worsens5 of2795 dependent win/loss comparisons. Omitting2025 reverses point gain. Six focused tests, independent U-statistic check and exact replay pass. No new forecasts or prospective admission. Broad statuses unchanged.

- [x] N18-2f Neutral-site rank uncertainty and season sensitivity against archived SRS.
- [ ] N18-2g Audit original119-game held-out margin and total residuals by source site and season, paired against SRS/PFPA with uncertainty. No refit, new probabilities or model changes. Continue N18-3 pregame screening.


## December19,04:00 Central — N18-2g point residuals

Same December18 night. [Full evidence](docs/research/ncaafb/POSTSEASON_POINT_RESIDUALS_20261219.md). Neutral margin MAE gain+.6418 [−.0127,+1.2726], non-neutral−2.5661 [−4.0826,−1.1591]. Total candidate gains negative for both groups (−.0756/−1.1299). Neutral margin worsens in2025; removing the2023 non-neutral outlier does not restore that subgroup gain. Five tests, exact stored-loss reconciliation and byte-identical replay passed. No new forecasts or prospective admissions. Broad statuses unchanged.

- [x] N18-2g Site/season margin and total residuals against original baselines.
- [ ] N18-3a Recover original2026 postseason forecast/receipt archives, particularly20261218T200049Z_e77ffa13 documented by the adjacent refresh handoff. Inspect original identities, quote/feature/forecast clocks and outcome-only coverage. No live line refresh, reconstructed historical forecasts or automatic admission. Record exact missing artifacts. Same December18 night plan.


## December19,05:00 Central — N18-3a archived2026 forecast receipts

Same December18 night. [Full evidence](docs/research/ncaafb/POSTSEASON_2026_RECEIPT_RECOVERY_20261219.md). Recovered original run20261218T200049Z_e77ffa13 and linked raw capture. Fifteen selected forecast file hashes, native response hash and250 unique quote IDs reconcile to418 offered model rows. Preserve420 rows:71 vectors (70 Shadow/1 OU) over35 confirmed games,276 no-probability and73 unscored rows. Recorded scoring precedes all35 starts; feature receipt remains retrospective, no new validated prospective/performance admission. Six paper rows represent opposite sides of3 games. Dec15 origin folder located. Five tests/exact replay passed. Broad statuses unchanged.

- [x] N18-3a Recover original2026 forecast/capture and audit identity, clock and coverage lineage.
- [ ] N18-3b Authenticate Dec15 v4 original receipt and six linked paper sides, preserving exact forecast/quote clocks, lines/prices and physical-game deduplication. Report missing native capture/dependency evidence. No actual cash inference. Close with a once-counted reconciliation of the December18 night plan.


## December19,06:00 Central — December18 night close

[Paper-origin audit and overnight reconciliation](docs/research/ncaafb/POSTSEASON_PAPER_ORIGIN_CLOSE_20261219.md). N18-3b matches all6 saved paper sides to3 Dec15 physical-game forecasts,42 value fields and native prices. Recorded score22:45:02UTC precedes each linked start; feature receipt remains retrospective. Five closing tests pass, exact replay.45 focused test methods reported across nine checkpoints; no full application-suite claim. All eight earlier checkpoints completed with verified commits. No missed/failed checkpoint identified for this night.

Opening priorities reconciled: original sources recovered,393 feature inputs reproduced (274 train/119 holdout),119 predictions/outcomes independently reproduced, calibration/site/mix/rank/point diagnostics completed, and Dec18 forecast/capture plus Dec15 paper origins authenticated. These are overlapping diagnostics, not additive validation samples. Zero new independently qualified prospective/performance admissions. Broad B1–B5/B8 Partial, B6/B7 Pending. No promotion or operational change.

- [x] N18-3b Authenticate original Dec15 v4 receipt and six paper-side links.
- [x] Close the December18 night plan with once-counted results, evidence and blockers.
- [ ] Recover Dec15 actual-phase schedule SHA256456f8dfae41886df54a564dcc1119ef291bd20af220daf17e7f0f8c1393ea580 and raw final-source receipts; check independent timing for preserved forecast inputs. Continue new pregame evidence screening without line retrieval or retrospective forecast replacement.


## Night beginning December19 — opening source-lineage checkpoint

[Night plan](docs/research/ncaafb/NIGHT_20261219.md) recorded before analysis. [Exact Dec15 schedule/source audit](docs/research/ncaafb/DEC15_ACTUAL_PHASE_LINEAGE_20261219.md) recovers hash456f8d…580 and35 receipt-matching raw responses.819 identities preserved. Compatibility alters only58 season_type cells, preserving every actual phase separately.76 prior-event sources match152 saved score fields; all48 targets retain blank scores. Raw observations are15m46s after declared cutoff.44 retained/source starts differ, all still before cutoff. Five focused tests and byte-identical replay pass. No new model/performance/prospective admission.

- [x] N19-1 Recover exact actual-phase schedule and original raw source receipts.
- [x] N19-2a Reconcile original phase/input/source fields and retained clocks.
- [x] N19-2b Independently reproduce48 Dec15 target feature rows from exact compatibility input and R13 archive, checking raw slope/PFPA/Z and feature receipt counts without fitting. Keep prior historical393-row replay closed. Continue N19-3 new pregame evidence screening.


## December19,23:00 Central — N19-2b and new-packet feature drift

[Feature replay and attribution](docs/research/ncaafb/DEC15_FEATURE_PARITY_AND_DRIFT_20261219.md). Same December19 night plan. Exact Dec15 R13 replay matches48 target rows/144 numeric cells, maximum error5.96e-14 and full431-row receipt. Original strict timing rejects later-observed input. New Dec19 run20261219T130003Z_c48912d6 recovered11 selected files,10 payload hashes and4 source-receipt hashes match. Its823-row input adds4 Week13 games to819 retained IDs. Fixed code reproduces48 new target features; deleting those4 additions restores original48 values (max5.85e-14). Slopes/Z change48/48,PFPA6/48; source capture follows retained Dec15 cutoff. Retained clocks are preserved;65 start strings/44 instants differ.

Twelve focused tests and three byte-identical JSON replays pass. An initial incorrect unchanged-PFPA test expectation was corrected after independent CSV inspection. No probability fitting, new performance games or prospective admission. Full application suite not claimed. Broad B1–B5/B8 Partial,B6/B7 Pending. Standing detailed reporting remains in docs/handoff/MODEL_ANALYSIS_REPORTING.md.

- [x] N19-2b Original48 Dec15 target feature/receipt parity.
- [x] N19-3a Discover and screen saved Dec19 pregame packet.
- [x] N19-3b Attribute feature drift to4 added prior games under fixed R13 code; preserve later-capture limitations.
- [x] N19-3c Recover original Dec19 all.csv,frozen_output.json,event_audit.json and native capture20261219T130007Z_7bc66d. Audit forecast/support/quote IDs and exact feature/quote/score/start chronology, retaining48 cohort/39 board/34 receipt-scheduled/35 confirmed denominator distinctions. No live lines, inferred probabilities, retrospective replacement forecasts or canonical-ID overwrites. N19-4 overnight reconciliation remains pending.


## December20 midnight — N19-3c native quote/forecast audit
Same night beginning December19. [Original forecast/native audit](docs/research/ncaafb/DEC19_FORECAST_NATIVE_20261220.md) verifies390 rows against234 native quotes/39 offered events, original raw body and receipt hashes.69 vectors (68 Shadow/1 OU) cover34 confirmed listed games;268 rows have no probability,53 remain unscored.35 confirmed cohort games include unlisted BYU–Georgia. All390 recorded quote/receipt/score/start chains pass;34 confirmed starts match retained ESPN starts. Retrospective feature cutoff persists, zero new performance/prospective admission.

Safe frozen-to-ledger reconciliation identifies140 explicit enrichment fields across50 pending-opponent rows (50 odds/40 lines/50 statuses), all still unscored with blank probabilities; remaining safe fields agree. Six focused tests and byte-identical replay pass. No probability recomputation, fitting, outcomes, cash inference, modeldata or authority changes. Broad statuses unchanged.

- [x] N19-3c Original Dec19 forecast/support/native quote/clock lineage.
- [x] N19-3d Inspect pinned R13 probability definitions and archived feature-to-forecast mappings; independently reproduce69 supported Dec19 vectors without fitting, gate expansion, missing-value substitution or scorer entry-point side effects. Preserve321 remaining rows and original authorization; report exact missing dependencies. N19-4 closing reconciliation remains pending.


## December20,01:00 Central — N19-3d supported probability replay
Same December19 night. [Replay evidence](docs/research/ncaafb/DEC19_PROBABILITY_REPLAY_20261220.md) independently reproduces69 saved vectors/207 cells:68 Shadow vectors over34 physical games max error2.22e-16;1 legacy half-point Under vector exact. All321 missing-probability rows untouched. Original R13 archive/source and three frozen dependency hashes verified.32 whole-line Shadow vectors retain push probabilities. Six focused tests and byte-identical replay pass. Scratch originals recovered from saved Library/Drive after maintenance. No fitting, expanded gates, new performance/prospective admission or operational changes. Broad statuses unchanged.

- [x] N19-3d Reproduce69 supported Dec19 vectors from pinned original probability definitions.
- [x] N19-3e Quantify fixed-Dec19-quote Shadow probability sensitivity to Dec15 versus Dec19 raw slope inputs for the same34 supported games. Recover original Dec15 features, retain frozen parameters/quotes/forecasts, and label counterfactual retrospective source sensitivity. No outcomes, recalibration, refit, gate expansion or prospective replacement. N19-4 overnight reconciliation remains pending.


## December20,02:00 Central — N19-3e fixed-quote feature sensitivity
Same night beginning December19. [Probability sensitivity](docs/research/ncaafb/DEC19_FEATURE_PROBABILITY_SENSITIVITY_20261220.md) compares original Dec15/Dec19 raw slopes at fixed Dec19 quotes for34 supported Shadow games. Mean absolute away-cover change0.048617pp,median0.020278pp,max0.572845pp (Stanford–Oregon State). Three games exceed0.1pp,one0.5pp,none1pp; whole/half-point mean absolute changes0.076857/0.023515pp. Max push change0.000643pp. Current saved-vector parity2.22e-16;321 missing rows unchanged. Six focused tests and byte-identical replay pass. Counterfactual retrospective sensitivity only;zero outcome/performance/prospective additions or operational changes. Broad statuses unchanged.

- [x] N19-3e Fixed-Dec19-quote probability sensitivity to original feature endpoints.
- [x] N19-3f Decompose individual/joint effects of4 added prior games using all16 inclusion subsets, same34 quote pairs and frozen feature/Shadow mathematics. Recover exact Dec19 model_input.csv/hash;preserve phase/cutoff/original forecast authority. Deterministic source attribution only;no outcomes,refit,promotion or live lines. N19-4 overnight reconciliation remains pending.


## December20,03:00 Central — N19-3f four-game source attribution
Same December19 night. [All16 subset analysis](docs/research/ncaafb/FOUR_GAME_SOURCE_ATTRIBUTION_20261220.md) reconstructs819–823 input/431–435 feature rows and544 dependent game vectors on the same34 fixed quote pairs. Source mean absolute away-cover Shapley contributions:Boise–Colorado State0.004833pp,Oregon State–Fresno0.038096pp,Texas State–Utah State0.016412pp,San Diego State–Washington State0.002642pp. Contributions can cancel. Oregon State–Fresno supplies−0.569582pp of Stanford–Oregon State's−0.572845pp endpoint change. Max joint-minus-singletons interaction0.001368pp;efficiency residual8.67e-19. Endpoint feature parity<5.86e-14;current saved probability parity<6.11e-16. Six focused tests and full deterministic replay pass. Zero new performance/prospective admissions or operational changes; broad statuses unchanged.

- [x] N19-3f Individual/joint attribution across all16 source-inclusion subsets.
- [x] N19-3g Decompose original raw-slope probability contribution versus the same frozen key-aware market anchor at zero slope shift on34 fixed Dec19 quote pairs;compare magnitude with measured source sensitivity. Preserve push treatment,near-zero states,original forecasts and all authority. Retrospective fixed-parameter diagnostic only;no calibrated uncertainty,eligibility change,outcomes or refit. N19-4 overnight reconciliation remains pending.


## December20,04:00 Central — N19-3g market-anchor decomposition
Same December19 night. [Fixed34 anchor analysis](docs/research/ncaafb/SHADOW_MARKET_ANCHOR_20261220.md) finds mean absolute current slope contribution0.552956pp versus source change0.048617pp. Median per-game source/contribution ratio6.56%. Source change exceeds current contribution in3/34 games;2 direction reversals relative to anchor (Baylor–Missouri,Stanford–Oregon State). All3 cases are whole-point. Anchor decisive no-vig identity error<3.86e-14,current saved error2.22e-16. Six tests,near-zero states and exact replay pass. Within-model retrospective decomposition only;no independent market-performance or uncertainty claim,new outcome/prospective evidence or authority change. Broad statuses unchanged.

- [x] N19-3g Frozen slope contribution versus same key-aware zero-shift market anchor.
- [x] N19-3h Screen newly saved Dec20 original NCAAFB packets and independent feature/training receipts in connected daily/source archives and saved project files. Only new original evidence;no repeated completed audits or inferred historical possession. Record exact search coverage/missing evidence and prepare once-counted6AM reconciliation. N19-4 overnight close remains pending.


## December20,05:00 Central — N19-3h new-source screen and manual export
Same December19 night. [Bounded search/manual export audit](docs/research/ncaafb/MANUAL_EXPORT_SCREEN_20261220.md) checks4 daily folders,40 source files,59 native-capture folders and documented Drive/Library title queries. NoDec20 packet or independent timing receipt located within bounds; broader Library retry returns100 at cap and surfaces previously unexamined Dec19 manual CSV/JSON.400 rows/40 labels,81 populated probabilities (80 Shadow/1 totals),319 missing.35 Listed labels/71 populated rows;5 If played/10 populated Shadow rows.7600 safe fields match across exports. Manual prices explicitly time-unverified;selected exports lack exact UTC/identity receipt fields. Five focused tests and byte-identical replay pass; no numerical model replay,new outcome/prospective admission or authority change. Broad statuses unchanged.

- [x] N19-3h New-source/timing screen and newly located manual export integrity/coverage.
- [x] N19-3i Replay80 manual Shadow vectors and1 totals scalar/gate from their own stored inputs and pinned original definitions. Preserve70 Listed/10 If played Shadow vectors,319 missing rows and unknown timing/identity. No feature-lineage/prospective claim or native-time substitution. Then complete once-counted6AM reconciliation;N19-4 close pending.


## December20,06:00 Central — December19 overnight close
[Manual replay and full-night reconciliation](docs/research/ncaafb/MANUAL_REPLAY_OVERNIGHT_CLOSE_20261220.md) reproduces all81 populated manual rows/243 win,push,EV cells exactly (80 Shadow/1 totals),preserving70 Listed/10 If played Shadow rows and319 missing rows. Five closing tests/exact replay pass. Opening plan and8 prior checkpoint commits retrieved/SHA-matched;9 checkpoints/57 focused test methods recorded once. No missed/failed/unverified prior checkpoint identified. Connector lacks parent lists;no separate ancestry-API assertion. No full-suite/CI-pass claim.

Night priorities complete within scope:original819-row source/phase chain and48 feature targets;native390-row/69-vector quote/model chain;34-game fixed-quote sensitivity/all16 source subsets/anchor diagnostics;manual400-row export and81-row replay. Mean source effect0.048617pp,max0.572845pp;2 anchor-direction reversals. Overlapping cohorts/counterfactuals are not additive validation samples. Zero new outcome/prospective/cash evidence;all timing/domain limitations and broadB1–B5/B8 Partial,B6/B7 Pending remain.

- [x] N19-3i Manual81-row numerical replay with missing/conditional/timing states preserved.
- [x] N19-4 December19 night once-counted reconciliation and closing evidence/tests/sync checkpoint.
- [ ] Carry-forward:recover related manual XLSX/HTML and original writer/input receipts;map stored features/matchup identity to checksum-pinned source inputs and inspect explicit timing evidence. Preserve35 Listed/5 If played,319 missing probabilities and unknown observation times;no metadata-as-capture or native-clock substitution. Screen newly saved originalDec20 packets separately. No operational authority change.


## December20 night opening — manual formats and raw-feature lineage
[Night plan](docs/research/ncaafb/NIGHT_20261220.md) recorded before analysis at7d0021f074365fe983705b2d04dc45ef837751f1. [Opening evidence](docs/research/ncaafb/MANUAL_RELATED_LINEAGE_20261220.md) recovers original XLSX/HTML,with400rows each and7600/9200 safe field comparisons matching manual JSON. All40 labels uniquely join original Dec15 after rank/whitespace cleanup;slopes match<4.35e-14,PFPA exact. All40 Z values differ,max0.000487129. Manual implied scale2.2823689481335143 versus original2.28339405356292. Predefined423-row displayed-target candidate gives2.304236247238529 and is rejected. Writer/timing receipt not located in bounded title/name searches. Six focused tests and two exact JSON replays pass;no new performance/prospective or authority change.

- [x] N20-1a Original related XLSX/HTML recovery and safe-field parity.
- [x] N20-2a Exact-label/raw slope/PFPA lineage.
- [ ] N20-1b/N20-2b Recover original writer/reference population and receipts;verify documented Z recipe against manual scale,without fitted substitution or original-Z overwrite.423-row candidate is not an explanation. If blocked,advance newDec20 source screen.
- [ ] N20-3 Screen newly saved originalDec20 packets/independent timing evidence.
- [ ] N20-4 Continue checkpoint evidence/tests/sync and6AM once-counted reconciliation.

## December20,23:00 Central — N20-3a newly saved archive screen

Same night beginning December20; checkpoint analysis completed at23:10 Central (December21 05:10UTC). Parent698a6a2984942dce27684f264d61e74ce0b03de1. [Archive evidence](docs/research/ncaafb/NEW_ARCHIVE_SCREEN_20261220.md). Extended bounded writer/reference searches did not recover the manual normalizer; advance independent N20-3 as already planned. Newly visible daily root entries now include Dec20 and separate Phase6/7 packets. Exact Dec20 receipt binds4 selected payloads:350 rows/35 event IDs,71 populated vectors(70 frozen Shadow/1 existing OU),276 no-probability,3 unscored.48 features are byte-identical to Dec19. Separate unreviewed P7 lock binds204 contracts/34 event IDs and calibration artifact;408 stored raw/calibrated vectors satisfy bounds/sums. All204 recorded quote/receipt/base-score/candidate-score/seal/start orders pass;34 review states remain pending. This is stored metadata/integrity evidence,not independent possession or model/training/native-capture verification.33 event IDs overlap;Texas–Wake Forest has conflicting provider IDs and is not merged. Zero new performance games,prospective admissions or model fits.

Five focused tests,including6 receipt/payload corruption subcases,pass;deterministic JSON replay byte-identical. Safe aggregates,source manifest and isolated audit utility retained. No full-suite/CI-pass claim. No changes to original probabilities,gates,tiers,sizing,operational authority or modeldata. BroadB1–B5/B8 Partial,B6/B7 Pending.

- [x] N20-3a Recover newly saved Dec20 daily/P7 lock/review payloads;verify selected hash bindings,coverage and recorded clocks without adopting reported performance.
- [ ] N20-1b/N20-2b Manual writer/reference-population receipt remains unresolved;retry only newly identified original evidence,without fitting a replacement scalar.
- [ ] N20-4 Continue checkpoints and6AM once-counted reconciliation. No missing/failed checkpoint identified so far this night;future hourly/closing runs not yet verified.
- [ ] N20-3b NEXT:recover exact P7 code,linked P6 model/receipt and native capture20261220T034307Z_5c3efd;verify dependency identity,feature/training/quote/seal lineage read-only. Recover P7 referenced training bytes where available. Resolve Texas–Wake Forest provider crosswalk before an outcome join. Keep prior paired analyses closed and recorded probabilities unchanged. Daily capture20261220T130010Z_3a589b remains a separate pending audit.

## December21,00:00 Central — N20-3b1 exact dependencies/native prices

Same night beginning December20,parent30c1f9f7a4ed954985b30396fbd70ad67561c3d5. [Dependency audit](docs/research/ncaafb/P7_DEPENDENCY_NATIVE_20261221.md). Recovered23 selected saved originals. P7 lock matches P6 model916c190…461 and verified receipt03804f…257;parent receiptfd46d8…491 and3 selected parent payloads bind48 features/823 inputs.6 native response bodies pass hashes,lengths and Date/Age checks. All204 committed contracts/34 IDs match original native IDs,prices,lines,starts and source clocks. Stored model has2851 unique support keys across2015–2019/2021–2022,weeks8–16;construction/timing unverified. Earlier same-label receipt differs in3 code and3 output hashes despite identical model bytes;do not substitute it.

Six focused tests,5 dependency corruption subcases and byte-identical replay pass. Initial EVEN price-token parsing issue corrected with tested EVEN=+100 equivalence;original bytes unchanged. No full-suite/CI-pass claim. Zero new outcome/prospective admissions. B1–B5/B8 Partial,B6/B7 Pending. No probability,model,authority or cash changes.

- [x] N20-3b1 Recover and bind exact P6 model/receipt,parent selected dependencies and204 native quotes.
- [ ] N20-1b/N20-2b Manual writer/reference-population receipt remains unresolved.
- [ ] N20-4 Continue checkpoints/tests/sync;6AM once-counted reconciliation pending.
- [ ] NEXT N20-3b2 Recover exact checksum-named P6/P7 source code and P7 training dependency bytes;inspect construction before new model-math replay. Preserve distinct execution receipts. If source code remains unrecovered,advance separate saved daily capture20261220T130010Z_3a589b audit. No new fitted substitute,probability imputation,live lines or repeated paired analyses. Texas–Wake Forest provider crosswalk and independent temporal attestation remain open.

## December21,01:00 Central — N20-3c daily native-source audit

Same December20 night,parent8acccaeed46545d211fd53ab364c09ba70cb942c. [Full daily evidence](docs/research/ncaafb/DEC20_DAILY_NATIVE_20261221.md). N20-3b2 new bounded GitHub/default-branch,Drive andLibrary hash/input-name searches did not recover source/training bytes;advance planned daily-native fallback.11 saved capture files recovered.4 raw bodies pass hashes,lengths and Date/Age clocks;210 extracted quotes and all350 model rows/35 event IDs match native keys/values and recorded prestart chains.279 missing-probability rows preserved;71 populated rows unchanged. All350 select attempt0004 snapshot13:00:04UTC. All4 attempts span12:55:06–13:00:04(298sec);manifest zero-skew selected-board summary must not be applied to all attempts. No manifest/source overwrite or implementation-defect claim.

Five focused tests,2 payload-corruption subcases and byte-identical replay pass. No full-suite/CI-pass claim. Zero new outcome/prospective admissions or model/authority/cash change. B1–B5/B8 Partial,B6/B7 Pending.

- [x] N20-3c Exact saved daily quote/source/clock audit,with selected-versus-all-attempt timing populations explicit.
- [ ] N20-1b/N20-2b Manual writer/reference-population receipt remains unresolved.
- [ ] N20-3b2 Source code/training construction remains unresolved;no fitted replacement.
- [ ] N20-4 Continue checkpoints/tests/sync and6AM once-counted close.
- [ ] NEXT N20-3b3 Inspect original saved P7 legacy.txt,golden.txt,evaluation.json for exact code/training dependency locations/provenance. Do not adopt/rerun their reported paired performance. Recover only exact hash-matching sources if found;otherwise record precise blockers and continue independent new evidence. Independent temporal attestation and Texas–Wake Forest crosswalk remain open.

## December21,02:00 Central — N20-3b3 provenance inspection and diagnostic plan

Same December20 night. Saved P7 legacy.txt,golden.txt,evaluation.json recovered and inspected for dependency provenance. Evaluation hash matches P7 lock;none contains64-hex source/training hashes or source-code locations. Golden report describes November2 fixture NCAAFB_20261102,not a P7-specific test;legacy transcript reports227 historical tests,not tests executed this run. These reports are not adopted as independent P7 validation.

Plan addition N20-3b4 before analysis:using only pinned original forward.csv and lock,quantify stored calibrated-minus-raw win/push/loss displacement by market on34 event IDs/204 contracts. Include all stored pairs;no probability filling,model fitting,source-code reconstruction,outcome scoring or eligibility change. Baseline is each exact same-quote raw stored vector. Check complementary opposing sides/push coherence and describe magnitudes with mean/median/max,not confidence intervals for predictive benefit. Expected deliverable:aggregate displacement/coherence tables,exact evidence,isolated audit/tests. Missing code/training/timing continues to block validation,not this explicitly retrospective prediction-only diagnostic. All existing frozen authority remains unchanged.

## December21,02:00 Central — N20-3b3 provenance and N20-3b4 stored displacement

Same December20 night;diagnostic plan recorded before calculation at25d9bce3cffeb353a41a7af836097f0e93ff33cc. [Full evidence](docs/research/ncaafb/P7_STORED_DISPLACEMENT_20261221.md).3 saved reports inspected:evaluation hash matches lock;none supplies original code/training hashes or locations. Golden fixture isNov2/9 outputs;legacy227-test transcript is historical reporting,not this run's validation. No old performance metrics adopted.

On original204 contracts/34 IDs,use canonical AwayML/AwaySpread/Over to avoid side double-counting. Mean absolute raw→calibrated win shift0.802137/0.641976/2.386536pp;max2.068979/2.037667/4.748653pp.29/34Total canonical shifts exceed1pp. Opposite-side win/loss/push residual0 inboth states. Fixed stored-vector diagnostic only;no model math,accuracy,refit or new outcome/prospective admission.5 focused tests,2 corruption subcases and exact replay pass. Full-suite/CI-pass not claimed. BroadB1–B5/B8 Partial,B6/B7 Pending.

- [x] N20-3b3 Saved report dependency/provenance inspection.
- [x] N20-3b4 Same-quote stored calibration displacement/coherence diagnostic.
- [ ] N20-1b/N20-2b Manual writer/normalization receipt andN20-3b2 exact source/training construction remain unresolved.
- [ ] N20-4 Continue checkpoints and6AM once-counted reconciliation.
- [ ] NEXT N20-3b5 Check necessary storedML/Spread nesting constraints on34 exact IDs,raw/calibrated separately,at original signed spreads andpush conventions. Structural retrospective diagnostic only;no model repair,new probabilities,accuracy claim or operational authority. Continue source/training recovery when new evidence appears.

## December21,03:00 Central — N20-3b5 necessary ML/Spread nesting

Same December20 night,parent9db0777781152f45787c591ef1a570c8d9634884. [Full nesting evidence](docs/research/ncaafb/P7_ML_SPREAD_NESTING_20261221.md). Original34 IDs/68 canonical AwayML/Spread contracts,raw/calibrated separately.12negative/22positive handicaps,18integer/16half lines. Bothstates0/34 violations at1e-10 probability tolerance. Median slack10.197366→10.368017pp;minimum approximately0 inUSC−1–OleMiss. Push-aware containment passes;cal residual−1.39e-15pp is floating-point scale. Necessary event nesting only,not full joint oraccuracy validation. Zero new outcome/prospective evidence.7 focused tests,2 corruption subcases,independent enumerated-margin oracle andexact replay pass. No full-suite/CI-pass claim orauthority changes.

- [x] N20-3b5 Stored raw/calibrated ML/Spread necessary nesting with push mass.
- [ ] N20-1b/N20-2b manual writer/reference receipt andN20-3b2 exact source/training construction remain unresolved.
- [ ] N20-4 Continue checkpoints/sync and6AM once-counted close.
- [ ] NEXT N20-3b6 Inspect connected development branch inventory/source-package pointers for exact hash-named P6/P7 source/training originals,beyond prior default-branch-only searches. No branch mutations orapplication changes. If no source lead emerges,advance integer-lattice/push-support structural checks on fixed stored vectors;no new fitted implementation,joint-feasibility certification oraccuracy claim. Independent timing/Texas–Wake Forest crosswalk remain open.

## December21,04:00 Central — N20-3b6 branch sources and training populations

Same December20 night,parent9078fb9d39d1306706a5ef7c18e67d668a87f471. [Full source recovery](docs/research/ncaafb/P7_BRANCH_SOURCE_RECOVERY_20261221.md). First100-branch page reveals P6/P7/matched development branches. P7 source3texts andP6 manifest correspond exactly to runtime hashes underexplicitCRLF-only representation;retrievedLF hashes differ. P6 core/check/report do not match pins underLF/CRLF/BOM variants;do not substitute.12 historical source CSV hashes match manifest. Authenticated P6/P7 ledgers reconcile415/858/1306 earlier-year training counts;2024/25 event sets agree(443/448). No full tuple-digest,feature construction orhistorical timing certification;source modules not executed.

6 focused tests,6 module syntax parses andbyte-identical replay pass. No old branch test/performance claims adopted,no full-suite/CI-pass claim.0 new outcome/prospective evidence. BroadB1–B5/B8 Partial,B6/B7 Pending;no authority changes.

- [x] N20-3b6 Branch source/package discovery,P7 text-representation proof,12 pinned input recovery andtraining-population mapping.
- [ ] N20-3b2 remains Partial:exact P6 runtime bytes andordered training-tuple hashes unresolved.
- [ ] N20-1b/N20-2b manual writer/reference-population receipt remains unresolved.
- [ ] N20-4 Continue checkpoints/sync and6AM once-counted close.
- [ ] NEXT N20-3b7 Advance approved fixed34 P7 integer-lattice/push-support checks(half-point zero push,integer-score identities,no-tie ML). No source/model repair ornew probabilities. Continue exact P6 runtime recovery onlyfromnew original archive/worktree leads. Independent timing/Texas–Wake Forest crosswalk remain open.

## December 21,05:00 Central — N20-3b7 integer-score/push support

Same December 20 night,parent5c57e7af1af060e62156027dad0f256c7ac3e7e3. [Full integer-support evidence](docs/research/ncaafb/P7_INTEGER_PUSH_SUPPORT_20261221.md). All2,851 pinned score tuples pass integer/parity/nonnegative/no-tie checks. On34 games/102 canonical contracts in both states,34ML,16 half-point spreads and21 half-point totals retain zero push. All18 integer spreads and13 integer totals retain positive push with possible support equality. Spread median push4.223914%→4.390148%;Total2.269221%→2.458440%. Stored levels,not observed calibration. Necessary checks only;no full joint/accuracy certification. Seven focused tests,two corruption cases,enumerated oracle andexact replay pass. Zero new outcome/prospective admissions;authority unchanged.

- [x] N20-3b7 Fixed34 integer-score/push-support diagnostic.
- [ ] N20-3b2 exact P6 runtime/full training tuples andN20-1b/N20-2b manual writer/reference population remain unresolved.
- [ ] NEXT N20-4 at6AM:screen only newly saved original source/timing evidence;then once-counted December20 night reconciliation of opening plan,verified commits/results/tests/limits. Flag missing/failed/unverified runs andcarry exact blockers forward. No repeated completed analysis,overlap-as-sample-growth ornew probabilities. Independent timing/Texas–Wake Forest crosswalk remain open.

## December21,06:00 Central — December20 overnight close

[Closing analysis and once-counted reconciliation](docs/research/ncaafb/OVERNIGHT_CLOSE_20261221.md). Opening plan7d0021f andeight prior research commits/reports/test sources/aggregates retrieved andSHA-matched.47 focused methods recorded once;not rerun atclose. Closing numerical/document assertions pass. Daily/P7 roots show10/5 unchanged named entries;bounded new-source Drive/Library screens return0 after a corrected Drive filter. One read retry andone local packet-size issue resolved;no missing/failed/unverified prior checkpoint remains. No full-suite/CI-pass orparent-list ancestry claim.

Opening priorities:related400-row formats and40-label slope/PFPA lineage complete;40 Z differences/normalizer receipt unresolved. Daily350 rows/210nativequotes andP7 204contracts/34IDs authenticated;P7 sourceCRLF correspondence,12 inputs and415/858/1306 prior-population counts verified. Three P6 runtime modules andfull training tuples remain unresolved. StoredP7 mean absoluteML/Spread/Total changes0.802137/0.641976/2.386536pp;29/34 totals exceed1pp. Nesting/integer-push checks findno contradictions butdo not prove calibration/fulljoint validity. Zero new outcome/prospective/cash evidence ormodel fits. BroadB1–B5/B8 Partial,B6/B7 Pending.

- [x] N20-4 December20 night checkpoint/test/evidence synchronization and6AM reconciliation.
- [x] Nine run records including this close;count8 earlier research checkpoint test totals once.
- [ ] Carry forward N20-1b/N20-2b original manual writer/reference population/timing receipt,andN20-3b2 exact P6 runtime bytes/full training tuples.
- [ ] NEXT:recover a new original manual writer/reference-vector receipt ormatching P6 runtime archive;verify pins before replay. Inspect newly saved sealed scoreboard/source receipts when available,retaining pending/unverified states. No probability imputation,promotion,new model fit,operational change orrepeated completed analysis. Independent timing andTexas–Wake Forest provider crosswalk remain open.

## December21 night,22:00 Central — N21-2a new original scoreboard

Plan[December21 night](docs/research/ncaafb/NIGHT_20261221.md) recorded before analysis at52b84f4e8396a4d00ddf514be213f547221c6a6a. [Opening evidence](docs/research/ncaafb/NIGHT_OPEN_SCOREBOARD_20261221.md). New daily-root entries15 versus10;modified-name/Library writer/runtime searches return0 within bounds,butenumeration recovers new Dec21 original run.4 files recovered;parent/source hashes agree. Original13:00:04.471947UTC scoreboard has47 events,9 finals/38scheduled;all34 locked P7 games arepresent withmatching participants/starts andremain pending.9 finals areoutside cohort. Observation is2h59m55.528s beforefirststart,not current status atnight.0new outcome/prospective admissions;no metrics invented.

6 focused tests,4 corruption subcases andbyte-identical replay pass. No full-suite/CI-pass claim. Existing source/runtime/training/manual normalization/timing/crosswalk blockers remain explicit;authority unchanged. BroadB1–B5/B8 Partial,B6/B7 Pending.

- [x] N21-1 bounded new original source search;no matching writer/runtime receipt recovered.
- [x] N21-2a original Dec21 scoreboard/34-game identity/clock readiness.
- [ ] N21-2 later authenticated target observations andN21-3 supported incremental evaluation remain open.
- [ ] N21-4 continue checkpoints/tests/sync and6AM reconciliation.
- [ ] NEXT N21-2b inspect new postseason context report/receipt/source-observation JSONs for explicit pregame covariate timing andexact original-ID links. New model labels remain unreviewed;no feature/model application orreported-performance adoption. Seek later sealed scoreboard receipts independently when available.

## December21 night,23:00 Central — N21-2b context integrity

[Context audit](docs/research/ncaafb/CONTEXT_INTEGRITY_20261221.md).20 saved files recovered;2 CSV/report hashes and8 metadata entries agree. Only6/8 HTML bodies match pins:utsa.html andwm.html fail;full bundle digest also differs. Neither source claim is adopted.31/34 locked ESPN IDs/kickoffs have62 context-only team-label rows;3 games lack context.55 rows explicitly retain unverified participation. Annotation categories overlap andcount team rows withlistings,not confirmed absences. Allsource receipt clocks arepost-P7-seal/prestart metadata;context was not part offrozen inputs.0 new outcome/prospective admissions ormodel fits.

6 focused tests andbyte-identical replay pass,including deliberate mismatch detection. Initial binary-annotation assumption corrected topositive count-valued team rows;originals unchanged. No full-suite/CI-pass claim orauthority changes.

- [x] N21-2b bounded context coverage/timing/integrity inspection;partial status explicit.
- [ ] Full context authentication blocked by2 mismatched bodies andaggregate digest.
- [ ] N21-1 original writer/runtime recovery,N21-2 later target observations,N21-3 supported evaluation remain open;N21-4 ongoing.
- [ ] NEXT N21-2c inspect saved original versions/other archived copies ofutsa.html andwm.html plusmatching receipts. Accept only exact pins,preservevariants,no current-page substitution forpast evidence. Later authenticated scoreboard evidence remains independent work.


## December21 night,23:05 continuation — N21-2c saved revisions

[Saved revision audit](docs/research/ncaafb/CONTEXT_SAVED_REVISIONS_20261221.md). Both immutable saved revisions match original body pins andlisted sizes. Original downloaded copies each containone extra ASCII s in an http link;cause unestablished,variants preserved. In-memory selection now8/8 bodies andfull16-file bundle match;source-reference bytecoverage67/69→69/69. Coverage remains31/34 games,62rows,55 participation-unverified. No temporal/source-assertion/model-validity upgrade,0new outcomes/prospective admissions/fits. Six focused tests andexact replay pass;initial test-pin transcription corrected. No full-suite/CI-pass claim. This continuation is not an additional scheduled hourly slot.

Bounded exact-name runtime searches return0;Dec21 daily folder hasonly the previously reviewed13:00 run. Unreviewed active/review packet inventories identify next source leads,not adopted performance. BroadB1–B5/B8 Partial,B6/B7 Pending;frozen authority unchanged.

- [x] N21-2c context byte-integrity blocker cleared using exact saved revisions;previous downloaded mismatch evidence preserved.
- [ ] N21-1 original writer/runtime/full-training/timing/crosswalk blockers remain;N21-2 later target observations andN21-3 supported evaluation open;N21-4 ongoing.
- [ ] NEXT N21-2d recover saved postseason_w8_active_20261220_v1 receipt.json,bind payloads andinspect explicit model/input/quote/forecast clocks andsource/package pointers. No adoption ofreported model performance orauthority;seek later sealed scoreboard originals independently.


## December22,00:00 Central — N21-2d active packet andselected native source

Same December21 night,parent62804f0734ba37be431dfd9beab3647452dbb89a. [Active source audit](docs/research/ncaafb/ACTIVE_PACKET_SOURCE_20261222.md). All7 payloads match receipt9965e048…ab17. Separate research releaseNCAAFB_POSTSEASON_W8_ACTIVE_V1_20261220 contains31forward/4excluded games and93stored win scalars.31/34 P7 IDs match participants,provider IDs andstarts. All35 original PP gates BELOW_Z,kept separate fromestimates.119 historical rows(41/39/39) and8December rows inventoried only,no paired outcome analysis repeated.

Selected native attempt0001 body95185bytes matches pin;all210quote IDs/prices/lines/starts agree. SnapshotDec20 13:45:26UTC,received13:50:38.607544,active seal17:56:59.870634. Date-minus-Age311seconds agrees. Allselected quote clocks postdate P7seal andcannot substitute originalP7quotes. Recorded ordering isnot independent historical possession.3 source texts matchactive pins underexplicit CRLF representation,without executing code orresolving distinct originalP6pins.

8focused tests andexact replay pass. One oversized transfer resolved bychunking beforehash validation.0new outcome/prospective admissions/fits. Frozen authority unchanged,B1–B5/B8 Partial,B6/B7 Pending. N21-4 ongoing,6AMclose pending.

- [x] N21-2d active packet receipt/identity/recorded chronology andselected native quote audit.
- [ ] N21-1 original writer/runtime/fulltuples,independenttiming andprovider crosswalk remainopen;N21-2 later observations/N21-3 eligibleevaluation remainopen.
- [ ] NEXT N21-2e recover exact active producer/bowl_candidates source andsource/history/R1 dependency packages fromnewreceipt pins. Inspect construction/orderedtraining membership read-only beforemathreplay. Continue seekinglatersealedscoreboards independently.


## December22,01:00 Central — N21-2e producer and training lineage

Same December21 night. [Producer lineage audit](docs/research/ncaafb/ACTIVE_PRODUCER_LINEAGE_20261222.md) recovers exact producer source, candidate CRLF correspondence and three matching parent files. The new active-study link binds the12 existing original inputs. Membership reconciles274training targets and119evaluation targets against masked schedules,zero ID overlap. All393 target outcomes are masked. 714 inherited R1 input cells and238 evaluation team-week sequences agree. Derived ordered fingerprints remain distinct from original active runtime tuple receipts.

Source explicitly generates historical features retrospectively and reconstructs active training features in memory. No archived active-fit matrix found. Historical completion metadataDec18,2026 cannot certify past pregame possession. No source module executed,fit orpaired performance repeated.6focused tests,2syntax parses andexact replay pass.0new outcome/prospective admissions. BroadB1–B5/B8 Partial,B6/B7 Pending. Frozen authority unchanged,N21-4 ongoing.

- [x] N21-2e active producer/parent recovery and original membership mapping,with active-fit-matrix limits explicit.
- [ ] N21-1 original manual/runtime/fulltuple blockers,independent timing,crosswalk andlater target observations remain open.
- [ ] NEXT N21-2f recover exact input-run model_input.csv and features.csv from matched input receipt. Audit31 forward played-week identities/cutoff against masked panel,then fixed-coefficient stored prediction replay only if complete inputs permit. No fitting ormodel/authority changes. Seek later saved scoreboard originals independently.


## December22,02:00 Central — N21-2f current feature and fixed-coefficient replay

Same December21 night,parent8679c23f8a80eb78e23d7e39f4deba9b535c5cbf. [Forward feature replay](docs/research/ncaafb/FORWARD_FEATURE_REPLAY_20261222.md) restores exact current panel/cache/venue originals after missing scratch copies.823panel rows comprise775prior/48maskedtargets. All31forward identities,62played-week sequences and31cached slopes match.12original cumulative rating feature systems recalculated,no predictive-coefficient fitting.

All186stored margin/win cells reproduce. Maximum reconstructed win error1.5543122344752192e-15 andmargin error5.46229728115577e-14. Stored-input margin error0,win error2.7755575615628914e-17. All62played-week sequences differ from12/13/14/15. This verifies feature/equation consistency without predictive benefit orindependent possession claims.4exclusions preserved,0new outcomes/prospective admissions.

6focused tests,independent scalar oracle andbyte-identical replay pass. No full-suite/CI-pass claim. Frozen authority unchanged,B1–B5/B8 Partial,B6/B7 Pending,N21-4ongoing.

- [x] N21-2f current original feature/venue linkage and31-game fixed-coefficient replay.
- [ ] Historical timing,original active fit-matrix identity,manual normalizer,distinct originalP6runtime/crosswalk andlater target observations remainopen.
- [ ] NEXT N21-2g screen newly saved later target observations. If unavailable,derive274-row active training-feature audit matrix frompinned historicalpanels without fitting predictive coefficients. Label reconstruction separately from originalruntime execution. No repeated119-game paired performance.


## December22,03:00 Central — N21-2g training-feature reconstruction

SameDecember21 night,parent259123aade57269adfa34b0395f822b38b09993d. [Training matrix audit](docs/research/ncaafb/ACTIVE_TRAINING_MATRIX_20261222.md) findsno later observation inthecheckedDec21folder/noexactDec22folder. Independent fallback reconstructs274training rows from7pinned historical panels,5111prior rows and84rating feature systems. All274targets masked. Inherited SRS/calendar differences<1.41e-13. Derivedmatrix digest e9f071d4…dbad explicitlydoesnot certify originalfit-time memory.

Trainingcalendar/active correlation0.600398,forward0.539313. Forward31has1SRSand1calendar-slope value outside trainingranges,0activeslope exceptions.548training team-week sequences include17calendar12–15. Fixedcoefficientequation residuals recorded without optimization ornewacceptance criteria. No newprobabilities,pairedperformance,outcomegames orprospective admissions.

7focusedtests,finite-differencegradientoracle andexactaggregate/matrixreplays pass. Frozenauthorityunchanged,B1–B5/B8Partial,B6/B7Pending,N21-4ongoing. Originalexecutionidentity andindependenttiming remainopen.

- [x] N21-2g later-saved-source screen andderived274-row training-feature/support audit.
- [ ] N21-1 manual/runtime blockers,original activefit-matrixidentity,independent timing,crosswalk andlater outcomes remainopen.
- [ ] NEXT N21-3a fixed31 original margin/logit SRS-versus-trend contribution audit,withtwo rangeexceptions explicit. No fitting,newprobabilities,performance scores orcausal claims. Continue later savedscoreboard research independently.


## December22,04:00 Central — N21-3a stored equation contributions

SameDecember21 night,parent6dd14e32227d84938c52322f2a17e0d7fe530a4a. [Contribution audit](docs/research/ncaafb/ACTIVE_CONTRIBUTIONS_20261222.md) reconciles186margin/logitcells for31forwardgames,marginresidual0/logitresidual3.89e-16. Meanabsolute trend terms R1→active are0.410489→0.109250marginpoints and0.008160→0.072627logitunits. Active trendopposes SRSin20/31games,with4logitreversals and0marginreversals. R1has0logit/1marginreversal. Fouractive reversals arenearbalanced anddo notbythemselves establish jointprobability contradiction orcalibration.

Active-minus-R1signed component identities reconcile. Two priorrange exceptions preserved. No newprobabilities,outcomes,prospective admissions,predictivefits orcausalclaims.6focusedtests andexactreplay pass. Frozenauthorityunchanged,B1–B5/B8Partial,B6/B7Pending,N21-4ongoing.

- [x] N21-3a fixed31 stored SRS/trend margin/logit contribution audit.
- [ ] Independenttiming,originalruntime/fitidentity,manualnormalizer,crosswalk andlaterobservations remainopen.
- [ ] NEXT N21-3b inspect saved postseason_w8_review_20261220T211008571468Z review.json/games.csv andneworiginal source-observation pins. Preservepending/conflicting/presealstates beforeanyoutcomescoring,thenprepare6AMonce-countedreconciliation.


## December22,05:00 Central — N21-3b saved review andclosing preparation

SameDecember21night,parenta349db6afbbf9812bff0727768c1e93c50f6dd00. [Saved review audit](docs/research/ncaafb/SAVED_REVIEW_CLOSING_PREP_20261222.md) bindsoriginalreview/games toexactactive study and31forwardIDs. CheckedDec20 21:10:15.768004UTC,beforefirsttargetstartby18h49m44.232s.31AWAITING_NEW_SNAPSHOT,0citedsources,0verifiedgames,metricsnull. Thisarchivedreviewcannotdescribecurrentstatus. BoundedDec21folderstillonlymorningrun,noexactDec22folder.0newoutcome/prospectiveevidence.

5focusedtests andexactreplaypass.8priorimmutable report/testsourcesretrieved,51priorfocusedmethods countedonce,56throughthisrun. Notrerun andnotfinalreconciliation. Frozenauthorityunchanged,B1–B5/B8Partial,B6/B7Pending.

- [x] N21-3b savedemptyreview/source-admission audit andclosinginventorypreparation.
- [ ] Originaltiming/manual/runtime/fitidentity/crosswalk/later-observation blockersremainopen.
- [ ] NEXT N21-4 at6AM:new-onlysaved-source screen,preparedfingerprint/runhistoryverification andonce-countedfullnightreconciliation. Countresearchrecordsseparatelyfromscheduledslots,flagmissing/failed/unverifiedruns,carrypreciseblockersandnexttaskforward.


## December22,06:00 Central — December21 overnight close

[Once-counted close](docs/research/ncaafb/OVERNIGHT_CLOSE_20261222.md) verifies9 prior research checkpoints,18report/test bytefingerprints and9resultartifacts.56 focused methods countedonce,notrerun.4closing assertions pass. All8 prior hourly records completed,none missing/failed. Thisclose isseparate fromlaterterminal recording.10researchrecords includingclose and9hourlyrecords aredistinctcounts.

Opening priorities reconciled:manual writer/originalruntime recovery unresolved;source/context/active packet lineage and31forward/274training feature audits completewithinlimits;newoutcomeevaluation blocked bynoqualifying laterfinals. Contextselected8/8bodies/fullbundle match,active210nativequotes match,186storedcells reproduce.2forwardrangeexceptions and4activewin-logitreversals documented.0newoutcome/prospective/cashevidence. BroadB1–B5/B8Partial,B6/B7Pending,frozenauthorityunchanged.

- [x] N21-4 December21 night evidence/tests/synchronization and6AMonce-counted reconciliation.
- [ ] Carrymanualnormalizer,distinctoriginalP6runtime/fulltuples,independenttiming,originalactivefitidentity,crosswalk andlaterfinals forward.
- [ ] NEXT inspect saved NCAAFB_Plan_B_Research_2026-12-21.zip fororiginalwriter/runtime/input-receipt leads,verifybytes/version anddistinguishoriginalsfromdocumentation. Theninspectnewdaily originalreceipts forlater targetobservations andgradeonlynewauthenticatedeligiblefinals againstunchangedforecasts. No repeatedpairedanalysis ornewauthority.


## Night beginning December25 — opening plan

[December25 night plan](docs/research/ncaafb/NIGHT_20261225.md) recorded before analysis. Current HEAD5994bdae8fbf8242ac0f6cfcbac463f2ded296a6 remains latest verified checkpoint; intervening nights not verified. N25-1 inspect exact saved December21 research ZIP for original writer/runtime/input receipts; N25-2 later saved observations/chronology; N25-3 supported incremental validation only on new eligible evidence; N25-4 tests/sync/hourly checkpoint and06:00 close. Existing completed finals/ledger/paired studies and31-forward/274-training diagnostics remain closed. BroadB1–B5/B8Partial,B6/B7Pending; frozen authority unchanged.


## December25 night,22:00 opening — N25-1/2/3 evidence checkpoint

[Opening research](docs/research/ncaafb/OPENING_RESEARCH_20261225.md) resumes verified5994bda after plan e6e846612051d119961d862065fe78593d68aa49, recorded before analysis at22:08:16Central. Exact688377-byte saved research ZIP inspected:37members,21input-manifest matches,15receipt-bound copies;0of11runtime references(10unique pins) bundled. Original manual/P6runtime/fit identity blockers remain;packaged model-fitting and optimizer code not executed.

NewDec24original receipt/source/body hashes agree. Saved observation2026-12-24T13:30:04.056071Z has47events/18finals. Locked34roster:8exact-startfinals admitted,25pending,1start-changequarantine(ArizonaState–Washington01:30→01:40UTC).24canonical market records/48quote sides are8games,notadditional samples. Same8active-study games scored separately atown frozenprices. P7 ML/spread/total decisive Brier0.242665/0.359249/0.229866 versusmarket0.175416/0.246558/0.249209;allthree paired Brierintervalsspan0. ActiveBrier0.233235 versusownmarket0.174162. Immature recorded-lock diagnostic,notindependentlycertifiedprospectivevalidation;no promotion/cash/authoritychange.

13focusedtests pass,0skipped;hash/path/identity/clockcorruption,Decimaloracle,syntheticpushseparation andexactreplay included. Initialstrictkickoffcheck exposeddiscrepancy;quarantineimplementedwithoutsourcerepair. Automationenabled/active hourly22–06Central;previous24returnedrecords no_update,notverifiedresearchcompletion,historytruncated. Currentopeningwasin_progressatlookup;no futureterminalclaim.

- [x] N25-1 exact saved research-package bounded recovery/inventory.
- [x] N25-2a neworiginalDec24source chain/34dispositions andstrictquarantine.
- [x] N25-3a new8-gamefrozenP6/P7andseparateactiveoutcomediagnostic.
- [ ] N25-2 later/cross-snapshotoriginalevidence andschedule-changechronology.
- [ ] N25-3 remainingcohortvalidation onlyasneweligibleinputspermit.
- [ ] N25-4 hourlycheckpoint/test/sync andDecember26,06:00close.
- [ ] Originalmanual/runtime/fulltuples/fitidentity/independenttiming/Texas–Wakecrosswalkremainopen. BroadB1–B5/B8Partial,B6/B7Pending.
- [ ] NEXT N25-2b recoverDec21lateandDec22/23originalscoreboardreceipts/bodies;check8admittedfinalsforconflicts andlocate401874411startchange01:30→01:40. Preservequarantineuntilsupporteddisposition;thenaddonlynewuniqueeligiblefinalsfromlaterobservations. KeepDecember25planacrossmidnight. No userdecisioncurrentlyneeded.


## December25 night,23:00 — N25-2b cross-snapshot consistency

[Cross-snapshot audit](docs/research/ncaafb/CROSS_SNAPSHOT_AUDIT_20261225.md) recovers three original receipt/source/body chains and compares four observations throughDecember24.136game/snapshot records represent34lockedgames.18finalobservations reconcile to9uniquefinalstategames including1quarantine;9repeatedfinalobservations add0games. Eightadmittedgames have16consistentfinalobservations.0scoreconflicts,0finalregressions,0participantconflicts. Priorperformance metrics unchanged;no scoring rerun.

ArizonaState–Washington401874411 retains01:30UTC inDecember22 13:00:04.442546UTCpendingobservation andfirstshows01:40UTC inDecember23 13:00:03.989391UTCfinalobservation. Change window86399.546845secondsspanskickoff;noindependentpregamechangereceiptrecovered. Quarantineretained,nohindsightcertification.8newfocusedtests pass,0skipped;nightunique focusedmethods21,earlier13notrerun. Latestdaily-root screen24entries,datedchildrenthroughDecember24only;boundedavailability result.

- [x] N25-2b original cross-snapshot final consistency andstart-change bracketing.
- [ ] N25-2 laterobservations/start-changepregameevidence;N25-3remainingcohortvalidation;N25-4ongoing/06:00closepending.
- [ ] BroadB1–B5/B8Partial,B6/B7Pending;manual/runtime/fulltuples/fitidentity/independenttiming/Texas–Wakecrosswalkblockersunchanged.
- [ ] NEXT N25-2c inspect savedoriginalviews/complete-sourceexports forpregame401874411changeobservationwithinboundedwindow. Preservequarantinewithoutone. Screennewdailyoriginalsforincrementaleligiblefinals;continueindependentmanual/runtime/chronologyrecoveryfromnewleads. No repeatedpairedanalysis orsampleinflation.


## December25 night,midnight continuation — N25-2c saved exports

[Saved export audit](docs/research/ncaafb/SAVED_EXPORT_AUDIT_20261226.md) finds top-levelDec22/23completeexports differ fromoriginalreceiptpins; separatelyarchivedoriginal_r13copiesmatchbothpins exactly. Original330/300rows span33/30events;all20-fieldprojections preserved in792/720rowpresentationvariants underexplicitmissing/null andnumeric-stringnormalization.462/420additionalpresentationrowsarenotnewgamesorvalidatedmodels. Noaccountfieldsadopted.

Dec22original10targetrowsretain01:30UTC;Dec23contains0targetrows(finishedgameomitted). Earlierderivedview3targetrowsalsoretains01:30. No newpregamestart-change evidence,noquarantineclearance,noperformance rerun,0newadmittedgames.5newfocusedtests pass,0skipped,26unique methodsnight-to-date;earlier21notrerun. BroadB1–B5/B8Partial,B6/B7Pending,frozenauthorityunchanged.

- [x] N25-2c bounded savedview/export search andoriginalprojection audit.
- [ ] Start-change/independenttiming/manual/runtime/fulltuples/fitidentity/Texas–Wakecrosswalk/laterfinalblockersremain.
- [ ] N25-3remainingeligiblevalidation,N25-4checkpoint/sync/06:00closeopen.
- [ ] NEXT N25-1b inspect savedBetsheet_Data_2026-12-19(1).zip metadata/version andcomparepriorarchivebeforecontentrecovery;followonlyneworiginalruntime/manual/input-receiptleadswithhashverification. Independentlyscreennewscoreboards;retainquarantinewithoutneworiginaltiming. Do notrepeatexhaustedexportsorpairedstudies.


## December 25 night, 01:00 — N25-1b/1c archive recovery

[Archive recovery](docs/research/ncaafb/ARCHIVE_RECOVERY_20261226.md) completes the accessible December19 duplicate comparison and adds migration inventory within approved source recovery. Three copies are byte-identical,206204 bytes/18 members,zero NCAAFB-named entries. Earlier libfile_15a5ed05d3208191a3439d8f80709351 is not visible; accessible same-name copy has a distinct Library identity. No equivalence to the inaccessible object asserted.

Migration archive40418921 bytes/247members, four nested ZIPs/367members,601nondirectory entries hashed with0matches to three P6runtimepins. Two historical reproduction verification records report62games/186markets(Nov2) and67/201(Nov8), with declared feature/quote clocks. These are unverified chronology leads,not new evaluated cohorts. Daily-root24entries stillthroughDec24.0new eligiblegames,8admitted/25pending/1quarantined unchanged. Sixsource assertiongroups pass;26uniqueunitmethodsnight-to-date unchanged. No performance rerun orauthoritychange.

- [x] N25-1b accessible saved archive identity/hash comparison.
- [x] N25-1c migration/nested inventory and historical chronology leads.
- [ ] N25-2 independent timing/later observations;N25-3remaining incrementalvalidation;N25-4ongoing/06:00close.
- [ ] BroadB1–B5/B8Partial,B6/B7Pending. Manualwriter/P6runtime/fulltuples/Activefitidentity/independenttiming/Texas–Wakecrosswalk/start-change blockersremain.
- [ ] NEXT N25-1d inspect nov02_production_feature_rebuild and nov08_week11_rollforward in pinned GAMBLING_DAILY_FEATURE_SOURCE_REPRO_20261112.zip. Bind reported clocks to original raw-capture metadata,feature-file hashes andscorer construction read-only;check cohort overlap before any evaluation. No archived fetcher/fitter execution or repeatedpairedstudies. Independentlyscreennew savedscoreboards only.


## December25 night,02:00 — N25-1d historical chronology

[Historical chronology audit](docs/research/ncaafb/HISTORICAL_CHRONOLOGY_20261226.md) binds recovered package metadata to stored features without archived code execution or fitting. Target62Week10/67Week11games have0IDoverlap withprior111/119studies or eachother.174/241feature rows reproduce stored-rating slope/PFPA/Z arithmetic within7.1055e-15. Internal quote/start/lastModified ordering has0violations, but no independent response/possession receipt. November2manifest19/23matches;fourderivedfeature/rating/provenance variants mismatch and0expectedcopiesfoundwithinmigration+nestedarchives. November8all201rowsretainUnscored status despitepopulatedML/total cells;producerbinding unresolved. No newvalidatedcohort/performanceclaim.

5newtests pass,0skips;31unique focusedmethodsnight-to-date. Earlier26notrerun. Daily-root24entriesstillthroughDec24;postseason8admitted/25pending/1quarantined unchanged. Noauthoritychange.

- [x] N25-1d bounded historical chronology/feature arithmetic/status/overlap audit.
- [ ] Independent capture/feature/training possession,4manifestvariants andNov8producer/statusbinding unresolved.
- [ ] N25-2laterobservations;N25-3remainingvalidation;N25-4ongoing/06:00close. BroadB1–B5/B8Partial,B6/B7Pending.
- [ ] NEXT N25-1e compare129archived raw-event quotes to normalized quoted_lines.csv byoriginalevent/market/side/line/price,read-only. Preservemissingprobabilities andoriginalstatus. Seek onlyneworiginalreceipt/manifestvariant leads;nonewodds/fitting/finalsverification/repeatedpairedstudies. Existingmanual/P6runtime/fulltuples/Activefitidentity/Texas–Wake/start-changeblockersremain.


## December25 night,03:00 — N25-1e quote parity

[Historical quote parity](docs/research/ncaafb/HISTORICAL_QUOTE_PARITY_20261226.md) verifies129/129raw-to-normalizedevent joins,772sideprices,516sidelines,258teamnames and129listedstarts,with0differences. BostonCollege–NotreDame33386565rawMLabsent;bothnormalizedMLblank,2missingcontracts preserved. Onlyrank-suffix/whitespace,EVEN andexplicitdatetimeformat normalization. No newodds orprobabilities.

8newtests pass,0skips;39unique focusedmethodsnight-to-date;earlier31notrerun. Independentcapturetiming,4Nov2manifestvariants andNov8all201Unscored/producerbinding remainunresolved. Preliminarynumeric-ID/final-stateprobe finds62/62Nov2targetIDs in28archivedsourcefiles,0scoreconflicts;participant/settlementadmissionpending,0newadmittedgames,0performanceevaluations. Postseason8/25/1unchanged. Daily-rootstill24entries,latestDec24.

- [x] N25-1e archivedraw-to-normalizedquoteparity andmissingcontracthandling.
- [x] N25-3b preliminary62-IDarchivalfinalcoverage only.
- [ ] N25-3b identity/settlement/unchangedforecastcomparisonpending;N25-2timing/laterobservations;N25-4ongoing/06:00close.
- [ ] B1–B5/B8Partial,B6/B7Pending;existingmanual/P6runtime/fulltuples/Activefitidentity/Texas–Wake/start-changeblockerspersist.
- [ ] NEXT N25-3b bind62targetfinalparticipant identities andoriginalcontracts to unchangedNovember2forecastrows. Evaluateonlynonmissingstoredprobabilities aftersupportedjoins,reportdescriptivepairedmodel/marketerrors,push/missingcoverage andgame-baseduncertaintywhen supported. Preservemanifest/timing/statuslimits;nofitting/imputation/promotion/newodds/repeatedpairedstudies. Independentlyscreennew savedscoreboards only.


## December25 night,04:00 — N25-3b retrospective forecast evaluation

[November2 retrospective](docs/research/ncaafb/NOV02_RETROSPECTIVE_20261226.md) binds62archivedparticipant/date/final/contract identities;14nonmissingpairedforecastrows span13games,with56spread/56ML/60total rows missing.6spread5–1,6ML0–6,2total0–2,noobservedpushes. Champion/Challenger/marketBrier spread0.237727/0.205415/0.251832,ML0.060228/0.060228/0.053138,total0.297521/0.297521/0.252174. SpreadChallenger−market−0.046417 nominal95[-0.078050,-0.004674];versusChampion−0.032313[-0.061084,+0.004443]. Sparse retrospective diagnostic only,independenttiming/4derivedmanifestvariants remainunresolved. Originalforecast/quote pinsmatch;no probabilitiesrecomputed.

8newtests pass,0skips;47unique focusedmethodsnight-to-date. DecimalBrier/influenceoracle andcoverage assertionspass. Prior39notrerun. Postseason8/25/1andearlierstudiesunchanged. Daily-root24entrieslatestDec24.

- [x] N25-3b November2stored-forecast retrospectivecomparison andleave-one-game-outdiagnostics.
- [ ] N25-2independenttiming/laterobservations;N25-3remainingmultiweekvalidation;N25-4ongoing/06:00close.
- [ ] B1–B5/B8Partial,B6/B7Pending;originalmanual/P6runtime/fulltuples/Activefitidentity/Texas–Wake/start-changeblockerspersist.
- [ ] NEXT N25-3c recover savedoriginaloutcome sources for67November8targetIDs andproducer/status evidence for201-rowexport before anyadditionalforecastevaluation. Preserve201Unscoredstatuses/missingprobabilities;no executioncertificationfrompopulatedcells. Continue new-onlytiming/source research,nomodel/policychange orrepeatedstudies.


## December25 night,05:00 — N25-3c Week11 source reconciliation

[Week11 source reconciliation](docs/research/ncaafb/WEEK11_SOURCE_RECONCILIATION_20261226.md) recovers2identical44-memberZIPs andstandaloneexport/lines/report.43/44membersmatchmigrationvariant;oneprovenanceCSVdiffers. Standalone201-rowexportmatchespriorbytes;all201Unscoredstatusespersist. Receipt-matchedDecember20ESPNbody(1087208bytes) has67/67targetfinalIDs/participants.10listedstartchanges,1datechange;2changedgameshavepopulatedforecastrows. No pregamecertification.

Existingfinalized7ML/3totalreportisadistinctquotecohort:4/10opportunitiesmatchthisexportline/pricewithnonmissingprobability,6differormissing;2lackprobability. Performance notadopted orrepeated. Originalexecutionreceipt/finalizedoutputbundleunrecoveredafterboundedsourcesearches.0newperformanceevaluations.

5newtests pass,0skips;52unique focusedmethodsnight-to-date;earlier47notrerun. Source/date/cohortassertionspass. Nov2diagnostic/postseason8/25/1unchanged. Daily-root24entrieslatestDec24.

- [x] N25-3c source/cohort/statusscreen;67archivedoutcomeidentitiesbound.
- [ ] AdditionalWeek11performanceheldpendingproducer/statussourcebinding;independenttiming/4Nov2manifestvariants/finalizedbundle unresolved.
- [ ] N25-2laterobservations/timing;N25-3multiweekvalidation;N25-4ongoing/06:00close. B1–B5/B8Partial,B6/B7Pending.
- [ ] NEXT N25-4 at06:00 new-onlysaved-originalscreen andonce-countedDecember25nightopeningplanreconciliation. Verifycommits/tests/runrecords,flagmissing/failed/unverifiedslots,carrypreciseblockersforward. No repeatedcompletedanalyses,newodds,fit,promotionorpolicychange.


## December25 night closed — December26 06:00

[Once-counted overnight close](docs/research/ncaafb/OVERNIGHT_CLOSE_20261226.md) reconcilesopening e6e8466/baseline5994bda against8verifiedresearchcheckpoints. N25-1boundedarchive/chronology/quoteauditscompletewithunresolvedoriginals;N25-2postseason0→8admitted/25pending/1quarantined;N25-3new8-gamepostseasondiagnostic andseparate14-row/13-gameNovember2retrospectivecomplete,Week11source-only67identitieswithproducer/statusconflicts;N25-4nightclosecompleteuponpublication.52unique focusedmethods,0newtestmethods/experimentsrerunatclose. NineJSONresultsparse,sevencommittedtestfilessum52,eightpriorcommitsandcompletedhourlyrecordverified. No missing/failedpriornightcheckpoint;olderno-updatesnotcounted. Closingpublicationverifiedseparately,notprematureterminalstatusclaim.

New-onlyscreensfind24dailyrootentrieslatestDec24,0newLibraryexacttitlematchesafter11:00Z. Noadditionaleligibleoutcomes. BroadB1–B5/B8Partial,B6/B7Pending. Manualwriter/P6runtime/fulltuples/Activefitidentity/independenttiming/4Nov2variants/Week11producerstatus-finalizedbundle/Texas–Wake/start-change/laterfinalblockerscarryforward. Nopromotion,fit,authoritychange,cashorimportclaim.

- [x] N25-4once-countedopening-planreconciliation,evidence/checkpoint/testinventoryandclose.
- [ ] NEXT N26-1verify13existingNovember8ML/totalprobabilityvalues againstoriginalstoredfixed-ruleinputs/arithmetic,read-only. Preserve201Unscoredstatuses,missingvalues,eligibility andvariants. Source-bindingdiagnosticonexistingvalues only,noprobabilityfill/newforecast/scorerexecutioncertification/performance rerun. Independentlyseekneworiginalreceipts/manifestvariants/outcomeobservations.


## December26 night opening plan

[Night plan](docs/research/ncaafb/NIGHT_20261226.md) records priorities before analysis at baseline91d7e4223b37a9e70d447efe4727305f35d5f056. N26-1checks only13populatedNovember8ML/total values against originalfixed-rule inputs;N26-2producer/status/chronology evidence;N26-3new-onlysupportedvalidation;N26-4checkpoints/06:00close. Preserve201Unscoredstates,missingprobabilities,sourcevariants andallfrozenauthority. Previouscompletedstudiesstayclosed. BroadB1–B5/B8Partial,B6/B7Pending.

- [ ] N26-1fixed-rule audit starts after this pre-analysis plan is published.


## December26 opening checkpoint — N26-1 / N26-3 source lead

[Opening analysis](docs/research/ncaafb/OPENING_RESEARCH_20261226.md) follows pre-analysisplan efa9eddd0deda0639ccfdd4c7b83a782343c56a8. N26-1verifies13existingNovember8values/26rolecells within1.0254e-16:6MLfixedlog-odds,5marketanchors,2totals54/99.188missingpairs preserved;201statusesmatchlineinput andremainUnscored. No originalexecution/pregamecertification.6newtests pass,0skips;priornight52notrerun. Initialsyntheticprecisionassertioncorrected,then6pass.

Newdailyroot29entrieslatestDec26. Recovered receipt-pinnedrun20261226T063139Z_8e552d69 bodyobservedDec26 06:31:40.852680Z,47events/20finals. Two newfinalcandidates:401874415Wyoming–Tulane34–26 and401874416SanDiegoState–UNLV25–47,bothoriginalstartsunchanged. Forecast/participant/contractjoinpending,noperformancecomputed,prior8/25/1retaineduntiladmission. Frozenauthorityunchanged.

- [x] N26-1fixed-rule/valueaudit;N26-2boundedstatusinheritancecheck;N26-3newsourcechainrecovery.
- [ ] N26-2producer/chronologyorigins;N26-3incrementalvalidation;N26-4ongoing/Dec27 06:00close. B1–B5/B8Partial,B6/B7Pending.
- [ ] NEXT N26-3a verify/admitonlytwo newfinalIDs againstoriginalfrozenforecast/quote/participantrecords,thenincrementalevaluateonlynewrows andcombinewithstoredpriorresultswhereappropriate. Preservequarantine,missingstates andoriginalprobabilities;nooldcohortrerun orprospectivepossessionclaim. Continueoriginalreceiptrecoveryfromnewleads independently.


## December26 night,23:00 — N26-3a incremental outcomes

[Incremental outcome report](docs/research/ncaafb/INCREMENTAL_OUTCOMES_20261226.md) admits401874415Wyoming–Tulane34–26 and401874416SanDiegoState–UNLV25–47 after frozenID/start/quote/chronology checks. Coverage10final/23pending/1quarantined. Only2newgames scored;24oldmarket and8oldActive score records reused unchanged.6newcanonicalrecords,12sides,notadditionalgames. CombinedP6/P7/marketBrier ML0.240552/0.241449/0.180895,spread0.338015/0.342881/0.246815,total0.225356/0.231722/0.248936,n10each. CombinedP7−marketspread+0.096066 nominal95[+0.006843,+0.195727];small recorded-lockdiagnostic,independentpregamepossessionunestablished. AllP7−P6Brierintervalsspan0. No model/policychange.

7newtests pass,0skips;night13unique focusedmethods. Decimalweightedscore andpriorrecordimmutability assertionspass;nooldforecastrescoring. Historicalstudiesclosed. Existingblockerspersist. December26folderstillonlytheknownsavedrun.

- [x] N26-3a two newfinal admissions/incremental scoring andstored-score aggregation.
- [ ] N26-2source/producerchronology;N26-3furthernew-sourcevalidation;N26-4ongoing/Dec27close. BroadB1–B5/B8Partial,B6/B7Pending.
- [ ] NEXT N26-2a inspect latestknownrun primary_receipt.json/run_archive.json for exact originalproducer/source pointers;follownewhash-pinnedmanual/runtime/feature receipt leads only. Keep currentimplementationdistinctfromfrozenP6/Active execution;excludeaccountartifacts/newodds. Independentlyscreennew savedoutcomes.


## December26 night,midnight — N26-2a producer lineage

[Producer receipt audit](docs/research/ncaafb/PRODUCER_LINEAGE_20261227.md) binds3receiptpayloads to63-entryarchive,validatesparent/daily/reportlinks and14/14outputhashreferences in explicitroot/nestedscopes. Outputpayloadsnotdownloaded. Recordedsource→selection→score→publish→sealclocksinternallyordered,notindependenttemporalattestation. KnownP6parameterhashmatches;dailycodepinsdifferfromhistoricalruntimepins.4currentmainfiles and8presealpath-historyversions yield0selectedcodehashmatches. Boundedsearch only,no globalsourceabsenceclaim.

5newtests pass,0skips;night18unique focusedmethods,earlier13notrerun. Initialnestedpathassumptioncorrectedforrootanalysis_report.md,no sourcechanges.0newperformanceevaluations;10final/23pending/1quarantined andmetricsunchanged. Othercompletedstudiesstayclosed.

- [x] N26-2a selectedreceipt/source-pointeraudit;originalruntimecertification remainsunresolved.
- [ ] N26-2furtherchronology/runtime/ordered-inputrecovery;N26-3new-onlyvalidation;N26-4ongoing/closepending. B1–B5/B8Partial,B6/B7Pending.
- [ ] NEXT N26-2b inspect currentP6inputmanifest/caller references atpinnedmainb08f6ca9811f500228a399fe3df498320abe4e81,read-only;followonlyexacthash-pinnedoriginaldataset/runtime/ordered-inputpointers. Do nottreatcurrentdefinitionasoriginalexecution. Independentlyscreennew savedoutcomes.


## December 26 night closed — December 27, 06:00

[Once-counted overnight close](docs/research/ncaafb/OVERNIGHT_CLOSE_20261227.md) reconciles openingplanefa9eddd/baseline91d7e422 against eight verified hourly research commits. N26-1:13existingvalues/26rolecells verified,missing/statespreserved. N26-2:12inputpins,6selecteddailycodeidentities,3/3P7lockmodules,original2851P6supporttuples recovered;historicalruntime/P7tuples/independenttiming unresolved. N26-3:2newfinals take8/25/1→10/23/1;oldscore records reused;new1278target feature-shift/geometry diagnostics remainretrospective. N26-4nightclose publication/readbackcheckedseparately.

Night43unique focused testmethods;8GitresultJSONs parse and8testfiles inventorysum43. Prior38notrerunat05:00;0methods/experiments rerunatclose. Sixdistance scalaroracleassertionsnotadditionalmethods. Gitcompareopeningplan→finalanalysisHEADaheadexactly8commits;openingplanpreservedasprefix. No missinghourlycheckpointidentified;initialcorrectedtest/pathassumptions andCRLFinterpretationdisclosed. CIworkflow/statuslists empty,notCIpassed.

Closingnewsaved-source screenstill29dailyrootentries/latestDecember26/onlyknownrun20261226T063139Z_8e552d69;0neweligiblefinals. P7minusmarketspreadBrier+0.096066nominal95%[+0.006843,+0.195727],n10;allP7minusP6Brierintervalsspan0. Targetpointsmean52.884994vs56.046243(−0.479575SD),nearestmedian0.045661vs0.049303;notcalibration/prospective/promotionevidence. Frozenauthorityunchanged.

- [x] N26-4once-countedopening-plan/checkpoint/test/evidenceclose,withGitpublicationverificationreportedafterpush.
- [ ] BroadB1–B5/B8Partial,B6/B7Pending;overallPlanBunfinished. Originalmanual/3historicalP6runtime/P7tuples-featureavailability/Activefitidentity/independenttiming/4Nov2variants/Week11producerstatus-finalizedbundle/Texas–Wake/quarantine-laterfinalblockerscarryforward. P6supportpayloadrecovered.
- [ ] NEXT N27-1 inspect savedphase7_sources_20261219 and research_20261218/validation artifacttrees read-only for originalstored2023calibrationtupleexport matching e20882892f823d816dcc6ccc2fb3926d162bacc5cd9ab6abe7fb55d527ce6891. Followexactreceipt/manifestpointers,nofeaturefit/regeneration. Ifabsent,documentboundedsearchandadvanceanotherneworiginallead. Independentlyscreennew savedoutcomes;nonewpolicy/modelauthority.No userinputcurrentlyrequired.
