# Engineering policy — authoritative development contract

This file is the canonical source for rules shared by Claude Code, ChatGPT/Codex, and contributors. Root `CLAUDE.md` and `AGENTS.md` are entry points; they must link here, not independently change model rules.

## Evidence, scoring and account boundaries

1. Frozen historical datasets, model artifacts, and original recorded prediction/authorization are immutable evidence. Preserve source hashes, point-in-time timestamps, and event/quote/transaction IDs.
2. SQLite history is authority for **observed market quotes and saved model records**, not for actual financial returns. Actual sportsbook P&L requires separately reconciled user wager, settlement, and account transaction evidence. Never equate a hypothetical winning quote with a real bet.
3. Each Bovada capture retains raw response, source endpoint, response time, bookmaker event/market/outcome identifiers, and quote-as-of time. Do not silently substitute a stale, later, or different-book quote.
4. Missing odds, features, unmatched teams, stale features, model failures, and book-not-listed games must be flagged as `UNSCORED`, `BLOCKED`, or a precise coverage reason. Never invent 0.5 probabilities or turn missing-input rows into `PASS`.
5. Only frozen, registered model releases may produce authoritative probabilities, tiers, EV, or Kelly. Maintain champion/challenger/research authorization separately from model EV; a strong research score does not become a production signal.
6. Keep original pre-bet model attribution separate from current-release retrospective classification. Every score and bet-sheet row preserves model release ID, version, quote time, score time, market, side, line, price, tier, and authorization.
7. Full Kelly and model-specific adjusted Kelly must be available wherever computable; preserve assumptions and missing-value reasons. Never double-apply shrinkage. Joint portfolio sizing is not approved without joint exposure, uncertainty, and dependency checks.
8. Keep all scored bet-sheet rows, including positive/zero/negative EV, `Pass`, `Lean`, and `Unscorable`; display filters are views, not record deletion. List events chronologically with UTC provenance and Central Time presentation.
9. Parlays require one leg per physical game, actual book-quoted combined odds, push/void behavior, and verified promotion-credit rules before production eligibility; theoretical combinations remain research-only.
10. No code automatically places wagers or manages real stakes. The project is a deterministic research and accounting system.

## Cross-chat evidence discovery

For every new betsheet or historical P&L request, search the connected Gambling
conversation history before declaring evidence missing:

- Search the **Gambling P&L** chat for account transaction or settlement-export
  attachments. Record the filename, coverage window, transaction count and
  SHA-256, but keep the private account file outside Git.
- Reuse the latest reconciled settlement export as the standing weekly cash
  authority until a newer export supersedes its coverage window; do not require
  a duplicate upload for every weekly betsheet.
- Search the sport's betsheet chats for pregame Bovada line pastes, receipt
  attachments, source URLs, retrieval timestamps, bookmaker event IDs and
  market-side quote IDs. A user-pasted line is useful manual-odds evidence but
  is not an authenticated quote receipt unless those provenance fields exist.
- Never infer model attribution from a settlement export by team, date, market,
  or price alone. Require an explicit verified prediction/ticket link; otherwise
  preserve cash P&L and model results as separate unlinked records.
- Approved exception (2026-12-23): NHL and NCAAFB tickets may be linked to
  user-pasted runs under the separate basis `user_paste_prebet`. These links
  are research attribution only, stored apart from `original_prebet` links,
  never primary, and never feed sheet cash, 4W or YTD columns. The quote time
  stays unknown and is bounded by the run's ingest time. See the
  [attribution spec](betsheets/attribution-spec.md#user-paste-pre-bet-links--user_paste_prebet-linker-8-2026-12-23).
- If a pregame receipt is absent from both the betsheet chats and settlement
  evidence, do not hold the board open waiting for one: exclude that quote or
  wager from eligible scoring/attribution, retain an audit-only excluded row
  with the reason `MISSING_PREGAME_RECEIPT`, and keep its numerical fields
  blank. A settlement export may satisfy the cash-accounting source boundary,
  but it does not create a model link by itself.
- Weekly settlement adapters may preserve ticket-level settlement facts and
  wallet-fund components for a separate cash sheet. They must not calculate
  model cash P&L or join tickets to predictions without explicit verified links.

## Code separation

- Each sport has its own `gambling/models/<sport>/` and `gambling/betsheets/<sport>/` modules and its own `docs/sports/<sport>.md` specification.
- Shared sportsbook capture, quote keys, release registry, settlement identities, bankroll conventions, and P&L stay in shared packages. Do not fork these calculations across sports.
- `legacy_models/`, `legacy_ops/`, and `legacy/v1_app/` are archived evidence. Do not edit their bytes during reorganization. New adapters are new code and require frozen parity fixtures.
- `apps/streamlit/` is a separate frontend that consumes shared Python APIs; never duplicate model scoring in the UI.
- Git holds code, small fixed regression fixtures, and vetted documents. Personal account data, SQLite runtime files, credentials, and browser profiles stay outside Git and receive separate encrypted backups.

## Documentation as a merge requirement

Every PR must update documentation **in the same commit series** as behavior changes:
- Model release, feature, tier, calibration or authority change: update `docs/sports/<sport>.md`, `docs/model-authority.md` and relevant golden fixtures.
- Bet-sheet columns, sorting, filtering or eligibility change: update `docs/betsheets/shared-contract.md`, that sport's spec and a fixture/test.
- DB schema or ingestion change: update `docs/architecture.md`, migrations and schema/ingest tests.
- Streamlit change: update `docs/streamlit.md` and UI validation.
- Work item/status change: update `ROADMAP.md`. Record decisions and known blockers; do not mark a phase complete because a directory exists.

Each PR must declare verification commands/results and whether historical score/EV/tier or real P&L changed. If unable to run required parity tests, keep the PR draft and label it unverified. Never merge a destructive archival cleanup until a separate offline backup is verified.

## Branch and release policy

Research branches (`research/*`, `codex/*`) may change only `docs/research/` and `scripts/research/`; CI enforces this with `scripts/check_research_paths.py`. Scheduled ChatGPT/Codex jobs follow `docs/research/JOB_SCOPE_RULES.md` and reach the application only through decision records.

`main` = validated integration/production authority. The branches `sport/nfl`, `sport/ncaafb`, `sport/nba`, `sport/nhl`, `sport/ncaabb`, and `ui/streamlit` isolate ongoing work; shared work uses short-lived `feature/core-*` branches. All promotions require PR review, CI, regression evidence, and explicit model-authorization records. Follow `docs/branch-strategy.md`.

### Temporary worktrees

Create temporary checkouts under `<parent>/.worktrees/Sports-Betting/<topic>` beside the main checkout. On this Windows machine use `C:\Github\.worktrees\Sports-Betting\<topic>`. Use `git worktree move` for existing checkouts after checking for active jobs and path dependencies. Once merged, verify the checkout is idle, clean and free of unique local data before removing it with `git worktree remove`. Preserve branch refs. Follow the [worktree checks](branch-strategy.md#worktree-checks).

The [Windows cleanup task](operations/worktree-cleanup.md) may retire a merged temporary checkout only after one hour of unchanged observations and a verified recovery test. Keep unmerged work, unique local evidence and active checkouts in place for review. Lock any long-lived checkout with `git worktree lock`.

## Model analysis reporting — all sports and runs

For every model research run, including scheduled overnight runs and runs with no new result, show the substantive analysis in the user-facing report. A link or progress label alone does not satisfy this requirement. Include, as applicable:

1. Research objective and hypothesis; exact data/artifact references, date range, population, inclusion/exclusion rules, sample sizes and coverage.
2. Model family, release/role, feature and quote cutoffs, chronology, method, assumptions and comparison baseline.
3. Numerical findings and model comparisons with useful tables or charts and interpretation. Show calibration, errors, returns, segment and Kelly metrics only where supported by verified data.
4. Uncertainty, missing evidence and limitations. Distinguish descriptive and retrospective diagnostics, out-of-sample validation, prospective evidence and reconciled actual cash performance.
5. What changed since the previous run, decision implications, tests and verification results, evidence and PR/commit links where applicable, full current plan status, exact blockers and next task.

If no analysis could be completed, state what was checked, why it was blocked, and the evidence needed to proceed. Mark unavailable figures explicitly; do not fabricate estimates. This reporting contract applies to model evaluation, calibration, attribution, validation, segment/tier research and portfolio/Kelly methodology across every sport. Reporting does not itself change release authorization.

## Authoritative project settings

### Bovada capture fallback and failure notice (all sports)

User setting, December 22, 2026. Applies to every sport that captures Bovada prices in the app (NBA, NFL, NHL, NCAAFB, NCAABB) and to future sports.

- **Automatic by default.** When every regular board URL is stale, the capture makes one extra request with a run-specific cache key (PR #84). Setting: `GAMBLING_STALE_FALLBACK=auto` (default) or `off`; `fetch --no-stale-fallback` turns it off for one run. The cache key and the setting are recorded in the capture manifest, so replay stays exact.
- **Freshness rule unchanged.** If the extra request is also older than 900 seconds, the sport's capture fails and no sheet is made. No older quote or other book is substituted.
- **Failure notice beside the sheets.** Each morning run writes `data/daily/<SPORT>/capture_status.html` and `.json` (FAILED or OK, feed detail, last good sheet, rerun command) and appends failures to `capture_incidents.jsonl`. Sealed run folders are never edited.
- **Manual rerun.** Run `scripts\morning_<sport>.bat`, or ask Claude in the project chat to run it on the PC. A manual run is never counted as a scheduled run for certification.

### Bet-sheet schedule and `_current` copies (all sports)

User setting, December 22, 2026 (timetable revised the same evening). Applies to NBA, NFL, NHL, NCAAFB, NCAABB and future sports.

- **Bet-sheet timetable (setting file `scripts/betsheet_schedule.json`).** Scheduled bet sheets run **only during each sport's regular season**. NFL and NCAAFB: once a day at **7:30 AM**. NBA, NHL and NCAABB: **7:00 AM and 4:30 PM** (NBA: morning task 7:00 AM, intraday task 4:30 PM). All times Central. 2026-27 regular seasons: NBA Oct 20 to Apr 11; NHL Sep 29 to Apr 10; NCAABB Nov 1 to Mar 14 (through conference tournaments); NFL Sep 9 to Jan 10; NCAAFB Aug 29 to Jan 25 (regular season plus bowls and the CFP final; changed from Dec 12 on request). `scripts/set_betsheet_schedule.ps1` applies the file: triggers end on the last regular-season day and a task whose season is over is disabled, not deleted. Update the dates each season; the installers and `tests/test_betsheet_schedule.py` must agree with the file. Closing-line observation (NBA, every 5 minutes near tip-off) is not a bet sheet and is unchanged. Hand-run or chat-requested sheets are not limited by this timetable.
- **A `_current` copy of every new sheet.** After a sheet is written to its timestamped run folder, its files are also copied to the sport's base folder `data/daily/<SPORT>/` under fixed names for Tableau: `<SPORT>_betsheet_pos_ev_current.csv/.xlsx`, `<SPORT>_betsheet_all_current.csv/.xlsx` (NCAAFB: `NCAAFB_betsheet_current.xlsx` plus the two CSVs), and `<SPORT>_current.json` naming the source run with hashes. The copy is swapped in whole; a file open in another program keeps its previous version (`LOCKED` in the JSON). The run folder stays the sealed record; a copy never fails a run (`gambling/pipeline/current_copy.py`).

## Betsheet and modeling sessions

NBA delivery follows the [shared run procedure](betsheets/nba-shared.md). Both assistants consume the deployed NBA engine, sealed run and official eight-column renderer. Compare pasted quotes separately, preserving original timestamps and authorization.

Permanent user decision, December 19, 2026. Applies to NFL, NHL, NBA, NCAABB, NCAAFB and future sports. Route work by purpose even when a single roadmap includes both kinds of work.

- **Betsheet sessions** validate source receipts and lines, integrate approved frozen releases, verify scoring parity, display original authority and diagnostic values, and maintain filters, exports, observed movement, linked settlement reports, exposure records, monitoring, rollback and season transitions. Report observed outcomes and benchmark comparisons without changing the predictive rule.
- **Modeling sessions** own feature engineering, training, probability calibration, push and tie estimation, predictive analysis of market movements, segment optimization, uncertainty, dependence, Kelly methodology, holdouts and model selection recommendations. Keep experiments, evaluation and proposed changes in the sport's separate modeling work session. Never tune a model or select a release in a betsheet task.
- **Handoff** follows the [research protocol](handoff/RESEARCH_TO_DEVELOPMENT.md). Share immutable evidence and parity fixtures. Record the decision, release and data hashes, permitted markets, original roles, restrictions and explicit authorization. The application owner verifies integration, replay, rollback and deployed identity separately. Keep unsupported fields unavailable and research rows visibly separate. A merge, successful run or profitable segment grants no new permission.

Keep existing scoped automations and paused states intact. For mixed work, record research dependencies separately and continue independent betsheet tasks. This separation preserves operational ownership and all historical evidence.

Every sport uses the [shared eight-column in-chat betsheet](betsheets/all-sports-inline.md) for new boards, pasted lines and refreshes. The final December 19 Create NHL Betsheet decision supersedes all earlier display instructions, including sport-specific exceptions. Preserve full exports, evidence and authorization.

The user reaffirmed these rules as mandatory project settings on 2026-11-29. They apply to all contributors and assistants throughout this repository. `AGENTS.md` and `CLAUDE.md` are entry points to this canonical contract. Sport specifications and implementation settings must conform to it. Record approved rule changes here and keep both entry points consistent; chat memory and informal summaries cannot silently override this contract or frozen model authorization.

### Required scoring and evidence details

- Only score configured pregame main-market spread, moneyline, and totals. Retain each full bookmaker response, source URL, retrieval timestamp, bookmaker event ID, and market-side quote ID. Never assign a single timestamp to differently timed pulls.
- Model P/EV/Kelly must come from a verifiable frozen release, never hand-derived approximations. Joint portfolio Kelly requires calibrated probability uncertainty, available prices, open exposures, and dependence.
- Same-day parlays require historical validation, exact book-quoted combined odds, promotion controls, and push behavior before production authorization. Archived Nov11 combinations remain **research-only/sizing blocked**. Bonus rollover speed is not proven without actual qualifying credit rules.
- Do not submit actual wagers, place orders, or manage real stakes, whether through an assistant or application code.

### Required development workflow

- Every code change must pass tests. Prefer a failing golden replay fixture before changing a production scorer. Record hashes of model binaries, schema migrations, source snapshots, and release parameters, plus run times.
- Never modify or overwrite bundled original archived evidence. Use append-only migrations and create new result archives only after tests pass.
- Explain incomplete migrations honestly. A wrapper around a legacy date-specific scorer is not a validated generalized live pipeline. Do not claim placeholder sport or Streamlit modules are implemented.
- Read `docs/architecture.md`, `docs/branch-strategy.md`, and relevant `docs/sports/<sport>.md` and `docs/betsheets/shared-contract.md` before workstream changes. Every change PR updates corresponding documentation, tests/fixtures, and `ROADMAP.md`, recording commands and actual results.
- Never untrack old files before a verified local/offline backup; follow `docs/cleanup-inventory.md`.
- Read `docs/handoff/README.md` and `docs/handoff/RESEARCH_TO_DEVELOPMENT.md`. ChatGPT owns model evaluation/refinement decisions; Claude Code owns application implementation. User-approved research tickets become scoped code/fixture/docs PRs. Merge and recorded model authorization are separate. Historical data and previous approved scoring states remain immutable.

Starting commands:

```bash
python -m gambling audit
python -m gambling replay --date 2026-11-11
python -m unittest discover -s tests -v
```

## Required reporting for scheduled model work

User-approved setting, December 6, 2026. For every scheduled or overnight run, display a detailed analysis report in the originating chat, including blocked or unchanged runs. Applies to every sport and all model research, calibration, replay and implementation.

Report run times, objective and model versions; sources/hashes/cutoffs/sample sizes/exclusions; methods, chronology, holdout, clustering and multiplicity controls; numerical results and uncertainty against baseline; changes since last run; actual commands/tests and failures; artifact paths and GitHub commit/PR; decision, authorization, blockers and next action. Use N/A with reasons when appropriate. Distinguish completed work from plans and exploratory results from independent validation. Save an append-only dated report when workspace access permits. Preserve task scope and pause state; this setting does not authorize promotion or resuming paused work.

## NBA chat bet-sheet layout (approved December 19, 2026)

The [shared eight-column layout](betsheets/all-sports-inline.md) supersedes this earlier display default. Keep the sport’s evidence and export rules.
