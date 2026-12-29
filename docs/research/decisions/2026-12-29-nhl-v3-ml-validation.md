# V3 moneyline forecast replay and historical validation

December 28, 2026, 11:22–11:30 p.m. Central. PR #80 base 8e07307059783113374f041cad390a6053a3d2d5. Main a49a4a255f3df1a775e8b55cc466081980d8decd.

**Keep current probability authority unchanged.** No archived V3 challenger significantly improved on its no-vig MarketAnchor in the original forward validation season. The independent replay recovered two probability paths. The original V3 executable and the separate v0.1 composite dispatch are still missing.

## Which history applies?

Revisited [Cleanup NHL Dataset Modeling, Continue NHL Model Progress and NHL Model](2026-12-29-nhl-original-training-sources.md). The cleanup conversation identifies the direct V3 moneyline master and limits the scope of that designation. Keep PL and OU separate. The October 7 NHL-ML-AUTH-2026-10-07 designation identifies MarketAnchor as the ML research reference and OffsetLinear as primary challenger. SegmentChampion is a legacy challenger here. No change to the daily Day-0 release follows.

From 6,551 physical games through June 17, 2025, the V3 master marks six as ML ineligible. Matched all 6,545 eligible rows to the V3 model population by game, date, ordered teams, price pair, source, snapshot, selected book and observation where present. Retained the archived 2020–21 seed, 2021–22 discovery, 2022–23 selection, 2023–24 forward validation and 2024–25 test roles.

| Season | Eligible | Forecasts per path | Home prices of −150 or −250 | Phase would change using season week |
|---|---:|---:|---:|---:|
| 2020–21 | 949 | 0 | 31 | 339 |
| 2021–22 | 1,401 | 1,401 | 68 | 10 |
| 2022–23 | 1,399 | 1,399 | 46 | 21 |
| 2023–24 | 1,398 | 1,398 | 44 | 0 |
| 2024–25 | 1,398 | 1,398 | 33 | 0 |

Normalize home and away implied prices by their sum. For SegmentChampion, use the global mean residual shrunk toward zero, then phase, home market role and odds band. Use analysis week for the week 7 boundary and a separate playoff phase. A normalized home probability of exactly 0.5 enters the home favorite group. The stored band labeled −100 to −149 includes −150, and the band labeled −150 to −249 includes −250. Those 222 observations would be misclassified by the earlier implementation. These checks recover assignments on the observed support only.

An initial check with the October 6 hierarchy settings (minimum 50, prior 100) failed on all 5,596 forecasts. The October 7 manifest specifies minimum 75 and prior 125. At each level, add 125 times the parent adjustment to the sum of residuals and divide by the number of games plus 125. Apply the deepest qualifying group. Freeze all earlier seasons before each prediction year, then append that year's home-win residuals for future years. Never use 2024–25 outcomes. All 5,596 evidence counts, group keys, levels and cutoffs matched. Maximum absolute differences were 4.996 × 10⁻¹¹ for MarketAnchor and 5.000 × 10⁻¹¹ for SegmentChampion (rounded up). [Annual results](../reproduction/nhl-2026-12-04/v3_ml_cell_replay.csv)

## Did a challenger improve on the market?

Compare the seven named alternatives from the V3 manifest on one home win per game, October 10, 2023 through June 24, 2024. All 1,398 predictions have a 2023 fit cutoff. Excluded Chicago at Buffalo and New Jersey at Buffalo because V3 lacked paired prices. The observed home win rate was 53.648%. Bias is mean predicted minus observed in percentage points. Brier and natural log loss favor smaller values. Differences subtract MarketAnchor loss.

| V3 model | Bias (pp) | Brier | Log loss | Paired difference and 95% interval | Holm p |
|---|---:|---:|---:|---:|---:|
| MarketAnchor | −0.369 | .232532 | .656759 | Reference | — |
| BaseStructural | −0.636 | .236890 | .666632 | +.009873 [.003148, .016598] | .036 |
| SegmentChampion | −1.035 | .232764 | .657161 | +.000402 [−.001702, .002505] | 1 |
| MarketPlatt | −0.732 | .232482 | .656532 | −.000227 [−.001429, .000975] | 1 |
| MarketIsotonic | −0.727 | .232676 | .656473 | −.000286 [−.003381, .002809] | 1 |
| OffsetLinear | −0.962 | .232613 | .657041 | +.000282 [−.003502, .004065] | 1 |
| GradientResidual | −0.833 | .235643 | .663661 | +.006901 [−.000291, .014094] | .357 |
| MarketStructuralGBM | −0.874 | .234613 | .661282 | +.004522 [−.001985, .011030] | .837 |

All 16 archived Brier and log-loss values and seven log-loss differences matched within 1e-8. The other six paths use stored probabilities. Their fitting code was not recovered here. Independently calculated pointwise intervals using 38 Monday–Sunday ISO weeks, summing centered paired differences within week. Multiply the sum of squared block sums by 38/37 and divide by squared game count for the variance. Use Student t with 37 degrees of freedom and Holm adjustment across seven two-sided log-loss tests. Mean calibration and Brier are descriptive. The original archive's interval procedure was not assumed. Dependence across weeks and prior inspection of this season limit inference. This is historical validation, with no fresh test or segment search. Only BaseStructural differed at adjusted 5%, in the unfavorable direction. [Full comparison](../reproduction/nhl-2026-12-04/v3_ml_validation_check.csv)

## Can the archived forecasts be assigned to Bovada?

Reverified 1,308 raw sides across [218 boards](../reproduction/nhl-2026-12-04/selected_game_boards.csv). Preserved the complete-slate and individual-game capture cutoffs. Of 114 development and 104 original test games, 113 and 104 respectively had V3 observations. Chicago at Buffalo (2023020691) has a verified board for the [rescheduled January 18 game](https://www.nhl.com/news/chicago-buffalo-game-postponed-to-january-18) and no V3 forecast.

Among 217 matches, both moneyline prices agreed on 10 games, one on 35 and neither on 172. Hold prior-season group counts fixed and compare only assignment using the observed Bovada pair. Seven games changed market role and 30 changed odds band, with two in both groups. Of 35 distinct changes, 34 changed the effective group (14 development and 20 original test). Game 2022030323 fell back to the same parent. Even the ten exact pairs lack independent evidence of contemporaneous V3 forecast issuance. No new probabilities were issued on these boards.

All four [handicap disagreements](2026-12-29-nhl-october-market-checks.md) were PL-ineligible in both masters. Their V3 moneylines came from FanDuel once and DraftKings three times, including one opening fallback. None supplies a verified original puck-line forecast. [Per-game join](../reproduction/nhl-2026-12-04/v3_board_comparison.csv)

## Reproduction and next step

From the reproduction directory, use the nested NHL_ML_MODEL_CURRENT_AUTHORITATIVE_V3 folder in Gambling/outputs/NHL_RESEARCH_20261204/NHL_UNIFIED_MODEL_AUTHORITY_V9_PACKAGE as V3DIR. DIRECT is the V3 direct reconstruction ZIP from the [original training sources](2026-12-29-nhl-original-training-sources.md), SEGMENT the pinned October 6 ZIP and CACHE the Gambling outputs directory. The two scripts pin full input SHA-256 values. The 6,545-row population starts ab3c87bf7a28, the walk-forward ledger 6989cfc1220a and the manifest 6fafd8aff2ef.

- Run [python v3_ml_cell_replay.py V3DIR DIRECT SEGMENT CACHE](../reproduction/nhl-2026-12-04/v3_ml_cell_replay.py). The replay function returns annual and game records. Standard output contains game CSV and standard error lists annual summaries.
- Run [python v3_ml_validation_check.py V3DIR](../reproduction/nhl-2026-12-04/v3_ml_validation_check.py). Two executions of each calculation matched. LF-normalized SHA-256 values for annual, board and validation ledgers were e8a6d719a2c614c50e2314aaed9a8fc214e459022fdcad0898da06e10d649b80, a8586a52f8dde300c26c2fac69eeb776fd830679ec45fb2192709a0299b3315c and cc8c1339d5463dfd434f95a7d0ec097a5d37aef3b3ea9b0d3e3d5bcc89036766.
- Python unittest discovery passed 25 reproduction tests (test_*.py) and 34 under scripts/research (test_nhl*.py). [Cell tests](../reproduction/nhl-2026-12-04/test_v3_ml_cell_replay.py) · [Comparison tests](../reproduction/nhl-2026-12-04/test_v3_ml_validation_check.py)

Next verify the source and training chronology of the OffsetLinear inputs against the archived manifest. Preserve the original test labels and prospective outcomes. No v0.1 replay, dependent discovery, tiers, P&L, sizing or promotion.
