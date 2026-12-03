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
| V3 | Verify all 24 games against official schedule records | Pending | ESPN event IDs, official starts, participants, venues, neutral flags; ambiguous games blocked |
| V4 | Recompute each team's games played before tip and assign the correct season-week input | Pending | Independent schedule-to-count reconciliation and no-lookahead checks |
| V5 | Confirm early-season model feature mapping against the frozen V4/V5 code and rating registry | Pending | Frozen model/input schema audit; hashes retained |
| V6 | Retrieve and timestamp Dec. 3 T-Rank moneyline forecasts | Pending | Raw capture, capture timestamp, exact event/team join, coverage report; unsupported rows blank |
| V7 | Replay V4/V5 using refreshed inputs and preserve supplied Bovada prices | Pending | 24-game input inventory, 72 V4 market predictions, V5 side inventory, priced/missing line reconciliation |
| V8 | Rebuild and audit the workbook and CSV/JSON outputs | Pending | Row-level provenance, verified/unverified status, refund-on-push calculation checks, visual review |
| V9 | Run focused regression checks and synchronize the reusable update path to `sport/ncaabb` | Pending | Passing tests and GitHub commit |

## Current findings and limits

- The 24-line board parses; two matchups lack moneyline prices.
- The saved run used prior-season ratings dated Oct. 31 and incomplete archived results through Nov. 28. It inferred season week 5 and treated supplied away/home order as venue. Those inputs are not currently certified.
- A Dec. 2 public score page reports three completed D1 games; a Dec. 1 public board reports 66 games. These are discovery leads, not yet a complete source extract or reconciled season-to-date feed.
- The original Bovada capture timestamp was not provided. The user message receipt time is known, but that alone does not prove when or where the displayed prices were captured.
- No fresh Dec. 3 T-Rank capture is attached to the existing run.

## Execution rule

Continue through V2–V9 without stopping at routine checkpoints. If primary-source schedule/results data or a timestamped T-Rank forecast cannot be retrieved, complete the best-supported rows, leave unavailable fields blank, record the precise blocker, and deliver a clearly labeled partial verification report. Do not relabel the entire board verified when a required input is missing.
