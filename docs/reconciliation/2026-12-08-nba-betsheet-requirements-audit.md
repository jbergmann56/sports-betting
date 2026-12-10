# NBA betsheet requirements audit — 2026-12-08

- **Requirements:** `docs/betsheets/nba-authoritative-fields.md`.
- **Base:** branch `local/morning-integration` (`f9b0997`), which includes the NBA N3–N8 migration.
- **Evidence:** the live run `data/daily/NBA/2026-12-08/20261208T231558Z` (24 rows, two games), the accounts database run 6, the Google Drive `backup_files` archives and the local `.local_archive`.
- **Changes made:** no model, coefficient, threshold, tier or registry change.

## 1. Fields: implemented, with real data, or placeholder

The "Real data" column is based on the Dec 8 5:15 PM CT run.

| Field | Implemented | Real data | Note |
|---|---|---|---|
| Date / Game Time CT / Matchup / Selection / Market | yes | yes | Bovada capture; start source recorded |
| Model / Model Role | yes | yes | registry at quote time |
| Segment/Tier | yes | yes | frozen `original_tier`; EV Basis column separates native from broad V3 (new today) |
| EV | yes | yes | push-aware; N7 dual-run 269/269 exact against ChatGPT's recorded runs |
| Full Kelly | yes | yes | |
| Adjusted Kelly | yes | yes, legacy | release value labelled `LEGACY_NOT_PORTFOLIO_CERTIFIED`; exposure `UNKNOWN_COVERAGE` |
| Qualification | **added today** | yes | Production-qualified / Challenger / Research / Shadow / Pass / Not evaluated |
| Bet Status | **added today** | yes, limited by export | today: `UNKNOWN: account export ends 2026-12-08T05:42Z` (lines quoted later) |
| Signal Status | **added today** | yes | NEW / EXISTING / CHANGED / REMOVED vs the previous same-slate run |
| D&T EV | yes (calculation and validation) | **no** | never had a pregame input; status now explicit (`NOT_SUPPLIED: …`) |
| Hoops EV | adapter only | **no** | synthetic tests only; provider unidentified (§4) |
| Actual Cash P&L / per bet / Historical Bet Count | yes (strict pre-bet) | **no** (0 rows) | no settled wager has both an exact pre-bet link and a recorded original tier |
| Look-back cash (research) | yes | yes | R4 Spread B: 42 tickets, +$56.49; R3 Spread B: 10 tickets, +$11.42 |

Other changes made today:
- **Short sheet.** `master_betsheet_pos_ev` was rebuilt on the required field list and now has an interactive HTML view.
- **Explicit status text.** D&T and Hoops always carry a status.
- **Morning routine.** It no longer captures Bovada (§7).

Tests: full suite run, 540 tests with all failures resolved, plus 13 new policy tests and a rewritten master-view test.

## 2. Dunks & Threes: historical acquisition

**Found:** `NBA_DNT_BASELINE_COMPARISON_V1_20261117.zip`, SHA-256 `edea8543…2225a11`. It is inside `SPORTS_ANALYTICS_PLATFORM_V0_6_GAMBLING_CONVERSATION_EXPORT_2026-11-26.zip`, under `originals/recovered_archives/`.
- It holds 62 D&T forecasts for Nov 9–16 (59 games; 54 paired with R4/R3).
- They were transcribed from the public `dunksandthrees.com/games` table: `inputs/PUBLIC_GAMES_VISIBLE_LINES.txt` and `DNT_PUBLIC_*.csv`.
- **All 62 are classed `RETROSPECTIVE_PUBLIC_ROUNDED`.** They were captured after tip (for example, the Nov 16 games were captured at 2026-11-18T03:23Z), with no original issue time. 0 of 62 were captured before tip.
- The API probe in the same bundle returned HTTP 401 with no key (`API_ACCESS_STATUS.json`, 2026-11-18T03:23Z).

**Conclusion:** the earlier workflow did work, but only retrospectively. It is valid for model-accuracy comparison, not for pregame EV. The requirement forbids that substitution.

**Every NBA betsheet workbook from Nov 18–25 in `backup_files` records D&T as unavailable.** For example:
- `NBA_BETSHEET_2026-11-23_ALL_SHEETS_DNT_PNL.xlsx`: "current Dunks & Threes Win Prob./pScore blank" on 120 rows.
- `NBA_V27_NOV22_2026_BETSHEET_1136CT.xlsx`.
- `NBA_NOV22_REFRESH_RESTORED_ADJUSTED_KELLY.xlsx`.

The two numeric "D&T EV" cells in the Nov 23 DNT workbook are column-shifted model values (Kelly and probability), not D&T data. The same workbook's "Total Profit/Loss" is flat-unit validation, not cash.

**Local captures:** `.local_archive/nba-env-sync/outputs/` holds D&T pages for Dec 4, 5 and 6. All have blank pregame Win Prob.

**Access route:**
- The Dec 6 audit (ROADMAP; `docs/reconciliation/2026-12-04-outside-forecast-source-audit.md`) records Basic at $24.95/year, with game win probabilities and REST API.
- It also records the API terms: personal or internal use is allowed, and commercial betting decision systems need written authorization.
- I could not re-verify this today: the site refuses automated fetches.
- Nothing was purchased and no API request was made.

## 3. The Forecast Card

- **Artifact:** `.local_archive/nba-env-sync/outputs/nba-source-audit-20261206/forecastcard-dec06-ml-comparison.csv`.
  - SHA-256 `ecc5fd12…ef89cec9`.
  - 14 moneyline rows; 5 have positive EV.
- **Raw HTML:** `forecastcard-dec06.html`. Its SHA-256 `237e58e1…299080f2` matches the documented value.
- **Timing:** forecast updated 15:07:38Z, before the 16:56:52Z quote; retrieved 17:39:14Z.
- **EV check:** I recomputed one row and it matches (PHX +340 at p = 0.277 gives +0.2188).
- **Status:** a research baseline only, as recorded. It was not added to the sheet.

## 4. Hoops

- **Commits:** the five listed commits (`1325f54`, `165f81b`, `8010c2b`, `7394e34`, `bf5a082`, all Nov 30) exist only in the local repo, on `chore/claude-project-settings`, `feature/core-daily-fetch` and `feature/core-morning-command`.
  - They add an optional Hoops input, evidence hashing and tests with synthetic probabilities.
  - None names a provider, URL or reason.
- **Archives:** "Hoops" appears in none of the Nov 26 conversation export, the v4.14 or portable recovery archives, or the Nov 18–25 workbooks. The only matches are ESPN headlines ("college hoops").
- **Project settings:** the project-settings export names Dunks & Threes EPM as the NBA outside baseline and no Hoops provider (2026-12-06 extended audit).
- **Shared contract:** the 2026-11-29 shared-contract revision says "NBA Dunks & Threes with Hoops comparison" without naming a source.
- **Candidates seen in the Dec 6–7 audits:** HoopModel and The Hoop Ledger. Neither was confirmed, and per the requirements neither is assumed.

**Recommendation (not applied; awaiting your decision):** remove Hoops EV from the required fields and the completion criteria. Keep the generic adapter (`--hoops-probabilities`) so a named provider can be added later without code.

## 5. Cash attribution

- **Ledger:** accounts run 6 covers settlements through Dec 7 04:31Z and the export through Dec 8 05:42Z. It has 144 settled NBA tickets.
- **Strict pre-bet attribution:** none. This is structural, not a missing file.
  - The two exact-linked wagers (−$110) have no original tier recorded on the wager.
  - Older tickets predate scoring links.
  - Going forward, bets placed at a sheet's exact price become linkable once their export is imported.
- **Retrospective attribution:** runs separately (`retro-nba-*`) and is labelled.
- **Hypothetical units:** the full ledger still has the runtime contract's backtest and paper columns (`nba_hist_backtest_*`, `nba_paper_*`, `nba_hist_hypothetical_bet_count`). They are labelled and kept out of the short sheet. Removing them from the shared contract needs ChatGPT's agreement, so it is recommended, not done.

## 6. Daily execution against requirement §8

| Step | Status |
|---|---|
| 1–2 Results and history without look-ahead | yes: ESPN finals with a Basketball-Reference fallback; history refused if more than 7 days stale |
| 3–4 Frozen scorer, all markets, partial slates | yes (`--board`); Clippers games blocked by the split history identity |
| 5 External forecast | supplied-file input only; no automated acquisition, because the pregame source is locked (§2) |
| 6 Cash and exposure | yes; exposure coverage depends on export cadence |
| 7 Complete sheet and downloads | yes |
| 8 Compare with previous run | yes (`new_vs_previous` per row; Signal Status per signal) |
| Pushes refund | yes (`p_loss = 1 − p_win − p_push`) |

## 7. Conflict resolved: automated Bovada retrieval

The `morning` command (main PR #50, local `f9b0997`) captured Bovada lines, and the 7 AM task ran it. Requirement §8 says lines are supplied manually, so:
- `morning` now records results and refreshes look-back cash, and scores only a `--board` you supply.
- The 7 AM task prepares inputs only.

Today's 15:55–23:15Z runs used `PUBLIC_FEED_CAPTURE` boards, before this change.

## 8. Plan A

The ROADMAP keeps "NBA Plan A 24/33". The 33 milestones are not listed in the repository, the project, the archives or the conversation export, so they cannot be re-certified one by one. Status against the nine operational priorities in the requirements:

| # | Priority | Verified status |
|---|---|---|
| 1 | Historical reconciliation | Done for results through Dec 7 (ESPN, Basketball-Reference check). Clippers split identity open. |
| 2 | D&T acquisition | **Blocked:** needs your decision on the paid route and its terms; the historical data is retrospective only |
| 3 | Hoops | **Recommend removal** (§4) |
| 4 | Bovada cash reconciliation | Done through the Dec 1–7 export (run 6; balance chain explained) |
| 5 | Segment cash recovery | Recovered as far as the evidence allows: 0 strict, retro separate. Recommend closing as "not recoverable; accrues forward". |
| 6 | Shared modeldata | Done (live finals appended; point-in-time guard) |
| 7 | Reliable manual execution | Done: `daily NBA --board`, dual-run 269/269, cutover approved and receipt deployed Dec 8 |
| 8 | Open wager exposure | Done; coverage limited by export frequency |
| 9 | Final operational certification | Pending: one week of clean daily runs with the new fields |

**Recommended Plan A adjustment:** replace the unlisted 33-milestone count with these nine priorities.
- Mark 1, 4, 5, 6, 7 and 8 done.
- 2 waits on your decision.
- 3 is closed by removal if you agree.
- 9 is certified after a week of runs.

That puts it at 6 of 9 verified done, 2 waiting on your decisions and 1 time-gated.

## 9. Decisions (Berg, 2026-12-08 22:41 CT)

1. **Hoops EV removed.** It is gone from the sheet, the contract and the `daily` command. The legacy runtime module keeps its code as frozen evidence.
2. **Hypothetical-unit backtest and paper columns removed** from `betsheet_v1`. They are mapped as `removed` in the contract.
3. **D&T scraping for trial use:** see the reply of 2026-12-08. A live check of `dunksandthrees.com/games` at about 04:45Z on Dec 9 showed:
   - each finished game's win % and predicted score;
   - the game in progress (SAS @ MEM, 3rd quarter) as "Premium" with no values.

   Non-subscribers see a prediction only after the game is final, so no scrape can produce a pregame value.
