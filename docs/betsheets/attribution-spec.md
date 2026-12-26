# Attribution spec (all sports): APPROVED

- **Status:** approved by Berg 2026-12-09 (decisions D1–D5 as recommended in §8). Built 2026-12-09 for NBA and NFL (§9). Package format (§6) approved by ChatGPT 2026-12-09 with the adjustments in §10, which are built.
- **Scope:** links each Bovada ticket to the sealed bet-sheet row it was bet from, so cash P&L is attributable to sport, release, market and original segment. Covers Bet Status, the look-back for research segments, and the weekly P&L package for ChatGPT. Applies to every sport, following `docs/betsheets/betsheet-standard.md`.
- **Out of scope:** model changes, sizing, promotion decisions. Account data never goes to the public repo.

## 1. Current state and root cause

- **Actual Cash P&L uses strict pre-bet links.** The path is `wagers` → `wager_links` → `model_scores` / `model_score_attribution` in `gambling.sqlite`. The links are made in the accounts cleanse step (`gambling/accounts/cleanse.py`), which matches tickets only against `model_scores`. That table holds the frozen November archive.
- **Daily runs since the cutover record their rows elsewhere.** They go to `pipeline_sheet_rows` and to sealed run folders, and nothing links tickets to them. That is why every current sheet shows `NO_STRICT_PREBET_LINKS` and no bet placed from a current sheet can be attributed.
- **Look-back (retrospective) cash** is computed separately (`retro_nba.py`; NFL `retro_nfl.py`) and covers the frozen releases' native tiers only.
- **Account P&L** is imported weekly by hand, on Tuesday (decision 2026-12-09).

## 2. Attribution classes

A settled ticket gets exactly one class:

| Class | Meaning | Counts in |
|---|---|---|
| `SHEET_SIGNAL_EXACT` | Matches a positive-EV row of a run scored before placement: same contract, line and price | Actual Cash P&L of that row's release, market and segment |
| `SHEET_SIGNAL_PRICE_DIFF` | Same contract and line as a positive-EV row, but a different price at placement | Actual cash of that segment, also reported separately with the price difference |
| `SHEET_SCORED_NOT_SIGNAL` | The contract was on a sheet but not as a positive-EV signal | "Against model" (`AGAINST_MODEL_*`) only when the model judged this side: a frozen-model EV, a frozen Pass, or a broad research EV. A row the model never evaluated is `MISSING_PROBABILITY`: unattributed, not against the model |
| `NOT_ON_SHEET` | No run scored the contract before placement (off-board market, unsupported sport, live bet) | Discretionary |
| `MULTI_LEG` | Parlay or teaser | Discretionary; legs are not attributed |
| `PRE_ARCHIVE` | Placed before sealed runs existed for that sport | Existing `wager_links` attribution where present; otherwise look-back only |

Every link also carries a `reason_code`: `SIGNAL_EXACT`, `SIGNAL_PRICE_DIFF`, `AGAINST_MODEL_EV`, `AGAINST_MODEL_PASS`, `AGAINST_MODEL_RESEARCH_EV`, `MISSING_PROBABILITY`, `MULTI_LEG`, `UNSUPPORTED_SPORT`, `LIVE_BET`, `NON_FULL_GAME`, `UNSUPPORTED_MARKET`, `PRE_ARCHIVE`, `SEAL_BROKEN`, `CHRONOLOGY_UNVERIFIED` (quote or score time missing or out of order), `SCORED_AFTER_PLACEMENT`, `MISMATCHED_LINE_OR_SIDE` (game on a sheet, not this side and line), `MISSING_EVENT` (no recorded run covered the game).

Linker `/3` (2026-12-14, PR #73 seal gate): `SEAL_BROKEN` covers every non-INTACT evidence status; the link row's `archive_status` says which (`MODIFIED`, `UNSEALED`, `FOLDER_MISSING`, `ARTIFACT_NOT_SEALED` when the scored `betsheet_v1.csv` is not a sealed file). Recorded database rows never establish seal evidence. Links also carry `probability_basis`, `p_win_decisive_scored`, `ev_conditional_placed`, `expectation_status` and `row_source` (accounts migration 0006): unconditional expectation (`ev_placed`) is NULL when the push probability is unknown, for conditional rows, and for NFL moneylines until the tie-refund rule is verified. The weekly report compares expected and realized P&L only on the expectation-covered tickets (`prob_*`, `residual_pnl_usd`) and lists `uncovered_*` apart.

Actual (classes 1–2) and look-back are never added together. A ticket without a match is never $0 for a segment; it is simply not in that segment.

## 3. Linker rules

Input: settled and open tickets of the latest accounts import, and every recorded run row (`pipeline_sheet_rows` plus the sealed run folder). The match key and timing:

1. **Same contract:** sport, Bovada event ID, market, side, period = full game, single.
2. **Same line** for spread and total. A different line is a different contract and goes to `NOT_ON_SHEET` or another row.
3. **Scored before placement:** the row's quote time ≤ the row's score time ≤ the ticket's placement time.
4. **Which run gets credit:** the **latest run** that scored the contract before placement, because it shows what you saw when you bet. See decision D1.
5. **Which row in that run:** the row whose release has the signal. If several releases have a signal on the same contract (for example R4 native and V3 research), the ticket is credited to **each** signal, in separate per-release views, and never double-counted in a total. See D3.
6. **Price:** equal → `SHEET_SIGNAL_EXACT`; different → `SHEET_SIGNAL_PRICE_DIFF`, with both prices recorded.
7. **Seal check:** a row from a run folder whose seal is not `INTACT` is not used, and the ticket is reported.

The output is an append-only `ticket_sheet_links` table in the **accounts database**, since it is account data. One row per ticket and credited row:
- ticket reference and accounts import run; class, reason code, `attribution_basis = original_prebet`;
- the sheet row: `run_key`, `row_no` (recorded row), `quote_id`, run folder and its seal status;
- chronology (`VERIFIED`: quote ≤ score ≤ placement), score time and placement time;
- release, role, market, segment (original tier, or research EV bucket);
- quoted line and price, placed line and price;
- the credited view's P(win) and P(push), EV at the sheet price and **push-aware EV at the ticket's own price**;
- stake, P&L and result; linker version on the link run.

A re-link after a new import adds rows under the new import and never edits old ones.

## 4. Sheet columns fed by attribution

| Column | Source |
|---|---|
| Actual Cash P&L / per Bet / Historical Bet Count | Sums of classes 1–2 for the row's release, market and segment, settled before the row's quote time |
| P&L Current To | The cutoff of the last weekly P&L summary (the end of the Tuesday Bovada export behind it), in Central time; the same on every row (Berg 2026-12-09) |
| Bet Status | This contract's own tickets: `NOT_BET`, `OPEN`, `SETTLED_<result>` (with price or line if different), each stated **as of the import date** when the export ends before the row's quote, e.g. `NOT_BET as of the 12/15 export` |
| Look-back (research) | The existing retro report, extended to research segments (§5) |

## 5. Look-back for research segments

Settled tickets are re-scored under the research layer (NBA broad V3) at the ticket's own line and price, with history as of that game, the same way `retro_nba` does for native tiers. Results are grouped by research segment: market × EV bucket. Each ticket is evaluated once, on the champion's (R4) structural forecast, so a ticket never counts twice. Buckets (lower bound inclusive): `EV_NEGATIVE` (< 0), `EV_0_2` [0, 2%), `EV_2_5` [2, 5%), `EV_5_10` [5, 10%), `EV_10_PLUS` (≥ 10%), `EV_UNAVAILABLE` (no usable probability, e.g. a moneyline without both prices). Negative and unavailable tickets are kept, never dropped or set to zero EV. Each segment carries observed wins, losses and pushes, the sums of predicted P(win) and P(push), and expected P&L at the ticket prices, for calibration. They are labelled `RETROSPECTIVE_CURRENT_AUTHORITY` and never added to actual cash.

## 6. Weekly P&L package (for ChatGPT)

After the Tuesday import, cleanse and link, `python -m gambling accounts weekly-report` writes to `G:\My Drive\Analytics\Gambling\pnl_weekly\<export cutoff date, CT>\`:

| File | Contents |
|---|---|
| `tickets.csv` | **Authoritative actual cash**: every ticket of the import, once: sport, market, side, line, price, stake and P&L (USD), result, placed and settled time, settlement date and week (CT), primary class and reason code |
| `segment_pnl.csv` | Original pre-bet attribution (`attribution_basis = original_prebet`) by `sport`, `release_id`, `market`, `segment`, `kind` (`signal` / `against_model`). For `week_` and `to_date_`: `bets`, `stake_usd`, `pnl_usd`, `expected_pnl_usd` (null when no bet had a usable probability), `price_diff_bets`, `wins`, `losses`, `pushes`, `prob_bets`, `sum_p_win`, `sum_p_push` |
| `lookback_pnl.csv` | Retrospective only, never cash: `kind` (`release_tier` / `broad_v3_research`), `attribution_basis` (`retrospective_champion` / `retrospective_challenger` / `retrospective_shadow`; from the report's own label, else the release's registry role), the same keys, and the same cash, expected and calibration columns |
| `ticket_sheet_links.csv` | Every link with the audit fields of §3 |
| `unattributed.csv` | Every ticket whose primary link is not a signal, with its reason code |
| `MANIFEST.json` | Export window and cutoff (the to-date period, also in Central time); report week; the partial week after it; first attributed placement; reconciliation; import data-quality gates; accounting adjustments; data quality of the links; SHA-256 of each file |

- **Weeks:** Monday–Sunday by settlement date, America/Chicago. The report week is the last complete week before the export cutoff. Settlements after it (the partial week) count to date only, and the manifest lists them. To date runs from the start of the export coverage through the cutoff.
- **Cash counted once:** a ticket may sit in several analytical views (D3), so `segment_pnl.csv` is not additive across releases. Authoritative totals are `tickets.csv` and the primary links.
- **Reconciliation** (`MANIFEST.json` → `reconciliation.balanced`): the same ticket IDs (and their SHA-256) in the import and the primary links; one primary link per ticket; stake and settled P&L equal to the cent; signal plus unattributed P&L equal to the total; the import passed its data-quality gates, which tie the tickets to the raw Bovada transactions (gate values copied into the manifest).
- **Accounting adjustments** (casino, poker, bonuses, deposits, the prior adjustment) are listed separately and never mixed with ticket P&L.

The package lives on Google Drive and is never committed to the repository.

## 7. Acceptance

- Unit tests for each class and rule (1–7 in §3), including ties, price differences, open tickets and a broken seal.
- On real data, link the Dec 8–15 tickets against the sealed Dec 8+ runs. Report the counts per class and the reason for every `NOT_ON_SHEET`, and check them by hand on 10 tickets.
- The primary links reconcile to the import as described in §6 (`MANIFEST.json` → `reconciliation.balanced`).
- A second link run on the same import adds nothing.

## 8. Decisions for Berg

| # | Question | Options | Recommendation |
|---|---|---|---|
| D1 | Which run gets credit when the game was scored several times before the bet? | (a) latest run before placement; (b) first run that showed the signal | **(a)**: what you saw when you bet |
| D2 | Bet at a different price than the sheet: in segment P&L? | (a) yes, flagged as price difference; (b) excluded | **(a)**: it is the same signal; the price difference is reported separately |
| D3 | Contract with signals from two releases (native and research) | (a) credit each release's view, no double count in totals; (b) native wins | **(a)** |
| D4 | Bets on non-signal rows | (a) "against model" bucket per segment; (b) discretionary | **(a)**: tells you when you overrode the model |
| D5 | Sports in the first build | (a) NBA and NFL (sealed runs exist); (b) all five | **(a)**: the others as their migrations adopt the standard |

## 9. Build record (2026-12-09)

| Piece | Where |
|---|---|
| Tables `link_runs`, `ticket_sheet_links` (append-only), views `latest_link_run`, `latest_ticket_sheet_links` | accounts DB migration `0005_ticket_sheet_links.sql` |
| Linker (§2–3) | `gambling/accounts/sheet_links.py`; `python -m gambling accounts link` |
| Weekly package (§6) | `gambling/accounts/weekly_report.py`; `python -m gambling accounts weekly-report [--dest]` |
| Sheet columns (§4) | `gambling/pipeline/nba_v1.py` (`_linked_cash`, `bet_status`); NFL adopts them with the standard |
| Research look-back (§5) | `gambling/performance/retro_nba.py` (`research_segment`, `research_segments` in `segments.json`) |

`NOT_ON_SHEET` reasons distinguish "no recorded run covered this game (gap in the run archive)" from "game on a recorded sheet, but not this side and line scored before placement".

**First real link (accounts import 6, 12 recorded NBA runs, no recorded NFL run yet, so every NFL ticket is pre-archive or live):** 1,377 tickets. Reason codes: 1,126 unsupported sport, 189 pre-archive, 28 live, 20 missing event (the Nov 29–Dec 7 NBA gap with no recorded run), 9 multi-leg, 2 mismatched line, 2 missing probability (R4 Total Over on an 11/28 legacy row: R4 does not evaluate Overs, so these are not "against model"), 1 signal at a different price (R4 Spread B, +$6.09; its legacy row has only the decisive-only probability, so expected P&L is null). Reconciliation balanced. All three linked tickets and the 22 NBA not-on-sheet tickets were checked by hand. The first Tuesday import after Dec 8 is the first one that overlaps the daily sealed runs.

Weekly routine (Tuesday, by hand): `accounts import` → `accounts cleanse` → `accounts link` → `accounts weekly-report` (commands in `docs/operations/morning-routine.md`).

## 10. ChatGPT review of the package (2026-12-09)

Approved the six-file structure and keys, with adjustments, all built:

1. Segment metrics named `week_*` / `to_date_*` in USD, with `expected_pnl_usd` (null without a usable probability). `kind` is `signal` / `against_model`, judged on the actual wager's side against the model's own evaluation of that side.
2. `attribution_basis` separates original pre-bet attribution from retrospective classifications, which never create cash or overwrite the original prediction.
3. EV bucket keys with explicit bounds, plus `EV_NEGATIVE` and `EV_UNAVAILABLE`. EV at the ticket's own line and price, push-aware.
4. Auditable links: row ID, release, role, score and placement times, quoted and placed side, line and price, basis and match status. Post-placement scores, unverified chronology and line mismatches are flagged with reason codes, never silently dropped.
5. `tickets.csv` is the authoritative cash, Monday–Sunday CT settlement weeks, explicit cutoff, partial week and to-date start, reconciliation by ID, count, stake and P&L, and adjustments kept separately.
6. Calibration: observed W/L/P and the sums of predicted P(win) and P(push) per segment and look-back group.

Two deviations to confirm with ChatGPT:
- `retrospective_shadow` is added for the NFL look-back's former champion (`stale_champion`), now a SHADOW release; labelling it a challenger would be wrong.
- `derived_complement` is accepted in the vocabulary but nothing produces it yet: no report derives the opposite side's probability from the selected side's.

## NBA pregame evidence · linker /5

Require exact event ID, game period, market, side and line, a sealed scored artifact, original authorization, and an authenticated offered Bovada price received by score time. Placement must precede both recorded starts unless a separately reviewed official start bound applies to that exact event, matchup and pair of clocks. Exclude ties between latest runs and duplicated release rows. Preserve detailed exclusion reasons and raw cash. [Evidence checks and release gates](../reconciliation/2026-12-21-nba-p0-verification.md).

## NCAAFB tickets and 4W / YTD cash · 2026-12-22

Berg approved the build on 2026-12-22. The ticket linker now reads NCAAFB runs. It adds no new attribution rule.

- **Rows.** NCAAFB runs are not in `pipeline_runs`. `gambling/accounts/ncaafb_rows.py` reads each run folder under `data/daily/NCAAFB/<CT date>/<run id>/`: `daily_betsheet/all.csv` sealed by `daily_betsheet/receipt.json`, otherwise `all.csv` sealed by `run_receipt.json`. A run is `INTACT` only when the receipt lists the ledger and every listed file beside it still matches its SHA-256. `MODIFIED` and `UNSEALED` runs give `SEAL_BROKEN`, never a strict link. Run folders are never edited.
- **Same rules as every sport.** Ticket event ID = row event ID, market, side and line; quote ≤ score ≤ kickoff and score ≤ placement; latest run before placement; exact or different price (`SHEET_SIGNAL_EXACT` / `SHEET_SIGNAL_PRICE_DIFF`); each release view credited once; a row without a numeric EV is `MISSING_PROBABILITY`, not against the model. Tickets placed before the first sealed NCAAFB run are `PRE_ARCHIVE`.
- **Cohort.** Release (`model_version`), market and segment (the ledger's segment label, else its tier). Phase 6, Phase 7 and the postseason challenger are research releases with zero allocation. Linked cash is reported as realized research-cohort history and does not authorize a bet.
- **Cells.** `gambling/betsheets/ncaafb/cash_view.py` feeds the shared 4W and YTD windows (`cash_windows.windows`) from `signal_links`. Each cell is a cohort figure, so every positive-EV row of the same release, market and segment shows the same number. It is not per game. 4W is the latest four reconciled report weeks, so it excludes the current partial week. A dash with a coverage status replaces a figure whenever there is no link run, the link run is stale (`RELINK_REQUIRED`), coverage is incomplete, or no ticket is linked. Account-wide NCAAFB cash is never placed in a row.
- **Ledger columns.** The daily `all.csv` gains the shared window columns (`4W bets` … `Cash cohort`) and `cash_window_status`. The legacy `cash_bets`, `cash_pnl` and `cash_pnl_per_bet` carry the YTD window, and `cash_attribution_status` becomes `VERIFIED_PREBET_LINK_WINDOWS`, only for rows whose window is VERIFIED.
- **Not changed.** The linker revision string, the reviewed-link path in `bowl_cash.py`, frozen run evidence, and the pinned implementation hashes in earlier receipts. `morning_view.py` and `morning_phases.py` change, so new receipts record new hashes.
- **Operation.** Tuesday import, then `python -m gambling accounts link`, then the next daily run reads the new link run. Until a link run exists after the account cutoff, every cell is a dash.

**NCAAFB cash status update (2026-12-22).** The 4W and YTD cells accept `VERIFIED` and `VERIFIED_TRACKED`. `VERIFIED_TRACKED` is how the deployed local `cash_windows` reports a YTD window that is complete from the first reconciled export date (2026-09-20), not from Jan 1. The coverage text names the YTD start. `main`'s `cash_windows` does not yet have this status and reports `INCOMPLETE_COVERAGE`, so the YTD cell stays a dash on a `main`-only checkout.

## NHL (linker /7, 2026-12-23)

Under D5(a), NHL is added now that it adopts the standard. Rows come from sealed `nhl morning` run folders (`gambling/accounts/nhl_rows.py`).

- **Seal:** `link_receipt.json` holds the `betsheet_v1.csv` SHA-256, the Bovada capture time and the scoring time.
- **Matching:** V11 rows have no Bovada event id, so they are matched by Bovada team names and UTC game date.
- **Releases:** each V11 model is its own cohort release (`NHL_V11:<model>`). Release 0015 is a CHALLENGER with $0 authorized, so these links are research attribution only.
- **Earlier runs:** runs without a receipt (pasted boards, runs before D) never give a strict link. NHL tickets placed before the first recorded NHL run are `PRE_ARCHIVE`.
- **Relink:** the linker version change (/6 → /7) makes the next morning run relink automatically (`RELINK_REQUIRED`).

## User-paste pre-bet links · `user_paste_prebet` (linker /8, 2026-12-23)

Berg approved a separate basis on 2026-12-23 for NHL and NCAAFB runs scored from boards the user pasted from Bovada. Those rows have no Bovada quote time, event ID or quote ID, so they never give an `original_prebet` link. Linker /8 links a ticket to them under its own label instead (`gambling/accounts/paste_links.py`).

- **Separate table.** Links go to `ticket_paste_links` (accounts migration `0007`), never `ticket_sheet_links`. They are never primary and never in `signal_links`, so the sheets' Actual Cash, 4W and YTD columns, primary counts and `segment_pnl.csv` are unchanged. The weekly report writes them to `user_paste_links.csv` and `user_paste_segment_pnl.csv`. Research attribution only; they authorize nothing.
- **When.** Only when the ticket's strict result is `PRE_ARCHIVE`, `MISSING_EVENT`, `SEAL_BROKEN`, `CHRONOLOGY_UNVERIFIED`, `SCORED_AFTER_PLACEMENT` or `MISMATCHED_LINE_OR_SIDE` (kept as `strict_reason_code`). Single, pregame, full-game, model markets only.
- **Chronology `INGEST_BOUNDED`.** The quote time is unknown and stays NULL. The run's recorded time bounds it: the paste was ingested no later than that. The run time must be at or before placement, and placement before kickoff (the ticket's event date and, when present, the row's start).
- **D1 across all evidence.** Use the latest paste run before placement, and only when no strict-path run of the same contract was scored after it and before placement. A strict row of that contract without a usable score time also blocks the link, because the order is unknown.
- **D2–D4 as everywhere.** `PASTE_SIGNAL_EXACT` / `PASTE_SIGNAL_PRICE_DIFF` for a positive-EV row; `PASTE_SCORED_NOT_SIGNAL` with `PASTE_AGAINST_MODEL_*` or `PASTE_MISSING_PROBABILITY` otherwise; one link per release view.
- **NHL source.** Research runs pinned in the modeldata store (`md_model_runs`, RESEARCH). Each ledger is rebuilt from its chunks and must match its SHA-256. Run time is the later of the variant's `daily_receipt.json` `started_utc` and `intake/receipt.json` `ingested_utc`; recovered runs use `input_cutoff_utc`. Runs with no time (four recovered Dec 7–10 runs) give no link.
- **NCAAFB source.** Pasted-board folders with a `NCAAFB_PASTED_BOARD*` manifest; run time is `generated_at_utc`. The paste states no time zone, so rows match on Bovada team names, and only when that pair is one game on the board. The 2026-12-15 board has no scored rows, so any link is `PASTE_MISSING_PROBABILITY`. On the 2026-12-22 import no NCAAFB ticket qualifies: the three tickets on that board's games were placed after sealed runs covered them.
- **Deployment order.** Migration `0007` must reach the scheduler checkout before any `accounts link` applies it to the live accounts DB, because older code refuses a database with unknown migrations.
