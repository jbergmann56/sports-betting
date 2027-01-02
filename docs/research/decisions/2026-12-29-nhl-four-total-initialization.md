# Early-season inputs for the four exact-price totals candidates

All 16 archived team scoring and conceding rates across workbook rows 2599, 2601, 2613 and 2614 reproduce from the prior regular season. Each team’s rates use 82 completed games. The model maps Utah to Arizona for prior-season goal rates. Arizona scored 256 goals and allowed 274, reproducing Utah’s archived inputs of 3.12195122 and 3.341463415 per game.

Each of the eight model strength fields equals its recorded prior-season SRS field. The four rows identify 2024 as the ending season for the base fit, base calibration and prediction fit. The target games belong to the season ending in 2025. This check independently recomputes the goal rates and verifies SRS field selection. It does not re-estimate the underlying SRS values or establish when the resulting probabilities were issued.

Base 312bf33. Run the [audit](../reproduction/nhl-2026-12-04/four_total_initialization.py) with NHL_SEGMENT_CHAMPION_CHALLENGER_PACKAGE.zip. The program verifies the package and prediction member hashes, then reads the original modern_nhl_schedule.json. It groups completed season-2024 regular-season games by team and checks the resulting rates against each archived OU_price forecast within 1e-8. The [eight team records](../reproduction/nhl-2026-12-04/four_total_initialization.csv) include integer goal counts and the archived rates. No target-game outcomes enter the calculation. All 34 scoped NHL research tests passed.

The [four delivery leads](2026-12-29-nhl-four-workbook-delivery-leads.md) still lack independently dated forecast issuance evidence. Zero rows are newly eligible for historical replay. The original v0.1 definitions and dispatch order remain outstanding.
