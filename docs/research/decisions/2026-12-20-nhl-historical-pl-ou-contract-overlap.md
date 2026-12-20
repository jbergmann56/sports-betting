# Historical puck-line and totals contract coverage

December 20, 2026. PR #80 base 13ca01a. Extend the ML overlap audit to the private Gambling/outputs/NHL_RESEARCH_20261204 archives. Use the 203-game selected-side ledger pinned at ba5470f. Each game has both sides of all three markets. Match by official game ID and verify date and ordered team abbreviations. Both archived files contain one row per game across 1,398 unique games. Each overlaps all 92 captured games in 2024–25 and zero of the other 111 games. Each file lacks a row-level forecast creation timestamp.

| Archive | Matched contract evidence |
|---|---|
| NHL_PL_2025_FROZEN_SCORES_V1.csv (SHA-256 4c26563dbaa1c8a802913c16c18e523218ef3c0045766c024d216d627da36748) | The modeled event is home −1.5. The captured home line is −1.5 in 54 games and +1.5 in 38. The latter requires a different margin threshold. The archive supplies no paired bookmaker prices or capture identity. |
| NHL_TOTAL_2025_FROZEN_SCORES_V2.csv (SHA-256 d6415cf64170b743df418ffffe9d313b58ca129043481eab8ca7889c196e8fe3) | The champion models over 6.5. The captured total is 6.5 in 28 games. Separately, 22 archived rows have both prices, 19 archived quoted lines equal the captured line, and ten match on the line and both prices. These are separate comparisons with the same 92-game denominator. |

To reproduce, index each forecast CSV by game_id after asserting uniqueness. Read wayback_v4_selected_sides.csv, select Puck Line/H or Total/O, and require equality of (date,away,home) to (league_date,away_abbr,home_abbr) on each matching ID. For totals, identify the corresponding Total/U row by game_id. Compare quoted_line with the captured handicap and over_odds and under_odds with the respective American prices after converting EVEN to +100. Count missing archive fields as unequal.

These data permit retrospective contract identification. They do not tie a forecast to a specific pregame Bovada capture. No outcomes, calibration, holdout performance, segment selection or sizing were evaluated. Research release identities are PL V1 and Total V2; neither substitutes for the missing frozen v0.1 registry. Verification: python -m unittest discover -s scripts/research -p "test_nhl*.py" -q passed 30 tests.
