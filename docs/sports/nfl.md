# NFL — model and bet-sheet authority

Follow the permanent [betsheet and modeling session boundaries](../engineering-policy.md#betsheet-and-modeling-sessions) for every sport. Route model development to the separate modeling session. See the [NFL betsheet roadmap](../../ROADMAP.md#nfl-betsheet-phases-1115).

The [Phase 14 ticket ledger](../betsheets/nfl-positions.md) reconstructs gross open exposure at a specified instant. Keep later settlement facts separate from point-in-time exposure. Require authenticated wallet records and preserve original authorization and Kelly provenance.

[Phase 13 settlement reporting](../betsheets/nfl-performance.md) uses the Phase 8 account and link checks. Preserve partial coverage, primary cash, original release permissions and separate overlapping model views. Retain unknown expectations and unmatched tickets.

[Phase 12 price history](../betsheets/nfl-inline-layout.md#phase-12-price-history) uses read-only public Bovada observations and original release EV. Opening means first observed. Compare only verified pregame quotes. Retrospective CLV stays outside scoring and wager attribution.

The [Phase 10 operating procedure](../operations/nfl-phase10.md) covers scheduled evidence,
calibration and forecast drift, rollback rehearsal and owner acceptance. Preserve Phase 5
certification independence and all existing approval boundaries.

The [shared eight-column betsheet](../betsheets/all-sports-inline.md) takes precedence over all earlier in-chat layouts below. Preserve full exports and sport-specific scoring and evidence rules. Each inline table saves and resets its filters independently by root ID.

The [approved Phase 6–10 roadmap](../../ROADMAP.md#nfl-phases-610--approved-december-18-2026) governs follow-up work. Phase 6 is research-only. Phase 5 continues on the deployed v4 revision without a reset. Retain the December slate roles, original quote-time decisions and all existing moneyline and sizing restrictions.

For historical v3 slate reviews, preserve the original Week 9 input label and distinguish it from the feature file’s through-week value. See the [December 26 timing audit](../research/nfl/2026-12-25-phase6-inventory.md#december-26-feature-timing-audit). Neither field alone authenticates time of availability.

The [Week 15 research review](https://github.com/jbergmann56/sports-betting/pull/118) completes provisional grading. The 11 later forecasts belong to the original 22. Keep the five nfelo comparisons and 15 joint games separate. The [December 25 inventory](../research/nfl/2026-12-25-phase6-inventory.md) found no original matched pregame contract. Continue checking corrections and authenticated pairs. One tie and no pushes across four eligible spreads and five eligible totals leave refund calibration open. No release or operational changes follow from these grades.

**Archived source:** `legacy_models/nfl/`  
**Working scope:** NFL calibrated champion/segments and challengers  
**Current certification:** frozen-replay adapter `gambling/models/nfl/rev2_legacy.py` (2026-11-25) reproduces the archived Nov 10 board exactly. The daily pipeline below adds the schedule source, the capture converter and a week driver.

## Authoritative NFL weekly review settings · December 18, 2026

For the v4 candidate use `betsheet_interactive.html` as the default review view, positive EV across all releases in ascending Central time. Include the model, tier, market, signal, bet status and movement filters with an all-row option. Retain CSV and workbook ledgers. The unit of reconciliation is one quote side per release. An eligible 16-game main-market board has 96 sides and 384 rows. A shorter later feed never replaces an earlier board. Use an audit-only record when timing is missing.

The [Phase 5 verification record](../research/implementations/2026-12-18-nfl-phase5.md) governs the test evidence. Require a clean scheduled week on the reviewed runtime before certification. Keep the existing freshness limit and frozen authority. Deployment was approved on Dec 18 for scheduled evaluation. Verify the installed commit separately. No model promotion or certification follows from deployment.

Use `python -m scripts.verify_nfl_schedule --data <private-data> --through YYYY-MM-DD --commit <deployed-full-SHA>` after the last Central slot. Require seven complete days on one clean revision. For later reconciled tickets, use `python -m scripts.verify_nfl_run <sealed-v4-folder> --data <private-data> --overlay <new-private-file.html>`. This read-only retrospective view refreshes ticket status and settled segment cash from verified links. It preserves the original model fields and prior movement. Keep the new file outside the archive.

## Phase 4 interactive review · December 18, 2026

Each weekly candidate run writes `betsheet_interactive.html` alongside the existing exports. The view starts in Central chronological order with all positive model rows. Use All rows to examine excluded, removed or nonpositive rows and the reasons for missing values. The same-week predecessor must be sealed and intact. Skip legacy manual boards without separate receipt provenance. Display movement by event, market, side and release regardless of rotating price IDs.

The latest passed accounts import must agree with the latest link run. Verified original prebet links to intact NFL sheets identify exact, different-price or non-signal bets. Without a supporting link the status stays unknown. Segment cash uses settled signal tickets by release, market and original tier through the earliest quote timestamp. Count each ticket once per segment. Keep original sheet history separate. See the [validation record](../research/implementations/2026-12-18-nfl-phase4.md).

## Week reporting v4 · December 18, 2026

The [Phase 3 candidate](../research/implementations/2026-12-18-nfl-phase3-reporting.md) keeps the REV2-CAL and W8 model files, tiers and registry roles. The November 10 frozen adapter and sealed pipeline versions 1–3 retain their original scoring basis.

- New regular-season two-way moneylines can tie. The binary output belongs in `p_win_given_decisive` with unknown push probability. Leave unconditional win, loss and push blank. The other side gets only a derived conditional complement. Display EV conditional on a decisive result and Full Kelly as a single-contract diagnostic. A positive champion action with unknown tie probability keeps its original action and release flags but cannot qualify the row for production. The existing spread and total rules continue unchanged.
- The v4 scoring wrapper verifies the first date of the target week against the schedule and checks prior-game inputs before writing model inputs. It records the latest rating snapshot's contributing week, exclusive date boundary, game count and last contributing date. The stale shadow retains its frozen October 27 fallback. Its last snapshot can end in Week 7 even though the four-snapshot slope includes a later game in another snapshot. `through_week` in the original team features remains a nominal target.
- New exports populate the shared contract ID and report positive model rows separately from distinct priced sides. See the [shared contract](../betsheets/shared-contract.md). The unverified Dec 16 board remains audit-only. Quote receipt, original tier, model decision, current eligibility and actual settlement are distinct.

## Daily pipeline (2026-11-28, `UNVALIDATED_GENERALIZED_WRAPPER`)

`python -m gambling nfl-schedule` then `python -m gambling daily NFL --date D [--capture …]` (`gambling/pipeline/nfl.py`, `gambling/models/nfl/live.py`).
- **Schedule/results source (resolved):** the frozen `games_snapshot.csv` is the nflverse `games.csv` (`https://github.com/nflverse/nfldata/raw/master/data/games.csv`). Same 46 columns; all 7,239 frozen rows agree on teams, dates, weeks and scores with the nflverse file of 2026-11-28 (the frozen copy writes scores as `17.0`). `nfl-schedule` downloads it to `data/nfl/nflverse_games.csv` and keeps a timestamped copy in `data/nfl/archive/`.
- **Board converter:** capture quotes → `board.json` rows with nflverse team codes. The archived Nov 10 raw payload converts to exactly the archived `board.json` (same 12 rows, same order, same 2 skipped events).
- **Week driver** uses the frozen Week 10 template with the scoring week, calibration week, first gameday and prior-week completeness parameterized. Legacy Week 10 fallback replay preserves the original bytes. Version 4 adds the reporting checks above. The REV2 calibration still distinguishes weeks 1–7 and 8+.
- **Guards:** all board games must be one regular-season week; the run is BLOCKED unless every game of the prior week is final in the schedule file. Events without six offered pregame sides are UNSCORED rows.
- **Validation:** daily runs for Nov 12, 15 and 16 on the Nov 10 capture reproduce all 36 archived Week-10 rows (within 1e-12; the archived numbers differ from any re-execution by ≤ 3.6e-14), with the frozen snapshot and with the current nflverse file alike (`tests/test_pipeline_nfl.py`).
- **Not yet:** dual-run/validation (M3/M4); playoffs (`game_type` other than REG) are out of scope of the frozen release.

## Week-based board intake (2026-12-08, migration step F2)

`python -m gambling daily NFL --week W [--capture … | --board FILE --as-of UTC]` (`gambling/pipeline/nfl_board.py`, `run_nfl_week` in `gambling/pipeline/nfl.py`). `--date D` still works and is a thin wrapper that scores the games of one Central date.
- **Boards:** a Bovada capture `quotes.csv` (`gambling fetch`), a pasted pipe table (`| Game | Away spread | Home spread | Away ML | Home ML | Total | [Tip] |`, team codes or full names), ChatGPT's long quotes CSV (`CHAMPION` rows carry the board), or `board.json` rows. For manual input use `--week` and follow the timing rules below.
- **Start times:** the board's own time is kept. The nflverse `gameday` + `gametime` (Eastern) is joined as a named second source (`start_source`: `BOVADA_CAPTURE`, `BOARD` or `NFLVERSE_SCHEDULE_ET`). A disagreement over 60 s is recorded as a start-time conflict with both times; the board's time is never overwritten. The earlier of the two decides whether a game had started.
- **Freshness (per game):** `CAPTURE_TIMESTAMPED`, `USER_ASSERTED_PREGAME`, `HISTORICAL_OR_UNVERIFIED`.
- **Started games:** a game whose quote time is at or after its earliest known start is excluded from scoring and carried on the sheet as UNSCORED (`STARTED_AT_QUOTE_TIME`), for every release.
- **Evidence:** ChatGPT's Week 11, Nov 17, Nov 18 and Week 12 boards load to exactly the `board.json` of the parity fixture; the week run reproduces ChatGPT's Week 12 champion rows (`tests/test_nfl_board.py`). The Week 12 board has three start-time conflicts between ChatGPT's tips and the nflverse schedule, which the intake reports.

### Manual timing and blocked boards (December 18, 2026)

Use `--as-of` only for the time the user says they read the lines. Each observed side in a long CSV keeps its own timestamp. Use `--received-at` for when a board reached the operator or was processed. Include a UTC offset. A quote time later than receipt, a receipt later than the run, or conflicting file and command quote times block intake.

With only receipt time, run `python -m gambling daily NFL --week 15 --board board.md --received-at 2026-12-16T16:10:46Z --no-record --no-accounts`. Missing observation times stay blank and their games receive `MISSING_PREGAME_RECEIPT`. A game can have multiple reasons. Only known starts at or before a known quote time count in `excluded_started`. If no games can be scored, the command returns a blocked result with `blocked.json` and hashed inputs. It creates no model scores. For a partially eligible board see the manifest's `inputs.board.excluded_reason_codes` and the all-rows sheet.

Use the original board or the original feed CSV as input. The intake names each normalized row's `start_utc_source` and refuses generated manual capture files, missing feed timestamps, missing offered price IDs, and inconsistent start times within a game. A prior generated file may contain a schedule fallback or a manually assigned time. Its contents cannot establish independent evidence. Stored replay still uses the original archived inputs.

See the [Week 15 evidence review](../research/implementations/2026-12-18-nfl-week15-timing.md) for the original paste and the two independent kickoff checks.

## Frozen-replay adapter (2026-11-25)

- Releases: `NFL_REV2_CAL_20261024` (champion, wagering authorized per registry), `NFL_W8_FULL_SLOPE_20261026` (challenger, research). Unchanged: the scorer is the frozen-ZIP `score.py`; its `model/src` files are byte-identical to `legacy_models/nfl/` (the "REV1 primitives" `core.py` is what REV2-CAL executes).
- Mapping: champion probability only for tiers A/B+ (binary win P → `SCORED` on half lines, `CONDITIONAL_SCORED` on integer lines); other tiers `EVALUATED`; the opposite side `NOT_EVALUATED_BY_MODEL`. Challenger with no selected segment = both sides `EVALUATED` / PASS. Actions mapped from recorded text: `POSITIVE EV`→QUALIFIED, `SHADOW POSITIVE EV`→RESEARCH_POSITIVE_EV, `PASS…`→PASS.
- Full Kelly: the legacy `max(0, p − (1−p)/b)` equals the shared conditional/no-push formula (verified to 1e-12). Adjusted Kelly: none computed by either release; null with the release's recorded reason ("Joint predictive distribution and existing exposure amounts unavailable").
- Evidence: golden fixture `NFL_20261110_072712CST`; `tests/test_nfl_adapter.py` matches all 72 archived `model_scores` rows (status, tier, exact probability, EV/Full Kelly to 1e-12) and re-executes the frozen scorer; regression bet sheet `tests/fixtures/betsheets/NFL_20261110_072712CST_betsheet.csv` (144 rows: 1 PRODUCTION_QUALIFIED, 1 RESEARCH_POSITIVE_EV, 100 PASS, 42 NOT_EVALUATED_BY_MODEL).

## Required model audit

Audit original spread, moneyline and totals regime mapping, calibration, REV2-CAL replay, source feature timing and wager eligibility.

Preserve market-specific champion/challenger/research distinctions, immutable release IDs and original-at-quote authorization. Record source cutoff, scoring/quote UTC times, production gates, holdout evidence, calibrated P(win/push/loss), EV, Full Kelly and Adjusted Kelly. A missing model artifact must be labelled blocked, not silently reimplemented as an unapproved authority.

## Bet-sheet acceptance criteria

Use `docs/betsheets/shared-contract.md`. Show all event/market/side rows (positive/zero/negative, Pass, Lean, blocked/unscorable), chronological order, original tier, model release, actual quoted price, EV, Kelly variants and reason when a figure is unavailable. Where an outside baseline or sport-specific diagnostic is used, document the real source, refresh time, and comparison calculation.

The manual runner uses the frozen exporter's EV basis to count numerical coverage. The run report and interactive payload expose overall and per-role coverage. The positive-only payload and export include the selected signal's EV/basis, original source action, current score status/reason, authorization, cash/paper coverage reasons, and unavailable-field statuses beside Champion/Challenger comparison values. A positive-EV view may have zero rows while retaining board status and coverage. The current Dec. 6–7 scorecard's filterable view is derived from the archived research replay and remains explicitly `NOT_CERTIFIED`.

## Settlement reference adapter and Dec. 6–7 scorecard (2026-12-05)

`gambling/betsheets/nfl/cash_reference.py` retains reconciled NFL settlement facts separately from model rows. A placed ticket may be paired to a settlement only through a unique exact shared `wallet.references` value and matching source risk; ambiguous, absent, or risk-mismatched pairs keep realized wallet net blank. For a verified pair, the adapter records placement and settlement wallet deltas by fund type and their net change. This is account-wallet accounting, not model cash P&L or prediction attribution. Model attribution remains `NOT_INFERRED` unless a separately verified ticket-to-prediction link exists.

The Dec. 6–7, 2026 private scorecard uses the reconciled Nov. 24–Dec. 1 export (SHA-256 `f77dae0d962630ad4e35aee9ef87d86d6193a47c2afd57c5c8add767de9460ab`). It contains 19 NFL settlements and 19 exact placement-reference matches, with wallet net $76.86 across fund types ($49.02 BonusFunds; $27.84 LockedFunds). These historical account records remain on a separate cash worksheet; none are joined to the current board. Current-board cash attribution is blocked, as are authenticated quote-time receipts and calibrated Adjusted Kelly. The workbook is local-only and remains research-only; this does not change frozen model authority or wagering authorization.

## NFL Plan A Part 2 data refresh (2026-12-06)

The local results table now contains 180 completed 2026 regular-season games through Dec. 3. It was refreshed append-only: 122 early-season results came from the hash-verified archived history input, 14 existing rows matched exactly, and 44 Week 10–13 results were parsed from retained raw NFL weekly-page responses with retrieval timestamps, URLs and response hashes. Full-season schedule checks passed for all 272 rows, including unique ESPN IDs, weekday/date and kickoff-time consistency, and one game per team per week. Historical point-in-time result availability remains unverified for the archive-derived rows.

The recovered frozen feature function generated a 32-team Week 13 pregame feature snapshot through Week 12 and passed a target-week outcome mutation check. The output remains research-only; it does not certify a current scoring run. Raw captures, parsed results, the refreshed history, and feature JSON are under the ignored local `outputs/` directory.

The historical Challenger archive re-aggregates 77 exact segment rules over 24,248 candidate records (823 games, 2021–2025, Weeks 8+, flat-unit paper results); six market-policy summaries cover 4,938 policy rows. Champion performance is available at aggregate market-policy level; exact Champion rule-level attribution and historical wager-to-model cash P&L are unavailable. The 19 settled Bovada tickets remain separately reconciled at $76.86 wallet net ($4.05 per settled ticket), without model attribution. Task statuses and executed verification are recorded in [the Part 2 checkpoint](../handoff/NFL_PLAN_A_PART2_2026-12-06.md). No model probabilities, authority, cash attribution or frozen source bytes changed.

## Before production promotion

- [ ] Name and hash frozen model release and inputs.
- [ ] Reproduce historical scoring with golden fixtures including negative EV and missing-data rows.
- [ ] Compare new outputs to original historical model output without rewriting recorded observations.
- [ ] Document version, tier/eligibility changes, new-versus-existing bet logic, and tests.
- [ ] Update `ROADMAP.md`, `docs/model-authority.md`, and this file in the same PR.

## betsheet_run_v1 for NFL (step F3)

Every week run now also writes `betsheet_v1.csv` / `.json` / `.xlsx` and `betsheet_v1_positive_ev.csv` next to the
legacy `betsheet.csv` (which is unchanged). One row per quoted side x release, so the slate champion, slate W8
challenger and the two stale comparison releases each have rows. Slate-cutoff rows carry their stale counterpart as
`nfl_comparison_*`; `nfl_feature_cutoff` says which feature cutoff produced a row. Scored values are copied from the
frozen scorer, never recomputed, and NFL sizing is untouched. Games that had started at quote time stay on the sheet as
UNSCORED with blank price columns. Cash P&L and open exposure come from the accounts database (`--accounts-db`, default
`<data>/accounts/accounts.sqlite`, `--no-accounts` to skip) and are NFL-scoped. `nfl_baseline_*` is reserved for the
nfelo external baseline (step F6) and stays blank until one is supplied; it is always labelled
`EXTERNAL_BASELINE_NOT_AUTHORIZED`. The shared writer code lives in `gambling/betsheets/v1_common.py`; the NBA writer
uses the same functions.

## Retrospective attribution (step F4)

`python -m gambling.performance.retro_nfl --accounts-db ... --games ... --out data/accounts/reports/retro-nfl-<date>`
re-scores settled pregame single NFL tickets with the slate-cutoff champion at the price taken (class
`RETROSPECTIVE_CURRENT_AUTHORITY`, never pre-bet evidence), with the stale champion beside it. Spread and Total are
determinable from the ticket's own line (the frozen rule reads only that market's line); Moneyline needs both prices
and the spread, so it is UNDETERMINED unless a captured board before placement supplies them. The report is written
outside the repository.

## nfelo external baseline (step F6)

`daily NFL --week N --fetch-nfelo` downloads `nfelo_games.csv` from greerreNFL/nfelo at the current pinned commit into
`<data>/nfl/nfelo/<utc>/` (with `nfelo_source.json`: URL, commit, retrieval time, SHA-256); `--nfelo <folder>` reuses a
saved copy. It is comparison only: Moneyline win probability, and Spread cover probability when the Bovada line equals
nfelo's closing line exactly; totals are unsupported. Columns `nfl_baseline_*` carry source, status and p, always
labelled `EXTERNAL_BASELINE_NOT_AUTHORIZED`, and the manifest records `inputs.nfelo`. No upstream code is executed, no
tier, probability or sizing reads the baseline, and a run without nfelo still produces the sheet (`NOT_SUPPLIED`). A
baseline fetched after a game's kickoff is not shown for that game.
## R2 recovery candidate: shared-store staging and research bridge (2026-12-08)

`gambling/modeldata/nfl_recovery.py` stages the checksum-pinned NFL R2 recovery archive (23 manifest members) in the existing modeldata store as STAGED dataset versions plus two RESEARCH run pins (2026 Weeks 11 and 12). `gambling/models/nfl/recovery_bridge.py` maps shared QuoteSide inputs to the archived R2 runner for those two weeks only. Both are research-only: no live feature source, no rows to an authority-enabled assembler, no insertion into `model_scores`, no account or cash data. This does not change the REV2-CAL champion or any challenger role, and it is not a validated generalized live pipeline.

## November 28 recovery candidate (draft)

See [checkpoint handoff](../handoff/NFL_RECOVERY_CHECKPOINT_2026-11-28.md). The external recovery candidate contains a parameterized replay and staged inputs; the branch includes a provisional ledger exporter, not a certified live model adapter. Independent tests and live input provenance remain outstanding. Proxy EV is research only, and is not release-authorized EV. No frozen release or registry flags changed.

## Manual paste parsing and Phase 3 status (2026-12-06)

`gambling/betsheets/nfl/manual_v1.py` now retains each six-contract market block when matchup/date/time cannot be matched uniquely to the frozen schedule. Such rows receive a deterministic unresolved local key, blank official `event_id` and kickoff, and explicit `BLOCKED` input status; they are excluded from scoring. A schedule match whose kickoff lacks independent verification remains matched for auditing but is also blocked. The preflight keeps these rows in its report rather than aborting the entire board. This prevents the KC–LA Dec. 6 paste from being rebound to the Dec. 3 event.

The saved 14-game source normalized to 84 contracts: 13 schedule matches with unverified kickoff and six unresolved KC–LA contracts. All 84 parsed sides match the saved contract audit by matchup, market, side, line and price. The workbook-source reconstruction hash differs from the prior manifest audit-source hash; the discrepancy is recorded locally. The current board has 0/168 scorer rows, EV, or Kelly values. Quote receipt time and exact run cutoff are missing; nfelo was not supplied; no verified previous board or ticket-to-model link exists. The separate 13-game research replay is not current-board scoring.

The local Phase 3 workbook and task-by-task progress are recorded in [the combined-plan Phase 3 checkpoint](../handoff/NFL_COMBINED_PLAN_PHASE3_2026-12-06.md). No model probability, tier, authority, or cash attribution changed.

## F8: NBA-style routine (morning NFL, short sheet, run-to-run comparison)

- `morning NFL`, `daily NFL --week auto`, `scripts/morning_nfl.bat`: see `docs/operations/morning-routine.md`.
- **Kickoff verification (shared-contract.md).** A game whose only start time is the schedule's (the board or capture gave none) is not scored: UNSCORED with `KICKOFF_NOT_INDEPENDENTLY_VERIFIED`, listed in `manifest.inputs.board.excluded_reasons`. Known gap: a pasted matchup that does not resolve to exactly one scheduled game still stops the whole run instead of staying in the audit as `BLOCKED` rows.
- **Three separate fields.** `nfl_qualification` (Production-qualified, Challenger, Research, Shadow, Pass, Not evaluated; from the scorer's own status and the registry role), `nfl_bet_status` (verified ticket link where available, otherwise unknown), `nfl_signal_status` (against the previous run of the same week).
- **Short sheet.** `master_betsheet_pos_ev.{html,xlsx,csv}`; nfelo and stale-champion columns stand where Dunks & Threes stands for NBA. Sizing is unchanged.

## F9: model-data import and run pins (2026-12-09)

- `gambling/modeldata/nfl_authority.py` stages ChatGPT's `NFL_BETSHEET_AUTHORITY_V1` package as research evidence and replays its four boards from database pins: 157 of 157 recorded results exact.
- The nflverse schedule and the pinned nfelo file are registered as datasets, one version per distinct file. nfelo stays comparison only.
- A recorded `daily NFL` run pins its exact inputs and outputs in the store. If the pin fails, the sheet and the score record remain and the command exits with a check failure.
- The frozen parameter files are already registered by hash as release artifacts of the two slate-cutoff releases.
- No release role, tier, probability, sizing or wagering authority changed. Commands, counts and limits: [model-data README](../model-data/README.md).

## F8 part 2: sealed runs and reproduction (2026-12-10)

- Every week run is sealed (`run_archive.json`) after it writes its context, its features (`features_*.csv`, `model_inputs_*.csv`, one pair per feature cutoff) and, when used, the nfelo file. The manifest records uncommitted code changes and library versions.
- `reproduce` and `archive backfill --sport NFL`: see `docs/operations/morning-routine.md`. Code: `gambling/pipeline/nfl_archive.py`.
- The short sheet has `P&L Current To` in standard column 15.
- `morning NFL` downloads nfelo on every run. A blank published value reads `NFELO_VALUE_UNAVAILABLE`.
- A recorded run also pins the stored nfelo file in the model-data store.
- **Layout.** NFL keeps `data/daily/NFL/<season>-W<week>/<run id>/`. A week is one slate, so a run is already one sheet; there is no separate `slates/` level.
- **Remaining limits.** NFL status stays unknown without verified links. No raw ticket list is archived. There is no NFL look-back report in the run. Certification needs a week of clean scheduled runs.
- No model, tier, probability, role or sizing changed.

## One entry point for the standalone tools (2026-12-10)

`python -m gambling nfl <tool> ...` forwards its arguments unchanged to the existing module entry points (`gambling/betsheets/nfl/commands.py`); the `python -m gambling.betsheets.nfl.<module>` forms keep working. Tools: `authority-replay`, `external-replay`, `manual-run`, `preflight`, `nfelo-ingest`, `archive`, `refresh`, `attribution`, `cash-reference`, `phase-y-export`, `feature-cutoff`. `refresh` and `attribution` are script-style modules without a `main()`; they run under their `__main__` guard. The pipeline commands (`daily NFL`, `morning NFL`, `nfl-schedule`, `reproduce`, `archive` at top level) are separate and unchanged; `nfl archive` here is the content-addressed run archive tool, not the sealed run folder.
This adds routing only: no scorer, release role, tier, probability, sizing or wagering authority changes, and no database writes beyond what each tool already did. Tests: `tests/test_nfl_cli_group.py`.

## Consolidation (PR #73 implementation, 2026-12-14)
`reproduce` on an NFL run now also compares the whole core contract (`gambling.pipeline.nfl_semantic`; authority from the run's archived `registry_roles.json`) and the CSV/JSON/XLSX views, and reports `certification` (INTACT seal + input hashes + scorer + exact semantics; backfilled seals labelled). Daily NFL pins are the model-only view (`gambling.modeldata.nfl_exchange`, run id `NFL_LIVE_MO_<run>_<week>`), never the raw `betsheet_v1.csv` / `manifest.json`. The retrospective look-back uses canonical release ids. Evidence: `docs/research/decisions/2026-12-14-nfl-consolidation-implementation.md`.

### December 18 consolidation review

[Independent Week 14 verification](../research/decisions/2026-12-18-nfl-consolidation-verification.md) closes the model comparison for PR #79. This preserves the V4 conditional moneyline policy, contract checks, archived exclusions and pre-V4 historical scoring. Scheduled V4 operation remains a separate Claude Code verification task.


### Phase 7 research decision · December 18, 2026

The [bankroll study](../research/nfl/2026-12-18-phase7.md) reproduced both original optimizer defects and verified the keyed research correction. Keep release Adjusted Kelly unavailable and the quarter-Kelly comparison explicitly uncalibrated. Independent uncertainty, dependence and open-exposure validation remain outstanding. No Phase 5, Phase 6 or deployed v4 changes.


### Phase 8 · December 18, 2026

The [private rolling report](../research/nfl/2026-12-18-phase8.md) uses the reconciled account package and verified original pre-bet links. Count primary tickets once. Keep release views separate and compare expectation with actual P&L only on identical tickets with unconditional EV. The research report does not alter the operational display.


### Phase 9 · December 19, 2026

The [release and segment evaluation](../research/decisions/2026-12-19-nfl-phase9.md) retains December REV2-CAL as champion, December W8 as challenger and both October releases as shadows. The independent comparison remains open. No change to the production application, role registry, tier thresholds, calibration or sizing.

### Phase 15 · December 20, 2026

The [operations runbook](../operations/nfl-phase15.md) covers release checks, scheduled
coverage, Central week rollover, incident escalation, private dated recovery and annual
recertification. The verifier cannot authorize a new season or amend scheduled evidence.

## nfl/5 scheduled sheet data points (2026-12-22)

On Berg's instruction, every NFL data point goes into the scheduled sheet (`betsheet_interactive.html`, `betsheet_v1.xlsx`/CSV/JSON). The inline chat board is no longer developed. v5 reuses shared code from `main`:

| Data point | v1 columns | HTML column | Source |
|---|---|---|---|
| Bet Status per contract | `nfl_bet_status` | Bet status | `nfl_v1.bet_status`: same rule as NBA, from the scoring-time link run's primary NFL ticket links on the linker-resolved Bovada event, market and side. No team, day or price matching; parlays and secondary links ignored |
| 4W / YTD Bets and P&L | `nfl_cash_<FIELD>` (13 fields of `cash_windows.FIELDS`) | 4W Bets/P&L, YTD Bets/P&L | `gambling/accounts/cash_windows.windows` with `sheet_links.signal_links`; cohort = release, market, original tier; one settlement per ticket; INCOMPLETE_COVERAGE until coverage reaches the window start (2026 tracking starts September 19 CT with September 20 first verified, then January 1 CT in later years) |
| nfelo EV | `nfl_baseline_ev` | nfelo EV | `nfl_v1.baseline_ev` (unchanged rules) |
| Opening price | `nfl_open_line`, `nfl_open_odds`, `nfl_open_as_of_utc`, `nfl_open_line_change`, `nfl_open_decimal_change` | Opening, From open | `nfl_v1.opening_prices`: first public Bovada pregame game quote for the contract's event, market and side received before the run (SQLite) |

- **Replay:** cash and Bet Status are account fields, and nfelo EV and opening price are display fields (`contract.NFL_DISPLAY_FIELDS`). None of them is among the 93 model-only fields, so v4 archives replay as before (`nfl/4` is still accepted as non-legacy) and the research comparator is unchanged.
- **Closing price and CLV** come after kickoff and stay in the retrospective overlay (`scripts/nfl_inline.py --closing-as-of`). They are never in the pregame sheet.
- **Historical rules from the November 18 ChatGPT workbooks**, already implemented and now all tested (`tests/test_nfl_v5_sheet.py`): nfelo cover probability only at the published handicap (`LINE_MISMATCH`); no nfelo totals (`UNSUPPORTED_TOTAL`); moneyline tie mass unspecified (`WIN_PUBLISHED_TIE_HANDLING_UNSPECIFIED`, EV basis "Provisional binary, tie unknown"); integer spreads (push possible) and missing values give no nfelo EV, never zero. The workbooks themselves (ChatGPT library links) were not reachable from Claude Code, so they are not parity fixtures.
- **Known data timing:** the nfelo game file adds a week's games partway through the week. Tuesday runs for Weeks 15 and 16 had `NO_NFELO_GAME` on every row, while Saturday 12/12 had Week 14 values. External EV fills in once nfelo publishes the week.
- **Evidence (12/22):** the v5 pipeline on the original Week 16 capture `20261222T133110Z` with copies of the scoring and accounts databases (accounts run 8, link run 4) gave 384 rows, all `NOT_BET`; 4W VERIFIED on 8 rows (11/23–12/20; B+ Under segment 1 bet, −$3.00); YTD INCOMPLETE_COVERAGE; 352 rows with an opening price. These values match the inline restatement.

### Tableau sheet, Drive copy and daily checks (2026-12-23)

- **Short sheet (`master_betsheet_pos_ev`, and so `data/daily/NFL/NFL_betsheet_pos_ev_current.*` for Tableau)** now carries the nfl/5 data points after the standard columns 1–24 and the existing NFL additions: 4W Bets, 4W Cash P&L, 4W Coverage, YTD Bets, YTD Cash P&L, YTD Coverage, Opening Line, Opening Odds, Opening Quote CT, Line From Open, Price From Open (decimal). A window without verified cash shows a dash and its coverage status, never $0. The full v1 sheet already held these fields. Reproduction is unchanged: it compares the scored sheets and the 93 model-only fields, not the short sheet.
- **Drive copy:** after each run, `morning_nfl.bat` copies `data\daily\NFL` to `G:\My Drive\Analytics\Gambling\run_archive\daily\NFL` (adds and updates only). Until now the NFL 7:30 run reached Drive only with the next morning's NBA mirror.
- **Daily read-only checks (scheduled runs):** `python -m scripts.verify_nfl_run --latest --data data` re-verifies the newest sealed run (log `data\logs\nfl-checks.log`). `python -m scripts.verify_nfl_schedule --data data --through yesterday --commit HEAD` writes the seven-day Phase 10 proof to `data\logs\nfl-phase10-latest.json`. Neither check changes the run's exit code.
- **Schedule proof follows the setting file:** from December 23, 2026 the expected slots come from `scripts/betsheet_schedule.json` (7:30 AM CT, regular season through January 10). Earlier days keep the game-day triggers that were registered then. Without this change, the proof would have reported the removed game-day triggers as missed runs. After the regular season the task is disabled, and postseason sheets are hand-run unless the setting changes.

### ChatGPT artifact reconciliation and postseason (2026-12-24)

The field-by-field reconciliation of ChatGPT's Nov 18 workbook audit is in `docs/handoff/NFL_ARTIFACT_RECONCILIATION_2026-12-24.md`. Every historical scoring rule (exact handicap, no totals, unspecified tie mass, N/A not zero) is on main and tested. Opening price and move are on the sheet. Closing price and CLV stay in the retrospective overlay, and EV at the open or close is not adopted. Postseason games are outside the frozen release (`game_type` REG only), so the scheduled task ends 1/10 and playoff boards would be unscored.

### Weekly model-health notes (2026-12-26)

`python -m scripts.research.nfl_weekly_health --scoring data/gambling.sqlite --accounts data/accounts/accounts.sqlite --since <date> --out data/reports/nfl-health/<date>.md` writes descriptive counts: positive-EV contracts per release, role, market and tier, and sheet-linked cash per release from the latest link run. It opens both databases read-only and does not grade models; model evaluation stays with ChatGPT. The report holds account figures, so it stays under `data/reports/`, which is not in Git.

## Cash-history freshness gate (2026-12-28)

Cash columns now pass the shared freshness and reconciliation check (`gambling/accounts/freshness.py`). A stale accounts database or one that disagrees with the latest weekly export shows `STALE_DATABASE` or `RECONCILIATION_MISMATCH` instead of values, and scoring is unchanged. Each run writes a receipt to `data/reports/cash_receipts/NFL/`. See `docs/betsheets/tracked-cash.md`.
