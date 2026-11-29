# NHL — model and bet-sheet authority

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
