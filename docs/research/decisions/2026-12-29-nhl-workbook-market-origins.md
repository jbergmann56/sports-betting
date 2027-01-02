# Workbook origins of NHL training and evaluation prices

December 28, 2026, 11:08–11:13 p.m. Central. PR #80 base a71566b624fa54710b5b81d90f1e885557903673. Main a49a4a255f3df1a775e8b55cc466081980d8decd.

**Eleven of the twelve 2024–25 price-specific puck lines came from moneyline formulas.** Ten have separately entered prices. Chicago at Calgary on October 15, 2024 also copied both prices from the moneyline. Keep all twelve in the historical numerical replay. Require independent evidence of the quoted handicap and prices before using those rows for market calibration, returns or tier validation.

## Source evidence

The [Gambling source history](2026-12-29-nhl-original-training-sources.md) identifies the cleanup and modeling conversations. This audit traces every workbook-sourced market selected by the original segment master to the NHL_Results worksheet. For ML and PL use the archived eligibility flag. For OU require both side flags. Exclude markets supplied by other archives. Across 2020–21 through 2024–25, the 5,799 market entries reconcile to 2,133 worksheet rows and 2,125 physical games. Eight games drew different markets from different rows. A game identifier alone cannot establish a simultaneous board.

| Market | Selected entries | All market fields literal | Numeric constant formula | Formula using another market |
|---|---:|---:|---:|---:|
| Moneyline | 2,100 | 2,099 | 1 | 0 |
| Puck line | 1,992 | 1,980 | 1 | 11 |
| Totals | 1,707 | 1,707 | 0 | 0 |

Rows 2619–2629 share a formula in column Q. If the away moneyline in R is at least −110, the formula assigns away +1.5. Otherwise it assigns −1.5. All eleven saved values match that rule. The workbook therefore supplies no independent observation of the handicap on those rows. On row 2628 (game 2024020055), O references S and P references R. The saved away and home puck-line prices of −163 and +137 are the home and away moneyline prices in reverse order. Row 2655 (Philadelphia at Washington, game 2024020108) is the sole 2024–25 puck-line entry with a literal handicap and two literal prices. The unrelated formulas O214 and S257 are numeric constants, with no dependency on other cells.

The [all-edition historical ledger](../reproduction/nhl-2026-12-04/historical_market_reference_all_editions.csv) contains none of the twelve NHL IDs. This finding adds zero eligible comparisons and leaves the 218 recovered boards intact. It narrows what the [9,046-forecast replay](2026-12-29-nhl-ml-pl-editions-replay.md) establishes. Numerical parity includes formulas as saved. It cannot establish bookmaker delivery.

## Dating and matching

Date2 (AL) and Time (AM) were empty across all 2,133 selected source rows. The workbook has no revision parts. All selected rows carry capture_time_unknown. The normalized map identifies seven games with date or orientation corrections across 17 market entries. The [exception ledger](../reproduction/nhl-2026-12-04/workbook_market_origins.csv) records these and 13 formula-bearing entries. It preserves the source and league dates, applicable market, row and original identity status. The two previously identified ML/PL board overlaps, rows 2082 and 2094, contain literal market terms and blank time fields. Their prices differ from the available board. [Earlier overlap findings](nhl-plan-a-research-package-v2.md)

Bounded Gmail searches for NHL, hockey or Gamble91 spreadsheet and archive attachments in October 1–22, 2022 and October 7–23, 2024 returned zero IDs. A separate October 18–22, 2022 search combined Winnipeg or Tampa Bay with Vegas or Florida and lines, forecast, Bovada, odds or puck line. It returned zero IDs. Drive titles containing NHL or Hockey created before October 24, 2024 yielded only NHL_DB_Gamble_2021. Its [previous revision review](2026-12-22-nhl-complete-slate-history-coverage.md) supplies no timely forecast receipt. These searches cover the accessible accounts and stated terms only.

## Reproduction and decision

Run python workbook_market_origins.py NHL_SEGMENT_CHAMPION_CHALLENGER_PACKAGE.zip NHL_ANALYSIS_AND_AUDIT_BUNDLE.zip from the reproduction directory with paths to the recovered archives. The [audit](../reproduction/nhl-2026-12-04/workbook_market_origins.py) verifies the [segment package pin](../results/2026-12-22-nhl-segment-archive-identity.json), NHL_DB_Gamble91.xlsx SHA-256 4a3373161a80740f350b020ad3bf970b63025d9fa4e7e05452a94da161696159 and NHL_SOURCE_RECORDS_NORMALIZED.csv SHA-256 544ae12fca6485420b9a05064eb3a1ea0ffd9a7c48e99f611845fe4a99aecbd6. It reads original XML, resolves shared strings, checks formula dependencies and cached values, follows the archived event map and reverses prices and handicap sign for reversed teams. It compares every selected price and line numerically against the original master.

The initial exploratory scan assumed a puck-line cell existed on every ML row. Sparse rows required checking only the selected market's cells. Two complete runs matched the LF-normalized 30-row ledger, SHA-256 4951eae27e86ffb9b27c46b551d9dfb41cdfec731391c9a4aaeaaefa89e59ceb. Python unittest discovery passed 15 reproduction tests (test_*.py) and 34 tests under scripts/research (test_nhl*.py). [Regression checks](../reproduction/nhl-2026-12-04/test_workbook_market_origins.py)

This deterministic source audit uses no outcome comparison or prospective result. Clustering, confidence intervals, multiplicity and performance tiers are inapplicable. Frozen models and authority stand. The original v0.1 definitions, dispatch order and dated pre-quote forecasts remain missing. Next seek independent pregame evidence for the affected October 14, 15 and 23 slates, retaining separate timestamps and source IDs for any recovered boards.
