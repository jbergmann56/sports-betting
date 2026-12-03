# NCAABB Dec. 3 verified-input refresh plan

Status: in progress. The existing Dec. 3 sheet is a research run and must remain labeled research until each required pregame input has traceable, date-appropriate evidence. This work updates only the Dec. 3 board and its evidence; it does not recalibrate or promote V4/V5.

## Verification target

For each of the 24 games, produce an auditable input row with:
- ESPN event ID, official tip time, away/home identity, venue and neutral-court flag.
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
| V2 | Rebuild complete 2026–27 D1 results through Dec. 2 from a primary/authoritative source | In progress | Date coverage report, unique event IDs, final-status/score checks, cutoff audit |
| V3 | Verify all 24 games against official schedule records | In progress | Official schedule pages found for all 24 matchups; resolve time conflicts and capture stable event/source identifiers |
| V4 | Recompute each team's games played before tip and assign the correct season-week input | Pending | Independent schedule-to-count reconciliation and no-lookahead checks |
| V5 | Confirm early-season model feature mapping against the frozen V4/V5 code and rating registry | In progress | V4 code confirms weeks below 8 use frozen prior-season ratings; certify calendar-week assignment and hashes |
| V6 | Retrieve and timestamp Dec. 3 T-Rank moneyline forecasts | Blocked | Raw capture, capture timestamp, exact event/team join, coverage report; unsupported rows blank |
| V7 | Replay V4/V5 using refreshed inputs and preserve supplied Bovada prices | Pending | 24-game input inventory, 72 V4 market predictions, V5 side inventory, priced/missing line reconciliation |
| V8 | Rebuild and audit the workbook and CSV/JSON outputs | Pending | Row-level provenance, verified/unverified status, refund-on-push calculation checks, visual review |
| V9 | Run focused regression checks and synchronize the reusable update path to `sport/ncaabb` | Pending | Passing tests and GitHub commit |

## Current findings and limits

- The Dec. 3 board has 24 matchups and two games without moneyline prices. Its user-pasted prices are preserved; the original sportsbook capture time remains unknown.
- Library search found the Dec. 2 NCAABB workbook, but its provenance also says current-season ESPN D-I results stop at Nov. 28 and venues are not independently verified. It is useful as historical comparison, not as a Dec. 3 verified feature source.
- Official school or conference schedule pages now confirm the matchup, home/away designation, and venue for the slate. Examples include [Vermont's official schedule](https://uvmathletics.com/sports/mens-basketball/schedule/2026-27?grid=true), [Indiana's official schedule](https://iuhoosiers.com/sports/mens-basketball/schedule/), [Elon's official schedule and game preview](https://elonphoenix.com/news/2026/12/2/mens-basketball-phoenix-back-at-home-to-host-james-madison.aspx), [UC Davis's official preview](https://ucdavisaggies.com/news/2026/12/2/mens-basketball-aggies-head-to-fargo-for-thursday-night-matchup-with-the-bison.aspx), and [Howard's official schedule](https://hubison.com/sports/mens-basketball/schedule/2026-27?grid=true).
- Official schedules reveal source conflicts that must be reconciled before setting the accepted event time: Wright State–Milwaukee is listed at 8 p.m. ET (7 p.m. CT) on Wright State's official schedule while the pasted board says 7:30 p.m. CT; Idaho State–Southern Utah is listed at 6:30 p.m. MT (7:30 p.m. CT) by Southern Utah while the board says 8 p.m. CT; Weber State–Utah Tech is listed at 7 p.m. MT (8 p.m. CT) by Utah Tech while the board says 8:30 p.m. CT; UCSB–CS Bakersfield is listed at 6:30 p.m. PT (8:30 p.m. CT) by both schools while the board says 9 p.m. CT; Utah Valley–Long Beach State is listed at 7 p.m. PT (9 p.m. CT) by the Big West while the board says 9:30 p.m. CT. See [Wright State](https://wsuraiders.com/sports/mens-basketball/schedule), [Southern Utah](https://suutbirds.com/news/2026/12/1/mens-basketball-back-in-the-big-sky-thunderbirds-host-bengals-in-conference-opener.aspx), [Utah Tech](https://utahtechtrailblazers.com/sports/mens-basketball/schedule), [UC Santa Barbara](https://ucsbgauchos.com/news/2026/12/1/mens-basketball-gauchos-take-seven-game-winning-streak-into-big-west-play.aspx), and [the Big West schedule](https://bigwest.org/schedule.aspx?schedule=2874).
- The Vermont schedule also demonstrates why stale aggregate counts cannot be copied forward: the official page lists three D-I games on Nov. 27–29 at the Hofstra MTE, including the Nov. 28 Colgate game absent from the Dec. 3 reconstructed count snapshot. The team count must be rebuilt from the full event history.
- The saved run used prior-season ratings dated Oct. 31 and a complete-season results archive through Nov. 28 only. It inferred season week 5 from the Nov. 2 opening and treated the pasted order as venue. These are not certified inputs yet.
- The frozen V4 code confirms that weeks below 8 use prior-season ratings. The repository's NCAABB research decision records the historical calendar-week value as inferred from the Nov. 2 season opening; the original source WEEK was unavailable. Therefore the V4 early-season rating choice is supported, but the exact numeric week remains inferred pending a source or explicit convention reconciliation.
- The NCAA official scoreboard page requires JavaScript/anti-bot verification in the available browser fetch, and its dated JSON endpoints are not reachable through the current research tool. The built-in NCAAMB schedule tool returned only a partial sample, not a complete date feed. Individual official team schedules are accessible and can support row-by-row reconstruction, but a complete, reconciled season-to-date D-I results extract has not yet been assembled.
- No fresh Dec. 3 T-Rank capture was found; baseline EV stays blank. This is separate from V4/V5 core feature verification and cannot be silently imputed.

## Execution rule

Continue through V2–V9 without stopping at routine checkpoints. Use official team/conference schedule records when a complete official scoreboard extract is unavailable, and retain the exact source URL/date for each result used. If a required input cannot be reconciled, keep that row's prediction unverified/blocked and deliver the best-supported partial report. Do not relabel the entire board verified while required inputs or time conflicts remain unresolved.
