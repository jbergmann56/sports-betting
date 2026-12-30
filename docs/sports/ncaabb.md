# NCAABB — model and bet-sheet authority

## Shared daily and manual betsheet • December 26, 2026

Use [one daily command](../../gambling/betsheets/ncaabb_operational/DAILY_WORKFLOW.md) for both assistants. This section supersedes the December 24 descriptions of the first master sheet and its missing integrations below. Use one saved run for a comparison. Switching the registry, account revision, quote type or feature source creates a different run.

| Item | Saved capture | Manual research |
|---|---|---|
| Intake | Original Bovada quotes and IDs, saved quote clock | Original paste, archive or inferred cutoff, hashed source receipts |
| Features | Existing current/prior schedule builder. Save the exact scored inputs once | Phase 4 pinned inputs and declared inferred-week assumptions |
| V4 | Frozen joblib through v4_engine.run_v4 with strict capture helpers | Same binary, entry script and runner with separately pinned research helpers |
| Extra scores | Optional pinned V5 shadow and T-Rank ML evidence. No inferred comparisons | V5 shadow and supported T-Rank comparisons kept separate |
| Authority | Preserve original registry and row-level eligibility | Research only. Official mode still blocks uncertified inputs |
| Cash | Explicit reconciled --ncaabb-history configuration, otherwise unavailable | Reconciled history required. Optional versioned comparison review |
| Outputs | Run directory before final archive seal | publication/ inside a completed daily.json delivery |

The capture adapter requires verified timing. The research adapter accepts manual terms with unknown quote time, never for authorization. Do not route an unverified paste through capture, backfill a missing release from another price, or certify identical forecasts from different schedules. A positive EV alone confers no eligibility. The daily command uses the shared ledger for the interactive view and master workbook without another model invocation. V4 original full_segment joins through release and quote ID, never by matching team text. The original account version label NCAABB_V4_THROUGH2025 is kept distinct from the registry release ID NCAABB_V4_PROD_THROUGH2025. Only explicitly linked original tickets contribute to its cash.

### Reconciliation plan

1. Preserve both original archives and compare source keys, controls and frozen artifacts. Reject a switched model or helper.
2. Use the shared publication and reporting paths. Compare every row for identity, probabilities, odds, EV, tier, Kelly, release and applicable cash. Exercise each input profile and the missing-evidence cases.
3. PR #186 integrated #177 into main at 25081a5. Use the optional comparison receipt described in the daily workflow. No scheduled deployment, model authorization change or benchmark acquisition is implied.
4. Retain both historical routes for evidence. For rollback use the prior reviewed revision with its original source, account snapshot and registry in a fresh output directory. Keep completed deliveries immutable.

## Phase 4 · Season 2027 daily research candidate

[Daily scoring](../../gambling/betsheets/ncaabb_operational/DAILY_WORKFLOW.md) derives features from hashed ESPN receipts. New runs use the confirmed calendar below. The two-conference-ID filter remains a research assumption. Past results enter strictly before each target date. Through inferred week 7 use the frozen prior and mask slopes. From inferred week 8 use current ratings and 28-day changes. A missing required prior blocks that matchup even if the rating solver can include its earlier games. Only neutral courts permit reversed orientation.

Independent replay matched all 198 prior values and 66 masked slopes on December 20 and all 320 numeric inputs on December 21 within 1e-9. The 2,102 matched final pairings include a cross-source date difference and a score difference. Their use for comparison gives no authority to revise source records. The original WEEK mapping, game eligibility and time-linked scoring snapshots are unverified. Official scoring remains blocked. V4 retains its frozen role. V5 remains shadow only. Neither replay nor file-level compatibility with November 26 certifies the missing December 1 standalone application.

## Phase 3 · Retrospective model agreement

A positive frozen model EV evaluated on the side the user held, at the actual ticket price, identifies historical agreement. It cannot establish a recommendation, authorization, or why the user placed the wager. Record the V4 and V5 results separately. Decisions in the overlap group count once in the partition. The same ticket can contribute to each model's separate comparison. Never add results across models or displayed board rows.

For the December 21 review, reconstruct Early inputs from the frozen prior, pregame venue and game information. Spread tickets supply the signed line. A moneyline needs the archived two-sided market anchor and handicap. Reprice the original forecast at the ticket price without combining the ticket with an unrelated opposite quote. Evaluate competing snapshots before joining any cash. Keep inconsistent classifications and unsupported tickets out of comparison cohorts. Undated manual boards are descriptive evidence only. No live wagers or voids qualify. Preserve the exact 4W and YTD original columns even when empty. See the [comparison workflow](../../gambling/betsheets/ncaabb_operational/DAILY_WORKFLOW.md).

## Manual intake and research delivery · December 21, 2026

The [operational replay](../../gambling/betsheets/ncaabb_operational/DAILY_WORKFLOW.md) checks time-stamped ESPN and T-Rank responses before joining a same-day feature reference and manual lines. V4 and V5 retain frozen probabilities, tiers, push treatment and Kelly outputs. T-Rank EV is a separate pre-tip moneyline comparison calculated at the supplied price. A missing or invalid benchmark stays blank. An as-of final retains each observation. Equal-time conflicting scores have no selected result.

Week 8 remains uncertified. The earlier inferred-week fixture is isolated research. Manual prices lack authenticated timestamps and bookmaker IDs. The board grants no wager authority. Historical attribution requires reconciled original V4 release, market and segment links. A user-specified partial-year reporting start must be labeled and independently covered. Never use account totals to fill unsupported segments.

Follow the permanent [betsheet and modeling session boundaries](../engineering-policy.md#betsheet-and-modeling-sessions) for every sport. Route model development to the separate modeling session.

The [shared eight-column betsheet](../betsheets/all-sports-inline.md) takes precedence over all earlier in-chat layouts below. Preserve full exports and sport-specific scoring and evidence rules.

**Archived source:** `legacy_models/ncaabb_v4/; legacy_models/ncaabb_v5/`  
**Working scope:** NCAABB V4 frozen release and V5 shadow research  
**Current certification:** frozen-replay adapter `gambling/models/ncaabb/v4_legacy.py` reproduces the archived Nov 1 V4 output exactly (golden `NCAABB_V4_20261101`). The golden's two external inputs were recovered by hash on 2026-12-22, and the replay passed again ([recovery](../golden-fixtures.md#recovered-without-the-original-package-2026-12-22)). It covers that archived board; live use needs the items below.

## Frozen V4 adapter (2026-11-25)

- **Release:** `NCAABB_V4_PROD_THROUGH2025` (CHAMPION, wager-authorized; effective date inferred, PR #4 decision 6). **Champion role confirmed by the user 2026-12-15** (migration 0016, evidence `USER_CONFIRMED`; the original `INFERRED` row and the 2026-10-06 effective date are kept; scope and open questions in `docs/research/decisions/2026-12-15-ncaabb-v4-champion-confirmed.md`).
  - `NCAABB_V5_PROSPECTIVE_SHADOW` (first score 2026-11-06) and `NCAABB_V4_VALIDATION_FROZEN2024` (retrospective only) have no scorer for this board and are not on the sheet.
- **What runs:** the unchanged `prepare_and_score.py` (via `rebuild_nov01_offline.py`) and `score_ncaabb_v4.py`, using `NCAABB_V4_PRODUCTION_CANDIDATE.joblib` (scikit-learn 1.8.0 mandatory). The master and the 2026 schedule come from the reproducibility package, hash-checked.
- **Quotes:** parsed from the archived Bovada response by the shared `gambling/core/bovada.py`: 14 events, 76 sides. Events the preparer blocked are `BLOCKED` with its reason. On Nov 1 that is Villanova @ Notre Dame: "Captured after scheduled tip / not a pregame quote".
- **Probabilities:** `selected_probability` is V4's conditional non-push probability. V4 also supplies `estimated_push_probability` (the segment's integer-line push rate on integer lines, else 0). The row is unconditional: P(win) = (1 − push)·p, P(loss) = (1 − push)·(1 − p), P(push) = push. EV equals `expected_unit_net_at_quote`, and Full Kelly equals `full_kelly`. Each market evaluates one side; the other is `NOT_EVALUATED_BY_MODEL`.
- **Action classes:** these follow V4's recorded pre-bet eligibility (`stake_eligible`): eligible → QUALIFIED; ineligible Lean → LEAN; otherwise PASS. The tier label stays in `original_tier`.
  - On Nov 1, V4 marks 9 rows eligible: 2 tier B and **7 tier Lean**, all positive-EV. All 9 are therefore PRODUCTION_QUALIFIED.
  - **Open for ChatGPT/user review:** whether a stake-eligible V4 "Lean" should count as a production qualifier. The adapter records what V4 recorded and does not re-tier.
- **Adjusted Kelly:** `final_recommended_kelly` = Full Kelly × evidence factor × health multiplier × portfolio factor (1.0, no correlation optimizer). Method `V4_EVIDENCE_FACTOR_HEURISTIC`, certification `LEGACY_NOT_PORTFOLIO_CERTIFIED` (PR #4 decision 2).
- **Master append:** `append_run_to_master` appends each run's games to `ncaabb/master` (see `docs/model-data/README.md` §6a).
- **Sheet:** 76 rows: 35 scored (9 PRODUCTION_QUALIFIED, 26 PASS), 35 not evaluated, and 6 BLOCKED/QUOTE_NOT_OFFERED. Regression sheet: `tests/fixtures/betsheets/NCAABB_V4_20261101_betsheet.csv` (SHA-256 `ce540699…`).

**Before live use:**
- A daily preparer on new captures: schedule refresh and ESPN/team mapping.
- A results builder for the 76 master-only columns.
- A V5 shadow adapter.
- Reconciling the Nov 6–10 user-database NCAABB batches (V4 and V5) against this adapter.

## Current-season ratings and V4 feature rows (in progress, 2026-12-23)

These are the first pieces of the daily preparer above. They build inputs only: neither module scores, writes a sheet, runs on a schedule, or changes any release or authorization.

- **Ratings.** `gambling/features/ncaabb_current_srs.py` ports the ridge-graph solve (prior weight 5) from the golden fixture's `prepare_and_score.py::solve_season` and adds a point-in-time cutoff. It produces SRS, OSRS and defensive allowance for any current-season date. Only games completed before the cutoff count.
  - **Source:** the SportsDataverse ESPN men's college basketball schedule release, the same source the Nov 1 fixture used.
  - **D1 filter:** both conference IDs present. That gives 365 teams.
  - **Prior layer:** exposed separately (`season_end_ratings`, `prior_and_current_ratings`, `games_played_before`).
- **Feature rows.** `gambling/features/ncaabb_feature_row.py` turns a board parsed by `gambling/betsheets/ncaabb_operational/bovada_paste.py`, plus those ratings, into the column set `legacy_models/ncaabb_v4/score_ncaabb_v4.py` requires.
  - **Matching:** team names use the fixture's normalization, and neutral site and tip time are cross-checked against the schedule.
  - **Rating layers:** both layers are always present, because the scorer chooses between them itself (`week_early`).
  - **Unmatched teams:** a team that can't be matched gives a `BLOCKED` row, not a guess.

**Known gaps (open):**

- **Prior anchor.** The original fixture anchored 2025–26 season-end ratings on a historical prior rebuilt from `NCAABB_DB_CLEAN_REBUILT_2021_2025.csv`, which isn't in this checkout. This module anchors that season on 0 instead: the same algorithm with a different anchor. That's an approximation, and its effect on V4 has not been measured.
- **`srs_slope_28d`** is not computed yet.
- **Week boundary, confirmed by Berg on 2026-12-23.** `season_week` is 1 + whole weeks since the season's first scheduled game. No canonical NCAABB week source exists for real dates, so this definition is the standard. It decides V4's week-8 early/late cutover.
- **Quotes are pasted, not authenticated.** The input is a manual Bovada paste, so rows built from it carry no Bovada quote time or IDs and stay unauthenticated (`MISSING_PREGAME_RECEIPT` rules apply).
- **End-to-end scoring:** done on 2026-12-23 through the live daily pipeline below.

**Tests.** `tests/test_ncaabb_current_srs.py` (3) and `tests/test_ncaabb_feature_row.py` (5) are unittest tests. They skip without numpy, pandas and scipy, so the contracts CI job (openpyxl only) skips them. The golden-replay job, which installs `requirements-models.txt`, runs them. 8/8 passed on Windows (Python 3.12.7, scikit-learn 1.8.0) on 2026-12-23.

## Live daily pipeline · `python -m gambling daily NCAABB` (2026-12-23)

`gambling/pipeline/ncaabb.py` (`gambling.pipeline.ncaabb/2`) builds a sheet for any date from a capture `quotes.csv`. It uses the shared daily layout (`pipeline/common.py`), the same as NHL. It is a generalized wrapper (`UNVALIDATED_GENERALIZED_WRAPPER`): there is no golden fixture for a live date, and without a registry no row can be production.

1. **Quotes:** the capture rows for NCAABB games on the slate date (Central), copied to `inputs/quotes.csv` and hashed.
2. **Board:** `gambling/models/ncaabb/v4_live.py::quotes_to_board` groups each event's six sides into the row the feature builder expects. It keeps the real Bovada event ID, so `game_id` is `BOVADA_<event_id>`.
3. **Features:** the current-season ratings and feature rows above.
   - **Schedules:** fetched from the SportsDataverse release for the inferred season (`--current-schedule` / `--prior-schedule` take a local file instead).
   - **Season label:** the year the season ends, so 2026-27 is 2027.
4. **Scoring:** the unchanged frozen scorer, run as a subprocess.
   - **Interpreter:** `--python` names one with scikit-learn 1.8.0 and numpy 2.x. The model file does not load under numpy 1.x. On the PC that is `C:\Github\Sports-Betting\.venv\Scripts\python.exe`.
5. **Sheet:** `v4_legacy.adapt` (unchanged mapping) and `build_live_sheet`, through the shared `assemble`.

**Pregame check.** A row is blocked when its tip is at or before the **latest quote time in the capture** (manifest `pregame_check`, basis `LATEST_QUOTE_AS_OF`). Only a capture with no quote times falls back to the run start (`RUN_STARTED_NO_QUOTE_TIME`).
- **Why:** pipeline /1 used the run start, so a sheet built after the first tip blocked every row. That happened to the Dec 23 sheet `20261224T012637Z`: quotes at 21:49 UTC, run at 01:26 UTC, all 30 rows BLOCKED. That sheet stays as it is.
- **Ratings:** these count only games completed before the slate date, so a late run cannot pick up same-day results.

**Tips missing from a paste.** When a paste clips the shared time header, the tip is recovered from the schedule by team match. The row's `tip_time_source` records this. The recovered tip then gets the same pregame check.

**Unpriced markets.** A market Bovada did not price (for example a moneyline) scores with no EV or Kelly. A price on only one side of scorer and quote still raises an error.

**Verification, 2026-12-23.** The Dec 23 board (the saved `inputs/quotes.csv`, quotes at 21:49 UTC) was re-scored with `--no-record` as run `20261224T033518Z`.
- **Scored:** 5/5 games, 30 rows.
  - 2 QUALIFIED_NOT_WAGER_AUTHORIZED: Marquette ML −400 and St. John's ML −370, both tier B.
  - 12 PASS, 14 NOT_EVALUATED_BY_MODEL and 2 QUOTE_NOT_OFFERED.
- **Authority:** none, because no registry was passed.

The same day's live `gambling fetch --sports NCAABB` (20:43 CT) returned `NO_EVENTS`. A real Bovada capture has not yet been scored end to end.

**Open:**
- Cash/accounts columns (item D).
- The standard 24-column `master_betsheet_pos_ev` tab (item C).
- A scheduler task (item E).
- `srs_slope_28d` and the prior anchor gaps above.

**Tests.** `tests/test_ncaabb_live_pipeline.py` (13). The CLI, import and unpriced-market tests run in the contracts job. The rest need numpy, pandas and scipy and run in golden-replay. The pipeline test stubs the scorer.

## CLI entry point, B2 live proof, and `master_betsheet_pos_ev` first cut (2026-12-24)

**CLI.** `python -m gambling daily NCAABB --date <d> --capture <quotes.csv>` is wired into the shared CLI (`gambling/cli.py`): `NCAABB` added to `daily`'s sport choices, plus `--current-schedule`, `--prior-schedule` and `--python` flags that forward to `run_ncaabb_daily`. Season labels and schedule URLs default from the slate date when not given.

**B2 live proof (confirmed live by Berg, not from this sandbox — it has no network path to Bovada).** `fetch --sports NCAABB` reached Bovada for real on 2026-12-23 at 23:43 CT and correctly returned `NO_EVENTS` (no NCAABB games left pregame that Christmas Eve night). `daily NCAABB` then correctly refused to score the empty capture (`BLOCKED: no capture with NCAABB quotes`) rather than fabricating a sheet. Both halves of the live chain behaved exactly as designed on a real empty board. A populated-board proof is still open — the next real D1 slate is 2026-12-28 (1 game), with real volume from 2026-12-29 — and must be run from Berg's own machine or his other local session, not from here.

**`master_betsheet_pos_ev` — item C, scoped-down first cut.** `gambling/betsheets/ncaabb/master_sheet.py` reshapes the existing, already-scored `betsheet.csv` rows (nothing is rescored) into the standard 24-column layout from `claude/betsheet-standard.md`, filtered to positive EV, and `run_ncaabb_daily` writes it alongside the existing sheet as `master_betsheet_pos_ev.csv`/`.xlsx` plus `master_betsheet_notes.json`.
- Columns 1–10, 16–19, 21 map directly from the existing row fields (Segment/Tier from `original_tier`, Qualification from `release_wager_authorized`/`release_role`/`recorded_role`, Signal Status read straight from the row's own `new_vs_previous` — no second run-diff computed here, unlike NHL's master sheet).
- Column 11 (External baseline EV, T-Rank) and columns 12–15, 20, 22–24 (cash/accounts, item D) are a dash with the reason printed in the notes file — never fabricated, never $0, per the standard's own "unavailable values" rule.
- NCAABB additions (SRS/OSRS/Def Allowance for both teams, D1 vs D1, Season Week, Rating As-Of Date, Tip Time Source) are joined on event ID from the per-game feature inputs that `build_feature_rows` already computes during scoring but previously discarded. `gambling/models/ncaabb/v4_live.py` gained a small additive function, `feature_inputs_for_capture`, that recomputes just that dataframe (deterministic, no extra network) so the pipeline can persist it to `inputs/features.csv` without touching `score_live_capture`'s existing, already-tested signature or behavior. A join failure (missing/unreachable schedule) degrades to a dash sheet; it never blocks the run, since `features.csv` is enrichment, not part of the scored contract.
- **Not done** (left for the full certification migration, not attempted in this pass): run-folder/archive sealing (`run_archive.json`, SHA-256 manifest), the `archive verify`/`reproduce` CLI, and the interactive filterable HTML that the full standard specifies.

**Verification, 2026-12-24.** Re-scored the saved 5-game, not-yet-played 2026-12-30 board: 2 of 30 rows were positive-EV and landed on the master sheet with T-Rank/cash columns dashed and all nine SRS/OSRS/etc. additions populated from the joined feature row. `tests/test_ncaabb_master_sheet.py` (new, 14 tests) covers the column mapping, the positive-EV filter, the Bovada-prefix strip on the feature join, and the pipeline wiring including the features-join-failure-does-not-block-the-run case. Full NCAABB suite: 56 passed, 2 skipped.

**Open, unchanged from the prior entry:** cash/accounts columns (item D — deliberately not started this pass; real financial-reconciliation code with strict hash/evidence requirements and no shared cross-sport implementation to reuse, needs Berg's call on approach first), a scheduler task (item E), `srs_slope_28d`, and the prior-anchor rebuild.

## Run folders sealed with `run_archive.json` (2026-12-25)

`run_ncaabb_daily` now calls `gambling.pipeline.run_archive.seal(run_dir, started)` as the very last step of
every run, after `manifest.json`'s final write (which already includes the `master_betsheet_pos_ev` block added
2026-12-24). This is the same shared `gambling/pipeline/run_archive.py` module NBA and NFL have used, and
NCAAFB adopted on 2026-12-24 (`#167`) — no NCAABB-specific archive code was written, just a two-line call at the
end of the pipeline, mirroring NBA's and NFL's own `out["archive_sha256"] = run_archive.seal(run_dir, now)`
pattern (the seal's SHA-256 goes into the returned dict for CLI display, never back into `manifest.json`, so the
file list `run_archive.json` records stays accurate).

- `run_archive.json` records the path, byte count and SHA-256 of every file in the run folder (itself excluded),
  so a later silent edit or corruption is detectable with `run_archive.verify(run_dir)` (`INTACT` / `MODIFIED` /
  `UNSEALED`).
- NCAABB does not yet have accounts/retro-attribution context (item D), so only `seal`/`verify` are used —
  `write_context` and `backfill_run` (the NBA/NFL-specific halves of the module, for accounts/look-back context
  and pre-archive backfill) don't apply yet and weren't touched.
- **Still not done:** the `reproduce`/`archive verify` CLI subcommands under `gambling/cli.py`'s `archive` command
  group (NBA, NFL and NCAAFB already have these) and the interactive filterable HTML the full
  `master_betsheet_pos_ev` standard specifies. Both are mechanical wiring, not financial judgment calls, so
  they're reasonable candidates for a future overnight pass.
- Verification: two new tests in `tests/test_ncaabb_master_sheet.py` — `archive_sha256` is present on the
  returned result and is exactly 64 hex characters, and separately, that it equals the SHA-256 of the
  `run_archive.json` actually written to disk, and that `run_archive.verify(run_dir)` reports `INTACT`
  immediately after a run. Full NCAABB suite still green. No score, tier, release, authorization or sizing
  change — `run_archive.json` is a new output file only.

**`archive verify` CLI subcommand already works for NCAABB (2026-12-25).** `gambling/cli.py`'s `cmd_archive`
calls `run_archive.verify(Path(args.run_dir))` directly, with no per-sport branch, so `python -m gambling
archive verify <run_dir>` already recognized a sealed NCAABB run folder as `INTACT` the moment archive sealing
landed above — no NCAABB-specific CLI wiring was needed. Updated the command's help text (it previously said
"Run archive (NBA, NFL)", which undersold what it already covered) and added a test that shells out to the
real CLI subcommand against an NCAABB-sealed run folder and checks the JSON report.

**`reproduce` CLI subcommand — not built, left as an open design question.** Unlike `archive verify`,
`reproduce` genuinely is sport-specific in its existing NBA/NFL implementations (`reproduce_nba_run`,
`reproduce_nfl_run`): it re-runs the frozen scorer against the run folder's own stored inputs and diffs the
result against what was recorded, row by row. For NCAABB this runs into a real gap: `run_ncaabb_daily` stores
the post-filter Bovada capture locally (`inputs/quotes.csv`, hashed), but the current/prior-season schedule
CSVs the scorer reads are only referenced in the manifest by path or URL — not copied into the run folder, and
no hash is recorded for them. Building `reproduce_ncaabb_run` before deciding whether (and how) to archive
those schedule inputs locally would either silently expand scope (archiving schedule data is a new behavior,
not wiring an existing one) or ship a `reproduce` command that can't actually detect a schedule-data change.
Flagged for Berg rather than decided here.

## Required model audit

Audit early-season feature completeness, moneyline orientation, champion vs shadow, T-Rank baseline if actually available and model-specific Kelly calibration.

Preserve market-specific champion/challenger/research distinctions, immutable release IDs and original-at-quote authorization. Record source cutoff, scoring/quote UTC times, production gates, holdout evidence, calibrated P(win/push/loss), EV, Full Kelly and Adjusted Kelly. A missing model artifact must be labelled blocked, not silently reimplemented as an unapproved authority.

## Bet-sheet acceptance criteria

Use `docs/betsheets/shared-contract.md`. Show all event/market/side rows (positive/zero/negative, Pass, Lean, blocked/unscorable), chronological order, original tier, model release, actual quoted price, EV, Kelly variants and reason when a figure is unavailable. Where an outside baseline or sport-specific diagnostic is used, document the real source, refresh time, and comparison calculation.

## Before production promotion

- [ ] Name and hash frozen model release and inputs.
- [ ] Reproduce historical scoring with golden fixtures including negative EV and missing-data rows.
- [ ] Compare new outputs to original historical model output without rewriting recorded observations.
- [ ] Document version, tier/eligibility changes, new-versus-existing bet logic, and tests.
- [ ] Update `ROADMAP.md`, `docs/model-authority.md`, and this file in the same PR.

## Operational betsheet workflow (2026-12-02)

The manual-board operational workflow is now synchronized in `gambling/betsheets/ncaabb_operational/` and merged through PR #33. It includes the Bovada paste parser, fail-closed cash-manifest/cohort validator, pregame metadata gate, same-date replay runner, and workbook exporter. Focused operational tests pass 21/21, and the existing NCAABB repository checks pass 5/5.

This workflow remains research-only. The December 1 workbook is preserved as an existing research output; fresh-date feature acquisition, newer ledger/provenance refresh, quote-time verification, T-Rank freshness, and production promotion remain open gates. No V5 authorization or wagering authorization changed.

## Input-gate hardening (2026-12-02)

The operational gate now rejects empty boards and invalid tip dates, validates required ISO-8601 start times, validates optional scoring timestamps, and has explicit regression coverage for missing total prices. The focused operational suite passes 25/25. This remains research-only; quote timing, fresh-date feature acquisition, and V5 production authorization remain unresolved.

### NCAABB read-only cash export (2026-12-07)

`gambling/betsheets/ncaabb/cash_reference.py` exports settled NCAABB cash from the accounts database (schema 4) without writing to it. It checks the source hash, backup, DQ run, market controls and integer cents. Cash is assigned to a model segment only when the original score, the pregame quote and the ticket placement time are all verified in order; other cash stays unattributed. Outputs are account data and stay outside Git. It changes no model, tier, EV or authorization.

## Decisions of 2026-12-15

- V4 champion role confirmed (above). Not decided by it: whether a stake-eligible V4 "Lean" is a production qualifier, the Adjusted Kelly method (Q2), V5.1.
- Operational path: the Dec 1 standalone `ncaabb_betsheet` V1 package is to be folded into `python -m gambling` as the single NCAABB path, after a line-by-line comparison with `gambling/betsheets/ncaabb_operational` and a byte-identical Nov 26 reproduction. Not implemented yet.
- Master dataset storage: Google Drive with hashes recorded like other model data. Not implemented yet.

## Running account integration

The operational board exporter accepts --ncaabb-history pointing to the private account configuration and discovers data/accounts/ncaabb.json by default. Configured exports read the running accounts first, validate archived original scores, then write the full 30-column workbook and cash fields in the JSON and positive CSV. Only explicit --legacy-cohorts historical replay retains the prior 26-column format. See the architecture and shared betsheet contract. The standalone history store is additive and does not change accounting or model authorization.

Verification on 2026-12-21 included python -m unittest discover -s tests -p "test_ncaabb*.py" and test_sheet_links.py, a private backup replay, an unchanged refresh, a synthetic additional settlement with ambiguous and exact links, and a full 396-row payload comparison. No model outputs or original cash amounts changed. Deployment requires reviewed integration and an approved private configuration.

Review hardening includes rejecting imports newer than DQ, duplicate score drift and inconsistent market aliases. Archived dual batches predate the normalized production_authorized field. Only the immutable reviewed list can use the original V4 stake eligibility, V4 authoritative flag, exact raw offer and pre-bet timestamp from those hash-pinned files. New tickets must use normalized authorized scores. External wager IDs resolve through the NCAABB baseline. Account and model file hashes record the first publication of each logical result and are excluded from its identity so an unrelated shared link append cannot retrigger publication. A failed NCAABB evidence check blocks the cash export independently of other sports. The history view is the last successful snapshot only.

### Calendar check and comparison evidence • December 26

The 6,154-game schedule (SHA-256 e5bf626653ae1604d49f1624bea3a3096853128c34d168430041cdb830704c0a) starts on November 1, 2026. Both paths agree for all 56 dates through December 26. Week 8 begins December 20. The previous manual November 2 anchor shifted Sundays. Keep those archived runs unchanged. An inferred December 20 rerun produced 99 Established V4 market rows for 33 games. Calendar agreement alone does not establish parity of the prior bootstrap, game eligibility, 28-day slopes or original time-linked predictions. Keep official manual intake blocked.

## Scheduled task · `Gambling NCAABB` (owner decision 2026-12-28)

Berg approved scheduling on 2026-12-28, on Codex's recommendation of the same day: 7:00 AM and 4:30 PM Central through 2027-03-14, the end of the regular season and conference tournaments (`scripts/betsheet_schedule.json`). V4 stays the champion as registered (migration 0016). Unsupported V5 and T-Rank fields stay unavailable, and nothing about authority changes.

- **Runner, `scripts/morning_ncaabb.bat scheduled`:**
  1. Waits until no NBA, NFL or NHL task is running, so only one task writes `gambling.sqlite` at a time.
  2. Runs `fetch --sports NCAABB`. If the capture fails it stops, so no sheet is ever built from an older board.
  3. Runs `ingest --all`.
  4. Runs `daily NCAABB --date <today, Central>`, which uses the capture just taken.
  - Log: `data\logs\morning_ncaabb.log`. The disk preflight applies (`docs/operations/morning-routine.md`).
- **Install (Berg, on the PC).** Run these after a deploy, from the deployed runtime, so the task runs the same code as NBA, NFL and NHL:

      powershell -ExecutionPolicy Bypass -File C:\Github\.worktrees\Sports-Betting\<runtime>\scripts\register_ncaabb_task.ps1

  `deploy_runtime_main.ps1` now includes `Gambling NCAABB` in the tasks it moves, so later deploys carry it along.
- **Still open:** the first populated-board scheduled run (its capture ID, row count and receipts go to Codex), cash columns (decision 2, option c), V5/T-Rank receipts, delivery parity and operating certification.

## Cash-history freshness gate (2026-12-28)

Cash columns now pass the shared freshness and reconciliation check (`gambling/accounts/freshness.py`). A stale accounts database or one that disagrees with the latest weekly export shows `STALE_DATABASE` or `RECONCILIATION_MISMATCH` instead of values, and scoring is unchanged. Each run writes a receipt to `data/reports/cash_receipts/NCAABB/`. See `docs/betsheets/tracked-cash.md`.

## Scheduled cash columns (2026-12-28)

`daily NCAABB` uses the standard history config `data/accounts/ncaabb.json` when `--ncaabb-history` is not given, so the scheduled task fills verified original-V4 cash. The 4W/YTD bets, P&L, cash as-of, start and `history_note` columns are always present. Without verified history they are blank with the reason. A failure of the default config never blocks scoring; an explicit `--ncaabb-history` failure still does. Tests: `tests/test_ncaabb_both_routes.py::CaptureCash`.

Cash freshness, fail closed (2026-12-29): when the shared freshness check cannot assess the accounts database the history config names, `add_cash` withholds every cash value with `SOURCE_UNAVAILABLE` and the reason. This covers a missing or stripped database, a failed integrity check, or a check that raised. Scoring and champion/challenger separation are unchanged. Tests: `tests/test_ncaabb_verified_cash.py` (`test_failed_freshness_assessment_withholds_ncaabb_cash`, `test_minimal_accounts_snapshot_is_unassessable_and_withholds_cash`).

Published cash columns (2026-12-29): the shared sheet writer (`gambling/betsheets/export._private_columns`) now appends the NCAABB verified-cash columns (`four_bets`, `four_pnl`, `year_bets`, `year_pnl`, `cash_as_of`, `cash_start`, `history_note`) to `betsheet.csv` and the workbook. Before, they were computed (manifest `cash: VERIFIED`) but never written, so the 12/29 scheduled sheets had no cash columns.
