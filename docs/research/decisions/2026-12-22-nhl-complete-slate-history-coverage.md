# History availability on complete historical NHL slates

Base f1d11a812f043c48f111b47d98bc04477ade6a9b. Of the [30 dates with complete moneyline, puck-line and totals prices](2026-12-22-nhl-30-complete-market-slates.md), 25 dates comprising 135 games clear the team-history timing check for every game. These dates contain 405 two-sided markets. This gives an upper bound on complete-date coverage for retrospective comparisons using the archived structural history. Actual forecast issuance remains unverified.

| Season | Price-complete dates | Dates passing for every game | Games on passing dates | Games failing on other dates |
|---|---:|---:|---:|---:|
| 2022–23 | 2 | 2 | 4 | 0 |
| 2023–24 | 12 | 10 | 58 | 2 |
| 2024–25 | 16 | 13 | 73 | 9 |

Join historical_complete_slate_market_pairs_v2.csv to all_editions_previous_game_clock.csv on official game ID, capture UTC and response SHA-256. Require exactly one away and one home clock per edition. Group by league date and count a date only if every team clock is AFTER_END_MINUTE or NO_PRIOR_IN_SEASON. The latter still requires validated season initialization. Count physical games once across all three markets. In the five failing slates the affected game counts were 1/11 on January 18, 2024, 1/4 on March 11, 3/9 on October 10, 3/4 on October 11 and 3/5 on December 15. Dropping those individual games would change the slate membership.

## Forecast delivery follow-up

The three outstanding first-sheet revision scans from the [delivery audit](2026-12-22-nhl-historical-delivery-overlap.md) succeeded on retry. Revision 27276 had 2,487 dated rows through November 26, 2022. Revisions 27451 and 27485 each had 2,515 dated rows through November 27. With all 17 listed revisions checked, none supplies a timely first-sheet row for the 206 eligible historical games. The December 22 Drive filename search again returned only the two previously examined timestamp folders. No new paired forecast was verified.

Both scoped unittest runs passed (34 NHL research tests and 10 registry audit tests). The archived four pregame pairs remain verified and their official finals have been recorded. Preserve the January fixed-window totals comparison. The outstanding evidence for frozen replay is the complete dated v0.1 rule release and contract-matched forecasts. Further original-source recovery can proceed independently of the daily application.
