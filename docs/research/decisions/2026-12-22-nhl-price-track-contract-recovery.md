# Price-specific forecast recovery on 25 complete dates

PR #80 base bba1fb966d191864db4a2eeb1c4d46bf07efa623. The [structural contract audit](2026-12-22-nhl-structural-contract-coverage.md) identified 135 different-line contracts. Match them to the archived price-specific tracks by game ID and market, requiring agreement on date and both teams. All 49 puck lines and 81 of 86 totals had no price-specific prediction. Five totals had predictions. One still had a different line, two matched only the line, and two matched the line and both prices. The last two are leads for provenance recovery. Their source says Workbook and their capture field says capture_time_unknown.

| Official game ID | Workbook source row | Forecast total and Over / Under | Archived total and Over / Under | Book market ID |
|---|---:|---|---|---|
| 2024020003 | 2597 | 5.5, -115 / -105 | 5.5, -117 / -103 | 352808614 |
| 2024020004 | 2598 | 5.5, -125 / +105 | 5.5, -117 / -103 | 354916955 |
| 2024020005 | 2599 | 6, -122 / +102 | 6, -122 / +102 | 347628697 |
| 2024020007 | 2601 | 6, -115 / -105 | 6, -115 / -105 | 352253003 |
| 2024020008 | 2604 | 6.5, -105 / -115 | 6, -120 / EVEN | 352253699 |

For reproduction, verify the segment ZIP and prediction CSV against the archive identity pins. Join all 405 structural contract rows to the complete-slate ledger by market ID. Use the corresponding ML_price, PL_price or OU_price track and require one prediction at most per game and track. The package maps home_price and away_price to Over and Under for OU. Compare line and both American prices numerically, mapping EVEN to +100. For the 270 already-matched outcome contracts there are just three additional price-track rows, all totals. Two match only the line and one has a different line. No outcome or holdout score enters this comparison.

No additional market has verified forecast issuance at quote time. The two exact price pairs can be traced to workbook rows 2599 and 2601 without assigning either one a bookmaker or timestamp by inference. Next seek the source export or dated message that populated those rows. Original frozen v0.1 registry recovery remains open. December 22 filename check found only the two previously reviewed timestamp folders. Both scoped unittest runs passed (34 NHL research and 10 registry audit tests).
