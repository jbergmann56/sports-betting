# NHL — model and bet-sheet authority

Follow the permanent [betsheet and modeling session boundaries](../engineering-policy.md#betsheet-and-modeling-sessions) for every sport. Route model development to the separate modeling session.

The [shared eight-column betsheet](../betsheets/all-sports-inline.md) takes precedence over all earlier in-chat layouts below. Preserve full exports and sport-specific scoring and evidence rules.

# Current Plan B status — 2026-12-01

The frozen V11 NHL betsheet path is operational for manual pasted Bovada/Grand Salami input. Archived full and partial replays, blocked-row conservation, publication safety, official NHL schedule capture, staged historical-results refresh, and PuckCast provenance validation are implemented without changing model authority or authorization. `run_with_history.py` stages the historical database update before invoking the unchanged `run_paste` scorer and records input hashes.

Remaining certification gates are completed-results coverage/daily-run evidence, cross-assistant parity, and final PR review. Adjusted Kelly remains blank unless independently validated; modeldata migration, calibration, promotion, and automated sportsbook retrieval through ChatGPT remain out of scope.


## Local Windows reproduction (2026-12-01)

Follow-up: all 71 NHL tests pass after introducing `publication.publish_new` for workbook, JSON and staged results DB publication. Windows uses atomic no-replace rename on the same filesystem; POSIX retains hard-link publication. The Windows staging pathname is consumed on success; no caller reads it afterward. No copy/replace fallback weakens no-overwrite behavior. Actual-filesystem tests cover existing destinations and concurrent publishers. Live API access is still unavailable. Earlier failure evidence below predates this fix.

PR #23 source head 07a6cc679efbd5a42e4caab17743972f11b6f48c was staged locally; all 22 files differing from the cached branch matched Git blob hashes after explicit UTF-8 decoding. The results-update test fixtures now close SQLite connections explicitly after transactions. This fixes Windows locked-file cleanup without changing the importer or frozen scorer. Workspace-temp NHL regression run: 69 tests, 65 passed, one failure and three errors remaining in hard-link publication paths denied by the runtime. Do not interpret this as integrated delivery or live API certification. Changes remain local and unmerged.

**Archived source:** `legacy_models/nhl_day0/`  
**Working scope:** NHL Day-0 source; later versions require explicit authority reconciliation  
**Current certification:** frozen-replay adapter `gambling/models/nhl/day0_legacy.py` reproduces the archived Nov 12 output exactly (golden `NHL_DAY0_20261112`). It is research only: no NHL release is wager-authorized, and nothing here changes that.

## Frozen Day-0 adapter (2026-11-25)

| Market | Champion (scoring authority, no wagering) | Challenger | Challenger state |
|---|---|---|---|
| Moneyline | `NHL_ML_DAY0_V1_20261025` | `NHL_ML_V3` | Re-emits the no-vig market probability (`MARKET_ANCHOR_NO_INDEPENDENT_EDGE`) |
| Spread (puck line) | `NHL_PL_DAY0_V1_20261025` | `NHL_PL_V1` | UNSCORED: no game-specific oriented PL V1 probability |
| Total | `NHL_OU_DAY0_V1_20261025` | `NHL_V15_CONDITIONAL_COUNT` | UNSCORED: certified 2026-27 current-season features pending |

- **What runs:** the unchanged `legacy_models/nhl_day0/day0_production.py` (SHA-256 `ae1f9c5b…`), driven through the unchanged original capture adapter (`3a52e462…`) on the frozen controls `OBSERVED_PRICE_ALL_CONTROLS.csv` (`4b6119a0…`, 20,470 rows, frozen through 2025). Everything runs in a subprocess and is hash-checked before running. The inputs come from the golden fixture or, by SHA-256, from the model-input store (`Day0Inputs.from_store`).
- **Probabilities and pushes:** probabilities are the scorer's own P(win/loss/push). The push probability is captured from `score_games` because the archived CSV drops it.
  - Integer totals (for example 6.0) carry the model's push probability (`push_probability_status=MODEL`; 0.109 on Nov 12).
  - Moneyline and ±1.5 puck lines carry the model's P(push)=0.
- **Pricing:** EV and Full Kelly are recomputed by `gambling/scoring/pricing.py`. They equal the archived values on all 88 scored rows.
- **Tiers:** `Lean` (status `RESEARCH_POSITIVE_EV`) for positive-EV champion rows, otherwise `Pass`. Exactly as recorded; no row is QUALIFIED.
- **Adjusted Kelly:** null. The scorer emits `adjusted_kelly=None` with `authorized_stake_usd=0`.
- **Incomplete boards:** an event without six `OFFERED_PREGAME` sides is skipped by the original adapter. The new adapter shows it as UNSCORED rows (`INCOMPLETE_OR_NOT_PREGAME_BOARD`) instead of dropping it.
- **Bet sheet:** `gambling.betsheets.nhl.build_capture_sheet(quotes_csv, authority)`. It gives each quoted side × the champion and challenger of its market (132 rows on Nov 12). Regression sheet: `tests/fixtures/betsheets/NHL_DAY0_20261112_betsheet.csv` (SHA-256 `b2b91b78…`).

**Reconciliation (2026-11-25):** all 552 recorded Day-0 rows of the user database (Nov 7–11) reproduce exactly from the database's own quotes (`docs/reconciliation/2026-11-25-recorded-history.md`).

**Daily pipeline (2026-11-27, `UNVALIDATED_GENERALIZED_WRAPPER`):** `python -m gambling daily NHL --date D [--capture …]` (`gambling/pipeline/nhl.py`). The capture rows of NHL games starting on D (Central) are copied to `inputs/quotes.csv` and scored by the unchanged Day-0 scorer on the frozen controls (hash-checked; frozen through 2025, so 2026-27 games use prior-season segments). Output: a new run folder (sheet CSV/Excel, manifest with hashes), recorded in `gambling.sqlite` (`pipeline_runs`, `pipeline_sheet_rows`). Research only: no row can be wager-eligible. Through the pipeline the Nov 12 capture reproduces the regression sheet (byte for byte here; within 1e-9 on platforms whose libm differs in the last digit, as in the adapter test; `tests/test_pipeline_nhl.py`).

**Known scorer artifacts (recorded, not changed):** the contracts carry a hard-coded `date` of 2026-10-27 and `source_label` "BetUS direct page", although the Nov 12 prices are Bovada. The sheet uses the quote's own time and bookmaker. The scorer label is kept in the row diagnostics.

**Before any live or production use:** a decision on refreshing the controls (frozen through 2025, so 2026-27 games are scored on prior-season segments only); the missing PL V1 and V15 inputs; and ChatGPT evaluation of the Day-0 residual edge. The user's `data/gambling.sqlite` holds no NHL `model_scores` for batch `20261112T134056Z_68f7ec`, so the fixture CSV is the reference.

## Required model audit

Distinguish sides/totals/Grand Salami; verify ties-refund semantics where market rules apply, V14/V13 authority, Day-0 restrictions and research-only classifications.

Preserve market-specific champion/challenger/research distinctions, immutable release IDs and original-at-quote authorization. Record source cutoff, scoring/quote UTC times, production gates, holdout evidence, calibrated P(win/push/loss), EV, Full Kelly and Adjusted Kelly. A missing model artifact must be labelled blocked, not silently reimplemented as an unapproved authority.

## Bet-sheet acceptance criteria

Use `docs/betsheets/shared-contract.md`. Show all event/market/side rows (positive/zero/negative, Pass, Lean, blocked/unscorable), chronological order, original tier, model release, actual quoted price, EV, Kelly variants and reason when a figure is unavailable. Where an outside baseline or sport-specific diagnostic is used, document the real source, refresh time, and comparison calculation.

## Before production promotion

- [ ] Name and hash frozen model release and inputs.
- [ ] Reproduce historical scoring with golden fixtures including negative EV and missing-data rows.
- [ ] Compare new outputs to original historical model output without rewriting recorded observations.
- [ ] Document version, tier/eligibility changes, new-versus-existing bet logic, and tests.
- [ ] Update `ROADMAP.md`, `docs/model-authority.md`, and this file in the same PR.

## V11 integration candidate (2026-11-28)

See [NHL V11 source pin and private-artifact bridge](../model-data/nhl-v11-authority.md). Source hashes and archived acceptance are preserved; a draft bridge registers and resolves eight model members via the existing modeldata store and delegates saved-board execution to the unchanged private package. It does not promote releases or replace the existing Day-0 adapter. Live, shared chronology, accounts-schema and common betsheet integration remain pending.

Store-only runtime: 33 pinned source assets can now be imported once and resolved from modeldata without the original ZIP for subsequent scoring. See [NHL V11 source pin and private-artifact bridge](../model-data/nhl-v11-authority.md). Two archived slates reproduced exactly in isolated local tests; the actual shared DB import, full-migrator CI, shared chronology and account adapters remain unverified.

Research chronology/paper checkpoint support (draft): V11 can materialize a pinned state digest from modeldata, in addition to its 33 frozen runtime assets, and reproduce the saved-board scorer. The test import reconciled 414 games through Nov 27 and 179 archived paper signals through Nov 25; Nov 25 UTC start times were reconstructed from intact archived Central tipoff times. No new model release, live certification or wagering authority is implied.

## Pasted Bovada V11 compatibility workflow (2026-11-28; draft)

This branch is independent of the modeldata migration. Use the exact private `NHL_BETSHEET_AUTHORITY_V11.zip` (SHA-256 pinned by run_paste.py), existing explicit NHL research and actual account state inputs, archived or current saved board and matching full-slate schedule evidence. This is offline research, not live certification. The actual account input stays separate and private. No registry release is added or promoted.

```bash
python -m gambling.betsheets.nhl.run_paste --date 2026-11-28 --archive /private/NHL_BETSHEET_AUTHORITY_V11.zip --paste /private/bovada.txt --schedule /private/schedule.json --nhl-db /private/nhl.sqlite --accounts-db /private/actual.sqlite --external-spec /private/puckcast.json --output /private/nov28-replay
```

Schedule JSON: date_ct, full_slate_attested=true, source, games array of away/home canonical team abbreviations, timezone-aware start_utc and state PRE at the archived quote snapshot. Attestation is supplied by caller, not independently verified by parser. Pasted game times interpreted as CT, earlier of sportsbook/schedule start used within explicit 0–15 minute tolerance. Missing or malformed paired main markets or incomplete slate block this specific strict adapter; do not silently extrapolate Grand Salami. Quote timestamp unknown; saved inputs never become authenticated live prices. EVEN maps to +100. Both sides of GS ML/spread/total supported when the matching official-time heading is supplied.

The runner checks the archive and all 161 manifest entries, calls the unchanged V11 scorer in private temporary staging, validates 3 individual model rows per offered side and one per supplied GS side with exact line/odds matching, rejects duplicate rows/nonzero authorization, and renders inline P&L and baseline EV with full diagnostics. Workbook validates ZIP integrity, row counts and error cells. V11 private dependencies (including artifact_tool for Excel) are needed; --csv-only skips Excel. Actual ledger snapshots and outputs must stay private.

Local acceptance used the exact Nov 28 pasted board and archived schedule reconstructed from prior scored rows (not fresh official retrieval). The original V11 scorer produced 240/240 model records, 43 positive research rows, six GS records and 26 PuckCast contracts. Against saved Nov 28 CSV, all quoted odds, normalized numeric lines, win/push probabilities, EV, Full Kelly, tiers, actual/paper segment P&L and baseline EV matched exactly. Inline renderer produced 18 worksheets; first three had 43, 240 and 6 data rows respectively, ZIP CRC and error-cell scan passed. Independent parser, frozen runner and renderer were executed locally; the newly committed end-to-end wrapper and public-safe regression tests await GitHub CI/clean-checkout acceptance. No changes to frozen models, tiers, accounting, or live authorization.

### Partial-slate continuation

The optional `--allow-partial` flag accepts missing whole games and explicit unavailable quote tokens (N/A, OFF, SUSPENDED, NOT OFFERED, dash) in the fixed-width copied-board grammar. It validates the original attested schedule; only games with all paired main markets enter unchanged V11. It retains six expected slots times three models for each excluded game, preserves the offered prices when present, and leaves probabilities, EV and Kelly blank. All six offered Grand Salami sides are retained as blocked if any game is excluded. No quote is synthesized. At least one complete game is required. This is conservative game-level isolation, not certified individual-market scoring within an incomplete game. The derived all-row CSV, coverage JSON and receipt are distinct from the hashed native output; workbook all-row and GS views include blocked rows. Receipt `quoted_sides` counts native scored-input contract sides; `gs_rows` includes blocked GS records in the derived view.

Acceptance: PR 23 initial CI run 42 passed. All three originally committed source blob hashes matched the local files. Exact committed wrapper CSV replay: 240 rows, byte-identical all_scored_with_pnl.csv versus reference. Fault fixture replaces one MTL/VGK ML price with N/A and removes EDM/SEA entirely: 11 complete games, 66 native quote sides, 198 native records, 42 blocked rows (36 individual + 6 GS), 35 positive records. All retained probability, EV, Kelly, tier, PuckCast EV and historical P&L fields match the full replay exactly. Full input through partial parser also equals strict parser. Direct partial Excel renderer generated 18 sheets with 35/240/6 first-three data rows; CRC and error-cell scan passed. Full Excel subprocess in the notebook environment hit permission/timeout errors; direct render passed, but one-command Excel acceptance is not certified by this test. Updated source files match Git blobs. Three new public-safe regression tests added; current head CI pending. No live capture, model or database migration change.

### Market-level Day-0 dependency recovery

The partial runner now invokes the exact hash-verified V11 Day-0 scorer functions for independently supported pairs. Moneyline requires its paired prices; puck line additionally requires paired moneyline prices for the original strength segment and favorite-margin coherence cap; totals require only the paired total prices and shared line. Integer total push handling is unchanged. No dummy prices are introduced. The recovered rows carry FROZEN_CHAMPION_PARTIAL_MARKET_RESEARCH, with original tiers, zero authorization, the native run's historical segment aggregates and exact saved external input sidecars (verified hashes and original pregame/contract validator). Native output files remain unchanged. Week 8 and V15 incomplete-game recovery are not certified by this change; they remain blocked. Whole missing games and all Grand Salami sides on an incomplete slate remain blocked. At least one complete game is still required.

Acceptance: CI run 47 on the earlier partial-slate branch passed. The new adapter was fault-tested on all 13 archived Nov 28 games, independently deleting a moneyline price, puck line price or total price (39 scenarios). 130 recovered records (26/52/52 by missing market) matched the complete reference exactly for probabilities, push, EV, Full Kelly, original tier, PuckCast EV and actual/paper segment P&L and coverage. Source status intentionally distinguishes recovered unauthenticated pasted input from the native saved-input classification. The integrated wrapper CSV replay on the previous two-game fault fixture emitted 198 unchanged native rows, two recovered Day-0 totals records, 40 blocked rows, 240 conserved, 35 positive records; all six GS sides remain blocked. Exact Git blob checks passed for adapter, runner and renderer. Added synthetic frozen-function parity regression including integer-total push. Updated CI and direct one-command Excel acceptance remain pending. No frozen model, authority, account or database integration change.

### Independent Excel delivery

Scoring acceptance now precedes Excel rendering. A verified scoring run produces an immutable paste_run_receipt.json plus excel_delivery_manifest.json, pinning the all-row CSV, native receipt, normalized board, original intake, and all present diagnostics used by the renderer. A CSV-only run prepares the same delivery manifest without rendering. Retry without rescoring:

```bash
python -m gambling.betsheets.nhl.delivery --run-dir /private/nov28-replay --timeout 180
```

The exporter verifies inputs and row counts before and after rendering in a bounded subprocess, writes into a separate attempt directory, verifies workbook integrity and required sheet counts, then publishes via a no-overwrite hard link on the same filesystem. Each attempt records a distinct receipt; exit 2 means delivery failed (scoring remains accepted), not a failed model run. If workbook delivery is not possible, the complete verified CSV remains available. A successful workbook is never overwritten automatically. Saved feed captures also retain scoring status separately from delivery status and must still pass freshness checks to be presented as current. No live certification is implied.

Evidence: shared capture CI run 57 passed; initial retryable-delivery CI run 61 passed (synthetic timeout/retry, corrupted workbook, tampered scores and unexpected diagnostic tests). A local copy of the real partial November 28 archive verified 23 delivery input hashes, 240 total rows, 37 positives and six blocked GS rows. Forced timeout returned exit 2, left the original scoring receipt byte-identical and did not publish a workbook. Subsequent real renderer calls failed in the notebook runtime (invalid spreadsheet objects); scoring receipt and pinned inputs remained valid, no workbook published. This is a successful failure-isolation check, not successful end-to-end Excel acceptance. Previous direct renderer workbooks remain the reference. Additional audit fix counts recovered partial rows from the derived CSV, and native normalized-board hash is checked against the scoring receipt; updated CI remains pending. No SQLite work or model changes.

### Grand Salami capture bridge (2026-11-28; research only)

The shared parser continues to classify aggregate placeholders as SPECIAL_NON_GAME. The NHL adapter now examines the exact raw response associated with the selected aggregate event's attempt ID, verifies its body digest and source metadata, and accepts the six main sides only when the response itself supplies the exact dated "NHL Grand Salami - MM/DD/YY - All games must go official time" title, open pregame status, oriented Away/Home Goals competitors, supported aggregate/full-game periods, paired market sides, valid prices, mirrored lines, and a first-game start within 15 minutes of the caller-attested full schedule. Require valid server Date/Age evidence and freshness; never search older captured attempts for a more favorable or complete quote. If the native feed uses a different rule schema, block aggregate capture and retain individual games. Preserve rule, event, price/market/outcome IDs, source attempt, body hash and timing in capture_evidence.json. All three aggregate pairs are required by the current pasted-compatibility bridge; suspended or missing aggregate pairs are audited as blocked rather than synthesized. A valid six-side header with incomplete individual-game coverage preserves six explicitly blocked aggregate rows and never resizes the slate. Valid complete slates use the unchanged frozen V11 aggregate scorer; the captured source classification is passed through the spec. No change to aggregate PMF, Poisson totals, grading or authorization.

Acceptance scope: prior PR 23 CI run 66 passed. Six new synthetic regression tests exercise the shared parser placeholder round trip, exact archived-price fixture, incomplete-slate blocking, missing rules, unsupported periods, stale/ambiguous pairs, selected-attempt integrity and tampered response. The locally available V11 fixtures contain normalized boards and pasted/archived aggregate specifications, not an independently timestamped raw Bovada Grand Salami response. Therefore real-feed schema/freshness acceptance remains pending; synthetic fixture is not proof the live API emits the exact required title or fields. Preserve explicit pasted rule fallback. The current adapter requires the slate to be entirely pregame, so it must not be used to recover a full-slate aggregate after the first start. Original GS spread parity and empirical totals recovery remain separate research gates.

### Original aggregate model recovery

Recovered byte-identical V14 source package, reproduced five bucket statistics and October 10 totals probabilities exactly. Historical residual equality at half-goal lines is not legal push probability; preserve original for audit only, not operational scoring. V11 reconstructed margin PMFs reproduce November 4 winner checkpoint but original source bytes and independent spread checkpoint remain missing. See [Grand Salami original authority recovery](nhl-grand-salami-recovery.md). No change to current betsheet scorer or model authority.

Settlement-consistent empirical GS research: 728 chronological proxy-line slates; both integer-goal challengers remove all impossible half-line pushes, but do not beat a simple market-sum Poisson proxy. Original V14 remains audit-only, V11 scoring unchanged. Matched historical V15 comparison and direct GS price evidence still missing; see [research evidence](nhl-grand-salami-recovery.md).

Original V13 archive recovered and hash verified; aggregate margin PMF and winner checkpoint reproduced from original source. Historical V15 clone matched to 536 full slates, mostly retrospective total-input proxies; no demonstrated advantage over market-sum Poisson. Exact historical V15 predictions and independent spread checkpoint still unavailable. See [GS recovery evidence](nhl-grand-salami-recovery.md).

### Betsheet delivery acceptance and scope reset

Return this workstream to daily betsheet implementation; recency, seasonal calibration, challenger fitting and further statistical research belong in the NHL model-research plan. Database migration remains deferred. CI run 88 passed before this change. A real retry of the accepted archived partial November 28 run succeeded in about 21 seconds with the earlier delivery worker and current renderer: 18 worksheets, 240 records, 37 positive EV, 34 blocked, eight independently recovered and six blocked Grand Salami rows. The 23-input manifest and scoring receipt remained unchanged; workbook SHA-256 6451e227a613cc541a6ce3f0fa0ddfc754e13938bfd8b23920c794c636cfa98c. All 35 standardized fields present. Adjusted Kelly and MomentumNHL EV were unavailable for this run and remain blank. New output_contract.py (exact local/Git blob matched) independently verified 10,010 cells in the three primary views against the accepted CSV, including headers, order, numeric precision, blanks and text. New delivery gate requires the full output schema, unique records, finite numeric fields, zero authorization and empty blocked forecast fields, then exact primary-view cell parity within spreadsheet numeric precision before publication. Regression fixture now exercises wrong cell values even if row counts match. Diagnostic tabs are still checked for structural integrity, not full cell parity. Current integrated delivery gate and CI require acceptance; target full one-command scoring plus workbook and live feed acceptance remain next implementation gates.

### One-command archived scoring and Excel acceptance (2026-11-28)

CI run 93 passed. The eight local scoring/delivery Python sources were independently checked against the exact branch Git blobs at 4b9fdbec4e47d72a5fdd50264d3436378280e44e. Complete archived November 28 Bovada paste + caller-attested archived schedule + explicit existing read-only state snapshots + archived PuckCast spec, using frozen V11 and the integrated output-contract gate: single run_paste invocation returned 0 in 33.79 seconds. 161 frozen authority members verified, 13 games/84 quoted sides, 240 all rows, 43 positive research rows, 6 GS rows, 18 sheets, 10,220 primary-view cells verified. Native all_scored_with_pnl.csv SHA d99cf9a2e76c552287a734c6b302a91daef8057111159dad298e891413a6c7b8 exactly matches original accepted reference; workbook SHA bf6902e948f3fcda6728c36e381f84d8f858bc66dad5911ea883b9868a96ae2a. The two input DB file hashes remained unchanged. No migration or model changes.

Partial fault fixture single command produced the accepted 240-row CSV (198 native + 8 recovered + 34 blocked; 37 positive and 6 blocked GS) byte-identical to the prior accepted CSV SHA ecd724b3075c666c136545396f6a582c29b81a1f1c75d19fee8924d7143ca180. Outer container execution timeout interrupted rendering before a final attempt receipt; no workbook published. Independent delivery retry returned 0 in 19.78 seconds, 18 sheets and 10,010 primary-view cells verified; workbook SHA d6fd569343285b1313d8b000e24fbe70e8b612326f774971b97b18bc95860763. This verifies full single-command complete slate and integrated partial score/retry, NOT uninterrupted partial one-command timing. New durable started.json marker and regression assertion added after these executions; current CI pending. Missing terminal receipt denotes incomplete attempt, not a certified failure or success. Live retrieval and genuine aggregate quote acceptance remain pending. Research-only, archived lines not current odds.


### Adjusted Kelly authority recovery (2026-11-28)

Historical project documents reviewed: NHL_MODEL_AUTHORITY_STATUS_V10.md and NHL_MODEL_AUTHORITY_STATUS_V12.md (2026-10-08), NHL_PROSPECTIVE_CHALLENGER_REGISTRY.xlsx (Data Dictionary), NOV9_CONSOLIDATED_BET_SHEET_AND_NOV8_RESULTS.md, and NHL_2026-11-22_MODEL_REPLAY_AND_MOMENTUM_STATUS.md. V10/V12 specify posterior-aware joint slate-level Kelly and prohibit a second generic effective-N haircut; the registry requires validated uncertainty and dependence inputs before sizing, and November 9/22 reports explicitly retain unavailable NHL Adjusted Kelly. These are historical project-library evidence, not independently hashed executable authority. No validated solver or reference output with non-null NHL Adjusted Kelly was recovered in this review. The current blank field is therefore consistent with the recovered policy, not evidence of an exporter regression. Preserve Full Kelly diagnostics where available, blank Adjusted Kelly, and zero authorized stake. Do not import another sport's multiplier or infer a stake from a positive research EV. Numerical solver recovery/certification remains blocked; any new calibration belongs to model research outside this daily implementation PR. No frozen model or authorization changes.


### November 29 native V11 regression reference

Reopened the delivered CSV/XLSX and duplicate uploaded authority ZIPs. Both authority copies SHA-256 9a07e822a91341d8a4f48825e48bba278ca67a7af401f8a69953f88c35ef879a (162 ZIP entries). CSV SHA-256 b70dfaa8e8d984bc8d4e1e9f879a8b032d10e82266d1f740c8613971b268c196; XLSX SHA-256 4fd516e5df65b6c288d8b98f20fc84da1d5c2cb6346cf45aa600623433ade472. CSV independently inspected: 35 fields, 36 rows, 12 per Day-0 Champion, Week 8 Structural and V15 Conditional Count; 9 positive EV rows covering 8 unique contracts; all 36 quote statuses SAVED_INPUT_UNVERIFIED, all adjusted Kelly blank and all authorized stake zero. Workbook opens with 14 tabs (native exporter). Archive current_results.csv contains 384 rows; earlier execution reported adding 43 to reach 427, but the updated state and execution receipts are not present in the available files for this review. Do not claim that chronology was persisted or independently validated. This is an artifact-level reference only, not a new scoring execution, integrated exporter parity, live odds acceptance or model promotion. Keep private raw outputs outside Git; next replay requires the dated state delta and its provenance.

### Interactive baseline presentation revision

PuckCast is the primary comparison EV column in chat, replacing paper units; MomentumNHL is an additional comparison when available. Keep paper units in full exports. Native display normalization carries the existing provider EV values without recalculation or substitution. Missing pregame provider forecasts remain null. Current retrieval and November 29 parity are not certified by this documentation change.

### November 29 display and workbook reference acceptance

CI run 123 passed contracts/offline and golden replay jobs at 7a646966e5a81a8535a0013fcc96ace561c6e482. Actual private enriched CSV SHA-256 8de73a4f42f2a3c0828d4b39e8e8a10052180a449c1e13075ed65d486a9184ef: 40 rows, only 12 PuckCast EV cells differ from updated native CSV. Executed display.py and display_adapter.py locally with exact Git blob matches 45b3dc09fc2718ebaeb30759868322f4560d5b8b and 275f045e6ef040bc4e24ded52e52b648e950d420. All 40 rows preserved, 8 positive signals, 7 unique contracts, mean EV 0.035331634573522626, 2 positive rows with baseline EV, four GS rows, zero confirmed new; all model filters and baseline/EV/actual P&L/Full Kelly sorts passed. Blank adjusted_kelly normalized to null in display, source rows unchanged. Exact release filters distinguish the three market-specific Day-0 releases. Updated existing 10-sheet workbook with baseline EV and provenance, reopened and checked 1,820 primary-view data cells against enriched CSV, ZIP CRC and error scan passed. Workbook SHA-256 ccbf6d1442726c1bee40d32a66a225afb85e6329640f98ab87bc7583e71f5dd0. Diagnostic worksheets retained, not independently certified cell-by-cell. PuckCast rendered-text forecast source remains independently unauthenticated; this is reference enrichment and display/delivery acceptance, not fresh scoring, live retrieval or integrated runner certification. Private files not committed. Plan B excludes model research and calibration.

### Daily display sidecar (Plan B)

After accepted scoring and Excel manifest creation, run_paste publishes display_view.json (nhl-display-view/1) from the manifest-pinned complete or derived ledger. Contains source path and SHA-256, slate date, coverage counts, positive model signals, exact release counts, unique contract count and mean EV, plus all supplied Grand Salami rows. Uses normalized existing values only; no forecast, Kelly or P&L calculation. Coverage must agree with scoring receipt; unknown new signals remain unconfirmed. Sidecar publication is atomic and refuses overwrite. If publication fails, record display_delivery_failure.json, keep accepted scores intact, attempt Excel delivery unless CSV-only and return delivery failure. Independently retry via python -m gambling.betsheets.nhl.display_delivery --run-dir /private/accepted-run (no rescoring). Output remains private; do not commit actual P&L rows. Tests added for coverage and tamper/overwrite rejection; current CI and integrated replay pending. The sidecar is a machine-readable presentation payload, not a deployed interactive front end or live certification.

### November 29 frozen native replay and omitted spread intake

CI 137 passed both jobs for display sidecar integration. Reopened original V11 archive (SHA-256 9a07e822a91341d8a4f48825e48bba278ca67a7af401f8a69953f88c35ef879a), copied archived state and imported normalized results through Nov 28 (384 matched, 43 inserted, 427 total, zero official IDs). Original run_daily.py --csv-only with reconstructed two-game Bovada board, four supplied GS contracts and saved PuckCast spec returned COMPLETE_OFFLINE_RESEARCH. Native CSV SHA ab89bfd93247d8f90d27420a491abed8ea3806a9cb2e23d98cae29a6dd66c494; against enriched reference SHA 8de73a4f42f2a3c0828d4b39e8e8a10052180a449c1e13075ed65d486a9184ef: all 40 identities and all native fields matched within numeric tolerance (rel 1e-12, abs 1e-14), 8 positives and 12 baseline rows. Not byte identical. Archived state copy only; no modeldata write, independent schedule attestation or native HTTP certification. Strict/partial pasted-board parser previously required six GS sides; now accepts exact 13-line omitted-spread layout as well as original 17-line header, with date/rule and paired price/line checks. Unoffered spreads are absent, not invented; incomplete schedule still blocks supplied GS sides. Added four regression cases; current CI and integrated run_paste execution still pending. No statistical changes.

### November 29 integrated one-command acceptance (Plan B)

CI run 143 passed both golden replay and contracts/offline jobs at 90d2979569a84fc5a3bd6757e46d64a9f83a9f79. Eight executed strict-path source files were reconstructed locally and Git blob verified: pasted_board d72af64739ecd458b0f79d6910bd811ad7122bda, run_paste 5368554022df8447f9da1fdd706c0ce5cdf401ff, display_delivery 5ee7a7a4317c1a3477e2824ef87c9ce7356bcdae, delivery d6166e9c1d2fcfc294d1d79a918a2f9f0a096cee, output_contract 654d2ceb45bfb4280b94371f693ad2bf2536b225, inline_export 8791d79395f5c0c2e1dfce9f1bcf0576d7e69ca5, display_adapter 275f045e6ef040bc4e24ded52e52b648e950d420, display 45b3dc09fc2718ebaeb30759868322f4560d5b8b. Strict run_paste including Excel and display returned exit 0 in 23.04 seconds using the reconstructed November 29 pasted board, reference-board-derived schedule fixture (not independently authenticated), staged 427-game NHL state, archived accounts database and previously saved rendered-text PuckCast spec. Verified 161 archive members, 16 quote sides, 40 records, 8 positives, 4 GS, 7 unique positive contracts and mean EV 0.035331634573522626. All 40 reference identities and shared native fields match within rel 1e-12/abs 1e-14 except quote_source (40) and quote_status (4 GS rows), expected standardized provenance differences. Native CSV SHA-256 ae4780a62cb8c925653741ed407183d8108dd5c4e69b1735245401bde46a60ac; display JSON 7b0f9d578fad7ce9895645c815b7d4f3229a1466f7067d3f6e089c40e3bb64e5; workbook 4825efcd7a83d54830d3eb0b5f20e42fc0a06e9b157be53b80d650971b5e0c12; 22-input delivery manifest ba4dffe7bed044bc8490a6befea5a6b600895163e497159c5d6a4bdee7988a1e. Excel terminal receipt COMPLETE, 18 tabs, 1,925 primary-view cells verified including headers. Both explicit database hashes unchanged. This is archived strict one-command acceptance, not current quote authentication, partial-run sidecar acceptance, modeldata migration, deployed UI, or cross-assistant parity. No private data committed and no model changes. Continue live-source implementation and partial archived acceptance separately from statistical research.

### ChatGPT manual sportsbook intake scope (2026-11-29)

User decision: sportsbook lines are always pasted by the user when operating through ChatGPT, including NHL Grand Salami. Automated Bovada and Grand Salami retrieval are excluded from ChatGPT acceptance requirements and deferred to the standalone scoring application. Earlier live sportsbook capture milestones are superseded for this interface only; retain existing capture code and manual intake validation. Automated official schedules, completed results and external forecast baselines remain in scope. Continue partial-slate delivery acceptance, baseline ingestion, modeldata integration and reproducibility; no statistical calibration or model promotion.

### November 29 partial-slate native fault replay (Plan B)

CI 149 passed both jobs at 7a099ddce1a3867d49220770c435fb4edd493630. In a newly extracted copy of the V11 archive (SHA-256 9a07e822a91341d8a4f48825e48bba278ca67a7af401f8a69953f88c35ef879a), sync_state import-csv through Nov 28 returned 384 matched, 43 inserted, zero official IDs added. Ran original run_daily.py with a reconstructed one-game MIN@CHI normalized board, saved PuckCast spec, copied state/accounts DBs and --csv-only, omitting VAN@BOS and GS input. Receipt COMPLETE_OFFLINE_RESEARCH; 18 native rows, five positive signals. Compared every native CSV field against the MIN@CHI subset of the prior enriched complete-slate CSV: zero unexpected differences (numeric rel 1e-12/abs 1e-14, excluding quote_source and quote_status). Output SHA-256 6d12f225eafe656a35183630fb686acb2dd2be519a806d19b96d076393974680; native receipt SHA-256 5026f9b479f9c8e8bda3b2192eee7f07a5a13230d77be7d59862699402edbc8d. This verifies available-game invariance, not integrated partial-board conservation, blocked GS delivery, or Excel/JSON parity. Those still require execution of the exact committed wrapper. No model changes, raw private records committed, live odds retrieval, or authoritative DB mutation.

### Official schedule evidence integration (Plan B)

Capture with `python -m gambling.betsheets.nhl.official_schedule --date YYYY-MM-DD --output /private/schedule-capture`, then pass `/private/schedule-capture/schedule.json` to run_paste. Keep sibling official_raw.json. The official date-score endpoint capture preserves raw bytes, UTC capture time, source URL, game IDs, source status, UTC starts and SHA-256. Normalizer strictly requires a complete FUT/PRE slate with gameScheduleState OK and capture before every start, including Central-date rollover. Runner verifies exact normalized equality against sibling raw bytes before scoring, adds official_game_id metadata without replacing frozen game_id/event_id, copies raw capture into paste_intake and pins digest in delivery manifest/retry checks. Legacy caller-attested schedule path remains usable without representing it as independently verified official evidence. Tests cover UTC rollover, duplicate identities, invalid date/state/timezone, empty response, and tamper rejection before output creation. Third-party API reference confirms endpoint shape, but direct container request failed DNS and raw live response was not obtained. Current CI and genuine API acceptance pending; late-day started-game behavior remains conservative (reject full official pregame normalization) and requires separate refinement. No model changes or sportsbook retrieval.

### Historical results orchestration (Plan B)

CI 165 passed at 8151af26d07496ddd83a83e6986d6301bbaf8242. New `python -m gambling.betsheets.nhl.results_update --archive /private/NHL_BETSHEET_AUTHORITY_V11.zip --source-db /private/nhl.sqlite --output /private/update --start YYYY-MM-DD --cutoff YYYY-MM-DD` verifies/stages the exact authority, takes a consistent SQLite backup of explicit source state using read-only connection, and invokes original sync_state.py fetch-native for each date strictly before cutoff. Optional --saved-dir expects one YYYY-MM-DD.json per requested day and uses import-native with original unverified evidence designation. All dates must succeed without nonfinal regular-season games; source is unchanged, failed batch publishes no nhl.sqlite, per-date process logs and frozen receipts remain for audit. Successful staged output includes integrity check, cutoff counts and update_receipt.json; pass that explicit DB to run_paste. No mutation of authoritative modeldata, no accounts DB access, no model changes. Explicit start is caller responsibility (do not infer absence of gaps from latest date); frozen importer excludes nonregular games and handles REG/OT/SO and official-ID reconciliation. coverage_certified remains false: successful imports do not independently prove complete official history. Five mock-process regression tests added; current CI, real archived wrapper execution, live HTTP acceptance and daily-run automation pending. Prioritize routine manual-input scoring independently.

### November 30 archived results updater execution (Plan B)

CI 178 passed at 8b9bf0692f417d20fe289ea98b3713a35aa95b4c. Executed results_update.py with exact Git blob a0dda3a62ca58261ba8ae7ed9f8cb8e77b19f093, using a locally reconstructed run_paste.stage dependency (not full clean checkout), original archive SHA-256 9a07e822a91341d8a4f48825e48bba278ca67a7af401f8a69953f88c35ef879a, original embedded state copy, archived CSV SHA-256 8db876b956be5dc37f295343e7ef0c1af5b80fa556247906a74c03aaf46ef860, start 2026-11-24 and exclusive cutoff 2026-11-30. Exit successful; receipt COMPLETE_STAGED, 161 verified members, 384 matched, 45 inserted, 0 official IDs added, 429 games, latest 2026-11-29, SQLite integrity ok. Source DB SHA-256 unchanged d797d5faa057dac8b8f0d982d4973a03cb62569cd67783af2a172895f0bfae9f; published staged DB SHA-256 3080254fc1f866b3ad3beb4909dbef8f44e9694f15dc48fdf89c4a382856cbd5. Evidence ARCHIVED_CSV_UNVERIFIED, coverage_certified false. No private rows or databases committed, no model changes. Actual updater CSV execution gate passed with stated dependency reconstruction limitation; complete-checkout and live HTTP certification remain open. Next integrate historical update into daily workflow.

### Archived CSV updater execution acceptance (2026-11-30)

CI 178 passed at 8b9bf0692f417d20fe289ea98b3713a35aa95b4c. Reconstructed results_update.py matched exact committed Git blob a0dda3a62ca58261ba8ae7ed9f8cb8e77b19f093. Executed its CLI with original V11 ZIP, original 384-game state, archived CSV SHA-256 8db876b956be5dc37f295343e7ef0c1af5b80fa556247906a74c03aaf46ef860, start 2026-11-24 and exclusive cutoff 2026-11-30. Archive stage function reconstructed from committed run_paste with equivalent hashlib adapter in isolated harness, not a full repository checkout. Receipt COMPLETE_STAGED, 161 members verified, 384 matched, 45 inserted, zero official IDs added, 429 games before cutoff. Source DB SHA-256 d797d5faa057dac8b8f0d982d4973a03cb62569cd67783af2a172895f0bfae9f unchanged. Bidirectional SQL EXCEPT on games table against previous accepted staged state returned zero differences; latest date 2026-11-29. This certifies isolated archived-CSV updater execution, not full daily runner integration or live official coverage. No model changes or persistent DB mutation. Next: daily runner orchestration.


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

## One CLI entry point for the V11 research tools (2026-12-08)

`python -m gambling nhl <tool> ...` forwards its arguments unchanged to the existing module entry points (`gambling/betsheets/nhl/commands.py`); the `python -m gambling.betsheets.nhl.<module>` forms keep working. Tools: `v11-runtime`, `v11-bridge`, `v11-state`, `paste`, `paste-with-history`, `daily-update`, `results-update`, `completed-results`, `schedule`, `parse-board`, `capture-intake`, `puckcast`, `delivery`, `display`. Example: `python -m gambling nhl paste --date 2026-11-28 --archive /private/NHL_BETSHEET_AUTHORITY_V11.zip ...`.

This is an entry point only. `daily NHL` still runs the frozen Day-0 scorer, V11 remains research, and no release role, tier, Kelly method or authorization changes. Registering the recovered ML V3 / PL V1 / V15 artifacts needs the private archives and is still open.

## V11 challenger release and archived run pins (2026-12-11)

Decision `docs/research/decisions/2026-12-10-nhl-v11-challenger.md` (user approval 2026-12-10). Migration `0015_nhl_v11_challenger.sql` registers `NHL_V11_BETSHEET_AUTHORITY_20261128` as a CHALLENGER: `scoring_authority = 0`, `wagering_authorized = 0`, artifact status PARTIAL (identity pinned by archive and manifest hash; no artifact rows). No existing release, tier or status row changes. Grand Salami stays BLOCKED and is not a listed market.

`gambling/modeldata/nhl_runs.py` pins an archived NHL run folder (`python -m gambling.modeldata.nhl_runs --db <copy> pin <folder> --date YYYY-MM-DD`) as one `RESEARCH` run `NHL_V11_RESEARCH_<date>_<tree digest>` against that release, with `INPUT`, `EXPECTED_OUTPUT` and `MANIFEST` pins. NHL V11 folders have no archive seal, so the module hashes every file and writes a `PIN_MANIFEST.json` of paths and hashes. Account data is never imported. A file is left out, and only its path and the reason appear in the manifest, when its name contains an account word (`actual`, `account`, `ledger`, `pnl`, `wager`, `ticket`, `bankroll`, `balance`), when it is a CSV with an account column (checked column by column; `authorized_stake_usd` and `paper_*` are model columns), or when it is a SQLite file other than a V11 research-state `nhl.sqlite` (exactly the `v11_state` tables). JSON and display/log text are scanned too (see the 2026-12-11 and 2026-12-22 notes below); run `pin --dry-run` first to list what would be pinned and excluded. Added 2026-12-11 after the local session found four archived Dec 3-5 files (for example `all_scored_with_pnl.csv`, `positive_with_pnl.csv`) with account P&L columns that the first name filter (`actual*` only) missed; nothing was pinned. `verify` re-hashes a pinned run from the database alone.

What this is not: a replay. `verify` proves the stored bytes are intact and retrievable; it does not re-score the board. A store-only V11 replay of Nov 23, Nov 28 and Dec 3-5 is still open and needs the V11 research state checkpoint (`v11_state`) registered first. The newest state located is the Dec 5 snapshot (see the project doc `2026-12-10-nhl-data-gate-scope`), approved as the one to checkpoint on 2026-12-11.

### Recovered Dec 6-10 runs (2026-12-11)

ChatGPT recovered nine Dec 6-10 V11 scoring runs as a bundle (`NHL_POST_DEC05_RUN_EVIDENCE_2026-12-06_to_10.zip`, `SHA256SUMS.txt` 64 files, all verified). They are **not original run folders**: the original state snapshot, execution log, intake bytes and audit file are missing for every run, so none can be replayed. Evidence per run (from `RUN_INDEX.json`): five score ledgers match a recovered native receipt (Dec 6 original and updated, Dec 7 early and updated, Dec 8 with GS); three match a saved-workbook audit (Dec 7 original, Dec 8 original, Dec 10); Dec 9 has no independent hash. Four runs have no recorded start time (Dec 7 original, Dec 8 original, Dec 9, Dec 10), so they cannot support a pre-game timing claim.

`python -m gambling.modeldata.nhl_runs --db <copy> pin-recovered <bundle> [--dry-run]` checks every file against `SHA256SUMS.txt` before writing anything, then pins each run as `NHL_V11_RECOVERED_<run>` (`RESEARCH`, against the V11 challenger release) with: a model-only projection of `all_scored_with_pnl.csv` (account columns `actual_*`, `gs_market_side_actual_*`, `gs_pnl_scope` dropped, their names and the source SHA-256 recorded in `PIN_MANIFEST.json`; paper and `authorized_stake_usd` kept), the recovered receipt and recovery manifest, and the results history the run used. `input_cutoff_utc` is the recorded start time or NULL. The bundle's `actual.sqlite` copies and bet-sheet workbooks are never read into the store. Every row in the nine ledgers has `authorized_stake_usd = 0`.

The guard now also leaves out spreadsheet workbooks (never scanned; the bundled bet sheets carry account columns on every scored sheet) and JSON whose account-named keys hold anything other than a SHA-256 digest, a boolean, null or a zero `authorized_*` amount.

`RECONSTRUCTED_NOT_ORIGINAL/nhl.sqlite` (`0a107cd3…`) is **not registered**. Its games run to Dec 9 (498), but its forecast snapshots and paper settlements stop at Nov 23: it is the V11 zip's Nov 23 state with newer results imported, not a continuation of the Dec 5 snapshot `585C64D4…`. It passes `v11_state` validation. The Dec 6-8 original state hashes named by the receipts (`03f5e8a0…`, `054f0928…`, `3638723c…`, `6780a45c…`) were not found on the PC or Drive.

### Overnight rehearsal (2026-12-13)

`gambling/modeldata/nhl_overnight.py` (see `docs/operations/morning-routine.md`) rehearses pinning the archived Dec 3-5 ChatGPT run folders on a copy of the live database overnight and reports the morning apply commands; it never writes the live file. State on 2026-12-13 (read-only check): the Dec 5 state checkpoint and the nine recovered Dec 6-10 runs are in the live database (applied 2026-12-11 after backup `20261211T232623Z_pre_nhl_dec5_state_and_recovered_runs`); the NHL gate reports NOT_STARTED because no NHL datasets are registered yet, with run pins PASS (9 runs, 41 files) and authority unchanged.

### Results candidate dataset (2026-12-13)

`gambling/modeldata/nhl_results.py` registers a ChatGPT-supplied NHL results file as the STAGED dataset `NHL/GAME_RESULTS_CHATGPT_CANDIDATE`. The file is a candidate, not an authoritative master: its rows come from aggregator sites and carry no retrieval timestamps (36 of 498 rows cite `api-web.nhle.com` or `nhl.com`). Registration keeps the supplied bytes untouched, moves rows that fail a deterministic check into a separate quarantine file, imports the rest as one STAGED version, and reports coverage gaps without guessing missing games. It never publishes a version and changes no release, role or authorization.

Quarantine rules: invalid date, team, score or outcome; tied final score; OT or SO margin other than one goal; duplicate game key; a team playing twice on one date; the same matchup and score on two different dates. Coverage (report only): days with no games or fewer than three, and teams whose game count is three or more below the median.

Rehearsal on a scratch database with the Dec 10 file (`results.csv`, sha256 `0d045ef3...`, 498 rows, Sep 29-Dec 9): 494 rows imported, 4 quarantined (BUF@MTL 3-4 on Oct 13 SO and Oct 17 OT; DAL@VGK 4-3 on Nov 17 OT and Nov 19 SO), a repeat registration adds nothing, and the NHL gate's lossless, point-in-time and idempotent checks pass. Against the Dec 5 file (463 rows) the Dec 10 file adds 35 rows and changes or removes none. Open coverage questions that only an official schedule can settle: Nov 20 and Nov 26 list no games, Nov 24 lists one, and CBJ, LAK and WSH have 28 games against a median of 31.

Not done: primary-source checks of the quarantined rows, per-day counts against the official schedule, and retrieval timestamps per pull (a research request to ChatGPT); the live apply (a single-writer step after a backup); publishing any version.

    python -m gambling.modeldata.nhl_results profile results.csv [--prior older.csv]
    python -m gambling.modeldata.nhl_results --db <copy> register results.csv [--prior older.csv]

### Operational delivery verification — December 4, 2026

At release-boundary commit c4ac3df80e22ba20f6e0cd886d7b1bb55c4dc29e, Verify run 237 (47042545580) passed both contracts-and-offline-tests and golden-replay jobs, including frozen history audit; official schedule certification run 26 (47042545609) passed capture/verification and artifact upload. PR 23 had no review submissions or inline review threads at inspection; no merge performed.

Audited the private delivered December 4 saved ledger (four individual games plus six Grand Salami rows): 78 records, 62 finite EVs, 17 positive model signals, 16 unique positive contracts. The 72 individual rows exactly equal the earlier saved CSV, and all CSV rows, positive rows and GS rows exactly equal the JSON lists. Recomputed all 62 EVs and diagnostic Full Kelly values from saved probabilities and exact odds using ties-refund; maximum EV absolute error 5.56e-17, no Kelly discrepancies within 1e-10, zero authorized stakes. Original compact XLSX passes ZIP CRC/error-cell and row-count checks but fails the standard view contract (nonstandard headers/tabs, Excel auto-coerces start_utc to a date-only numeric value).

Reconstructed the exact committed inline_export.py (Git blob 8791d79395f5c0c2e1dfce9f1bcf0576d7e69ca5) and output_contract.py (654d2ceb45bfb4280b94371f693ad2bf2536b225) in a local isolated package; both hashes verified. First local staging write failed directory permissions, resolved by creating a writable temporary directory. Re-rendered the saved CSV via unchanged standard exporter using an explicitly reconstructed board from exact saved Day-0 quote rows and archived native receipt, not a new model run. Standard primary-view contract passed all 3,640 cells including headers (17/78/6 data rows); original UTC strings preserved with source suffix; CRC passed. Corrected private five-tab workbook SHA-256 eb934a83b3ed239d1f4213e66be2830b10414861e8ebac502d3846d8ec96ed40; source ledger SHA-256 ee8b376762774d34fc4ed509c7f1cdf92455012b00c69734d3dfb6c2f3bcd1e5. Native diagnostics not present in this saved delivery replay; do not claim full clean-checkout scoring/manifest acceptance. Original workbook/ledger unmodified. No private rows, accounts, credentials or forecast data committed.

Operational recommendation: use the standard verified exporter for future daily delivery; preserve exact timestamps, full field coverage and research-only labels. Actual P&L cutoff remains 2026-11-10; Adjusted Kelly unavailable; Grand Salami margins reconstructed, totals independent Poisson research; GS and individual quotes from different unauthenticated snapshots. Existing approved release boundary remains unchanged; modeldata migration, automated completed-results ingestion and cross-assistant replay remain deferred.

### Consolidated data-readiness report (2026-12-04)

Added `python -m gambling.betsheets.nhl.readiness --run-dir <accepted-run-directory>` as a read-only diagnostic. It uses delivery.load_verified to check the existing scoring manifest and row contract, reports manual quote status, official schedule raw-evidence presence, partial-slate indicator, historical snapshot as-of count and latest result, unique quoted/matched PuckCast ML contracts, last actual settlement dates, GS coverage, blocked/unsupported/positive counts, and Adjusted Kelly availability. It verifies the native historical snapshot SHA before and after a read-only immutable SQLite query; no account data or score mutation. Last settlement dates and prior-day historical presence are not evidence of complete ingestion. Missing optional evidence remains explicitly unavailable. No prospective price, publication freshness, historical completeness or live certification is asserted. CLI output is JSON on stdout; automatic orchestration attachment is not yet implemented.

Code blob 4548977fe2a616de81175179eb7af525417d1f45 and test blob de966c5979b7fdd2e9cacb78db26995ac6b6d91c were reconstructed byte-for-byte locally (Git blob hash verified). Seven targeted unit tests passed with ResourceWarning treated as error; dependencies were reconstructed for the isolated tests (manifest loader mocked, path/digest operations equivalent), not a full clean checkout. Direct GitHub DNS resolution failed; remote CI has not yet been observed. Separate summarize-only replay of the saved December 4 CSV: 78 model rows, 62 numeric EV, 17 positive, 16 unsupported, 0 blocked, PuckCast 8/8 unique quoted ML contracts, GS 6/6 scored, no Adjusted Kelly, last actual settlement date November 10. Saved ledger replay did not have a manifest-pinned native history snapshot in the current container; no end-to-end manifest/readiness acceptance claimed. The readiness milestone is implemented and unit-tested, pending full runner/CI acceptance. No private data committed, no changes to model, tier or authorization boundaries.


### Plan B continuation — 2026-12-08 (B14, B15, B16)

B14: common run_paste entry point now invokes publish_products after accepting the delivery manifest, so both historical-refresh wrappers inherit readiness publication. readiness.py publishes data_readiness.json atomically without replacing a prior result; separate failure receipt and nonzero delivery status preserve accepted scores and allow display/Excel attempts. Added explicit UNSCORED/PARTIAL_RESEARCH Grand Salami states. Readiness can be retried via --publish; default CLI remains read-only stdout. Integration commits 790c5978f8c6c48a954d0f6b240eb6d890a43b54, afeb64c7fddaae7f5caea3a763174b73bffbc16f, 0838896658cd80a2196e9e83ca9eef1ab4d3d09f. Locally verified exact readiness Git blob 2d3382a455f2aec42d922beed6907ded4777c77d, publication blob cb9c1c73612e5496b8daee58765c2689e0e61f1b and six-test blob 4944075c52e227bb08c5f8d318fdfafbc5963296. All six new tests passed with ResourceWarning treated as error (0.078 seconds). Isolated reconstruction used committed manifest creation/validation, output-contract and publish_products functions and minimal stubs for renderers, not a full checkout. No GitHub CI runs returned for latest implementation commits; direct git ls-remote fails DNS. Verify workflow already includes operational branch push trigger. No full-repo acceptance or merge claimed.

B15/B14 native partial replay: verified V11 archive and all 161 authority members, extracted into isolated temporary directory. Used existing saved December 8 quote ledger to reconstruct normalized board, deliberately omitted SEA @ SJS; imported inherited archived results (101 inserted, 384 matched; zero official IDs), exclusive cutoff December 8. Native run_daily returned COMPLETE_OFFLINE_RESEARCH, 9 accepted games, 162 rows, 126 numeric EV, 28 positive. All overlapping internal EV, win/push, Full Kelly, tier, actual P&L, cutoff and scoring status matched saved full-board scores (numeric tolerance 1e-12). Native CSV SHA-256 9450d0d6a4ba5ab4e608fcbd5974b39ff9531073e14f0e94c81efc56c9abebd3. Native historical snapshot digest ac8d6176beef3df22c516fe43146df440c6de8a9c8d0e260f564b512caf6de14 matched receipt and readiness read-only query returned 485 games, latest December 7, history coverage not certified. Constructed explicit diagnostic fixture with reconstructed intake/schedule and 18 unpriced blocked slots mirroring absent-game branch (not an execution of partial_board parser or full run_paste). Manifest-bound readiness publication passed with 180 total, 126 numeric, 28 positive, 18 blocked, 36 unsupported; 18 quoted ML sides, zero baseline matches, no GS or Adjusted Kelly, stale actual cutoff November 10. Native CSV digest unchanged. No official schedule/history or full integrated partial-market recovery/display/Excel certification claimed.

B16 saved mixed-date delivery audit: December 6–7 archived CSV/JSON exact row parity, 90 total (72/18), 16 positive (12/4), no duplicate date/model/contract keys, all UTC timestamps mapped to expected America/Chicago slate date and zero authorized stakes. Stripping only slate_date and bet_status and reproducing native CSV serialization recovered exact per-date receipt output digests: December 6 03e7d9a2972b1ea550942fca95fe6492cc0cfde78a53239fc97653d33edd9154; December 7 5a7fc194a79e021f91fd023011414313cef07cfb74ba874c3fa381f4070b5d01. Saved results archive cutoff counts 475 through Dec 5 and 476 through Dec 6 (partial), as labeled; underlying snapshot bytes not retained, so chronology certification not implied. Excel ZIP CRC and error-cell checks passed, all 3,922 data cells in Positive EV and All Scored matched CSV including source-text date and UTC timestamps. This is saved-output acceptance, not a new mixed-date runner replay; full integration gate remains open. No private rows, forecasts, credentials or databases committed. No model, tier or authorization changes. B13 ledger freshness remains unresolved; B17 final release review/merge remains pending.


### Plan B continuation — 2026-12-08, evening

B14 closed: previous CI lookup used the default pull_request event and therefore missed branch push runs. Explicit event=push retrieved successful Verify runs #542 (48106548807, readiness delivery tests commit) and #544 (48107667726, prior documentation commit); contracts/offline tests, frozen history audit, and golden replay succeeded. B14 is accepted within the previously approved offline operational boundary. No live publication freshness or complete historical ingestion certification inferred.

B15: found strict official schedule capture and partial parser previously refused the entire slate after any game started. Added opt-in official normalize/CLI partial-update mode, preserving official IDs and original source state; started or elapsed games are excluded from scoring, represented by 18 unpriced BLOCKED_GAME_ALREADY_STARTED rows per game. Explicit pasted started game is refused; capture time must precede the earlier of book and official start for quoted games. Missing future games remain BLOCKED_GAME_NOT_IN_PASTE. Aggregate contracts remain blocked when the slate is incomplete. Unknown/postponed states still fail closed and default official pregame behavior is unchanged. Local Python 3.13.5 exact Git blob reconstruction (official_schedule aa76390672a0da2572d894e201bf094a874b9810, partial_board 447e69b3851d87ecbce0d3170a93f0666ce40e22, pasted_board d72af64739ecd458b0f79d6910bd811ad7122bda, tests 7aac232122029a1e0fb36461ed7316303690bbc0): eight late-update tests passed. Push Verify #585 (48193233948) passed both jobs. Live late-update capture and full native partial-wrapper replay remain open; synthetic official JSON is not live evidence.

B16: mixed_date.partition preserves canonical explicitly dated 15-line game blocks and date-bound 13/17-line aggregate headers, rejects missing/duplicate dates or games and orphan aggregate headers; no inferred dates. dispatch materializes partitions and invokes existing run_with_history independently by date, with date-specific schedules and external inputs; errors recorded per date without discarding other dates. Shared archived results CSV is independently sliced at each exclusive slate cutoff, and source and derived hashes retained. Exact Git blobs 61a6cfb4fc11e92bf91e7ad028d57aa62522e60f (mixed_date) and 5ef3377664db374c02baeb222cf9e4c1c9c7c9d2 (dispatch tests) match local source. Seventeen targeted tests (8 late, 5 partition, 4 dispatch) passed locally; dispatch tests use a fixture runner. Push Verify #587, #589, #591 passed. Added mixed_delivery.py to combine independently accepted daily manifests, history receipt/snapshot counts and raw input hashes into combined CSV/JSON and date-scoped interactive view; no rescoring, no combined Excel yet. Four tests exercise real manifest machinery with synthetic scores/snapshots. Verify #593 (48194132064) contracts/offline tests and frozen history audit passed; golden replay was in progress at this inspection. Full actual multi-date frozen wrapper execution and combined Excel remain uncertified. Direct local GitHub clone still DNS-blocked. New private-ledger search returned older November files, no authoritative post-November-10 replacement; B13 remains partial. Formal milestones 13 complete, 3 partial (B13/B15/B16), 1 pending (B17), 3 deferred. No model, tier, authorization, or account changes.


### Plan B offline acceptance — December 8 continuation

B15/B16 accepted within the manual offline release boundary. Repository push Verify #593 (48194132064), #594 (48194262714), #596 (48199075913), #598 (48199198949) completed successfully. Shared workbook formatting extracted to inline_export.add_tab and output_contract.verify_views; unchanged native single-date rendering and validation contract retained. mixed_excel.py publishes a five-sheet date-scoped workbook from the revalidated combined CSV/JSON receipt, with a separate retryable render attempt, no overwrite, source revalidation and all-cell verification. Tests exercise timeout/retry, tampered combined CSV even with rewritten digest, and altered workbook cells using a synthetic OOXML fixture. Real artifact_tool rendering checked separately.

Local direct Git checkout remains DNS-blocked, so reconstructed exact Git source blobs (18 NHL/shared modules) in an isolated Python 3.13.5 package; no mocks in full native acceptance. Relevant hashes: run_paste f73899b3b0ccf863535e6df20ef6b79575f7cbfa; mixed_date 61a6cfb4fc11e92bf91e7ad028d57aa62522e60f; mixed_delivery 7cc8d218718339fb561c205f022989ff4dfe8195; mixed_excel 49a768ac715e64fd6b8ea646de0da60d1cf6796b; inline_export 3723f31caefe01512febb057ccb7e15511a1f9d7; output_contract b6349497e875ec19d75a4025fcbbccf9c9bc2708. Isolated saved-ledger renderer test passed 3,932 cells, with 90 archived rows and 16 positives; verification input mocked for this renderer-only test, not a source acceptance claim.

Full mixed-date native replay used the prior Dec 6 evening and Dec 7 early pasted boards (five quoted games), caller-attested reconstructed saved schedules (not official API evidence), archived results_early.csv (476 rows), and the original V11 authority/state archive. Both run_with_history invocations returned zero, verified all 161 archive members, used distinct date cutoffs (475/476 prior games, latest Dec 5/6 respectively), and preserved actual ledger cutoff Nov 10. First outer execution timeout interrupted the second date before accepted receipt; second full dispatch completed, then outer execution limit interrupted the workbook attempt. Independent mixed_excel retry returned zero. Combined CSV/JSON/display: 180 rows = 90 native model records + 36 started-game blocked slots + 54 unquoted-game blocked slots, 16 positive, 14 unique positive contracts. All 90 archived internal rows matched on ten fields (900/900 comparisons, numeric tolerance 1e-12), including EV, probability, Full Kelly, tiers, actual cash P&L and cutoff. External comparison absent because exact historical PuckCast sidecars unavailable. Source archive, frozen SQLite inputs and archived results hashes unchanged. Combined workbook verified 7,172/7,172 cells; dispatch SHA 6f732ca015bf742526b7c4a84e42fffcaadf6f68e937eadb1ec6dbf1644e0f2f, combined receipt SHA e5146c4bb4af4b13ea204e146e7758a07f745dc8c0ce2af44f0fd4d14fa6da8a, workbook SHA 9ed36cfef06dba8ee0e8074b1d1c5450fb9cde75f3128b21a7ee5144e0f666fe. No live or uninterrupted-runtime claim.

Additional full partial-market wrapper acceptance on Dec 8 archived odds: one complete game, one game with a spread price deliberately removed, eight unquoted games, all six supplied aggregate sides. run_with_history exit 0, 161 authority members, 485 historical games through Dec 7, 186 derived rows = 18 native + 10 independently recovered (4 Day-0, 4 Week 8, 2 V15) + 158 blocked (144 unquoted, 8 incomplete-market, 6 aggregate); four unsupported native combinations and 24 numeric scored rows. All 24 numeric EV/probability/Kelly values matched the saved full board at tolerance 1e-12. Readiness and display publication passed; actual per-date workbook retry returned zero, 17 sheets, 7,035 primary-view cells verified. Derived ledger SHA fe933175b8b4bb9dd948ab5c5d41d32e3b58411708ddd028a7855d9e1fba86ca, workbook SHA 6c75aa2ea1f82b679458f339c420b18b83393ac7da3b9b25df81c8383b7429e0. V15 recovery retains original parity-unverified research label; no global statistical calibration or live capture certification inferred.

B13 remains partial. Project/Library index search identified three post-cutoff Bovada transaction exports for Nov 10–18, Nov 17–24 and Dec 1–7 with explicit NHL single-ticket settlement entries (252 candidate entries before reference deduplication). Original raw-byte materialization of the December export is not authorized in this chat; no private rows or account data transferred to Git. Need original export access, gap coverage for Nov 25–30, transaction/ref deduplication, wallet cash versus bonus accounting, and pre-bet model attribution evidence before importing a reconciled ledger into the frozen actual-state importer. Existing actual SQLite and Nov 10 cutoff unchanged. No inferred historical model attribution or units-as-cash.

Release review: PR #23 was merged into sport/nhl at 871389ce5a9c2b8a2e5e486352d34ad98eaf31aa on December 3, at earlier feature head c4ac3df80e22ba20f6e0cd886d7b1bb55c4dc29e. Later readiness/partial/mixed-date work is not included in that PR. Target branch has independent follow-up completed-results, PuckCast storage and cross-assistant reproducibility work; preserve those changes and use a new follow-up review. Consolidated operational tracker: 15/17 complete (B15 and B16 now offline-certified), B13 partial and B17 pending follow-up review/merge. No frozen model, tier, authorization or account-boundary change.

## Plan B follow-up on main (2026-12-22)

`sport/nhl` (readiness, late update, mixed-date delivery) is merged into `main`; see `ROADMAP.md`. The Dec 1 `codex/nhl-plan-b-continuation` branch is not merged (it rewrites shared core files). Its two NHL capture fixes are ported: `official_schedule` sends browser request headers (`api-web.nhle.com` returns 403 to Python's default user agent) and accepts the schedule endpoint's `gameWeek` schema with source `NHL official schedule API`; `run_paste` verifies saved raw evidence for either source. The capture command still fetches the score endpoint.

## R4: ChatGPT Dec 14-22 runs and evidence transferred (2026-12-22)

Research only: nothing rescored, refit, re-tiered or promoted; release 0015 stays CHALLENGER with $0 authorized. Source: `C:\Users\jberg\Documents\ChatGPT\Gambling\outputs` (read-only), copied and hash-checked (582 files, `SOURCE_SHA256SUMS.txt`). Script: `scripts/nhl_r4_chatgpt_transfer.py` (run under V11's pinned stack: Python 3.13, numpy 2.3.5, pandas 2.2.3, scipy 1.17.0, scikit-learn 1.8.0, joblib 1.5.3; V11 manifest 161/161).

**Runs pinned** (`RESEARCH`, re-hashed MATCH from the store):

| Date | Run | Files | Note |
|---|---|---|---|
| Dec 14 | `NHL_V11_RESEARCH_2026-12-14_5634454602ec` | 117 | three scorings (first FAILED; `scoring-pinned` and `scoring-utf8` produce identical `all_scored.csv`) |
| Dec 15 | `NHL_V11_RESEARCH_2026-12-15_e9e9defd4542` | 65 | from the combined Dec 15-16 folder |
| Dec 16 | `NHL_V11_RESEARCH_2026-12-16_c15f442ab1f0` | 54 | Dec 16 board scored Dec 15 evening; superseded |
| Dec 16 | `NHL_V11_RESEARCH_2026-12-16_bb08fff7b892` | 45 | Dec 16 morning refresh (delivered sheet) |
| Dec 17 | `NHL_V11_RESEARCH_2026-12-17_c06fca4979ab` | 58 | superseded by the update |
| Dec 17 | `NHL_V11_RESEARCH_2026-12-17_0eeb234b939f` | 44 | updated sheet (delivered) |
| Dec 18 | `NHL_V11_RESEARCH_2026-12-18_99900d4371c5` | 47 | remaining slate (7 of 8 games) |

**Paper snapshots** (child state checkpoint `c976ca27faeb61ca…`, parent Dec 5 checkpoint `943d3b1b…`; games, legacy paper and settlements all matched, none removed). One canonical snapshot per date, from the delivered sheet: the latest completed run whose board ingestion preceded every included puck drop. None of these runs recorded a quote time (`observed_utc` null, "quote timestamp unknown"), so `observed_utc` is the board ingestion time, an upper bound on observation; the source text says so. V11 `sync_state archive` (ML/PL/OU, from `individual_scored.csv`, which equals `all_scored.csv` minus Grand Salami rows) and `sync_gs archive` (Grand Salami, full-slate spec) enforced the pregame check themselves.

| Date | Games | Ingested (UTC) | First puck drop (UTC) | Positive signals | Grand Salami |
|---|---|---|---|---|---|
| Dec 14 | 5 | 17:42 | 19:00 | 16 | 6 rows |
| Dec 15 | 11 | 22:26 | Dec 16 00:00 | 33 | 6 rows |
| Dec 16 | 4 | 14:25 | Dec 17 00:30 | 13 | 6 rows |
| Dec 17 | 8 | 18:24 | Dec 18 00:00 | 25 | 6 rows |
| Dec 18 | 7 | 19:18 | Dec 19 00:00 | 23 | none (run has no GS spec) |

Not archivable: Dec 11-13 (no run on either side). Finals after Dec 4 are not in this checkpoint; settlement of these snapshots waits for the results import (build item B).

**External evidence** registered as `PUBLIC_MARKET` source files (50 files, none excluded): PuckCast rendered pages Dec 19-22, MomentumNHL rendered pages Dec 19-22 (`https://www.renenunez.dev/nhl/games`), and NHL score API snapshots, each with ChatGPT's `captures.json` (URL, retrieval time, SHA-256).

**MomentumNHL finding.** V11's `MomentumNHL` adapter (`capture_external.py --provider MomentumNHL`) parses **0 of 9** games from the Dec 19 capture: the page now shows "Pregame win probability" cards that the V11 grammar does not match. `momentum_ev` is empty in all eight ChatGPT scorings, so there are no MomentumNHL values to transfer. The MomentumNHL EV column stays a dash with that reason until a parser for the current layout is built and tested on these captures (spec build item C).

**Guard changes** (`gambling/modeldata/nhl_runs.py`), found by the dry runs: (1) the CSV header check matched substrings of the whole line, so `stake_usd` inside `authorized_stake_usd` excluded every model ledger (`all_scored.csv`, `day0_all.csv`, `v15_all.csv`, `positive.csv`); it now checks column by column with the existing allow-list. (2) JSON: a zero `authorized_*` amount may be a numeric string (`"0"`), and an http(s) URL under a key naming a link or URL (NHL API `ticketsLink`, `ticketsLinkFr`) is not account data; without this every official schedule/score capture was excluded. (3) HTML, NDJSON/JSONL, text, log, Markdown and TSV files are scanned for actual P&L, an actual ledger, or ticket/wager/transaction ids; this excludes ChatGPT's Dec 15-16 interactive betsheet HTML and workbook dump, which carry actual segment P&L as text. Public pages that only say "bankroll" are kept. Excluded files are listed by path and reason only in each `PIN_MANIFEST.json` and in the transfer receipt.

**Live apply.** The transfer ran on a copy of `gambling.sqlite` (byte-identical to live, `93dec701…`). The live file is written only natively on Windows: from the Cowork shell the folder is a FUSE mount whose SQLite locks are not shared with the Windows scheduler (the NBA closing-observation task runs every 5 minutes) and whose file deletes are blocked, so a rollback-journal commit cannot complete (compare the stale `gambling.sqlite-journal.STALE_failed_commit_20261208T1710`). `scripts/modeldata_delta.py` exports the appended rows (`r4_delta.sqlite`, `e364d256…`: 359 source files, 7 runs, 7 release links, 430 run inputs; no existing row changed) and applies them with the standard library only: backup via the SQLite backup API, one IMMEDIATE transaction, insert-if-absent and refuse on any differing row, then re-hash every delta source from the live chunks, check references and `quick_check`. Rehearsed on a live copy: tables identical to the verified copy, re-apply inserts 0, 16 NHL pinned runs MATCH. Command (from `C:\Github\Sports-Betting`): `data\nhl_inline\r4_transfer\apply_r4.cmd`.

## R5 and B: official results and state continuation (2026-12-22)

**Official finals.** All 85 dates from Sep 29 to Dec 22 were fetched from `https://api-web.nhle.com/v1/score/<date>` in the desktop browser at 05:14 UTC on Dec 23 (the PC shell and the cloud workspace cannot reach the NHL API). Every response was HTTP 200; each response's SHA-256, size, retrieval time and game count is in `nhl_official_score_receipts_20260929_20261222.txt` (`1774f29c…`), and the 599 final regular-season games in `nhl_official_score_rows_20260929_20261222.txt` (`536d2324…`; the transcription was checked against a hash computed in the browser). One Dec 22 game (SJS@SEA) was still in progress and is left out. Thirteen responses match, byte for byte, the raw JSON in ChatGPT's own run folders: Dec 5-11, 14, 16 and 17 have identical hashes, and Dec 12, 13 and 15 differ only outside the games (all games final and equal).

**Cross-checks (no differences).** R4 checkpoint state 463/463 games and the inline state 589/589 games match the official score, decision period and date; no official game is missing on a covered date. The four games quarantined in the Dec 13 rehearsal are real, separate games with their own IDs (BUF@MTL 2026020092 and 2026020126; DAL@VGK 2026020342 and 2026020358). Zero-game days (Nov 20, Nov 26) and low days are the real schedule; LAK, SEA and WSH sit 3-4 games below the median of 38 because of their schedule, not missing rows.

**R5, released.** `python -m gambling.modeldata.nhl_results register-official <rows> <receipts>` registers `NHL/GAME_RESULTS_OFFICIAL` (STAGED, key `game_id`, `available_from_utc` = latest retrieval): 599 games, none quarantined. The quarantine rule "same matchup and score on different dates" now skips rows that carry distinct official game IDs, and a repeated game ID is quarantined (`DUPLICATE_GAME_ID`). The ChatGPT candidate (`NHL/GAME_RESULTS_CHATGPT_CANDIDATE`) was never registered in the live database and is superseded; nothing is published.

**B, state continued.** `scripts/nhl_state_continue.py` builds child checkpoint `2a26188d…` from the R4 child `c976ca27…`: Dec 5-17 imported with V11 `import-native` from the 13 raw responses above (official game IDs; evidence `USER_SUPPLIED_NHL_JSON_UNVERIFIED`), Dec 18-21 with `import-csv` from the official rows (source text carries the game ID, retrieval time and response hash; V11 takes official IDs only from native JSON). Then V11 `settle` and `sync_gs settle` with cutoff Dec 22. Result: 589 games (174 with official IDs), paper settlements 26 -> 136 (110 new: the Dec 14-18 snapshots), every state game equal to the official rows. The 24 Grand Salami rows (Dec 14-17) stay pending: V11 grades Grand Salami only from finals fetched by its own HTTP capture (`NHL_NATIVE_HTTP_CAPTURE`). They settle after the Windows `results-update` fetches Dec 14-17 natively (first `morning NHL` run).

**Live apply.** Delta `r5_delta.sqlite` (`ffb3a1c0…`: 5 source files, 1 dataset, 1 version, 11 columns, 599 rows, 1 event), rehearsed on a live copy (`556f5f95…`): identical result, re-apply inserts 0. `scripts/modeldata_delta.py` now also carries the dataset tables; dataset version and event ids are AUTOINCREMENT, so a version added to the live database first makes the apply refuse rather than write. Command on the PC: `data\nhl_inline\r5\apply_r5.cmd`.

## C: standard short sheet and MomentumNHL parser (2026-12-23)

**`master_betsheet_pos_ev`.** `gambling/betsheets/nhl/master_sheet.py` writes `master_betsheet_pos_ev.csv` / `.xlsx`, `betsheet_v1.csv` (every scored contract, exactly as V11 wrote it) and `master_betsheet_notes.json` (why each dashed column is blank) into each `paste` run folder, as one more product in `run_paste.publish_products` (a failure writes `master_sheet_failure.json`; the score receipt is untouched). Columns 1-24 follow `claude/betsheet-standard.md` in order, with PuckCast as the external baseline (column 11); NHL additions follow: P(win), P(push), P(loss), Line, American Odds, MomentumNHL EV, Paper P&L units / per Bet / Count / Coverage, Quote Source, Quote Status, Score Time CT, Contract ID. Values are copied from V11's ledger, nothing rescored. Qualification is "Challenger (not wager-authorized)" or "Research" (release 0015, $0). Adjusted Kelly is blank with basis "NHL policy: no validated joint slate-level solver". Actual cash (12-14) and Bet Status wait for the NHL account linker (D). Look-back cash (22-24) is V11's segment join to the archived ledger through Nov 10 (research). Signal Status compares with the earlier run given in `NHL_PREVIOUS_RUN`, only for games both runs scored (NEW / EXISTING / CHANGED / REMOVED); without one it is "NEW (no earlier run supplied)". `NHL_PNL_CURRENT_TO` fills column 15. Gate: non-removed rows equal V11's positive rows. On ChatGPT's runs: Dec 17 updated vs Dec 17 original, 26 positive (22 CHANGED, 4 EXISTING) and 1 REMOVED; Dec 18, 23 positive.

**MomentumNHL.** `python -m gambling nhl momentum --html <saved page> --date D --output spec.json` parses the current page layout ("Pregame win probability" cards) into V11's external-spec format for `run_daily.py --external-spec`; V11 is unchanged. Only complementary pregame moneyline probabilities are taken; final and live cards are skipped; the publication time is the page's "Updated" stamp (V11 refuses forecasts published at or after puck drop). On the six ChatGPT captures (Dec 19-22) it reads every game (9, 9, 5 by slate; captures taken before the page rolled over show the previous slate and are refused by `--date`). The frozen V11 `load_spec` accepts the Dec 19 spec: 18 contracts, no rejections. A live capture of the page is part of build item A.

## A and E — `nhl morning` orchestrator and schedule (2026-12-23)

`python -m gambling nhl morning` runs the whole NHL V11 bet sheet (release 0015, CHALLENGER, $0) in one step:

1. **State.** Materialize the head state checkpoint. Update finals from the earliest ungraded date, using V11 native HTTP first. If that fails, fall back to saved official JSON. Then settle and Grand Salami settle. If both result paths fail, the step is recorded as `FAILED_TOLERATED`, scoring continues on the existing state, and V11's own staleness guard decides.
2. **Schedule.** Official schedule, `--allow-partial`.
3. **Baselines.** PuckCast via `PUCKAPI_KEY`; MomentumNHL only from saved page HTML (`--momentum-html`). A missing baseline is N/A.
4. **Score.** Bovada live capture plus scoring (`capture_intake --live`), with the previous run used as the master-sheet comparison.
5. **Record.** Pregame state archive, child checkpoint, run pin, `_current` copies, capture status. `--no-record` skips this step.

The V11 zip lives in the git-ignored `data/nhl_inline/v11/`. It is copied from the Drive backup when missing, and the copy is refused unless the SHA matches. Each run writes `data/daily/NHL/runs/<date>/<run_id>/morning_receipt.json`.

**Schedule (E).** The scheduled task `Gambling NHL morning` runs at 7:00 AM and 4:30 PM Central through the end of the regular season, per `scripts/betsheet_schedule.json`. Register it with `scripts/register_nhl_task.ps1`. `scripts/morning_nhl.bat` waits for any running NBA or NFL task.

**Rehearsal on a copy (VM, 2026-12-23), without network:**
- State step from `2a26188d…`: 136 already settled, 0 pending; Grand Salami 24 pending (these need NHL native HTTP).
- The schedule step stopped on the network allowlist as expected.
- The first full run has to happen on Windows.

## D — NHL account linker, actual cash and Bet Status (2026-12-23)

- **Linking.** `gambling.accounts.sheet_links` (/7) now links NHL tickets to sealed V11 morning-run rows (`gambling/accounts/nhl_rows.py`). The rules are in the attribution spec, NHL section.
- **Sealing.** `nhl morning` seals each scored folder with `link_receipt.json` before pinning it.
- **Pasted runs (linker /8).** Tickets from before sealed runs can be linked to the pinned, user-pasted V11 runs of Dec 6–18 under `user_paste_prebet` (attribution spec). These links sit in their own table and never fill the cash columns. On the 2026-12-22 import, 84 NHL tickets qualify; four recovered runs have no recorded time and give no link.
- **Cash columns.** `gambling/accounts/nhl_cash.py` fills master-sheet columns 12–15 from the latest current link run:
  - Actual Cash P&L, Cash P&L per Bet and Historical Bet Count are YTD from 2026-09-19 Central, for the cohort (V11 model, market, tier).
  - P&L Current To is the cash cutoff.
- **Bet Status (column 20).** Per contract: OPEN, SETTLED_<result> (with "bet at …" when the line or price differed), NOT_BET, or UNKNOWN with the reason.
- **Accounts DB.** It is read-only. `nhl morning` uses `data/accounts/accounts.sqlite` when present (`--accounts-db` to override).
- **What shows a dash, and why.** Without an accounts DB, or with a stale link run, the columns are a dash with the reason in the notes, never $0. Earlier NHL tickets have no sealed pre-bet run, so YTD cohort cash starts from the first sealed morning run. Reconciling to the cent follows the Tuesday account import.

## F — certification watch (2026-12-24)

`python -m scripts.nhl_certify_run <run folder> [--rescore]` checks one `nhl morning` run without changing it. It writes its report to `data/daily/NHL/certification/<run_id>.json`.

Checks:
- **Run status:** COMPLETE, or NO_GAMES.
- **V11 output hashes:** every output still matches its recorded SHA-256.
- **Seal:** the link receipt is INTACT.
- **Standard sheet:** it exists and no failure file was written.
- **`_current` copies:** each one equals its source.

`--rescore` re-runs V11 `run_daily.py` on the run's own saved inputs, using the state and actual snapshots V11 kept, and compares every native CSV cell. Numbers must agree within 1e-12; text must be equal after decoding. Windows writes cp1252 and Linux UTF-8, so an encoding difference is reported but is not a mismatch.

The Windows `.venv` is not the pinned stack (numpy 2.5.5, scipy 1.18.1, pandas 3.1.1, Python 3.12.7), so the rescore is run in the pinned environment (Python 3.13, numpy 2.3.5, pandas 2.2.3, scipy 1.17.0, scikit-learn 1.8.0, joblib 1.5.3).

- **Evidence:** on the Dec 14 run, the pinned rescore reproduced all 96 rows of `all_scored_with_pnl.csv` with a maximum difference of 2.2e-16, and no text mismatch.
- **Scheduled task:** `morning_nhl.bat` runs the structural check after each scheduled run and logs to `data\logs\nhl-checks.log`. The rescore is done per run in the pinned environment during the watch week.
- **No-game days:** `nhl morning` checks the official schedule first. A date with no games (for example the Dec 23–25 break) ends as `NO_GAMES` with exit 0. Nothing is scored or recorded.

## Shared-capture intake: Bovada event status · December 26, 2026

The 12/26 7:00 AM `nhl morning` was the first game day after the holiday break, with 11 games. It stopped with `ValueError: no fresh eligible captured games` (exit 1, certification FAIL), although the shared capture was `OK` with 11 of 11 games complete and all 66 quotes `OFFERED_PREGAME`.

Cause: `capture_intake.prepare` required the Bovada event's own `status` to be `'O'`. In every shared-feed capture on the scheduler machine from 12/20 to 12/26, all sports, pregame events show `'U'`; `'O'` appears only on a few events close to start. Whether a price is open is carried by the market and outcome status `'O'`, which the shared parser already checks. The synthetic tests had used `'O'`, so the adapter had never met a real pregame board.

Fix: `PREGAME_EVENT_STATUSES = {'U', 'O'}`; any other status is still refused. The live, started, stale, period, slot and price checks are unchanged. Regression test `test_real_shared_capture_2026_12_26` uses the real 12/26 board and official schedule (`tests/fixtures/nhl_capture_20261226/`, `board.json` SHA-256 `7e05a0c4…`) and accepts all 11 games. Scoring after the intake (`run_paste`, V11 CHALLENGER, $0) was not exercised here; the next scheduled run after a deploy is the first full game-day test.

## Shared verified delivery and Week 8 presentation (2026-12-26, decision PR #189)

This implements [the NHL betsheet parity decision](https://github.com/jbergmann56/sports-betting/pull/189), items 2–5, on top of the existing V11 path. Item 1 (manual and scheduled intake through the same V11 scorer) was already in place: `capture_intake` (scheduled) and `run_paste` (manual) both reach `run_paste.main`. Nothing here changes a model, tier, release or authorization.

- **One projection.** `gambling/betsheets/nhl/board.py`, `project()`. Every row of the run's sealed `betsheet_v1.csv` appears exactly once, in start-instant order (parsed UTC, not text). `master_sheet.build` and the inline board both consume it, so they cannot disagree.
- **Display roles (presentation only).**
  - Regular-season slates from 2026-12-20 (Week 8): Week 8 Structural is shown as Champion (the comparison lead), Day-0 as Challenger, and V15 Conditional Count as Challenger (totals only).
  - Weeks 1–7: Day-0 first.
  - Grand Salami is always Research.

  The labels match the ChatGPT view (`scripts/research/nhl_sheet_parity.py`). The master sheet keeps the original V11 role in **Model Role** and adds **Display Role**. Each inline row's details keep the original role, full tier, scoring status, authorized stake ($0) and diagnostic Kelly.
- **Signals and movement.** NEW / EXISTING / CHANGED / REMOVED are kept from the earlier run on the same Central date and game; a matchup on another date is never compared. Previous EV is shown only for the same model, game, market, side and handicap; a handicap change shows "line moved". The board also lists agreeing models and opposing positive sides in the same market.
- **Cash** (`accounts/nhl_cash.cash_views`, shared `cash_windows`):
  - Four completed weeks and tracked YTD (from 2026-09-19 Central) by V11 model, market and tier.
  - Game totals add an exact side-and-line view next to the broader cohort. `cash_windows.windows(match=...)` only narrows the cohort, and ticket links keep their side and line for it.
  - Grand Salami stays `GS_NO_STRICT_LINK`.
  - No sample is a dash, never $0; a settled zero shows as 1 bet / $0.
- **Externals.**
  - PuckCast (pregame moneyline, from V11's external spec at scoring time) is the inline benchmark. MomentumNHL is shown separately.
  - Each source's capture status comes from the morning receipt. The stale "parser pending" note is gone.
  - Grand Salami capture accepts Bovada's real pregame event status `U` (same set as PR #195). A complete slate and all three paired, open markets are still required, otherwise it is `BLOCKED_AGGREGATE_EVIDENCE` and the individual games are still scored.
- **Sealed delivery.** `master_sheet.publish` writes the workbook and then `board/<revision>/`, which holds `inline.json`, `nhl_inline.html` (shared eight-column template) and `receipt.json`. The receipt records:
  - run ID, slate date, ledger SHA-256;
  - SHA-256 of the master CSV and XLSX and `display_view.json`;
  - input hashes: quotes, Grand Salami spec, state and actual snapshots, daily receipt, official schedule, PuckCast and MomentumNHL specs, morning receipt;
  - renderer commit and dirty flag;
  - account import, link run and cash cutoff;
  - counts by display role.

  `board.load_verified(scored_dir)` re-hashes the newest revision and the run files before anything is shown, and raises if they don't match. A refresh (for example a new account link run) adds a revision and keeps the earlier ones. The certification checker now includes a `board` check.

**Verification on identical inputs (pinned stack: Python 3.13, numpy 2.3.5, pandas 2.2.3, scipy 1.17.0):**
- **Dec 22 (Week 8, 11 games, V11 run folder from `data/nhl_inline/runs/2026-12-22`).**
  - 198 ledger rows went to 198 board rows, with 37 positive rows in both the master sheet and the board, and the same positive set in each.
  - Zero EV, Kelly, PuckCast or odds differences from the ledger. Rows are chronological. The revision verified.
  - Display roles: Week 8 Structural 25 Champion, Day-0 5 Challenger, V15 7 Challenger (totals only); the original roles were kept.
- **Dec 17 (ChatGPT `NHL_BETSHEET_2026-12-17_UPDATED.json` against the board built from the same V11 scored folder).**
  - The contract and model key sets are identical (150). The positive sets are identical (26), and so is ChatGPT's 26-row short sheet. Tiers are equal.
  - The maximum difference in EV and Full Kelly is 0.
  - 48 PuckCast cells differ only because ChatGPT's `display.py` added PuckCast after scoring; the V11 ledger has none for that run. The app takes PuckCast only through V11's pregame external spec.
- `check_views` itself needs the Dec 21 chat-export format and its private workflow ZIP (`bc1ed960…`), which are not on this machine.

## Live intake fixes from the 12/26 game-day runs

Both scheduled runs on 12/26 failed at intake, so no sheet was produced. #195 fixed the 7:00 AM cause (Bovada pregame event status `U`); the 4:30 PM run then exposed two more:

- **Alternate-line warnings.** Bovada's v2 feeds list alternate-line ladders, team totals and props as "main" markets with composite ids (for example `G-2W-OU.Total Goals O/U.1191`). The shared parser keeps the first Game Lines market and warns about each later one: 248 warnings across the 11 games. NHL intake blocked any event with any warning, so it rejected every game.

  `capture_intake.blocking_warnings` now accepts only `duplicate main <market> market <composite id> ignored`, and only when every kept quote has a numeric Bovada market id. A duplicate with a numeric id (two real main markets) or any other warning still blocks the event.
- **Grand Salami rule text.** The aggregate's dated all-games-official-time rule is now in the event's `notes` field (`NHL Grand Salami - 12/26/2026 - All games must go official time`, four-digit year). The description is just `Away Goals @ Home Goals`. The rule is now accepted from the description or from the notes, with a two- or four-digit year. A wrong date or a missing rule still blocks, and the derived V11 header keeps the canonical title.

**Evidence.** The real 4:30 PM capture is now the fixture `tests/fixtures/nhl_capture_20261226_1630`. Replayed end to end in the pinned stack (intake, V11, master sheet, board) on that run's own state:
- all 11 games accepted;
- Grand Salami `CAPTURED_COMPLETE_PAIRS_RESEARCH`;
- 204 V11 rows, 35 positive (Week 8 Structural 21 Champion, Day-0 7, V15 5, Grand Salami 2 Research);
- board VERIFIED, with cash read from account link run 8 (no sealed earlier NHL run, so no cash sample yet).

## Partial-slate 4:30 PM refresh · owner decision 2026-12-28

On 12/27 and 12/28 the 4:30 PM `nhl morning` failed with "invalid/non-pregame schedule". Afternoon games (PHI @ CHI and NYR @ STL on 12/27) had started, and the shared-capture intake required the whole slate to be pregame. On 2026-12-28 Berg approved Codex's recommendation (12/28 §1F) to score the games that are still pregame.

**Intake (`capture_intake.prepare`).**
- **Which schedules count as partial.** When the official schedule is a partial update (`partial_update: true`; `nhl morning` always passes `--allow-partial`), a game counts as excluded when the schedule marks it `STARTED`, or when it is `PRE` but its start is at or before the capture time. Its Bovada event (often live) is skipped and never freshly scored.
- **What is recorded.** Each excluded game goes in `excluded_started` (game, start, reason `OFFICIAL_SCHEDULE_STARTED` or `SCHEDULED_START_BEFORE_CAPTURE`). The evidence and the capture receipt carry `slate_mode` `FULL` or `PARTIAL`.
- **Unchanged.** Every other check (freshness, identity, periods, prices, pairing) is the same. A schedule without `partial_update` keeps the old full-slate rule.

**Grand Salami.** On a `PARTIAL` slate it is not extracted (`BLOCKED_PARTIAL_SLATE_AFTER_FIRST_PUCK`), so it is never freshly scored after first puck. `partial_board` also blocks it on any incomplete slate. Earlier Grand Salami records stay as issued, with no repricing.

**No eligible games.** When every game has started, the intake writes `NO_ELIGIBLE_PREGAME_GAMES` in its capture receipt (exit 4). `nhl morning` ends with that status and exit 0, and earlier runs of the date are untouched.

**Scoring.** Unchanged: the V11 paste runner with `--allow-partial`. Started games' slots are kept as `BLOCKED_GAME_ALREADY_STARTED` rows; nothing is fabricated. One sealed delivery serves every view (#196).

**Certification.** `scripts/nhl_certify_run.py` accepts `NO_ELIGIBLE_PREGAME_GAMES` and reports `slate_mode` (`FULL`, `PARTIAL` or `NONE`), so full-slate and partial-slate runs are counted apart. V11 stays CHALLENGER at $0.

**Evidence.** On the real 12/27 4:30 PM capture and schedule (`tests/fixtures/nhl_capture_20261227_1630_partial/`), 5 of 7 games are accepted, 2 are excluded, 0 are rejected, and `partial_board` gives 5 complete games, no Grand Salami spec and 36 blocked slot rows. Tests are in `tests/test_nhl_capture_intake.py` (6 new), `tests/test_nhl_morning.py` and `tests/test_nhl_certify.py`.

## MomentumNHL automated pregame capture · owner decision 2026-12-28

Berg approved automated acquisition on 2026-12-28 (Codex §1D). `www.renenunez.dev/nhl/games` is server-rendered: a plain GET returns every game card, including the "Pregame win probability" blocks and the "Updated" publication stamp, without running scripts. The site's `robots.txt` allows `/nhl/games`.

When no `--momentum-html` is given, `nhl morning` now calls `momentum.fetch`. It sends one GET with an identifying user agent and keeps the raw response as `momentum/games.html`. `momentum/capture.json` records the URL, final URL, HTTP status, retrieval time, SHA-256, size and method. The unchanged parser then builds the V11 external spec.
- **Unchanged rules.** The page date must equal the slate date, and only complementary pregame moneyline probabilities are taken. V11 refuses any forecast published at or after puck drop.
- **Failures.** A wrong date, an HTTP error or a parse failure becomes `MomentumNHL: UNAVAILABLE: …`, and scoring continues without it. A saved page (`--momentum-html`) is still the fallback.
- **Comparison only.** MomentumNHL never authorizes or sizes a bet.
- **7:00 AM runs.** The 12/28 page was "Updated Dec 28, 12:00 PM EST", so the 7:00 AM run will usually find the previous day's page and report UNAVAILABLE. The 4:30 PM run gets the current slate.
- The site's `/data` page also publishes downloadable tables. That may help Codex's historical evaluation; nothing here uses it.

**Tests.** `tests/test_nhl_momentum_fetch.py` uses a fixture derived from the real 12/28 server response (`tests/fixtures/nhl_momentum_server_20261228/`, with scripts, styles and attributes removed; the raw SHA-256 is in its header). It covers 7 games published 17:00 UTC, the raw-byte receipt, the HTTP error path and the wrong-date refusal.

## PuckCast website: not scraped

On 2026-12-28 Berg asked to "scrape info from website" instead of setting `PUCKAPI_KEY`. PuckCast's Terms of Service, §8 Acceptable use, say users agree not to "scrape, harvest, resell, or redistribute PuckCast data or predictions without written permission". Their `robots.txt` also disallows `/api/`. So no website capture was built.

PuckCast stays `UNAVAILABLE: PUCKAPI_KEY not set`. It can come back through their official PuckAPI with a key Berg sets, or through written permission from PuckCast. The December post-scoring join stays historical display evidence only (Codex §1B).

## Cash-history freshness gate (2026-12-28)

Cash columns now pass the shared freshness and reconciliation check (`gambling/accounts/freshness.py`). A stale accounts database or one that disagrees with the latest weekly export shows `STALE_DATABASE` or `RECONCILIATION_MISMATCH` instead of values, and scoring is unchanged. Each run writes a receipt to `data/reports/cash_receipts/NHL/`. See `docs/betsheets/tracked-cash.md`.

Publication check (2026-12-28): after the NHL morning or refresh publishes its `_current` copies, `gambling.ops.verify_publication` checks the published workbook against its CSV, the hashes against the pointer, sealed run and Drive, and the sheet against the cash receipt. The result is recorded as `steps.publication_check` in the morning receipt and in the health summary. Scoring is unaffected.

V11 output encoding (2026-12-29): the frozen V11 scorer writes its CSVs in the Windows code page. `gambling/betsheets/nhl/v11_text.py` reads them as UTF-8 (with or without BOM), then cp1252, strictly, in `inline_export.read`, `master_sheet.read_rows` and `partial_day0.read`. This fixes the 12/29 16:30 failure (`UnicodeDecodeError` on byte 0x97, an em dash in "MARKET/SIDE ONLY — NOT MODEL"). The frozen runtime is unchanged. Tests: `tests/test_nhl_v11_text.py`.

Absolute data folder (2026-12-30): `morning.run` resolves `--data-dir` to an absolute path (`data_root`). V11 steps run with the staged engine as their working directory, so the scheduled task's relative `data` made their path arguments point inside the engine. On 12/29 the paper archive failed with `FileNotFoundError`, giving `COMPLETE_DELIVERY_RETRYABLE`, and the settle steps likely ran against no state. Test: `tests/test_nhl_v11_text.py::DataRoot`.

Cash IDs on the sheet (2026-12-30): the NHL master sheet adds "Cash import" and "Cash link run" after "4W Window CT". These are the accounts run and link run behind each row's cash (a dash when no accounts database is supplied), so the publication check can compare them with the cash receipt. Test: `tests/test_nhl_master_sheet.py::test_rows_print_the_accounts_and_link_run_behind_their_cash`.
