# Delivery evidence for four exact-price NHL workbook rows

At PR #80 base 32e068d, the [price-track audit](2026-12-29-nhl-all-price-track-reconciliation.md) identified four totals matching the selected board and passing both team-clock classifications, subject to season initialization. The original Excel file confirms all four totals and price pairs.

| NHL game | Excel row | Matchup | Total | Over / Under |
|---|---:|---|---:|---|
| 2024020005 | 2599 | Chicago at Utah | 6 | −122 / +102 |
| 2024020007 | 2601 | NY Rangers at Pittsburgh | 6 | −115 / −105 |
| 2024020019 | 2613 | St. Louis at San Jose | 6 | −110 / −110 |
| 2024020020 | 2614 | Tampa Bay at Carolina | 6.5 | EVEN / −120 |

The newly checked original cells are T2613/U2613 and T2614/U2614. Reproduce by extracting upload/NHL_DB_Gamble91.xlsx from NHL_ANALYSIS_AND_AUDIT_BUNDLE.zip and verifying SHA-256 4a3373161a80740f350b020ad3bf970b63025d9fa4e7e05452a94da161696159. Read C, K, L, T and U from xl/worksheets/sheet1.xml for each row, resolving shared strings using xl/sharedStrings.xml. All 20 cells are literal values, with no cell formulas. The container has zero xl/revisions parts. The C cells are game dates. The earlier [raw lineage audit](2026-12-22-nhl-ten-total-source-rows.md) found blank Date2 and Time for all four.

A bounded Gmail search from October 1 through October 12, 2024 checked spreadsheet/CSV/ZIP attachments with NHL, hockey or NHL_DB_Gamble, plus separate searches combining each newly checked matchup's team names with total, Bovada, odds or forecast. All three returned zero message IDs. A Drive filename search for Gamble/gamble/Hockey/hockey created before October 12 returned 13 items. The only NHL-titled result was the previously examined NHL_DB_Gamble_2021; its [accessible first-sheet revision checks](2026-12-22-nhl-complete-slate-history-coverage.md) yielded no 2024 game rows. These checks do not establish the contents of other accounts, sheets or differently named deliveries.

Zero of the four rows has a verified delivery time at or before its selected bookmaker capture. The workbook itself verifies recorded market terms. A separate dated artifact carrying the original model output is still needed for forecast issuance. No new eligible replay observation, model score or authority decision. V0.1 remains blocked.

Verification passed the original workbook hash and cell checks and all 34 scoped NHL research tests.
