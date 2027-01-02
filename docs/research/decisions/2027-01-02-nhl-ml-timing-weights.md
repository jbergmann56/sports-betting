# Moneyline comparison after excluding December 19

**PuckCast moved from a near tie with Day-0 to lower error when the nine games with uncertain native completion times were omitted.** The difference changed sign before any team appearances were recounted. MomentumNHL led on both measures and Week 8 trailed Day-0 under each weighting method. This check cannot distinguish a timing effect from differences in the games played on those dates.

## Results

Mean paired loss minus Day-0's loss on the recorded away win, with one observation per physical game. A negative difference favors the comparator. Brier uses squared error and log loss uses natural logarithms.

| Comparator | Loss | Original 22, equal teams | 13, equal games | 13, original weights rescaled | 13, teams recounted |
|---|---|---:|---:|---:|---:|
| Week 8 Structural | Brier | +.010745 | +.011063 | +.011557 | +.011864 |
| Week 8 Structural | Log | +.024651 | +.027074 | +.027503 | +.028877 |
| PuckCast | Brier | +.000008 | −.005636 | −.005048 | −.007182 |
| PuckCast | Log | +.000676 | −.011923 | −.010173 | −.015048 |
| MomentumNHL | Brier | −.005693 | −.010077 | −.007814 | −.010907 |
| MomentumNHL | Log | −.011008 | −.021415 | −.016425 | −.023128 |

Followed the [planned comparison](2027-01-02-nhl-ml-team-weights.md#next-comparison). The retained fixtures account for 18/29 of the original equal-team weight. Rescaling by 29/18 preserves their relative weights. Recounting appearances gives each of the 25 remaining teams an equal contribution. Philadelphia plays twice, so each of its games receives 6% and each other game 8%. Equal game weights give each 1/13.

Of PuckCast's 0.007190 reduction in relative Brier error, 0.005056 came from restricting coverage and 0.002134 from recounting. For MomentumNHL the corresponding reductions were 0.002121 and 0.003093. The three analyses share the same games. Two date clusters cannot support a reliable confidence interval. No significance tests, multiple-testing selection, new fit or independent validation. No verified bookmaker price enters the comparison, so market-relative calibration and P&L are outside its scope. Keep authority and sizing unchanged.

## Evidence and chronology

January 2, 2027, 09:29–09:31 Central. PR #80 base c19f3ed9ea5bd909e421224913b8cb578f42eab1. Replayed the [88 source records](../reproduction/nhl-2026-12-04/side_audit.csv), SHA-256 b29bb3b96c3c2db9ce8be14560a05a86f9984f776d26d37d9f935c0407bad236. The [source audit](2027-01-01-nhl-side-audit.md#evidence-and-gaps) preserves release names, source hashes and timestamps.

- NHL-ML-DAY0-V1-2026-10-25 and Week 8 Structural (Legacy SegmentChampion research). December 19, 2026 has a run start only. Use eight games on December 20 and five on December 21 with pregame captures at 13:55:25 and 16:04:29 UTC respectively, with 575 and 584 prior finals. Ottawa at Chicago remains excluded for missing native forecasts. Native original JSON and exact training cutoffs remain unavailable.
- PuckCast GAME_DAY and MomentumNHL nhl-poisson-v2.2 displayed pregame probabilities retain their separate receipts. No revised forecasts or current holdout outcomes were used.
- Consulted [Cleanup NHL Dataset Modeling, Continue NHL Model Progress and archived NHL Model](2026-12-29-nhl-original-training-sources.md). Reverified the direct V3 ZIP and master hashes and cohort counts. The 5,153 development games include six ineligible rows and all 1,398 original holdout games are ML eligible. Those cohorts, later rebuilds and the archived Grand Salami work remain separate from these already graded forecasts.

## Reproduction

From docs/research/reproduction/nhl-2026-12-04. The first test compared floating point thirds exactly. After correcting the test to 15 decimal places, all four focused tests and [1,384 scoped checks](2026-12-29-nhl-prospective-watch.md#january-2-moneyline-timing-sensitivity) passed. Checked the restricted weights, date counts, altered input rejection, separate per-team averages and additive changes.

~~~powershell
python -m unittest -q test_ml_timing_weights
python -c "import ml_timing_weights as mt; from pathlib import Path; mt.reproduce(Path.home()/'Documents/ChatGPT/Gambling/outputs')"
~~~

| Artifact | SHA-256 with LF line endings |
|---|---|
| [Method](../reproduction/nhl-2026-12-04/ml_timing_weights.py) | 146eb4ca9979cd5ba36ace4bcad7bf1b46f771cacb4bb8b28957c55748ed4f5a |
| [Tests](../reproduction/nhl-2026-12-04/test_ml_timing_weights.py) | b55e080557ab6756511de7dd9aac1971d60c622189252001eb233b3ddb8d6a81 |
| [Game weights](../reproduction/nhl-2026-12-04/ml_timing_weights.csv) | b37abfd4c090ce5f40cd2ee5fe58d10f74c58d9773b8e6f52ff444669377606a |
| [Six paired comparisons](../reproduction/nhl-2026-12-04/ml_timing_weights_summary.csv) | 97c7887c022049447957c7f4c263fe42944c545c430f0337591e3c5fe6c5bda4 |

## Next step

Audit whether the same 13 games have archived pregame Bovada main moneylines with both sides, exact event and quote IDs, retrieval times, source URL and full response hashes. Check prior work first. Report eligibility and timing relative to the four forecasts before considering a market benchmark. Keep missing coverage explicit.
