# Grand Salami home wins on decisive dates

**December 31, 2026 Central · historical research · NHL-GS-MARGIN-2Y-v1.** Grouping games by away win probability reduced squared prediction error in all three seasons. The average forecast missed in opposite directions in the first and last seasons. Keep the grouped method as a research comparator. Do not apply a single adjustment to the home-win probability.

## Decision evidence

Across 507 decisive dates, home teams won the aggregate on 299 (58.97%). The grouped forecast averaged 59.88% and the pooled benchmark 59.07%. The pooled average was closer, yet it made larger errors across individual dates. Brier scores were 0.225964 grouped and 0.241621 pooled, weighting each date equally. Lower is better.

| Season | Home wins / decisive | Observed | Grouped mean | Bias, points | Pooled mean | Bias, points | Grouped Brier | Pooled Brier |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 2022–23 | 91 / 164 | 55.49% | 62.32% | +6.84 | 60.44% | +4.96 | 0.228902 | 0.246995 |
| 2023–24 | 100 / 174 | 57.47% | 58.32% | +0.85 | 58.52% | +1.05 | 0.226164 | 0.245018 |
| 2024–25 | 108 / 169 | 63.91% | 59.12% | −4.79 | 58.31% | −5.59 | 0.222907 | 0.232907 |

Bias is mean forecast minus observed frequency. Each Brier score equals squared mean bias plus the average squared deviation of the forecast errors around their own mean. The latter includes variation in results and forecast quality. It cannot isolate calibration across the entire probability range.

| Season | Brier difference | Squared bias contribution | Centered contribution | Brier difference after omitting one week | Grouped bias range, points |
|---|---:|---:|---:|---|---|
| 2022–23 | −0.018094 | +0.002218 | −0.020311 | −0.020944 to −0.016264 | +5.40 to +8.21 |
| 2023–24 | −0.018854 | −0.000037 | −0.018817 | −0.020485 to −0.016501 | −0.52 to +2.44 |
| 2024–25 | −0.010000 | −0.000833 | −0.009167 | −0.011789 to −0.006893 | −6.07 to −3.38 |

Every difference is grouped minus pooled, calculated before rounding. The centered contribution favored grouping after each of 84 weekly omissions. The 2022–23 mean bias actually worsened with grouping. The 2024–25 gain was smaller and the direction of average error reversed. The overlapping Monday-week omissions describe sensitivity. They have no assigned confidence level. Training seasons overlap. No significance tests or search over models or thresholds were performed.

## What was replayed

Followed the [locked comparison](2026-12-31-nhl-gs-tie-seasons-results.md#next-winner-calibration-check), SHA-256 2ed9f342d51534da5cce79a15d4967728df767d931d766bfe2f6d6945451bb0b. Used the stored edition, five fixed groups and 100 pooled observations per group. The benchmark ignores groups. Both use exactly the same two earlier seasons. Rebuilt the same weights without retuning. Convolved home-minus-away margins with integer arithmetic and divided positive mass by all nonzero mass. Excluded the 29 tied dates only from the conditional winner comparison.

| Season | Original role | Prior regular season games | Last training date | Games on complete dates | Dates / ties |
|---|---|---:|---|---:|---:|
| 2022–23 | Development | 2,178 | 2022-05-01 | 1,299 | 177 / 13 |
| 2023–24 | Development | 2,623 | 2023-04-14 | 1,300 | 181 / 7 |
| 2024–25 | Previously inspected holdout | 2,621 | 2024-04-18 | 1,312 | 178 / 9 |

The missing-moneyline rule excluded 25 games on December 17, 2022, January 18 and March 29, 2024. No postseason dates. These are historical season-forward reconstructions. None supplies fresh independent validation. Only the last period matches the previous V13 reconstruction. Reopened the Gambling project's [Cleanup NHL Dataset Modeling](https://chatgpt.com/c/6ac3c3ed-89fc-83ea-9ed1-6499f435de94) and [Continue NHL Model Progress](https://chatgpt.com/c/6ac676b4-1c2c-83e9-a231-0e371361862f) plus the [archived NHL Model](https://chatgpt.com/c/6ada20ea-b618-83ea-8368-8467abee1f54). Followed the [source guide](2026-12-29-nhl-original-training-sources.md). The cleanup title is the closest match found. V14 recovery claims remain separate.

Replayed the [historical sources](../reproduction/nhl-2026-12-04/gs_earlier.py) including direct V3, October V13, earlier closing inputs and six Seattle derivations. Retained the [known source limitations](2026-12-29-nhl-gs-window-results.md), including the shortened first training season, orientation and boundary flags and SportsbookReview opening fallbacks. Input availability at first puck drop remains unverified. No authenticated aggregate Bovada prices, cash returns, settlement inference, model promotion or sizing approval. The prospective December and January outcomes remain sealed.

## Reproduction

The [calculation](../reproduction/nhl-2026-12-04/gs_winner_calibration.py) checks the historical daily tie probabilities, both conditional losses per decisive date, the season summaries and each weekly omission within 1e−12. An independent check used population variance of signed errors and mean squared errors to verify all 87 summaries. The conditional log loss differences are −0.03873114, −0.04043745 and −0.01976210. The prior narrative rounded the middle value to −0.040438. The archived CSV and this replay agree on −0.0404374500, which rounds to −0.040437 at six decimals. No prior file changed.

SHA-256 values below use LF. The [run report](2026-12-29-nhl-prospective-watch.md#december-31-decisive-date-calibration) records commands and verification.

- Calculation 1edce3953d0b0d13e3e7d2c86dfddc0ced684c1b8bdccca597b140a5790a1286
- [Tests](../reproduction/nhl-2026-12-04/test_gs_winner_calibration.py) e39c44860e3335c3248e6e598d112499afe1bc891e39a67279027e35c9799a0c
- [Season results](../reproduction/nhl-2026-12-04/gs_winner_calibration.csv) bf1e9a9946e5028090d47b6fdb2e0302c8dacc072081ce16885c26083aa6158c
- [Weekly omissions](../reproduction/nhl-2026-12-04/gs_winner_calibration_weeks.csv) 3d328fdd2ad412553edc92ca88379c2b7a6456fdbeda2c17f9dabb6f77b8860d
- [Decisive dates](../reproduction/nhl-2026-12-04/gs_winner_calibration_days.csv) 2204b5f6dbf45699a920fb8f8555767d0582d270f993c30269f8b91c1550376f

## Next comparison

On these same 507 dates, compare the two forecasts with the home-win frequency on decisive dates from the previous two complete training seasons, fixed before each evaluation season. Use the same game eligibility and full-slate exclusions, with a separate record of all skipped dates. Verify a constant benchmark uses no evaluation outcomes. Report mean bias, Brier and log loss by season and all 84 weekly omissions. No parameter search, significance testing or release change.
