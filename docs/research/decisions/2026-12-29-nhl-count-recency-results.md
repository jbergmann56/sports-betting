# NHL totals — does recent league scoring improve forecasts?

December 29, 2026, 3:22–3:28 a.m. Central. [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) base 507e66eaede42a85bce912dd20398ae5d982f37d, main a49a4a255f3df1a775e8b55cc466081980d8decd.

**Recent results reduced mean overprediction. The improvement in exact goal-count accuracy remains uncertain.** The 60-day variant reduced bias from +0.136 to +0.051 goals per game. Log loss fell by 0.000893 relative to the expanding tie model, with a 95% interval from −0.002793 to +0.001007. No change to the champion, production model or probability authority.

## Chronology and sources

Used the [protocol fixed before recalibration](2026-12-29-nhl-count-recency-protocol.md). Revisited the [Gambling cleanup and model progress chats and archived NHL Model](2026-12-29-nhl-original-training-sources.md). Reproduced the [parent forecast file](../reproduction/nhl-2026-12-04/count_tie_predictions.csv), SHA-256 fa1d3878bca82c87f28dd709c5e0e35d4c4ff00a23691a6b037463c8198f2c78, against the V13 master, original week labels, [prior-season training IDs and parameters](../reproduction/nhl-2026-12-04/count_forward_fits.json) and [96 NHL club receipts](../reproduction/nhl-2026-12-04/gs_v13_receipts.json). Verified all 4,198 regular and playoff finals on both schedules. Season end 2023 supplies 1,400 historical errors. Evaluation spans October 10, 2023 to June 17, 2025, with 1,400 development and 1,398 previously inspected holdout games, 456 dates and 75 weeks. No exclusions. These seasons helped motivate the study, so this is exploratory historical evidence.

NHL-COUNT-TIE-EXP-v1 retains the original expanding, season-forward fit. All three variants keep the same team features, tie transformation and frozen parent forecasts as inputs. For each target date take (600 + weighted prior goals) divided by (600 + weighted parent forecasts) and multiply the parent mean by this ratio. Use only earlier league dates at least three calendar days before the target. Each date shares one multiplier. No recalibrated forecasts enter future multipliers.

- NHL-COUNT-TIE-PRIOR-v1 uses the previous season only.
- NHL-COUNT-TIE-POOL-v1 adds completed current-season history at equal weight per game.
- NHL-COUNT-TIE-DECAY60-v1 uses the pooled history with a fixed 60-day half-life.

[Daily histories](../reproduction/nhl-2026-12-04/count_recency_history.csv) retain 1,368 multipliers, history cutoffs, counts, weighted totals, effective sample sizes and season shares. On November 15, 2024 the decay calculation used 1,400 prior-season games and 250 current games through November 12. Current games supplied 77.70% of game weight before the 600-goal stabilization. The effective size was 400 games and the multiplier was 0.9933. Across both years the decay multipliers ranged from 0.9569 to 1.0146. No search for an optimal half-life.

## Forecast results

Observed mean 6.14153, six goals in 11.51%, seven in 19.37%, and overtime or shootout in 20.69%. Bias is predicted minus observed. Smaller root mean squared error (RMSE) and log loss are better.

| Model | Mean | Bias | RMSE | Log loss | P(6) | P(7) | P(tie) |
|---|---:|---:|---:|---:|---:|---:|---:|
| Parent | 6.27738 | +0.13585 | 2.31460 | 2.188736 | 11.02% | 19.01% | 16.51% |
| Prior | 6.25264 | +0.11111 | 2.31361 | 2.188410 | 11.02% | 18.94% | 16.54% |
| Pooled | 6.22872 | +0.08719 | 2.31266 | 2.188037 | 11.02% | 18.89% | 16.58% |
| Decay | 6.19302 | +0.05149 | 2.31226 | 2.187843 | 11.02% | 18.81% | 16.63% |

The decay adjustment moved the average closer to actual scoring while moving the seven-goal frequency slightly farther away. Regulation ties remain underpredicted by roughly four percentage points.

| Paired log loss | Difference | 95% interval | Omit one week range | Holm p |
|---|---:|---:|---:|---:|
| Prior − parent | −0.000326 | −0.001619 to +0.000966 | −0.000462 to −0.000082 | 1.000 |
| Pooled − parent | −0.000699 | −0.002175 to +0.000777 | −0.000916 to −0.000424 | 1.000 |
| Decay − parent | −0.000893 | −0.002793 to +0.001007 | −0.001175 to −0.000556 | 1.000 |
| Pooled − prior | −0.000373 | −0.000899 to +0.000153 | −0.000454 to −0.000288 | 0.810 |
| Decay − pooled | −0.000194 | −0.001133 to +0.000746 | −0.000361 to +0.000006 | 1.000 |

[Paired tests](../reproduction/nhl-2026-12-04/count_recency_tests.csv) use one row per game, Monday weeks, game weighting, 75/74 cluster correction, two-sided pointwise intervals on 74 t degrees of freedom and Holm across five comparisons. Leaving out any single week kept all variants ahead of the parent on average. All five intervals include zero.

[Season and phase diagnostics](../reproduction/nhl-2026-12-04/count_recency_metrics.csv) show decay improved log loss by 0.00035 in 2024 and 0.00143 in 2025. The prior-season model had the lowest 2025 loss. Decay worsened loss by 0.00046 in the first seven regular weeks (640 games), then improved by 0.00116 later (1,984 games). The 174 playoff games improved by 0.00280 overall but the sign reversed between years. The season-specific early and playoff slices have only 8–11 weeks each. No separate tests or phase rules.

## Separate archive timing audit

A three-day lag from game date alone does not prove inputs were available at an earlier archive capture. Checked calibration dates against [all original and alternative editions](2026-12-29-nhl-edition-market-provenance.md) for season ends 2024 and 2025. For this additional descriptive audit, apply the parent team and league timing checks, block calibration games scheduled at or after capture, and verify official end minutes for starts in the preceding 24 hours. Treat starts more than 24 hours earlier as completed under this screen. Rechecked the [three October 8 game reports](../reproduction/nhl-2026-12-04/v3_strength_reports.csv) from their retained bytes and required the full reported end minute to have elapsed.

| Board editions | Examined | Parent and prior pass | Pooled and decay pass |
|---|---:|---:|---:|
| Selected | 197 | 163 | 163 |
| Earlier | 46 | 36 | 27 |
| Total | 243 | 199 | 190 |

[Capture ledger](../reproduction/nhl-2026-12-04/count_recency_clock.csv) SHA-256 628148ad7d3220c0f1c23247d43c856ce80052e19477212eccdc355f8292899e. Nine earlier observations would use October 4–5 New Jersey–Buffalo games that had yet to start. They are August 30, September 7 and October 2, 2024 captures of St. Louis–Seattle, Boston–Florida and Chicago–Utah on October 8. Two Anaheim–San Jose observations also had pending calibration inputs but were already excluded by parent clocks. All 163 qualifying physical games remain available at the selected capture. This restriction applies to these new calibrations only. It does not reclassify the original tracks or establish model issuance.

## Verification and decision

From the [research folder](../reproduction/nhl-2026-12-04/count_recency.py), ran `python count_recency.py C:/Users/jberg/Documents/ChatGPT/Gambling/outputs` and [the clock audit](../reproduction/nhl-2026-12-04/count_recency_clock.py) with the same argument twice. All five file hashes reproduced. [Game forecasts](../reproduction/nhl-2026-12-04/count_recency_predictions.csv) SHA-256 e9151d7339b5d44abe636ab2375f9304d390b2f0c57a1e1690f75bd4cb9fad04. [Five tests](../reproduction/nhl-2026-12-04/test_count_recency.py) passed via `python -m unittest test_count_recency -v`, including perturbing recent and future outcomes, a date-aggregated independent weight calculation, team-score grid, observed scores, clustered uncertainty and end-minute boundaries.

The [next comparison](2026-12-29-nhl-count-recency-market-protocol.md) is fixed before computing market scores. This run estimates no market edge, EV, Kelly or P&L. No production changes. The [live watch](2026-12-29-nhl-prospective-watch.md) found no additional pair at 3:22 a.m. Central. Its outcomes remain sealed. Original v0.1 rules, boundary and missing-input behavior, dispatch order and verified historical issuance evidence remain missing. Frozen replay and dependent discovery stay blocked.

From repository root, `python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py"` passed 192 tests and `python -m unittest discover -s scripts/research -p "test_nhl*.py"` passed 34. Staged scope, local links, pregame ledger and `git diff --cached --check` passed. No analysis or test failures.
