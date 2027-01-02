# Resolving regulation ties improved NHL final goal distributions

December 29, 2026, 3:03–3:07 a.m. Central. [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) base 7c66d57c1206d2e81fb54d4f5ec4dce84e3abed4, main a49a4a255f3df1a775e8b55cc466081980d8decd.

**The tie adjustment reduced average log loss for the exact final goal count by 0.06086 for both training histories.** The error at six and seven goals fell below half a percentage point. The adjusted models still underestimated the frequency of a regulation tie by about 4.2 percentage points. This is evidence about the shape of the final goal distribution, with no market or live performance claim.

## Inputs and timing

We followed the [frozen protocol](2026-12-29-nhl-count-tie-protocol.md) after observing an excess of seven-goal games in the [historical Poisson study](2026-12-29-nhl-count-distribution-results.md). Revisited the [Gambling cleanup and model progress chats plus the archived NHL Model](2026-12-29-nhl-original-training-sources.md) for the historical training scope. The original V13 master covered development through season end 2024 and a 2025 test group already inspected in previous research. The tie hypothesis arose from that same historical sample. This comparison is exploratory even with fixed calculations and season-forward predictions.

- Used [previously frozen means](../reproduction/nhl-2026-12-04/count_distribution_rates.csv), SHA-256 d12a5aadd7b451a8dadeca47fa6d97f493a6b71735d5a48b52ac8e8e6cab345d. Rechecked the [six fit memberships](../reproduction/nhl-2026-12-04/count_forward_fits.json). Each ends before the target season. NHL-COUNT-STRUCT-EXP-v1 expands from season end 2022. NHL-COUNT-STRUCT-ONE-v1 uses only the preceding season. Both use form and strength through prior league dates. No book prices or retrospective forecast issuance were used.
- Rechecked [96 official schedule receipts](../reproduction/nhl-2026-12-04/gs_v13_receipts.json) and files. Both clubs agreed on date, phase, teams, scores, period and finish for every game. All 651 overtime and 254 shootout finals across the three seasons ended by one goal. All 4,198 games from October 7, 2022 through June 17, 2025 were scored once per method, with zero missing or impossible outcomes. Season end 2023 is descriptive only.
- The new research versions NHL-COUNT-TIE-EXP-v1 and NHL-COUNT-TIE-ONE-v1 assume equal, independent regulation scoring rates. For each parent mean m solve r + exp(−r) I0(r) = m. Starting with a Poisson regulation count of mean r, move the tied share at each even total to the next odd total. For n even the share is binomial(n,n/2) divided by 2 to the power n. This leaves zero probability at zero final goals. The computation bounds omitted probability and first moment above 80, with both below 1e−12. Probability and mean checks passed to 1e−10. No parameter fitting or adjustment to the parent means.

## Primary comparison

The primary set includes 2,798 games over 456 dates and 75 Monday-start weeks in season ends 2024 and 2025. Lower exact count log loss is better. Percentages describe game counts and finish types.

| Quantity | Observed | Expanding parent | Expanding adjusted | Prior-season parent | Prior-season adjusted |
|---|---:|---:|---:|---:|---:|
| Log loss | — | 2.24959 | 2.18874 | 2.24880 | 2.18794 |
| Exactly six goals | 11.51% | 15.95% | 11.02% | 15.95% | 11.02% |
| Exactly seven goals | 19.37% | 14.30% | 19.01% | 14.27% | 18.96% |
| Odd total | 66.76% | 50.00% | 66.51% | 50.00% | 66.53% |
| Regulation tie | 20.69% | — | 16.51% | — | 16.53% |

The parent models predict final totals directly and supply no separate regulation tie estimate. Of 579 games tied after regulation, 420 ended in overtime and 159 in a shootout. Even with a good prediction of odd totals, the simplified team model misses a substantial share of tied regulation scores. The mean remains high, 6.2774 and 6.2597 versus 6.1415 observed.

| Paired contrast | Mean | 95% interval | Omit one week range | Holm p |
|---|---:|---:|---:|---:|
| Expanding adjusted loss − parent | −0.06086 | −0.07221 to −0.04951 | −0.06268 to −0.05908 | <0.000001 |
| Prior-season adjusted loss − parent | −0.06086 | −0.07222 to −0.04950 | −0.06268 to −0.05909 | <0.000001 |
| Expanding six − observed | −0.49 pp | −1.69 to +0.71 | −0.63 to −0.27 | 1.000 |
| Prior-season six − observed | −0.49 pp | −1.69 to +0.71 | −0.63 to −0.27 | 1.000 |
| Expanding seven − observed | −0.36 pp | −1.77 to +1.04 | −0.62 to −0.17 | 1.000 |
| Prior-season seven − observed | −0.41 pp | −1.80 to +0.98 | −0.66 to −0.21 | 1.000 |

[Inference](../reproduction/nhl-2026-12-04/count_tie_tests.csv) uses game-level paired differences, intact weeks, game weighting, 75/74 variance adjustment, 74 t degrees of freedom, pointwise intervals and one six-test Holm family. Probability differences are in percentage points. The two variants share most inputs. Similar results are not independent replications. The four residual intervals include zero and do not demonstrate exact calibration.

[Season and phase results](../reproduction/nhl-2026-12-04/count_tie_metrics.csv) show reductions of about 0.0715 in 2024 and 0.0502 in 2025 for both methods. The 2023 descriptive reduction was 0.0755. Expanding improved by 0.06095 across 2,624 regular-season games and 0.05949 across 174 playoff games. Prior-season improved by 0.06096 and 0.05937 respectively. Individual playoff seasons span only 9–11 weeks and remain fragile.

## Evidence gates and next step

The [November 23 workbook](2026-12-29-nhl-count-distribution-results.md) has one accessible Drive revision, 123,239 bytes, modified November 23 at 13:48:51.794 UTC. Listing revisions with file ID 1Alkd3bvpfq9Uq3i_ffMNgzWVeLwgoVK4 returned no previous revision or continuation token. This does not establish completeness of other archives. Original dated v0.1 definitions, boundary conventions, missing-value dispatch, ordering and contemporaneous forecast receipts are still absent. Leave replay and dependent discovery blocked.

The [3:03:30 a.m. pregame check](2026-12-29-nhl-prospective-watch.md) found no new pair. Native holdout outcomes remain sealed. The [next protocol](2026-12-29-nhl-count-tie-market-protocol.md) compares the adjusted variants at existing verified Bovada thresholds. No promotion or changes to live probabilities, authorization, daily app, segments, tiers or sizing. No P&L or EV estimates.

## Reproduction

Run `python count_tie.py` from the [research directory](../reproduction/nhl-2026-12-04/count_tie.py). Two runs gave identical hashes for all three outputs. [Frozen predictions](../reproduction/nhl-2026-12-04/count_tie_predictions.csv) SHA-256 fa1d3878bca82c87f28dd709c5e0e35d4c4ff00a23691a6b037463c8198f2c78. The [independent check](../reproduction/nhl-2026-12-04/test_count_tie.py) convolves separate team probabilities, moves the tied score pairs, verifies means, calibration and probability mass, and recomputes scores, cluster intervals, week omissions and adjusted tests. All three checks passed with `python -m unittest test_count_tie -v`.

From repository root, `python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py"` passed 177 tests and `python -m unittest discover -s scripts/research -p "test_nhl*.py"` passed 34. Staged scope, local links, pregame ledger and `git diff --cached --check` passed. No analysis or test failures.
