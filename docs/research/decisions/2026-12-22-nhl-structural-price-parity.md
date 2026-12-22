# Historical structural price tracks versus the recovered Bovada editions

December 22, 05:55 UTC; PR base d42fb60bff8b26e584be9ad4964adc026cf5c4fe. Starting from the [hashed structural release](2026-12-22-nhl-structural-registry-overlap.md), reconcile every overlapping price track with all observed Bovada editions by physical game ID and market. The [comparison fixture](../results/2026-12-22-nhl-structural-price-parity.csv) retains workbook values and snapshot status separately from the archive's capture time, response hash, market and price IDs. It has 34 edition comparisons for 28 distinct game/market pairs across 24 games.

| Market | Game/market pairs | Same line in any edition | Same line and both prices in one edition |
|---|---:|---:|---:|
| Moneyline | 2 | 2 | 0 |
| Puck line | 2 | 1 | 0 |
| Total | 24 | 21 | 10 |

Moneyline has no handicap; require identical away/home assignment. Check both signed puck lines and align Over/Under at the same total. Normalize EVEN to +100 for numeric equality. An exact match requires both prices in a single capture. Ten totals satisfy this value check; 14 pairs have matching contracts but different prices, and four pairs lack a matching line. Every structural snapshot is marked capture_time_unknown. The ten matches cannot date the workbook or the forecast. Keep these matches out of executable-price validation and chronological holdout inference. No outcome, probability, performance comparison, significance test, or tier was needed for this identity check. Frozen historical v0.1 replay remains gated.

To reproduce, verify the ZIP and prediction CSV against the preceding receipt. Select ML_price, PL_price and OU_price; join all matching rows from historical_market_reference_all_editions.csv. Compare ml_away/ml_home, pl_price_away/pl_price_home, or over_price/under_price respectively. Match pl_away to away handicap and total_line to total. Aggregate logical any by game and market after testing each edition. All 34 NHL research tests passed with python -m unittest discover -s scripts/research -p "test_nhl*.py" -q. Next inspect workbook source-row references behind the ten exact totals matches for independently preserved timestamps.
