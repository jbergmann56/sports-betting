# Week13 missing-identity source audit — 2026-12-06

## Objective and hypothesis
Continue PR #26 from `a4bc8c67c59c2fdb6a4571722f259db2c274dd78`, after reading VERIFICATION_LEDGER_EVALUATOR.md and current PLAN_B.md. Determine whether the four roster matchups with null archived Event ID can be tied to independent official schedules without inventing IDs, features or missing quotes. Hypothesis: flex-week games omitted from the archived feature roster may still be identifiable in official school records.

**Result:** all4 physical matchups are independently corroborated by official school pages at the saved November28 date and away/home orientation. Four ESPN-number candidates are located through secondary discovery, but **zero are provider-verified**: direct ESPN pages return JavaScript/robot verification; API endpoints are inaccessible through the research web reader. Canonical numeric IDs stay null. School page IDs are retained only in their own URL namespaces.

## Exact sources and population
The recovered original source is NCAAFB_WEEK13_SHADOW_V3_REPLAY_COMPLETE_20261125.xlsx, persistent file ID libfile_ab02499afeac8191bbf2aa65dc47a7c5; SHA-256 `0e873d78adaa29db99759b6bb7419aaf9234fd69bb740df47c7b341ae085ddd4`, matching the prior [Week13 receipt](evidence/20261204_week13_source_audit/week13_source_audit.json). The file remains available from the saved project artifacts and was read locally; no claim of source unavailability follows from a Git search.

Include every row in All Model Sides whose archived Event ID is null: four distinct matchups,10 rows each,40 total. All40 have NO_SNAPSHOT_QUOTE, null current-board line/odds, no P(win), and production approval NO. Original archived-price columns are not the Nov25 board and are not substituted. Other65 roster games are outside this targeted identity review. Their original identity assignments are not re-audited.

| Saved matchup | Original sheet rows | Saved kickoff CT, Nov28 | Primary identity/timing evidence | Result |
|---|---|---|---|---|
|Boise State @ Colorado State |192–201 |5PM |[CSU game center21978](https://csurams.com/game-center/21978), linked from [2026 schedule](https://csurams.com/sports/football/schedule/2026) |Date/orientation corroborated;4PM host-local display |
|San Diego State @ Washington State |212–221 |5:30PM |[WSU Nov24 preview](https://wsucougars.com/news/2026/11/24/washington-state-set-to-host-san-diego-state-for-senior-day) and [SDSU Nov28 report](https://goaztecs.com/news/2026/11/28/aztecs-fall-at-washington-state-14-20-in-regular-season-finale) |Date/orientation corroborated;3:30PM host-local display |
|Texas State @ Utah State |302–311 |8:30PM |[TXST Nov26 preview](https://txst.com/news/2026/11/26/football-game-preview-txst-vs-utah-state.aspx) and [Nov29 report](https://txst.com/news/2026/11/29/football-game-recap-bobcats-fall-at-utah-state.aspx) |Explicit8:30PM CT /7:30PM MT agrees |
|Oregon State @ Fresno State |312–321 |9PM |[OSU Nov23 preview](https://osubeavers.com/news/2026/11/23/football-game-no-12-comes-saturday-as-osu-visits-fresno-state) and [game center22720](https://osubeavers.com/game-center/22720) |Explicit7PM PT agrees |

Host-local interpretations for the CSU/WSU displays use the venue's standard November timezone; source labels are less explicit than TXST/OSU previews, so no exact new UTC field is certified. The [conference TXST schedule](https://pac-12.com/schedule.aspx?schedule=9201) displays6:30PM without a clear timezone, conflicting as displayed with the explicit school preview. Preserve both observations; do not rewrite the saved kickoff or treat this as proof of a different event. The opened [USU opponent-history page](https://utahstateaggies.com/sports/football/opponent-history/texas-state/109) stops at October24 despite a newer search snippet. It is stale/incomplete for this review, not evidence that the November28 flex game did not exist.

OSU's preview explicitly describes a second same-season trip to Fresno; the CSU schedule also lists both November7 and November28 Boise visits. A season/team-pair-only key would conflate distinct games. Date and home/away identity must remain part of any future mapping.

## Method, provider candidates and comparison baseline
Compare original workbook date/away/home tuples with official school event pages and dated previews/reports. This is manual primary-source identity corroboration, not a fuzzy matcher or score evaluation. The baseline is the four archived null-ID states. Matchup existence can be confirmed while the archived provider-number crosswalk remains unresolved.

| Matchup | Candidate ESPN ID | Candidate discovery only | Provider verification |
|---|---|---|---|
|Boise State @ Colorado State |401860926 |[unofficial mirror](https://espntoday.pages.dev/college-football/game/_/gameId/401860926) |Blocked; canonical ID null |
|Oregon State @ Fresno State |401860927 |[stat-card page](https://collegefootballstatcards.com/games/401860927?type=2&year=2026) |Blocked; canonical ID null |
|Texas State @ Utah State |401860928 |[third-party game page](https://collegefootballdigest.com/games/401860928) |Blocked; canonical ID null |
|San Diego State @ Washington State |401860929 |[unofficial mirror](https://espntoday.pages.dev/college-football/matchup/_/gameId/401860929) |Blocked; canonical ID null |

The pages.dev domain is not ESPN authority despite its page title. Secondary numbers are investigation leads only. All four www.espn.com game URLs were attempted individually; all displayed a JavaScript/robot gate. Four site.api.espn.com summary endpoints and alternate regional provider pages were inaccessible. This is a specific reader limitation, not a declaration that ESPN data is unavailable everywhere. No browser was used to bypass a challenge. Generic live-coverage links do not supply an immutable crosswalk.

## Model family, release and cutoffs
This is source research; no model is executed. Shadow identity remains NCAAFB-KEYAWARE-COHERENT-SLOPE-MLE-SHADOW-v3-20261119. Frozen Continuous v1, W8+ Spread Champion v2 and shared ML/totals labels retain their prior support and authority. No distinct Challenger2 release is invented.

Exact Week13 quote_as_of_utc and feature_cutoff_utc remain null. Dated school previews corroborate scheduled event identity, not when a bookmaker quote or model feature was observed. The four games still lack current-board quotes and rebuilt feature rows; all40 records remain unsupported/unauthorized. Historical762 training/142 holdout feature chronology remains unresolved after prior saved-source recovery.

## Quantitative coverage and uncertainty

| Gate | Before | After |
|---|---:|---:|
|Target physical matchups with official identity corroboration in this supplement |0 |4 |
|Target verified numeric ESPN crosswalks |0 |0 |
|Target current-board quotes / new feature rows / new probabilities |0 /0 /0 |0 /0 /0 |
|Existing quoted/replayed Week13 games |50 |50 |
|Roster outside exact50-game quote board |19 |19 |
|New verified prospective games |0 |0 |

This is descriptive source-coverage evidence, not OOS performance, probability calibration or a model comparison. No confidence interval, Brier/log loss, monetary performance or predictive conclusion is appropriate. School pages observed now do not prove untouched pregame artifacts. The saved69-game roster/65-feature/50-quote populations remain unchanged. No raw workbook, prior ledger or original receipt is modified.

## Decision impact and next step
The physical-matchup portion of identity recovery is complete. Numeric crosswalk recovery remains blocked until a readable provider-owned record or retained original provider response attests the four candidate IDs. Retry that narrow provider task only when reader access or new original evidence changes; do not silently accept secondary IDs.

Continue the unblocked B8 task already contemplated in the Week13 audit: a research-only probability-contract projection for all69 roster matchups, copying the100 saved Shadow side vectors on50 quoted games and retaining the19 missing-quote games (including these4) as separate explicit unsupported states. Preserve original per-side roles, conditional-only totals, null quote/cutoff times, no-distinct-Challenger2 status and zero authorization. Do not remove selective gates or create broad probabilities by extrapolation.

B1–B5/B8 statuses remain unchanged; B2/B5/B8 Partial and B6/B7 Pending. No promotion, operational tiers/eligibility/sizing, wager, actual cash P&L or modeldata import is supported.

## Evidence and checks
[Machine-readable supplement](evidence/20261206_week13_identity/review.json) records source workbook hash, exact sheet rows, primary URLs, candidate IDs separately from null verified IDs, access failures, kickoff caveats and zero added quote/feature/probability counts. Local read-only checks confirm4 distinct matchups,40 rows, all null Event IDs/current-board lines/odds, zero numeric P(win), and zero approvals. The workbook checksum matches the original receipt. Documentation/evidence only; no scorer/code changes and no new model replay. GitHub documentation/regression/frozen-history checks are inspected after synchronization.
