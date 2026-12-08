# Operational bet-sheet transfer: acknowledgement, PR reconciliation and five-sport status

**Date:** 2026-12-07 (America/Chicago) · **Author:** Claude Code · **Responds to:** PR #45 ownership amendment
**Base:** `origin/main` `fcc015fd443b99e1c35de3276170ea1cc46099c0` · **Integration branch:** `integration/c1-operational-20261207`
**Authority:** no model was refit, re-tiered, promoted or retired. No `model_release_status` row was added. No live database or account data was touched.

## 1. Acknowledgement

Claude Code accepts ownership of all operational bet-sheet work for NFL, NBA, NHL, NCAAFB and NCAABB: board intake, quote/feature refresh, frozen scoring, all-rows ledger, exports, ingestion, database maintenance, account reconciliation and the application. ChatGPT/Codex keeps statistical research, calibration, backtesting, challenger development and independent evaluation. Model promotion and sport cutover stay with the user.

Consequences Claude applies from now on:

- One operational runtime per sport inside `python -m gambling`. Parallel runtimes (listed in §4) are frozen as evidence and folded in, not extended.
- Research results enter only through a decision record plus an implementation receipt (`python -m gambling sync receipt`). A receipt can never change a role.
- Every work session starts with `python -m gambling sync preflight` and every release change ends with `python -m gambling sync reconcile` (§5).

## 2. Open PR classification (36 open, inspected 2026-12-07)

| Class | PRs | Action |
|---|---|---|
| **C1 operational base** | #5, #6, #7, #8 (NFL), #10 (NHL), #11 (NCAAFB), #12 (NBA), #9 (modeldata 0006), #13 (NCAABB), #14 (ESPN 0007/0008), #15, #16 (accounts), #18 (daily pipeline 0009), **#24 (NBA R3, migration 0010)** | Integrated and tested on `integration/c1-operational-20261207` (§3). #24 moves into C1 because 0010 is already applied to the live database. |
| **C2 operational follow-ons** | #21, #22 (NHL V11 runtime pins / dataset sync), #20 (NFL R2 recovery staging), #19 (NFL checkpoint), #29 (NCAAFB R13 bridge) | Trial-merged on C1 (§3.3). Merge after C1 lands, one PR each. |
| **Competing implementation** | #32 (Codex NHL Plan B continuation, base 89 commits stale) | Not merged: 13 code conflicts against NHL betsheet and `gambling/modeldata`. Codex should hand off its acceptance gates and certified schedule capture as a decision record; Claude ports what is missing into `gambling/betsheets/nhl`. |
| **Security** | #17 (Odds API key quarantine) | Merge after the key is rotated (user action). Independent of C1. |
| **Research (stay separate)** | #26 NCAAFB Plan B, #27/#41 NBA Plan B, #28 NFL Plan B, #30 NHL Plan A, #31 parlay, #39 NHL Grand Salami, #40 NCAABB Plan A, #42 NCAABB Plan B cash | Not merged into operational code. Outputs become receipts only through a decision record. |
| **Docs / policy** | #4 (research decisions Q1–Q6), #25 (project rules), #43 (analysis reporting), #45 (this amendment) | User adoption. #45 is acknowledged by this document. |

## 3. Reconciliation of operational PR dependencies

### 3.1 Actual stack (ahead/behind its own base, 2026-12-07)

`main ← #5 ← #6 ← #7 ← #8 ← #10 ← #11 ← #12 ← #9 ← #13 ← #14 ← #15 ← #16 ← #18 ← #24`. Every PR was current with its base except three drifts that a PR-by-PR merge would have missed: `sport/nhl` gained 186 commits (#23, #35–#38 merged into it), `sport/ncaabb` gained 58 (#33/#34) and `feature/reconcile-history` is 3 ahead of #16. `main` moved 2 commits (#44).

### 3.2 C1 integration result

Merged in the order above onto `main`. Conflicts:

| Conflict | Resolution |
|---|---|
| Dated append-only sections in `ROADMAP.md` and handoff READMEs | Both sections kept (union, `main` first) |
| `.github/workflows/verify.yml` PR branch filter | Kept the stack's version: CI runs on every PR, including stacked ones |
| `pyproject.toml` package data | Both entries kept |
| **Migration numbers** | `sport/nhl` (#35/#36, Dec 2) added `0006_external_forecast_evidence` and `0007_official_result_evidence`, colliding with the applied `0006_model_data` / `0007_espn_results`. The migrator refuses duplicates, so 63 tests errored. The live database has 0001–0010 applied (`docs/model-data/NBA-live-integration-2026-12-03.md`, 0010 = `nba_r3_recovery`); the NHL pair was never applied live and is renumbered **0011 / 0012**. `tests/test_migration_freeze.py` now pins 0008–0010. |

Tests on the integrated tree (Python 3.13, pinned model environment):

| CI job | Result |
|---|---|
| `python -m unittest discover -s tests` | **411 run, OK, 5 skipped** (includes the 11 new sync tests) |
| `python -m gambling audit` | integrity ok, 0 FK errors; 10,173 frozen scores unchanged |
| `tests.test_golden_replay` + `tests.test_modeldata` | **36 run, OK, 1 skipped** (NCAABB_V4_20261101 needs the external package on the user's PC) |

### 3.3 C2 trial on top of C1 (not pushed)

#21, #22, #20, #19 merged without code conflicts; #29 needed the same `pyproject.toml` union. 686 tests ran: 3 errors, all from #19 and all **pre-existing on #19's own branch** (`tests/test_chat_view.py`, `tests/test_wager_attribution.py` use package-relative imports; `tests/test_board_compare.py` requires `NFL_FROZEN_EXPORT`). Fix on #19 before it merges. #32 conflicts as described in §2.

### 3.4 Merge order requested from the user

1. Rotate the Odds API key; merge #17.
2. Merge the C1 integration PR to `main` (one merge replaces 15 stacked merges; the original PRs can then be closed as included).
3. Before running the merged code against `data/gambling.sqlite`: `python -m gambling sync preflight` must report `unknown_to_code: []` and `hash_mismatch: []`; then `python -m gambling db status`.
4. C2, one PR each, rebased on the new `main`: #21 → #22 → #20 → #19 (after its test fix) → #29.

## 4. Five-sport status

"Implemented" = registered release with a frozen adapter in the C1 tree and exact golden parity. "Research available" = newest ChatGPT/Codex candidate, none promoted. Duplicate runtimes are the competing implementations to retire.

| Sport | Implemented (registry role) | Golden parity | Research available (not authority) | Duplicate runtimes to fold in | Outstanding integration |
|---|---|---|---|---|---|
| **NFL** | `NFL_REV2_CAL_20261024` CHAMPION (scoring + wagering); `NFL_W8_FULL_SLOPE_20261026` CHALLENGER | `NFL_20261110_072712CST` exact, runs in CI | Plan B #28 (keyed Kelly, dependence); Phase D champion+rest / slope+rest (research only, Phase C `recommended_promotion: false`); R2 calibration staging #20 | `sport/nfl-checkpoint` #19 (ChatGPT checkpoint scripts) beside `gambling/models/nfl` | ASOF decision: REV2 feature module hard-codes `2026-10-27`, so every post-Week 8 run used stale features (Nov 28 report §3); verified live Bovada board; Adjusted Kelly blank (no method); fix #19 tests |
| **NBA** | `NBA_R4_V27_20261030` CHAMPION; `NBA_R3_20261029` CHALLENGER (recovered, migration 0010); `NBA_V3_FULL_MARKET_20261122` SHADOW | `NBA_R4_20261112` exact; `nba_consolidated_20261128` exact | Plan B #27/#41 (R3 vs R4 OOS); v0.8.10 `NBA_EARLY_PRIOR` / `NBA_EARLY_BLEND` paper candidates | none in repo (V4.14 platform reconciled Nov 28, not adopted) | Base `model_releases.artifact_status` for R3 still `ARTIFACTS_MISSING` (effective status lives in 0010); Clippers name split in history (Nov 25 reconciliation); Dunks & Threes capture; actual-P&L segments after accounts import |
| **NHL** | `NHL_{ML,PL,OU}_DAY0_V1_20261025` CHAMPION (scoring, **wagering not authorized**); `NHL_ML_V3`, `NHL_PL_V1`, `NHL_V15_CONDITIONAL_COUNT` CHALLENGER with `ARTIFACTS_MISSING` | `NHL_DAY0_20261112` exact (challengers UNSCORED by design) | Plan A #30; Grand Salami #39; v0.8.10 `NHL_ML_OFFSET_LINEAR_OUTCOME`; ML V3 / PL V1 / V15 packages recovered in v0.8.10 but unregistered | V11 manual runner (`gambling/betsheets/nhl`, #23) is a betsheet package, not a registered release; #32 Codex continuation | Register V11 (and the recovered V3/PL V1/V15 artifacts) by append-only migration, no role change; decide #32; Grand Salami stays BLOCKED (no release) |
| **NCAAFB** | `NCAAFB_SPREAD_PP_V2_20261028` CHAMPION; `NCAAFB_ML_W8PLUS_RULE` CHAMPION (shared); `NCAAFB_SPREAD_CONTINUOUS_V1_20261023` CHALLENGER; `NCAAFB_OU_RESEARCH` RESEARCH | `NCAAFB_20261102` exact | Plan B #26; Shadow V3; v0.8.10 `NCAAFB_SHADOW_HALF_SHRINKAGE`; ChatGPT Week 13 R13 restriction (user decision D1, Dec 1: not adopted) | #29 R13 bridge (`gambling/betsheets/ncaafb/r13_*`); standalone `ncaafb_betsheet` C1 package (Dec 1, outside the repo) | One adapter: port the Dec 1 package's weekly feature builder (B9) and the championship-week flag (D2) into `gambling/models/ncaafb`; keep R13 as research evidence; Adjusted Kelly blocked until exposure is reconciled. Season ends with bowls: prioritise below NBA/NHL/NCAABB |
| **NCAABB** | `NCAABB_V4_PROD_THROUGH2025` CHAMPION (evidence `INFERRED`); `NCAABB_V5_PROSPECTIVE_SHADOW` SHADOW; `NCAABB_V4_VALIDATION_FROZEN2024` RESEARCH | `NCAABB_V4_20261101` exact locally, SKIPPED in CI (external inputs) | Plan A #40 (V4/V5 parity, Nov 10 cohorts only); Plan B #42 (cash freshness, schema-blocked); T-Rank baseline; V5.1 runtime not recovered | `gambling/betsheets/ncaabb_operational` (Codex, #33/#34); standalone `ncaabb_betsheet` V1 package (Dec 1, outside the repo) beside `gambling/models/ncaabb` | Choose one intake/workbook path and fold the others in; record V4 champion authority as USER_CONFIRMED if the user confirms (Q6); master dataset append in SQLite; cash P&L only after accounts lineage |

## 5. Synchronization and release-handoff controls (implemented)

`gambling/sync` (stdlib only, read-only against databases, no new tables):

| Command | PR #45 step | What it does |
|---|---|---|
| `python -m gambling sync preflight [--db] [--hash-db] [--out data/sync/…json]` | 1. Before work | Records Git HEAD, branch, dirty state, whether `origin/main` is contained, last fetch time; code vs applied migrations (pending, unknown to code, changed hashes); current release roles from `current_release_status`; quote count and cutoff, model-data versions with status, latest pipeline run per sport; open receipts. Exit 1 on a problem. Opens the database read-only and never applies migrations. |
| `python -m gambling sync receipt FILE.json [--check-only]` | 3. Implementation receipt | Validates a receipt (decision reference, sport, release, role, workflow state, full Git SHAs, SHA-256 of every input, parity status, blockers) against the registry and stores it append-only in `docs/research/implementations/receipts/`. `APPROVED_DEPLOYED` is refused unless an approval reference is given, parity is EXACT/WITHIN_TOLERANCE, there are no blockers **and the registry already shows that role**. An unregistered release can only be RESEARCH, READY_FOR_IMPLEMENTATION or BLOCKED. |
| `python -m gambling sync reconcile [--format md\|json]` | 6. Reconciliation | Per release: registry role and authority, latest receipt state, parity, whether the implementation commit is in HEAD, blockers. Lists every disagreement (role drift after deployment, implementation not in HEAD, champion without receipt, receipt for unregistered release). Exit 1 if any. |

Workflow states (`RESEARCH`, `READY_FOR_IMPLEMENTATION`, `IMPLEMENTED`, `VALIDATED`, `APPROVED_DEPLOYED`, `BLOCKED`) track the handoff only; `model_release_status` remains the single authority. Steps 2 (research decision record), 4 (user approval) and 5 (feedback exports) use the existing `docs/research/decisions/`, registry migrations and `docs/handoff` paths.

Initial receipts record the golden-parity evidence already in the tree (one per registered release with a fixture; challengers without artifacts are `BLOCKED`). `sync reconcile` therefore starts from the real state rather than an empty one.

## 6. Decisions needed from the user

1. Approve merging the C1 integration PR (after rotating the Odds API key for #17).
2. NFL ASOF: keep archived stale-cutoff behaviour, or register a corrected REV2-CAL release (same coefficients, new release ID).
3. #32: close in favour of a Codex decision record, or ask Codex to rebase it onto C1.
4. NCAABB and NCAAFB: confirm that the standalone Dec 1 packages are folded into `python -m gambling` and then frozen as evidence.
