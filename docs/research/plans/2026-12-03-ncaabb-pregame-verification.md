# NCAABB Dec. 3 verified-input refresh plan

Status: in progress. The existing Dec. 3 sheet is a research run and must remain labeled research until each required pregame input has traceable, date-appropriate evidence. This work updates only the Dec. 3 board and its evidence; it does not recalibrate or promote V4/V5.

## Verification target

For each of the 24 games, produce an auditable input row with:
- ESPN event ID (or another stable official event identifier if ESPN IDs are unavailable), official tip time, away/home identity, venue and neutral-court flag.
- D1 games played before that game's tip, rebuilt from a complete season-to-date results source through Dec. 2; no result starting at or after tip can contribute.
- Season-week rule and source, not a guessed week copied forward.
- Frozen prior-season rating source and date, confirmed to be the model's intended early-season input.
- Current T-Rank forecast snapshot for eligible moneylines, with capture time and source; leave its baseline EV blank if unavailable.
- User-supplied prices preserved exactly. Message received at 2026-12-03 13:09:40 UTC; original Bovada capture time was not stated, so quote-source timing stays unverified unless corroborated.
- Per-row verification state and reason for any missing/failed input.

A board is feature-verified only when the schedule, venue, current-season result cutoff, and required model features pass row-level checks. Missing external baseline or original sportsbook capture time must remain disclosed as a separate limitation and cannot be silently filled.

## Work plan

| ID | Task | Status | Acceptance evidence |
| --- | --- | --- | --- |
| V1 | Preserve and inventory the existing Dec. 3 paste, reconstructed reference, V4/V5 outputs, and prior workbook | Complete | Immutable input archive and checksums |
| V2 | Rebuild complete 2026–27 D1 results through Dec. 2 from a primary/authoritative source | Blocked: bulk retrieval rejected; approval or supplied archive needed | Date coverage report, unique event IDs, final-status/score checks, cutoff audit |
| V3 | Verify all 24 games against official schedule records | In progress | Official schedule pages found for all 24 matchups; correct board-time metadata; stable event/source identifiers |
| V4 | Recompute each team's games played before tip and assign the correct season-week input | Blocked on V2 | Independent schedule-to-count reconciliation and no-lookahead checks |
| V5 | Confirm early-season model feature mapping against the frozen V4/V5 code and rating registry | In progress | V4 code confirms weeks below 8 use frozen prior-season ratings; certify calendar-week assignment and hashes |
| V6 | Retrieve and timestamp Dec. 3 T-Rank moneyline forecasts | Blocked | Raw capture, capture timestamp, exact event/team join, coverage report; unsupported rows blank |
| V7 | Replay V4/V5 using refreshed inputs and preserve supplied Bovada prices | Pending | 24-game input inventory, 72 V4 market predictions, V5 side inventory, priced/missing line reconciliation |
| V8 | Rebuild and audit the workbook and CSV/JSON outputs | Pending | Row-level provenance, verified/unverified status, refund-on-push calculation checks, visual review |
| V9 | Run focused regression checks and synchronize the reusable update path to `sport/ncaabb` | In progress | Existing NCAABB regression suite passes; add refreshed-input checks and record GitHub commit |

## Current findings and limits

- The Dec. 3 board has 24 matchups and two games without moneyline prices. Its user-pasted prices are preserved; the original sportsbook capture time remains unknown.
- Library search found the Dec. 2 NCAABB workbook, but its provenance also says current-season ESPN D-I results stop at Nov. 28 and venues are not independently verified. It is useful as historical comparison, not as a Dec. 3 verified feature source.
- The Dec. 1 research workbook is now readable through Library read. Its five tabs include the full contract sheet, and its provenance confirms the result archive stops at Nov. 28, counts are incomplete, week 5 is inferred, and venue was taken from a Nov. 26 archive. It is useful for comparing the prior run, not as a fresh feature source.
- Official school or conference schedule pages now confirm the matchup, home/away designation, and venue for the slate. Examples include [Vermont's official schedule](https://uvmathletics.com/sports/mens-basketball/schedule/2026-27?grid=true), [Indiana's official schedule](https://iuhoosiers.com/sports/mens-basketball/schedule/), [Elon's official schedule and game preview](https://elonphoenix.com/news/2026/12/2/mens-basketball-phoenix-back-at-home-to-host-james-madison.aspx), [UC Davis's official preview](https://ucdavisaggies.com/news/2026/12/2/mens-basketball-aggies-head-to-fargo-for-thursday-night-matchup-with-the-bison.aspx), and [Howard's official schedule](https://hubison.com/sports/mens-basketball/schedule/2026-27?grid=true).
- Official home-team or conference records resolve five pasted-time differences. Preserve the original paste, but use these official Central-time starts in the verified schedule metadata: Wright State–Milwaukee **7:00 p.m. CT** (pasted 7:30); Idaho State–Southern Utah **7:30 p.m. CT** (pasted 8:00); Weber State–Utah Tech **8:00 p.m. CT** (pasted 8:30); UC Santa Barbara–CS Bakersfield **8:30 p.m. CT** (pasted 9:00); Utah Valley–Long Beach State **9:00 p.m. CT** (pasted 9:30). Sources: [Milwaukee's official preview](https://mkepanthers.com/news/2026/12/2/mens-basketball-preview-panthers-and-raiders-set-for-first-league-contest-of-season-thursday.aspx), [Southern Utah's official preview](https://suutbirds.com/news/2026/12/1/mens-basketball-back-in-the-big-sky-thunderbirds-host-bengals-in-conference-opener.aspx), [Utah Tech's official schedule](https://utahtechtrailblazers.com/sports/mens-basketball/schedule), [UCSB's official preview](https://ucsbgauchos.com/news/2026/12/1/mens-basketball-gauchos-take-seven-game-winning-streak-into-big-west-play.aspx), and [the Big West schedule](https://bigwest.org/schedule.aspx?schedule=2874).
- Vermont's official schedule lists three D-I games on Nov. 27–29 at the Hofstra MTE, including the Nov. 28 Colgate game absent from the Dec. 3 reconstructed count snapshot. This demonstrates that stale aggregate counts cannot be copied forward and the team count must be rebuilt from the complete event history.
- The saved run used prior-season ratings dated Oct. 31 and a results archive through Nov. 28 only. It inferred season week 5 from the Nov. 2 opening and treated the pasted order as venue. These are not certified inputs yet.
- The frozen V4 code confirms that weeks below 8 use prior-season ratings. The repository's NCAABB research decision records the historical calendar-week value as inferred from the Nov. 2 season opening; the original source WEEK was unavailable. Therefore the V4 early-season rating choice is supported, but the exact numeric week remains inferred pending source/convention reconciliation.
- The NCAA official scoreboard page requires JavaScript/anti-bot verification in the available browser fetch, and dated JSON endpoints are not reachable through the current research tool. The built-in NCAAMB schedule tool returned a partial sample, not a complete date feed. Individual official team schedules are accessible and can support row-by-row reconstruction, but a complete, reconciled season-to-date D-I results extract has not yet been assembled.
- No fresh Dec. 3 T-Rank capture was found; baseline EV stays blank. This is separate from V4/V5 core feature verification and cannot be silently imputed.
- Focused tests ran from an isolated snapshot of the `sport/ncaabb` branch at `bafe69b`: 25 tests passed and 2 external-fixture tests skipped because `GOLDEN_EXTERNAL_DIR` and the pinned model environment are not present. The first run exposed missing IANA timezone data; rerunning with the installed `tzdata` zoneinfo path passed. This validates the existing adapter/V5 regression suite, not the Dec. 3 refreshed input rows; no scorer code changed in this checkpoint.

## Update — Dec. 4, 2026

- The Dec. 3 evening research JSON is newer than the initial morning sheet, but it still records `history_through: 2026-11-28`, a T-Rank capture from Nov. 26, and `quote_timing_verified: false`. It does not supply the missing Nov. 29–Dec. 2 model history.
- T-Rank follow-up found a Dec. 3 11:40 a.m. CT forecast page from TruRanking, but it is a different rating system, so it is not accepted as the Bart Torvik T-Rank baseline. College Basketball Lab exposes Bart Torvik ATS spreads in a multi-model card but not T-Rank moneyline probabilities or a source-level capture; it is also excluded. V6 remains blocked, with baseline EV left blank. Sources checked: [TruRanking predictions](https://truranking.com/predictions) and [College Basketball Lab](https://collegebasketballlab.com/picks/?date=2026-12-03&market=ats&tier=all).
- The Dec. 2 workbook remains unreadable through Library's text reader. I prepared its exact Library materialization, but the local transfer helper could not start because the workspace launcher failed to launch its packaged PowerShell executable; the failure occurred before any file transfer. No workbook bytes were copied.
- Scoreboard research located date-specific result pages from WarrenNolan and 21Sports for Nov. 29–Dec. 2. The available browser reads are not yet a reconciled import: some rendered pages are stale or return date-mismatched content, while search snippets are not sufficient evidence for the canonical archive. No results have been appended or used to rescore models.
- The retrievable Dec. 3 evening JSON companion contains only games PASTE1203_7 through PASTE1203_24: 18 matchups, 216 contract rows, and 11 rows in its `positive` array. The first six matchups from the user's 24-game paste are absent. Comparing its six market-side quotes for each covered game with the latest paste found 80 mismatched quotes out of 108. Library could not extract the Excel companion, so its row coverage remains unconfirmed. The earlier 24-game/288-contract and 31-positive-row claims are not supported by the retrievable Library artifact. Do not rely on this saved package as a complete copy of the latest board; full price reconciliation and rebuild remain required.
- Three focused NCAABB checkpoint tests passed, and the refreshed workbook passed structural and ZIP-integrity checks. These tests do not certify the Dec. 3 model inputs.

V2 remains in progress. A one-day ESPN scoreboard request succeeded, but the 31-day retrieval was rejected by auto-review, which flagged possible telemetry disclosure; the results archive was not retrieved. V4 remains blocked on a reconciled results archive. V6 remains blocked because no current T-Rank capture was found. The exact latest line set also needs reconciliation before V7–V8. The feature-verified label remains withheld.

## Execution rule

Continue through V2–V9 without stopping at routine checkpoints. Use official team/conference schedule records when a complete official scoreboard extract is unavailable, and retain the exact source URL/date for each result used. If a required input cannot be reconciled, keep that row's prediction unverified/blocked and deliver the best-supported partial report. Do not relabel the entire board verified while required inputs or time conflicts remain unresolved.
