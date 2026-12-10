# S07 — SP+ source recovery (2026-12-04)

Betsheet release paused; no model changes or new scoring output.

## Local inventory

Scanned 19 top-level ZIPs, descending to depth 4 into nested ZIP members below 350 MB; deduplicated nested bytes by SHA-256 (70 unique, 21 repeated, one unreadable nested ZIP). Identified 11 distinct CSV byte streams with SP+/SPPLUS names. Main SPPLUS_FORECASTS.csv (SHA prefix 20ecef9a7389) contains 812 forecasts, weeks 0–12; latest kickoff 2026-11-22T03:30:00+00:00. Other explicitly dated/week-indexed SP+ CSVs do not extend into Weeks 13–14. This bounded filename scan does not rule out unlabeled data or other archives.

## Public source recovery

Bill Connelly's ESPN syndicated preview, dated Dec 4 2026 11:28 AM on ABC7, https://abc7.com/post/connelly-breaking-down-10-conference-championship-games/20117175/ , supplies published game margins for all nine updated-board matchups. All nine listed kickoffs match the archived board after ET-to-CT conversion. Source publication date/time is displayed but original capture not established. Home designation here means board second team, not physical venue for neutral games.

Board matchup | Published SP+ margin toward board second team
---|---
Louisiana Tech / Georgia Southern | 6.5
San Diego State / Boise State | 21.6
Texas Tech / Utah | 2.3
North Dakota State / New Mexico | 6.3
Toledo / Buffalo | -11.9
Wake Forest / Miami | 0.7
Texas / Georgia | 10.4
North Texas / UTSA | 4.4
UCLA / Indiana | 4.9

Secondary source https://cleatz.com/cfb-sp-plus-rankings/ labels Week 14 and source check Dec 4 9:16 PM ET. Five Saturday matchups have published rounded win probabilities, margin matches 5/5 against Connelly preview. https://www.saturdaydownsouth.com/news/college-football/espns-sp-projects-the-final-score-of-the-big-12-championship-game/ reproduces Connelly's Nov 29 post with seven matching rounded score projections; rounded scores are not exact decimal totals. Direct public sheet located at https://docs.google.com/spreadsheets/d/1vwoVl-Dxy0es87Z9I1RTvFzr72Lb1fAkREfbLxbK-eg/edit ; web extraction exposes summary through Week 13, not underlying forecast tabs/workbook bytes. Week 13 game-level forecasts remain unrecovered. No use of third-party sportsbook prices.

## Import authority gap

Inspected frozen tools/spplus.py and forecast CSV schema. Attacher requires per-game home probability even for point-edge comparisons, matching original source .xlsx SHA-256, declared pregame observation, exact matchup and kickoff, and quote_observed_utc at/after forecast observation and before kickoff. Updated board source states capture time unverified and lacks quote_observed_utc. Recovery of published margins is not verified temporal pairing. No fabricated workbook hashes, timestamps, probabilities or calibrated EV. Current internal numerical coverage remains unchanged; baseline EV integration remains incomplete.

Next: recover original forecast-tab export with source receipts, quote capture evidence, and verify historical Week 13 data; then perform exact frozen import. Cash attribution and original sizing executable remain separate unresolved tasks.
