# Attribution spec (all sports): DRAFT for approval

- **Status:** draft, 2026-12-09. Needs Berg's approval of the decisions in §8 and ChatGPT's review of §6 (the weekly package) before any build.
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
| `SHEET_SCORED_NOT_SIGNAL` | The contract was on a sheet but not as a positive-EV signal (Pass or negative EV) | "Against model", per segment; never in the segment's signal P&L |
| `NOT_ON_SHEET` | No run scored the contract before placement (off-board market, unsupported sport, live bet) | Discretionary |
| `MULTI_LEG` | Parlay or teaser | Discretionary; legs are not attributed |
| `PRE_ARCHIVE` | Placed before sealed runs existed for that sport | Existing `wager_links` attribution where present; otherwise look-back only |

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
- ticket reference and accounts import run;
- `run_key`, `row_no`, `run_archive_sha256`;
- class, release, role, market, segment (original tier, or research layer and bucket);
- line and price at score and at placement;
- stake, P&L and result;
- linker version.

A re-link after a new import adds rows under the new import and never edits old ones.

## 4. Sheet columns fed by attribution

| Column | Source |
|---|---|
| Actual Cash P&L / per Bet / Historical Bet Count | Sums of classes 1–2 for the row's release, market and segment, settled before the row's quote time |
| Bet Status | This contract's own tickets: `NOT_BET`, `OPEN`, `SETTLED_<result>` (with price or line if different), each stated **as of the import date**, e.g. `NOT_BET (as of Tue 12/15 export)` |
| Look-back (research) | The existing retro report, extended to research segments (§5) |

## 5. Look-back for research segments

Settled tickets are re-scored under the research layer (NBA broad V3) at the ticket's own line and price, with history as of that game, the same way `retro_nba` does for native tiers. Results are grouped by research segment: market × EV bucket. They are labelled `RETROSPECTIVE_CURRENT_AUTHORITY` and never added to actual cash.

## 6. Weekly P&L package (for ChatGPT)

After the Tuesday import, `python -m gambling accounts weekly-report` writes to `G:\My Drive\Analytics\Gambling\pnl_weekly\<import date>\`:

| File | Contents |
|---|---|
| `tickets.csv` | Every ticket of the import: sport, market, side, line, price, stake, P&L, result, placed/settled time, attribution class |
| `segment_pnl.csv` | Actual cash by sport × release × market × segment, for the week and to date |
| `lookback_pnl.csv` | Look-back by the same keys, labelled research |
| `ticket_sheet_links.csv` | The links: ticket → run, row, price difference |
| `unattributed.csv` | Tickets in classes 3–6, with the reason |
| `MANIFEST.json` | Accounts import run ID, coverage dates, row counts, SHA-256 of each file, linker version |

ChatGPT reads the folder via its Drive connector or a direct upload. Segment definitions and column names are agreed with ChatGPT before the first package. The package lives on Google Drive and is never committed to the repository.

## 7. Acceptance

- Unit tests for each class and rule (1–7 in §3), including ties, price differences, open tickets and a broken seal.
- On real data, link the Dec 8–15 tickets against the sealed Dec 8+ runs. Report the counts per class and the reason for every `NOT_ON_SHEET`, and check them by hand on 10 tickets.
- The totals of `segment_pnl.csv` plus `unattributed.csv` equal the import's settled total to the cent.
- A second link run on the same import adds nothing.

## 8. Decisions for Berg

| # | Question | Options | Recommendation |
|---|---|---|---|
| D1 | Which run gets credit when the game was scored several times before the bet? | (a) latest run before placement; (b) first run that showed the signal | **(a)**: what you saw when you bet |
| D2 | Bet at a different price than the sheet: in segment P&L? | (a) yes, flagged as price difference; (b) excluded | **(a)**: it is the same signal; the price difference is reported separately |
| D3 | Contract with signals from two releases (native and research) | (a) credit each release's view, no double count in totals; (b) native wins | **(a)** |
| D4 | Bets on non-signal rows | (a) "against model" bucket per segment; (b) discretionary | **(a)**: tells you when you overrode the model |
| D5 | Sports in the first build | (a) NBA and NFL (sealed runs exist); (b) all five | **(a)**: the others as their migrations adopt the standard |
