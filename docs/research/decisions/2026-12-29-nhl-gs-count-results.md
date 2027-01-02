# Grand Salami full goal distributions across 456 NHL dates

December 29, 2026, from 3:38 a.m. Central. [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) starting head b1536ae0c8df201a5a47ea7c5bc4ad52c1095d80 and main a49a4a255f3df1a775e8b55cc466081980d8decd.

**Accounting for regulation ties improved the complete goal distribution by 0.12% relative to Poisson.** The effect was small and consistent across the two historical seasons. The previous season's empirical distribution had the lowest overall score, but neither comparison involving it was conclusive. All three methods overpredicted. No change to production or authorization.

## Population, chronology and limits

Applied the [fixed comparison protocol](2026-12-29-nhl-gs-count-protocol.md), SHA-256 2f79351bca9201928d18117b45707ab015f8e1ddd44254aa839eabc55ff2903e. Consulted the [Gambling cleanup and model progress chats and archived NHL Model](2026-12-29-nhl-original-training-sources.md). The chat's earlier Grand Salami work used different populations and scoring rules. These findings do not reproduce original V13 or V14 authority.

Rechecked [prior-season fits](../reproduction/nhl-2026-12-04/count_forward_fits.json), prior-date features and both clubs' official finals against [96 schedule receipts](../reproduction/nhl-2026-12-04/gs_v13_receipts.json). Reproduced [NHL-COUNT-TIE-EXP-v1 game inputs](../reproduction/nhl-2026-12-04/count_tie_predictions.csv), SHA-256 fa1d3878bca82c87f28dd709c5e0e35d4c4ff00a23691a6b037463c8198f2c78. The expanding model uses completed seasons beginning with season end 2022, with no new seasonal multiplier. Season end 2023 supplied 1,400 history games. Evaluate October 10, 2023 through June 17, 2025. All 2,798 games contributed exactly once, with 17,184 official final goals including shootout decisions. There were 361 regular dates and 95 playoff dates, no mixed dates and no exclusions. Season ending 2024 is development. The 2025 holdout was inspected previously. This is exploratory.

Poisson uses the sum of expanding means. The tie model convolves mean-preserving game distributions after adding a goal to regulation ties. The empirical model convolves the immediately preceding season's unsmoothed game distribution once per game on the slate. The latter uses 1,400 games for each forecast season. All methods assume independence. No line, bookmaker settlement, authenticated historical issuance or profit inference enters this score.

## Results

Lower ranked probability score (RPS) means a better forecast across all integer thresholds. Give each date equal weight. Intervals include both discrete endpoints. Width is the difference between the 95th and 5th percentiles.

| Method | RPS | Forecast minus actual goals | Forecast variance | Mean squared error | Coverage | Width | Below / above | Predicted odd |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Poisson | 2.909923 | +0.834 | 38.52 | 30.44 | 94.96% | 19.07 | 19 / 4 | 50.00% |
| Tie adjustment | 2.906485 | +0.834 | 37.29 | 30.44 | 94.74% | 18.65 | 20 / 4 | 51.75% |
| Prior empirical | 2.884728 | +0.815 | 32.18 | 29.97 | 93.64% | 17.31 | 23 / 6 | 51.87% |

Observed mean 37.684 goals and 252 odd totals (55.26%). Both structural methods have identical means. The tie adjustment reduced variance and moved more mass to odd totals. Its narrower interval lost one covered date. All methods missed more often below the lower bound. Integer intervals can have coverage above 90% even with calibrated probabilities.

| Paired RPS difference | Mean | Pointwise 95% interval | Holm p | Leave one week out |
|---|---:|---:|---:|---:|
| Tie − Poisson | −.003437 | −.005509 to −.001365 | .00439 | −.003743 to −.003198 |
| Empirical − Poisson | −.025195 | −.056054 to +.005665 | .21607 | −.029675 to −.019876 |
| Tie − empirical | +.021757 | −.008511 to +.052026 | .21607 | +.016345 to +.026052 |

All physical games on a date stay together. Used 75 Monday-start weeks, G/(G−1) variance adjustment, t intervals with 74 degrees of freedom and a single three-comparison Holm family. No pair changed sign in any weekly omission.

| Descriptive group | Dates | Poisson | Tie | Empirical |
|---|---:|---:|---:|---:|
| 2023–24 | 232 | 2.797431 | 2.793721 | 2.785655 |
| 2024–25 | 224 | 3.026432 | 3.023277 | 2.987339 |
| Regular | 361 | 3.269776 | 3.266615 | 3.237364 |
| Playoffs | 95 | 1.542479 | 1.537993 | 1.544709 |
| 1–3 games | 164 | 1.631802 | 1.628016 | 1.635128 |
| 4–7 games | 126 | 3.075452 | 3.075015 | 3.066673 |
| 8+ games | 166 | 4.047001 | 4.041631 | 3.981169 |

The empirical advantage concentrates on larger slates. The tie method led on small slates and playoff dates. These overlapping groups do not support selecting a different method by slate size. The aggregate squared error less summed individual squared errors averaged −2.429 goals squared, ranging from +2.760 on 4–7 game dates to −8.683 on 8+ dates. This cross-product is affected by shared forecast bias. The [next protocol](2026-12-29-nhl-gs-count-dependence-protocol.md) separates these contributions. No covariance or staking assumptions follow.

[Daily membership and forecasts](../reproduction/nhl-2026-12-04/gs_count_dates.csv) · [Calibration metrics](../reproduction/nhl-2026-12-04/gs_count_metrics.csv) · [Paired tests](../reproduction/nhl-2026-12-04/gs_count_tests.csv)

## Supplementary schedule audit

After scoring, applied a [12-hour screen](2026-12-29-nhl-league-srs-clock.md) to all earlier league dates before the first scheduled game on each target date. This sensitivity check did not change membership or scores. On 455 dates no earlier game was scheduled within 12 hours. For November 19, 2023, verified [Colorado–Dallas](https://www.nhl.com/scores/htmlreports/20232024/GS020264.HTM), [Seattle–Vancouver](https://www.nhl.com/scores/htmlreports/20232024/GS020265.HTM) and [St. Louis–Los Angeles](https://www.nhl.com/scores/htmlreports/20232024/GS020266.HTM). Latest end minute 05:59 UTC, a full seven hours clear before 13:00 UTC after including that minute. The screen does not prove the publication time of every prior final or guarantee availability at an earlier quote.

[Date checks](../reproduction/nhl-2026-12-04/gs_count_clock.csv) · [Source URLs, receipt hashes and timestamps](../reproduction/nhl-2026-12-04/gs_count_reports.csv). Raw reports retained under Gambling/outputs/NHL_GS_COUNT_CLOCK_20261229. An initial web preview formatting error was resolved by reading the response as text. All three direct requests returned HTTP 200.

## Reproduction and decision

From the [reproduction directory](../reproduction/nhl-2026-12-04/gs_count.py), ran `python gs_count.py C:/Users/jberg/Documents/ChatGPT/Gambling/outputs` and `python gs_count_clock.py C:/Users/jberg/Documents/ChatGPT/Gambling/outputs` twice each. All five hashes repeated. Daily SHA-256 2525b099d70e33fda8fb819d66cdc528cc29ea75445492122c60565dec8066d7. Checked probability mass, moments, tail bounds below 1e-12 and independent frequency-domain multiplication. Ran `python -m unittest test_gs_count -v` (three passed) and `python -m unittest test_gs_count_clock -v` (one passed). [Independent checks](../reproduction/nhl-2026-12-04/test_gs_count.py) use team-score grids, polynomial powers, Poisson recurrence, an absolute-distance score identity, pairwise products and independent week variance calculations. [Timing tests](../reproduction/nhl-2026-12-04/test_gs_count_clock.py) reject late finishes and altered hashes.

The [3:39 a.m. check](2026-12-29-nhl-prospective-watch.md) found no new Day-0 OU V1 and V15 Conditional Count V6 pairs. Live outcomes remain sealed. No original dated v0.1 dispatch, complete boundary or missing-value rules, or timed historical model issuance recovered. Frozen replay and dependent discovery remain blocked. No wager, P&L, sizing, production release or daily app changes.

From repository root, `python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py"` passed 202 tests and `python -m unittest discover -s scripts/research -p "test_nhl*.py"` passed 34. Staged scope, local links, pregame ledger and `git diff --cached --check` passed. No analysis or test failures. Verification completed at 3:45 a.m. Central.
