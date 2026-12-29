# Historical NHL training comparison at matched Bovada prices

December 29, 2026 from 2:00:27 p.m. Central. [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) base f73230d82e9ba7991902e3908bffa240b84a34b6. Main a49a4a255f3df1a775e8b55cc466081980d8decd.

**Keep Day-0 unchanged.** The apparent benefit of removing playoff games from totals training weakened when we required matching pregame prices. On 25 Over 6.5 games in 2024–25, removing playoff games lowered Brier error by 0.000115. The resulting score still trailed the market by 0.006540. The direction of the training effect changed when a single group was omitted. In 2023–24 removing playoff games increased error by 0.000078. The regular-only version improved on the original in just one of six comparisons, the 2024–25 totals.

## Matched evidence

NHL-RESEARCH-REGULAR-MARKET-20261229-V1 follows the [fixed design](2026-12-29-nhl-postseason-market-protocol.md), SHA-256 4f22cd4bc12e2f96fc3dde7d138e8904a788d913e68dee3ed625787cbcf0555f. Revisited [the original Gambling chats](2026-12-29-nhl-original-training-sources.md) and reproduced all [previous annual fits and metrics](2026-12-29-nhl-postseason-training-results.md) before comparison. Both versions use the same features computed before each game date, with estimation and calibration ending in the prior season. The diagnostic excludes playoffs from the training and calibration samples. Original 2023–24 and 2024–25 fits used 4,953 and 6,353 games respectively. The alternative used 4,574 and 5,886. No training changes here. Original package SHA-256 cf369649bcd18e23375f5903d1bcb89d38db06e0208b00d4a5539d344913ab96. Maximum absolute error in the original 39-field replay across 6,551 games was below 5.01e−10.

Reverified 1,308 open, pregame main-market sides against retained Bovada bodies. The [source ledger](../reproduction/nhl-2026-12-04/selected_market_provenance.csv) records each original URL, archival capture, later retrieval, response digest, event, market, outcome and price IDs. Matched ordered teams, official schedules and scores from both clubs, prior team and league results, and [the timing cohort](2026-12-29-nhl-count-recency-market-results.md). Used the earlier of applicable game and complete-date deadlines. The actual bookmaker start must also follow capture. The archive demonstrates historical availability of these prices. Neither version has verified pre-quote delivery. The original validation and test years have both been inspected.

- Of 218 selected games, 21 were from the 2022–23 schema-selection season. Of 197 remaining games, 22 lacked timely league history, seven lacked timely team history and five failed both. Of 163 that passed, 12 were playoff games. Regular-season coverage was 66 games in 2023–24 and 85 in 2024–25.
- Each regular game supplied one home ML. Of 151 puck lines, 60 were home +1.5 and excluded. Of 151 totals, 95 were at other lines and excluded. The 298 retained market observations cover 151 games across 22 dates and 22 distinct responses. No substitutes, alternate snapshots, inferred quotes, wager results or cash returns.
- [All 654 inclusion decisions](../reproduction/nhl-2026-12-04/postseason_market_coverage.csv) · [298 aligned records](../reproduction/nhl-2026-12-04/postseason_market_matched.csv) · [All metrics and date ranges](../reproduction/nhl-2026-12-04/postseason_market_metrics.csv).

## Forecast error by season

Proportional no-vig probabilities divide each implied probability by the sum for both sides. Lower Brier and natural log loss are better. The final column shows the range of regular-only minus market Brier after omitting one linked group at a time.

| Season | Event | Games | Groups | No-vig Brier | All games | Regular only | Omission range |
|---|---|---:|---:|---:|---:|---:|---:|
| 2023–24 | Home win | 66 | 7 | .225111 | .237033 | .237183 | +.00803 to +.01704 |
| 2023–24 | Home −1.5 | 39 | 6 | .256748 | .259565 | .260643 | +.00024 to +.01110 |
| 2023–24 | Over 6.5 | 31 | 7 | .251500 | .249293 | .249372 | −.00415 to −.00063 |
| 2024–25 | Home win | 85 | 7 | .236323 | .234525 | .234638 | −.00500 to +.00047 |
| 2024–25 | Home −1.5 | 52 | 6 | .251718 | .257421 | .257508 | −.00306 to +.00952 |
| 2024–25 | Over 6.5 | 25 | 6 | .248388 | .255044 | .254928 | +.00276 to +.01303 |

Both models beat the market on 2023–24 totals and 2024–25 moneylines only. The moneyline advantage disappears under at least one omission. Puck lines favored the market in both years. Natural log loss ranked the three versions in the same order as Brier in all six rows.

**Calibration.** In the [fixed market bands](../reproduction/nhl-2026-12-04/postseason_market_bands.csv), all 56 totals fell in the 45% to below 55% band. The two outer bands are empty. In 2023–24, 13 of 31 went Over (41.94%), compared with market 49.93%, original 50.47% and regular-only 50.14%. In 2024–25, 10 of 25 went Over (40.00%), compared with 48.79%, 47.74% and 47.52%. The revised model averaged 7.52 percentage points high in that subset against 4.05 points high in the full regular season. Only two puck-line games in each season reached the 55% band. Avoid generalizing from either tail.

**Uncertainty.** Join all markets for each game. Link shared response hashes or Monday weeks transitively within season. Only six or seven groups supported each comparison, below the fixed minimum of 12. All [18 paired comparisons](../reproduction/nhl-2026-12-04/postseason_market_tests.csv) therefore omit bootstrap intervals and p-values. Missing tests retain their place in the Holm family. The omission ranges are descriptive. For 2024–25 totals, regular-only minus original spanned −.000644 to +.000641. Calendar dependence, narrow line coverage and earlier inspection limit any inference. No model promotion, EV, sizing, tiers or production changes.

## Recovery and verification

The [historical market audit](2026-12-29-nhl-market-coverage.md) reproduced all five ledgers. SQLite SHA-256 2e2ba9cda3f8f965daf844a11dc63c300ed4c26b6ee49d7da9b64920c457ac20. Across 2,043 registered objects and 3,901 payloads, the registry reference still points to the older driver. No new v0.1 evidence surfaced in two local delta files since 19:52:43 UTC or a targeted Drive title check. Zero of 12,594 game and market records established both historical issuance and an eligible price. The [October 7 rules](2026-12-22-nhl-original-chat-rule-evidence.md) still lack complete definitions, precedence and missing-input handling. Keep v0.1 and dependent discovery blocked. [Pregame enrollment](2026-12-29-nhl-prospective-watch.md) remains sealed. Next [audit unclassified archive entries](2026-12-29-nhl-archive-residual-protocol.md).

From the reproduction directory run the [comparison](../reproduction/nhl-2026-12-04/postseason_market.py) and [independent check](../reproduction/nhl-2026-12-04/postseason_market_check.py) with the private archives in Downloads and Gambling/outputs.

```powershell
python market_coverage_registry.py C:/Github/Sports-Betting/data/gambling.sqlite
python market_coverage.py
python -m unittest test_postseason_market test_postseason_training test_count_recency_market test_market_coverage -q
python postseason_market.py --save
python postseason_market_check.py
```

All 25 focused checks passed. Independent verification reproduced eight archived edition ledgers and all 298 fair probabilities and 18 omission ranges. A dry run and two saved runs matched all five SHA-256 values. From root, unittest discovery in tests passed four *pre2023* and eleven test_nhl_run_pins checks.

| Ledger | SHA-256 with LF endings |
|---|---|
| Coverage | b8a4bd81ab0c808e133484942aabdb1db0c7cd20265fdd08c4ed05398abe91fd |
| Matched | 38591af16bcaf9dabfb9856b9b87814957649968d14f576541ceab9287eb8b38 |
| Metrics | 27146f0471bd7e01199079708e0faa28e601a05defb33ea2d09ed67efe11df9e |
| Bands | 170cb2e35f4af926c932d24c980fce4ce7637ac961dfe9c54c9a593946787a10 |
| Comparisons | da417c5fd46f96d9534d62b81980daa8db1bdcd3f3e104b94477de80e6ac61a2 |

From repository root, `python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py"` passed 683 tests and `python -m unittest discover -s scripts/research -p "test_nhl*.py"` passed 34. Staged scope, local links, pregame ledger and `git diff --cached --check` passed. Registry audit command `python -m unittest discover -s tests -p "test_nhl*registry*audit.py" -q` passed ten tests. Verification completed at 2:08 p.m. Central.
