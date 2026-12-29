# Price-specific recovery on the 56 partial-date line mismatches

Of 25 home puck-line and 31 Over contracts whose structural forecast line differed from the archived bookmaker line, 54 lacked a price-specific forecast in the pinned package. The remaining two had workbook forecasts.

| NHL game | Market | Archived bookmaker terms | Workbook terms | Result |
|---|---|---|---|---|
| 2022020071 | Home puck line, home/away prices | +1.5, −245/+205 | −1.5, +215/−260, row 2094 | Different contract |
| 2024020037 | Total, Over/Under prices | 6, −120/+100 | 6, −120/+100, row 2618 | Same line and both prices |

For Anaheim at San Jose (2024020037), the all-editions archive has one total on the board. Its capture was October 9, 2024 at 18:11:16 UTC, market ID 359668039. The workbook snapshot field is capture_time_unknown. The previous-game clock also records that San Jose’s preceding game (2024020019) had yet to start when the board was captured. Matching both prices cannot establish forecast issuance at this quote, and that team's subsequent history was unavailable at capture. No additional replay-eligible contract resulted.

Base fd302b3. Run the [replay](../reproduction/nhl-2026-12-04/partial_date_price_tracks.py) with the path to NHL_SEGMENT_CHAMPION_CHALLENGER_PACKAGE.zip as its sole argument. It checks the package and prediction member hashes, joins by game and track, verifies date and both teams, and compares the selected side's line and both American prices. The bookmaker edition is pinned by capture time, response SHA-256, market ID and game ID. EVEN is normalized to +100. The [56-row ledger](../reproduction/nhl-2026-12-04/partial_date_price_tracks.csv) preserves absent forecasts and mismatches. Two executions produced identical rows and all 34 scoped NHL research tests passed. No outcome was used. The frozen v0.1 replay and subsequent segment discovery remain blocked.
