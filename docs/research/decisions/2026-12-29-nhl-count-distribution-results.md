# NHL historical totals — six goals overpredicted, seven underpredicted

December 29, 2026, 2:56–3:02 a.m. Central. [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) base 0cc445220a06bd6183797c5abb6ab5d1af266a82, main a49a4a255f3df1a775e8b55cc466081980d8decd.

**The two structural Poisson models made similar mistakes at six and seven goals.** On 2,798 games ending in 2024 and 2025, both assigned about 16% probability to six goals, observed 11.51%, and 14% probability to seven, observed 19.37%. All four differences survive Holm correction. Neither method reliably improves exact count log loss against a constant Poisson rate estimated from previous seasons. This finding concerns the unconditional distribution of final scores. It cannot establish the push rate on any particular bookmaker line.

## Scope and chronology

The [earlier quote comparison](2026-12-29-nhl-count-forward-results.md) found seven pushes on 73 whole-number lines. We fixed the [full-schedule protocol](2026-12-29-nhl-count-distribution-protocol.md) before running this follow-up. Revisited Gambling's Cleanup NHL Dataset Modeling and Continue NHL Model Progress, plus the archived NHL Model outside that project, using the [training-source record](2026-12-29-nhl-original-training-sources.md). Original development covers season ends 2023 and 2024 here. The originally labeled 2025 holdout has been inspected. The following season-forward comparison is exploratory. The fitted V15 binary includes 2025 observations and is not used as an independent comparator.

- Used the frozen V13 master (SHA-256 ae2b264667e91ea1fc16e2b35ca9f840ff8624750cd6d84bc5f65ee10ae5df12). Matched every target against both official club schedules with [96 receipts](../reproduction/nhl-2026-12-04/gs_v13_receipts.json). Verified physical ID, date, ordered teams, start, final status and score. Included all 4,198 games on 678 dates from October 7, 2022 through June 17, 2025. Zero exclusions.
- Rechecked the last five and ten game averages, rest, back-to-back flags, opener missing values and strength against only earlier dates. Used previous-season strength for weeks 1–7 and previous-season priors with current regular-season results thereafter. Updated history after all games on each date. No prices, inferred lines or claim of a receipt before puck drop.
- Verified [six saved fits](../reproduction/nhl-2026-12-04/count_forward_fits.json), SHA-256 7ef5b924075f95c3de63cc49f2ad94c866b926eacc1da0ffb477e5daaf72986b. NHL-COUNT-STRUCT-EXP-v1 uses 1,401 / 2,801 / 4,201 training games, starting season end 2022. NHL-COUNT-STRUCT-ONE-v1 uses only the preceding 1,401 / 1,400 / 1,400. Rechecked each training ID, feature and target hash, applied the saved transformations and coefficients, and matched all 175 overlapping rates for both methods within 1e−13. The constant baseline uses the expanding training mean, recomputed before each season. [All forecast means](../reproduction/nhl-2026-12-04/count_distribution_rates.csv), SHA-256 d12a5aadd7b451a8dadeca47fa6d97f493a6b71735d5a48b52ac8e8e6cab345d.

## Results

Primary observations span 456 dates and 75 calendar weeks. Mean final goals were 6.1415, with population variance 5.3438. Of 2,798 games, 322 ended with six goals and 542 with seven.

| Method | Mean goals forecast | Mean squared residual divided by rate | Exact log loss | P(6) | P(7) |
|---|---:|---:|---:|---:|---:|
| Constant | 6.3014 | 0.8518 | 2.25042 | 15.94% | 14.35% |
| Expanding | 6.2774 | 0.8535 | 2.24959 | 15.95% | 14.30% |
| Prior season | 6.2597 | 0.8543 | 2.24880 | 15.95% | 14.27% |

Lower log loss is better. Compute the residual ratio per game, then average. All three methods produced values below the Poisson reference of one. The six-goal shortfall and seven-goal excess occurred in both primary seasons and in the descriptive 2023 cohort. Regular season (2,624 games) had 11.55% six and 19.25% seven. Playoffs (174 games) had 10.92% and 21.26%. The smaller season-by-playoff slices below twelve weeks are fragile. [Metrics by season and phase](../reproduction/nhl-2026-12-04/count_distribution_metrics.csv).

| Contrast | Estimate | 95% interval | Omit one week range | Holm p |
|---|---:|---:|---:|---:|
| Expanding loss − constant | −0.00083 | −0.00244 to +0.00078 | −0.00126 to −0.00056 | 0.308 |
| Prior-season loss − constant | −0.00162 | −0.00354 to +0.00031 | −0.00195 to −0.00124 | 0.197 |
| Expanding six − observed | +4.44 pp | +3.24 to +5.64 | +4.30 to +4.66 | <0.000001 |
| Prior-season six − observed | +4.45 pp | +3.24 to +5.65 | +4.30 to +4.67 | <0.000001 |
| Expanding seven − observed | −5.07 pp | −6.47 to −3.67 | −5.33 to −4.87 | <0.000001 |
| Prior-season seven − observed | −5.11 pp | −6.50 to −3.71 | −5.36 to −4.91 | <0.000001 |

[Six comparisons](../reproduction/nhl-2026-12-04/count_distribution_tests.csv) use one observation per game, game-weighted means, Monday-start weeks with intact dates, 75/74 variance adjustment and 74 t degrees of freedom. Intervals are pointwise and Holm adjusts the six two-sided p-values. Probability differences are percentage points. The inspected sample and related models limit generalization.

**Additional descriptive check after the primary analysis.** Both club files agree on all finish types. Of the 542 seven-goal games, 360 ended in regulation, 129 in overtime and 53 in shootouts. All 322 six-goal games ended in regulation. The post-regulation finishes suggest a possible mechanism. The [next protocol](2026-12-29-nhl-count-tie-protocol.md) tests a tie adjustment at unchanged means. Its assumptions remain unvalidated.

## Registry and prospective checks

The Drive name search for SEGMENT_ROUTER, PL_EARLY_COMPOSITE, OU_LATE_OVER_CONSENSUS, NHL_SEGMENT or NHL_REGISTRY returned one [November 23 workbook](https://docs.google.com/spreadsheets/d/1Alkd3bvpfq9Uq3i_ffMNgzWVeLwgoVK4/edit). The original XLSX is private, 123,239 bytes, SHA-256 c30c932bbd75d64812fd84b5af670b43c55098e5aa3971e407c3b3d2b342ac46. Reproduce by searching all 53 decompressed members case-insensitively for the two named composites, SEGMENT_ROUTER, v0.1, registry, composite, consensus, net10, early and segment. The sole hit was “segment” in the Sources and Authority worksheet describing a reporting summary. A name search and exact byte scan cannot exclude unrelated naming conventions. No wager values or P&L were extracted for research. The [original dispatch, endpoint and missing-value rules](2026-12-22-nhl-original-chat-rule-evidence.md) and dated forecast evidence remain missing. Keep v0.1 and dependent discovery blocked.

[Pregame watch](2026-12-29-nhl-prospective-watch.md) at 2:56:52 a.m. Central showed no new native pairs. Holdout outcomes remain sealed. No release, production probability, research tier, sizing, authorization or daily betsheet change.

## Verification

From the [reproduction directory](../reproduction/nhl-2026-12-04/count_distribution.py), ran `python count_distribution.py C:/Users/jberg/Documents/ChatGPT/Gambling/outputs` twice. All three output hashes matched. The [independent checks](../reproduction/nhl-2026-12-04/test_count_distribution.py) use factorial probabilities, original NHL scores, ISO calendar weeks and separately summed cluster residuals to verify calibration, log loss, ranges, intervals and Holm adjustment. `python -m unittest test_count_distribution -v` passed four tests.

From repository root, `python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py"` passed 174 tests and `python -m unittest discover -s scripts/research -p "test_nhl*.py"` passed 34. Staged scope, local links, pregame ledger and `git diff --cached --check` passed. No analysis or test failures.
