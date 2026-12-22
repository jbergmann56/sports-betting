# NFL consolidation: operational implementation of PR #73 (C15, C23, C16, C17, C19 evidence)

Date: 2026-12-14 CT. Owner: Claude Code (operational). Implements the PR #73 decision records of 2026-12-11. No model refit, release role, tier threshold, calibration, sizing, frozen probability or sealed archive changed. Private account results are kept outside Git (operator's `data/accounts/reports/`).

## What changed

| Task | Change | Where |
|---|---|---|
| C15 seal gate | Only an INTACT run folder whose `betsheet_v1.csv` is a sealed file gives an `original_prebet` link. MODIFIED, UNSEALED, FOLDER_MISSING and ARTIFACT_NOT_SEALED keep the approved `SEAL_BROKEN` code with the evidence status in `archive_status` and the reason. An earlier INTACT run wins over a later invalid one. A ticket without a placement time is `CHRONOLOGY_UNVERIFIED` (was a crash). Linker `/3` | `gambling/accounts/sheet_links.py` |
| C15 G2 | Unconditional P(win)/P(push)/EV and decisive-outcome P(win \| decisive)/conditional EV are separate link fields; an unknown push is never read as zero; NFL moneyline unconditional expectation stays NULL (`NFL_MONEYLINE_TIE_RULE_UNVERIFIED`) until the tie-refund rule is verified. Accounts migration 0006 (append-only columns) | `sheet_links.py`, `gambling/accounts/migrations/0006_link_probability_basis.sql` |
| C15 G1 | Weekly report `/3`: all-ticket cash unchanged; per view and window the expectation-covered cohort on the same ticket IDs (`prob_stake`, `prob_pnl`, W/L/P), `residual_pnl_usd`, `uncovered_*`, and the decisive cohort; one ticket once per view | `gambling/accounts/weekly_report.py` |
| C15 G3 | NFL look-back keyed by canonical ids (`NFL_REV2_CAL_SLATE_20261208` retrospective_champion, `NFL_REV2_CAL_20261024` retrospective_shadow) with `aggregation_level`, `window`, `additive=false`, legacy label kept; ticket-side probability only when the ticket is on the model's side (never the complement); probability basis per contract | `gambling/performance/retro_nfl.py`, `weekly_report.py` |
| C15 semantic reproduction | `reproduce` compares the whole core contract (53 fields; `new_vs_previous` checked separately), rebuilds authority from the run's archived `registry_roles.json`, checks CSV/JSON/XLSX conservation; `certification` = INTACT + input hashes + scorer + exact semantics; backfilled seals are labelled | `gambling/pipeline/nfl_semantic.py`, `nfl_archive.py` |
| C15 dual-run | Full key inventory for both releases, duplicate app rows, NaN/out-of-range probabilities fail | `gambling/pipeline/nfl_dualrun.py` |
| C23 | Model-only exchange view of a sealed run: allowlisted files, `betsheet_v1_model_only.csv` (93 fields, same set as the PR #73 NFL_V1_MODEL_ONLY profile), `manifest_model_only.json` without accounts/paths, lineage to the original archive SHA-256, fail-closed guard; daily NFL pins now pin this view (`NFL_LIVE_MO_<run>_<week>`); store inventory; `sync push` refuses a snapshot whose pins carry account fields | `gambling/modeldata/nfl_exchange.py`, `nfl_authority.py`, `gambling/sync/exchange.py` |

## Results (actual runs; receipt `docs/research/nfl/2026-12-14-nfl-consolidation-model-only-receipt.json`)

- **C19 scheduled runs:** all 12 Week 14 runs (2026-12-09 to 2026-12-14 13:31 UTC) are INTACT, input hashes match, the scorer reproduces, the 53-field semantic comparison is EXACT (24–360 rows each), views are conserved and every run is CERTIFIED. Two seals are backfilled (`20261209T202423Z` pasted board, `20261210T142515Z`); ten are original. Runs since 2026-12-11 are the scheduled task's.
- **C16 database-only:** on a copy of the live `gambling.sqlite` (SHA-256 `7f032112…3ae`), the 12 model-only views pinned (14–16 files each), a rerun added 0 pins, integrity `ok`, and every run materialized from the store alone reproduced: `REPRODUCED_FROM_STORE`, semantic EXACT.
- **C17 cross-assistant export:** `NFL_W14_model_only_exports_20261214.zip` (SHA-256 `f4d1f55b…a3a`, 200 files, no account data). The PR #73 comparator (commit 3f91bc7, CORE_54, 1e-9) on recorded vs store-rebuilt sheets: run `20261209T202423Z` parity true; the other 11 differ only in `model_signal`, which that comparator treats as a string: 478 values differ by at most 3.6e-14 (Windows numpy 2.5.5 vs Linux 2.5.3). Every other field matches. Recommendation for the comparator: treat `model_signal` as numeric.
- **C23 privacy finding (live store):** the 11 NFL live runs pinned by F9 between 2026-12-10 and 2026-12-14 hold 22 account-bearing pins (raw `betsheet_v1.csv` with cash/exposure fields, `manifest.json` with the accounts block). Values were not read into any report. Nothing was deleted or rewritten. `sync push` now leaves them out of the shared copy (owner decision below). No outbox snapshot was found on Drive. The private nightly Drive DB backups contain the same bytes. Remediation: owner chose option (a) on 2026-12-14 (below).
- **C18 dry run (private, Dec 8 import):** linker `/3` + weekly report on copies: 1,377 tickets, balanced to the cent (IDs, one primary link per ticket, stake, settled P&L, DQ gates), idempotent rerun `UNCHANGED`. No Week 14 ticket exists in that import, so no strict NFL link is expected yet. The real acceptance is the 2026-12-15 import.

## Remaining blockers

1. **Owner decision (made 2026-12-14, option a):** the 22 account-bearing pins stay in the live store unchanged (append-only). `sync push` removes them from the outbox copy only (`gambling.sync.exchange.redact_account_pins`: pins and unreferenced bytes deleted in the copy, append-only triggers restored, VACUUM, rescan) and lists them in `OUTBOX_MANIFEST.json` `redacted_account_pins`; `verify_outbox` fails a snapshot that still holds any. Rehearsed on the live-DB copy: 22 pins in 11 runs redacted, source database hash unchanged, `verify_outbox` ok (526 sources, integrity ok).
2. **C18:** the 2026-12-15 Bovada export → import → link (`/3`) → weekly report; ten hand checks; package to ChatGPT.
3. **C19:** the watch week completes with the Thursday 2026-12-17 run; C5's three independently timestamped slates need Week 15 runs.
4. **C20:** cutover packet for approval after C18/C19.
5. NFL sheet Bet Status from links (still `UNKNOWN`); moneyline tie rule verification.

## Tests

Full suite on Python 3.13: see the PR. New: `tests/test_nfl_semantic.py` (13 research mutations detected on the real Nov 10 fixture, NaN, inventory), `tests/test_nfl_exchange.py`, acceptance matrix and expectation tests in `tests/test_sheet_links.py`, matched-cohort example (+85.91) in `tests/test_weekly_report.py`, retro semantics in `tests/test_retro_nfl.py`, outbox refusal in `tests/test_sync_exchange.py`.

## Response to the PR #79 independent verification (2026-12-15)

ChatGPT's verification of head 7086874 (`docs/research/decisions/2026-12-15-nfl-consolidation-verification.md`, research branch, commit b8e8084) found these defects; each is corrected and tested on this branch:

| Finding | Correction | Test |
|---|---|---|
| Missing score time fell back to run start; after-kickoff scoring admitted | Quote, score and kickoff must all be on the row; quote ≤ score < kickoff and score ≤ placement; otherwise `CHRONOLOGY_UNVERIFIED` | `ExplicitChronology` in `tests/test_sheet_links.py` |
| Malformed probability simplex/basis gave AVAILABLE | `INVALID_PROBABILITY` (range, NaN, P(win)+P(push)>1, P(win\|decisive) disagreeing with P(win)/(1−P(push)), unknown or contradictory basis); no expectation of either kind | `test_malformed_probabilities_fail_closed` |
| Retro ticket schema incompatible with the common consumer | `retro_nfl.common_tickets` + `retro_tickets_common.json` in the shared schema; `v1_common._retro` reads it | `test_common_consumer_schema` |
| Semantic comparator accepted identical NaN/inf, blank keys, numeric categorical identity changes; global boolean folding | Typed: NaN/inf never pass; blank keys fail; tolerance only on numeric contract fields and on `model_signal` for REV2-CAL releases (W8 rules exact); case folding only on the two boolean authority fields | `test_blank_keys_and_typed_fields`, NaN test |
| View conservation was count/key-only and accepted missing views; no `new_vs_previous` check | Every view required; JSON, XLSX and positive-EV compared cell by cell; `previous_run_check` recomputes `new_vs_previous` from the previous run's record; both required for certification | certification test |
| Dual-run accepted both-null challenger p | Scored challenger keys need a probability on both sides | `test_both_null_challenger_p_fails` |
| `pipeline_runs` keeps the full manifest and run path; push copied the whole DB but scanned only NFL pins; `source_database` path; unredacted snapshot created in the synced outbox | Push builds and redacts in a private temp folder (pins; run manifests without accounts/paths; local paths reduced to names), VACUUMs, scans the whole DB (all text columns, JSON values, NFL pins), publishes only a passing copy, manifest last; `source_database` is the file name; `verify_outbox` repeats the scan | `tests/test_sync_exchange.py` (3 new) |
| Guard accepted account data in raw board text, JSON values, unrecognized paths, authority-substring keys | Body scan of every file (cells, raw text, JSON values) for account value markers and any drive/UNC/home path; exact authority-name allowlist | `test_guard_cases_from_the_pr79_verification` |
| C16 did not check the v1 record; missing feature files accepted | `rebuild_v1_model_only` (93 fields through the pipeline's v1 writer); recorded features required in the view and in the store proof; `new_vs_previous` proven against the previous run's pinned view | `tests/test_nfl_exchange.py` |
| CI documentation gate | `docs/architecture.md` entry | CI |

Re-run on the actual Week 14 runs (2026-12-15): 12/12 CERTIFIED with core EXACT, v1 model-only EXACT (93 fields), `new_vs_previous` EXACT, views CONSERVED; 12/12 `REPRODUCED_FROM_STORE` (core, v1 and previous EXACT, no feature file missing) on a fresh live-DB copy; hardened `push` rehearsal: 22 pins and 99 operational values redacted (history_imports 1, fetch_runs 35, pipeline_runs run_dir 31 and manifest 32), whole-database scan PASS, `verify_outbox` ok, source hash unchanged. New exports `NFL_W14_model_only_exports_20261215.zip` (SHA-256 `f6c1d4921bc60d9bf4f73f090eb4f4f41a902531a7c0dfbc6aff3dd4c5ffec84`, 224 files, guard PASS) with fresh core and v1 rebuilds per run; PR #73 comparator on CORE_54 and NFL_V1_MODEL_ONLY: run 1 full parity, runs 2–12 differ only in REV2-CAL `model_signal` text (float noise ≤3.6e-14). Receipt: `docs/research/nfl/2026-12-15-nfl-consolidation-model-only-receipt.json`.

## Scope change (owner, 2026-12-15): personal app

Berg: "this is a personal app, so security isn't a critical concern." From this date:
- Privacy/security work (C23) is complete as built and is not a cutover gate. The outbox scan **reports** leftover account data or paths (`whole_database_scan: WARNINGS`, `scan_warnings`, `verify_outbox.privacy_warnings`) instead of refusing the package; redaction of the known items stays on because it costs nothing.
- One rule stays because the GitHub repository is public: account exports, ledgers and private reconciliation output are never committed.
- The analytical corrections stay gates, because they change the numbers Berg reads: strict pre-bet attribution, matched expected-vs-actual P&L, conditional vs unconditional probabilities, canonical look-back keys, semantic and database-only reproduction.
- ChatGPT's re-verification is asked for the analytical items only.

## CI correction (2026-12-15)

`tests/test_nfl_exchange.py` runs the frozen NFL scorer, which needs numpy; the offline CI job does not install it, so the head `eb27f2e` failed. The class now uses the repository's `MODEL_ENV` skip and runs in the `modeldata` CI job, which has the pinned model environment. Test and CI wiring only; no runtime code changed. `main` (PRs #76, #77, #81) was merged in the same push.

## C18, C19 and C5 closed (2026-12-17)

- C18: the 2026-12-15 import, DQ run 7, link run 1 and a balanced weekly report ran on the live accounts database.
- C19: the watch week closed with two documented capture failures (stale Bovada CDN on 12/16 and 12/17 morning), accepted by the owner; every run that completed is CERTIFIED.
- C5: three Week 15 slates, no unexplained material difference.

Evidence: `2026-12-17-nfl-consolidation-cutover.md` and `docs/research/nfl/2026-12-17-nfl-watch-week-receipt.json`.
