# Original Excel cells for the two price-specific totals leads

PR #80 base 1b10987047a14733a5953b8f354909572f9d7378. The [two exact numerical matches](2026-12-22-nhl-price-track-contract-recovery.md) already appear in the [normalized workbook lineage audit](2026-12-22-nhl-ten-total-source-rows.md). This check inspects the original Excel container for a cell formula, hyperlink, comment or dated input that could establish provenance.

Open upload/NHL_DB_Gamble91.xlsx within NHL_ANALYSIS_AND_AUDIT_BUNDLE.zip. The workbook SHA-256 is 4a3373161a80740f350b020ad3bf970b63025d9fa4e7e05452a94da161696159. Read columns C, K, L, T and U on NHL_Results to verify the date, teams, total and prices.

| Game | Date | Original cells | Total | Stored Over / Under |
|---|---|---|---:|---|
| Chicago at Utah | 2024-10-08 | T2599, U2599 | 6 | -122 / +102 |
| NY Rangers at Pittsburgh | 2024-10-09 | T2601, U2601 | 6 | -115 / -105 |

In xl/worksheets/sheet1.xml, the two T cells contain numeric literals and the two U cells reference shared strings. None contains a formula. The results sheet contains no hyperlink elements. The workbook ZIP has no comment, revision, externalLink, connection or queryTable parts. Its custom XML root identifies PowerBIAddIn WorkbookState. Working and Spread Data include odds parsing formulas. Scanning their literal dates and text for October 8 or 9, 2024 (US slash and ISO forms) found no target-date input. Spread Data has a February 27, 2022 date. These checks establish the workbook edition and the prices it contains. Neither game has an independently verified workbook capture time or model issue time.

A targeted historical email check for each team pair with Bovada, total, forecast or odds in a window around the game returned zero accessible matches. The December 22 Drive filename check again found only the two previously examined timestamp folders. The last four December 21 native pairs remain preserved. Verification passed 34 NHL research tests and 10 registry audit tests. No additions to the verified forecast cohort. Reopen these two leads on receipt of an independently dated input or transmission. The original v0.1 registry remains outstanding.
