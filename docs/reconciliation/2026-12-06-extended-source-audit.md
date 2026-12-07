# NBA Plan A source checkpoint — December 6 (UTC evidence through Dec. 7)

This checkpoint records source discovery and a partial results refresh for the existing 33-milestone NBA Plan A. It does not add a milestone, change a forecast, or alter the frozen model releases.

## Historical results poll

The existing ESPN results collector was run against the ignored staging database, not the live results or account databases. At 2026-12-07 01:00:20 UTC (Dec. 6, 7:00 p.m. Central), ESPN returned seven events: two completed finals, both already present in the staging history; zero new finals recorded; zero conflicts.

| Event | Latest observed status | ESPN final if complete |
|---|---|---:|
| Phoenix Suns at Houston Rockets | Final | PHX 110, HOU 121 |
| Milwaukee Bucks at Utah Jazz | Final | MIL 109, UTA 136 |
| Orlando Magic at Cleveland Cavaliers | In progress | Not recorded |
| Washington Wizards at New York Knicks | In progress | Not recorded |
| LA Clippers at Minnesota Timberwolves | In progress | Not recorded |
| Los Angeles Lakers at Oklahoma City Thunder | In progress | Not recorded |
| Sacramento Kings at Denver Nuggets | Scheduled | Not recorded |

Capture URL: https://site.api.espn.com/apis/site/v2/sports/basketball/nba/scoreboard?dates=20261206

Capture ID: 35708707da31606ea815255f4dd41008ce196eb592f75a1b2d18fc038df2f694  
Retrieved UTC: 2026-12-07T01:00:20.820172+00:00  
Response size: 124,852 bytes  
Body SHA-256: 1200abc9fd6c537e66eb49cb1f188c0ef3ddc00f9e14c5d3a55c422a4b050406  
Collector: gambling.results.espn/1

The Dec. 6 slate was not complete at this capture. No derived history or modeldata version was published, and no board was scored from partial results.

## Forecast provider search

The Gambling Project's read-only settings export, GAMBLING_PROJECT_SETTINGS_EXPORT_20261128.zip, was scanned along with the dedicated NBA-Plan-A-Dec01 folder and available text artifacts. The export SHA-256 is 9ced52e82c115d172e2542118c77a08167e84ac3a9850249cd9f7621f55b5138. Its SETTINGS_SUMMARY.json SHA-256 is 9e509e0c2951c1b7bfa2e249ef855202885450d83be4113d2980b85689bcc962 and names the NBA external baseline as Dunks & Threes EPM. The attached setting text specifies unavailable status when a forecast or required market probability is missing and says projected scores alone do not establish betting EV. No Hoops provider name or Hoops forecast file appears in the searched project settings or NBA plan folder.

A direct public capture of the Dunks & Threes Dec. 7 games page returned HTTP 200 at 2026-12-07T01:06:58.870387Z, 102,617 bytes, SHA-256 ee68bf60fd262736008c1aeb2bb5d1127c0292ddbd423cf6d21b98e114ff661b. The page includes a LOGIN link; the upcoming rows show locked probability/projected-score fields with no public values. No environment variable name for a D&T/Hoops credential is present, and no credential value was read. The public page therefore supplied no usable pregame forecast capture.

The Hoop Ledger is a separate public source candidate, not an identified alias for Hoops:

- Its Forecasts page says forecasts are posted during the day, may update during the final hour, and the last saved forecast before tip is graded: https://thehoopledger.com/forecasts/
- Its About page distinguishes timestamped live forecasts from retrospective walk-forward forecasts, and describes its output as projected scores and home-team win probability: https://thehoopledger.com/about/
- The Dec. 5 Memphis–Portland page records a 57% Memphis win probability and projected score, with a forecast-made time of 9:47 p.m. ET before its 10:00 p.m. ET tip: https://thehoopledger.com/games/0022601204/
- The Dec. 6 Milwaukee–Utah page says no forecast is stored: https://thehoopledger.com/games/0022601206/

Raw HTTP 200 captures are retained under ignored outputs/nba-source-audit-20261207/hoop-ledger/. The forecast archive capture was retrieved at 2026-12-07T01:06:20.623773Z (1,154,763 bytes, SHA-256 cce8e722bc9b168cc93178e24cb6b97347f024f1c7f04659b41766c7f9e0345e). The Dec. 5 detail capture was retrieved at 01:06:21.200136Z (82,362 bytes, SHA-256 a04ebb70d36a1eb7918c2fc5d0907ed357e44f15e1c58e15daeab0c839c7e3d8). The Dec. 6 detail capture was retrieved at 01:06:21.365850Z (74,488 bytes, SHA-256 dad3612c37c17f7c2f0ed3be5479d35ab2c2b04cae89293539c656a17b6db168).

This candidate can supply a timestamped moneyline probability when a live forecast exists. It does not publish spread or total outcome probabilities, has no Dec. 6 forecast for Milwaukee–Utah, and is not identified by the project settings as Dunks & Threes or Hoops. No provider label, baseline EV, or model probability was substituted or imported. Using it as a separately named comparator still requires a source designation; it cannot close the Dec. 6 outside-forecast gate.

## Account and P&L source search

The dedicated local NBA-Plan-A-Dec01 folder contains Dec. 1 replay artifacts and the already documented account replay through the Dec. 1 cutoff. The separate `data/accounts/accounts.sqlite` passes SQLite integrity check and records the latest complete export as `bovada_transactions_2026-11-24_to_2026-12-01`: 17 pages, 485 raw/unique transactions, finished `2026-12-02T02:06:23.333845Z`. It does not include later account activity. The strict requirement to record the wager's original tier remains in place. No cash was inferred from scores or hypothetical outcomes.

At `2026-12-07T01:21:03Z`, the existing `bovada_transactions.py` exporter was attempted using its saved browser profile for the full available date window. The request returned HTTP 401 (`session expired or not logged in`) before any page was received: 0 pages, 0 transactions. The run wrote only its ignored failure log; the account SQLite was not opened for writes. A renewed authenticated session or a newer complete export is still required for post-Dec. 1 reconciliation.

## December 7 results recheck

The existing ESPN collector was polled again at `2026-12-07T01:23:33.240616Z` in the isolated results staging database. It observed two finals, both already recorded (PHX 110–HOU 121; MIL 109–UTA 136), and five games still in progress or scheduled; zero new finals and zero conflicts. Capture ID: `ef1c7943343958ec7ff9cc8b79b602f7793c82a356c2a9825e57fcf16744fb4b`; response SHA-256: `b87a224889374b030c377683af2a8991ed60b69508f176c9934a4aed069160fe`.

Basketball-Reference was fetched again at `2026-12-07T01:24:03.586389Z`. The December page was 440,743 bytes with SHA-256 `1e69ef62e24d2785f8b54a939a538cfb1e19b74bcf4ef31981162aafb5b61a50`, unchanged from the prior capture. It still has null scores for all seven Dec. 6 games, including the two ESPN finals; BRef has not caught up and provides no independent confirmation yet. The Dec. 6 slate remains incomplete, so no history or modeldata append and no scoring were performed.

## Verification and status

The full repository suite passed before these documentation-only edits: uv --cache-dir outputs/uv-cache run --no-sync --locked python -m unittest discover -s tests -v — 305 tests passed, 4 expected skips. No scoring code or fixtures changed in this checkpoint. Plan A remains 24 of 33 milestones; the incomplete slate, unavailable authorized D&T forecasts, unnamed Hoops provider, and account coverage after Dec. 1 remain open. No model P/EV/tier, frozen authorization, original evidence, or actual P&L changed.
\n
