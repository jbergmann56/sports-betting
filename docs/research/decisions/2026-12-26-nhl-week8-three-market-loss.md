# Week 8 Structural versus Day-0 on the five recovered December dates

Base d5c701d9af7c2407cc1d4fce5d89f84ff23ac83e. Compare archived Legacy SegmentChampion (research) to the three NHL-ML/PL/OU-DAY0-V1-2026-10-25 family releases on the same December 14–18 population as the [V15 totals replay](2026-12-26-nhl-v11-retrospective-totals.md). Mean errors and paired differences use one observation per game per market. Lower is better.

| Market | Games | Day-0 | Week 8 | Week 8 minus Day-0 | Descriptive 95% date-block interval |
|---|---:|---:|---:|---:|---:|
| Moneyline | 35 | .253038 | .256978 | +.003940 | [−.002050, +.008102] |
| Puck line | 35 | .205624 | .207091 | +.001467 | [−.002281, +.005406] |
| Totals | 35 | .247482 | .245350 | −.002131 | [−.009409, +.002493] |

Day-0 had lower error on the two sides markets and Week 8 on totals. All three intervals include zero. These retrospective forecasts lack independently established issuance times. Three exploratory market comparisons share the same games. No multiplicity-adjusted test, tier or promotion follows.

Use one non-superseded edition per date, collapsing the identical December 14 outputs in the [source identity ledger](../results/2026-12-26-nhl-v11-output-identities.csv). Resolve week8_all.csv under that receipt's run/scored directory from md_run_inputs and verify its SHA-256 from the ordinal source chunks. Filter Week 8 to Legacy SegmentChampion (research) and Day-0 to the exact version for each market. Join by game ID, market, side and numeric line. Use away for ML and PL, Over for totals. Require an exclusive Week 8 cutoff equal to the league date and valid win/push/loss distributions. Match the official final scores to ordered teams and league date using the NHL schedule digest pinned in the V15 replay. Use away minus home plus the quoted away handicap for puck line; compare combined goals to line for totals. Average squared errors on win and loss indicators, equivalent to binary Brier for the no-push contracts. All 105 game-market pairs matched. Enumerate all 3,125 ordered five-date block resamples retaining physical-game pairs and take inclusive percentile limits for each market. [Game-level fixture and source hashes](../results/2026-12-26-nhl-week8-three-market-loss.csv). All 34 scoped NHL research tests passed. Next prioritize independent prospective dates; the v0.1 segment replay still needs its original dated rules.
