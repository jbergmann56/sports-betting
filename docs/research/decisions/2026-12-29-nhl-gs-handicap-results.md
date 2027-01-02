# Grand Salami home spreads and prior-season calibration

December 29, 2026 · Started 9:53 a.m. Central · [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) at b6e60d7d8c7ce151bca5fc78e59063520cbca13c · main a49a4a255f3df1a775e8b55cc466081980d8decd

**Retain current authority.** Reconstructed V13 beat the pooled baseline on average at three of four thresholds, with uncertainty spanning zero at all four. Training on the previous season alone improved all three scores against pooled in 2023–24. Those improvements were smaller and statistically uncertain in 2024–25. No reliable improvement over V13 emerged. No promotion, retirement, tier, sizing or daily application changes.

## Four fixed spread thresholds

Followed the [committed spread protocol](2026-12-29-nhl-gs-handicap-protocol.md). The four home handicaps come from [four archived market observations](2026-12-22-nhl-v13-archived-spread-replay.md). Applying each threshold on every date measures distribution quality. It does not imply availability at a price. Actual game scores include OT and the recorded shootout goal. Aggregate bookmaker settlement terms remain unverified.

Revisited [the original Gambling sources and archived NHL Model](2026-12-29-nhl-original-training-sources.md). Reproduced the [V13 game ledger, date scores and three comparisons](2026-12-29-nhl-gs-margin-results.md) exactly. Rechecked both official clubs for 3,936 regular games. Training ran October 7, 2022–April 18, 2024 with 2,621 eligible games and three exclusions for missing ML. The source start on 2022020949 differs by 30 minutes. Preserved that flagged record in the original fit. Evaluation covers October 4, 2024–April 17, 2025, the previously inspected holdout. All 1,312 games and 178 dates are retained.

Used archived SportsbookReview individual moneyline selections, including five training and 16 evaluation opening fallbacks. Neither release verifies simultaneous availability before the first start on each date. Conditioned on five away no-vig probability groups with 100 pooled pseudo-observations each. Convolved independent game margins and checked against exact integer counts in home coordinates. All 712 threshold rows matched. Home margin plus handicap must be positive. At −0.5 the home probability includes the chance of a tied slate in its denominator.

[Date and threshold ledger](../reproduction/nhl-2026-12-04/gs_handicap_dates.csv) · [Summary](../reproduction/nhl-2026-12-04/gs_handicap_summary.csv) · [Tests with leave-one-week-out ranges](../reproduction/nhl-2026-12-04/gs_handicap_tests.csv)

| Home handicap | Covers / 178 | Observed | V13 | Pooled | V13 error, points (95% interval) | V13 minus pooled Brier (95% interval) |
|---|---:|---:|---:|---:|---:|---:|
| +1.5 | 128 | 71.91% | 67.60% | 66.88% | −4.31 (−11.54, +2.91) | −.01071 (−.02313, +.00170) |
| −0.5 | 108 | 60.67% | 55.69% | 55.02% | −4.99 (−12.04, +2.07) | −.00984 (−.02202, +.00235) |
| −4.5 | 55 | 30.90% | 31.58% | 31.05% | +0.68 (−6.86, +8.22) | +.00260 (−.00741, +.01262) |
| −7.5 | 31 | 17.42% | 18.84% | 18.43% | +1.43 (−3.19, +6.05) | −.00543 (−.01329, +.00242) |

Error is predicted minus observed. Lower Brier loss is better. Averaging all four losses within each date first, V13 minus pooled was −.00585. Removing one week at a time preserved the direction of each threshold's Brier difference. Every pointwise interval crossed zero. Smallest Holm p=.7025 across the eight predeclared tests. One equally weighted observation per date and 28 Monday weeks. Used centered cluster sums, G/(G−1) variance correction, two-sided t tests and 95% intervals with 27 degrees of freedom.

## Is one prior season enough?

After the threshold results, fixed the [separate one-season protocol](2026-12-29-nhl-gs-one-year-protocol.md) before the new fits. NHL-GS-MARGIN-1Y-v1 retains the distribution method and changes the training window. Each baseline also uses that same prior season. The earlier test season was part of original V13 training and the later season was previously inspected. No fresh holdout claim. Neither target contributed to its own fit.

- **2023–24.** Trained on 1,311 games through April 14, 2023, omitting 2022020485. Evaluated October 10, 2023–April 18, 2024. Missing ML for 2023020691 and 2023021164 excluded the entire January 18 and March 29 slates, 12 games in total. Kept 1,300 games across 181 dates. Seven ties leave 174 decisive dates.
- **2024–25.** Trained on 1,310 eligible games through April 18, 2024. Included the ten eligible games on the two previously excluded dates for this later training only. Kept 1,312 games across 178 dates. Nine ties leave 169 decisive dates.

[Fit counts](../reproduction/nhl-2026-12-04/gs_one_year_fits.csv) · [Excluded dates](../reproduction/nhl-2026-12-04/gs_one_year_excluded.csv) · [Date forecasts](../reproduction/nhl-2026-12-04/gs_one_year_dates.csv) · [Calibration](../reproduction/nhl-2026-12-04/gs_one_year_thresholds.csv) · [All nine tests](../reproduction/nhl-2026-12-04/gs_one_year_tests.csv)

| Target | Baseline | Score | One year | Baseline loss | Difference (95% interval) | Holm p |
|---|---|---|---:|---:|---:|---:|
| 2023–24 | Pooled | Ranked margin | 3.68102 | 3.90320 | −.22218 (−.33052, −.11384) | .0020 |
| 2023–24 | Pooled | Four spreads | .19609 | .21009 | −.01400 (−.02055, −.00745) | .0014 |
| 2023–24 | Pooled | Decisive log | .64519 | .68268 | −.03749 (−.05757, −.01741) | .0048 |
| 2024–25 | Pooled | Ranked margin | 3.54455 | 3.61053 | −.06598 (−.16799, +.03602) | .7822 |
| 2024–25 | Pooled | Four spreads | .18681 | .19271 | −.00590 (−.01240, +.00059) | .3657 |
| 2024–25 | Pooled | Decisive log | .63621 | .65627 | −.02006 (−.04065, +.00054) | .3354 |
| 2024–25 | V13 | Ranked margin | 3.54455 | 3.57037 | −.02582 (−.07391, +.02226) | .8409 |
| 2024–25 | V13 | Four spreads | .18681 | .18738 | −.00057 (−.00390, +.00277) | 1.0000 |
| 2024–25 | V13 | Decisive log | .63621 | .63887 | −.00266 (−.01386, +.00854) | 1.0000 |

Each season has 28 weekly groups. Same clustered estimator, one separate Holm family over the nine comparisons. Omitting any week left the 2023–24 spread difference between −.01515 and −.01258. Against V13 in 2024–25 that range crosses zero (−.00140 to +.00010). The one-season home-win estimate of 57.77% came closer than V13's 55.69% to the observed 60.67%, but the one-season estimate at −7.5 moved farther away, to 20.38% versus 17.42% observed. No season-switch rule follows from this evidence.

## Verification and next step

The [earlier probability supplement and catalog recheck](2026-12-29-nhl-early-normalization.md) records seven derived market pairs, the two initial verification stops and their resolutions. All 452 verified files lacked the nine named candidates and router marker. Complete dated rule definitions, boundary and missing-input conventions, dispatch order and historical issuance remain unresolved. Keep v0.1 replay and dependent discovery blocked. The [pregame ledger](2026-12-29-nhl-prospective-watch.md) retains all 11 December 29 pairs. No prospective outcomes opened, no cash result inferred. Next use the [older-season protocol](2026-12-29-nhl-gs-earlier-protocol.md) to measure source sensitivity.

Run [python gs_handicap.py](../reproduction/nhl-2026-12-04/gs_handicap.py) and [python gs_one_year.py](../reproduction/nhl-2026-12-04/gs_one_year.py) from docs/research/reproduction/nhl-2026-12-04 with the original downloads and recovered Gambling bundle. Repeated both analyses, earlier_ml.py and october_named_sources.py with identical output digests. [13 focused tests](../reproduction/nhl-2026-12-04/test_gs_handicap.py) passed with python -m unittest test_gs_handicap -q. From the repository root python -m unittest discover -s tests -p "*pre2023*.py" -q passed four checks.

| Artifact | SHA-256 |
|---|---|
| V13 source | ae2b264667e91ea1fc16e2b35ca9f840ff8624750cd6d84bc5f65ee10ae5df12 |
| V3 direct package | 508bde322897706e25da16e6ccc4f13c4c863caa06382a3cee9e6be10ac65bd2 |
| Four-threshold protocol | 4596e994d3159b2cf94a9e9f7e41d6aa929869243beadf8163caf137aeca1f17 |
| Threshold rows | 99e338d5082792d551327a9c1ba021138239c019c9dd168566bf4270720e6243 |
| Threshold summary | 4a1fb3e1d3b700ad2d034b8730a58ffe5aa4a038df686f6fe7f86fdaf589b923 |
| Threshold tests | 1aae100a90b056afd3913e73fd7cbf0e7a19bcf984b7ced8c3a0b5655e24ca1b |
| One-year protocol | 338d364c3dd9d20ed24fef3bc9180a736974900f78f2580fbb7096634b438f0c |
| One-year fits | ad4cae596243bfea9624ec16295efcb2fa44b1599bd79b4f142fb631011e4950 |
| Exclusions | d12f410666c8668dc9eab398a139955b245d018d1c6aeec58f13d50a9ba220f5 |
| One-year dates | fd264e386379a26de0dbc0081b3db34477c86c7fe34d7203758468a89e99964c |
| One-year thresholds | a0a40369c0ead8a59d8e0502233d0de6c42d10828e876294dac2694e89a5cb0d |
| One-year tests | 8a43b3fc23e7499772efd52169a7d446c5599f5325e7305a32e31eb6935e7b74 |

From repository root, `python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py"` passed 464 tests and `python -m unittest discover -s scripts/research -p "test_nhl*.py"` passed 34. Staged scope, local links, pregame ledger and `git diff --cached --check` passed. Registry audit command `python -m unittest discover -s tests -p "test_nhl*registry*audit.py" -q` passed ten tests. Verification completed at 10:06 a.m. Central.
