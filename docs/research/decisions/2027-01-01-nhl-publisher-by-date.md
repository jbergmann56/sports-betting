# PuckCast and MomentumNHL disagreement across five NHL slates

**Most of the disagreement was specific to individual matchups.** Among 41 games, MomentumNHL’s displayed home probability averaged 0.60 percentage points below PuckCast. The average absolute difference was 3.82 points. After subtracting each date’s average difference, 93.55% of the original squared disagreement remained. Applying one adjustment to every game on a date would account for little of this sample’s disagreement. This comparison cannot tell which publisher was more accurate.

## Matched pregame sample

Followed the [previously recorded comparison](2027-01-01-nhl-kelly-ml-difference.md#next-comparison), SHA-256 0ffaff3a936f767a95a9e85cdf9ce7e3ec4fc6aba63658989152e7bf21e4efcc. Reopened the [Gambling cleanup and progress conversations and archived NHL Model](2026-12-29-nhl-original-training-sources.md). The historical V3 master and prior model training cohorts have no role in this comparison. The data are archived December 2026 publisher forecasts. No bookmaker prices or later model rebuilds were substituted.

- Replayed [MomentumNHL](2026-12-29-nhl-momentum-editions.md) from receipts, archived pages and official schedules. Used the first displayed home probability from nhl-poisson-v2.2. Excluded five later December 21 revisions. The separate pure probability is for sensitivity only.
- Replayed [PuckCast](2026-12-29-nhl-puckcast-editions.md) and matched the game-day edition by physical game ID, teams and UTC start. Excluded the 11 preliminary December 29 records in this comparison. Their original enrollment stays frozen. The archived methodology describes v2.0 en95+trend. Per-game model binaries and exact publisher training cutoffs remain unverified.
- Both pregame receipts preceded each start. The shortest lead was 66.32 minutes for MomentumNHL and 96.01 minutes for PuckCast. Different capture times may contribute to disagreement. These five dates were previously examined. No new holdout results, grading or accuracy claims.

## Calculation

For each game subtract PuckCast’s home probability from MomentumNHL’s and express the difference in percentage points. On each date the average squared difference equals the square of that date’s mean difference plus the population variance of its differences. Average these quantities using game counts or equal date weights. Divide the weighted variance by the weighted mean square to obtain the share remaining within dates. Squaring a daily mean includes any overall bias. It does not measure a causal effect of the date.

| December | Games | Mean difference, points | Mean square | Squared daily mean | Within-date variance | Within-date share |
|---|---:|---:|---:|---:|---:|---:|
| 19 | 9 | +1.17 | 15.025 | 1.379 | 13.645 | 90.82% |
| 20 | 9 | −1.65 | 15.311 | 2.726 | 12.585 | 82.19% |
| 21 | 5 | −0.47 | 21.035 | 0.221 | 20.815 | 98.95% |
| 28 | 7 | −1.14 | 21.016 | 1.290 | 19.726 | 93.86% |
| 29 | 11 | −0.90 | 31.112 | 0.808 | 30.303 | 97.40% |

Mean squares and variances are in squared percentage points. The root mean square difference below is in percentage points. Each omission drops every game on one date. The ranges describe sensitivity to five dates and have no confidence level.

| MomentumNHL field | Equal weight per | Root mean square | Mean square | Daily component | Within dates | Within share | Omission range |
|---|---|---:|---:|---:|---:|---:|---:|
| Display | Game | 4.600 | 21.159 | 1.365 | 19.794 | 93.55% | 91.04–95.69% |
| Display | Date | 4.550 | 20.700 | 1.285 | 19.415 | 93.79% | 92.24–95.81% |
| Pure | Game | 4.345 | 18.882 | 1.566 | 17.316 | 91.70% | 87.24–93.71% |
| Pure | Date | 4.249 | 18.052 | 1.524 | 16.527 | 91.56% | 88.51–93.83% |

**December 28 deserves separate treatment.** Only those seven games had populated MomentumNHL market fields. Switching from display to pure lowered the day’s mean square from 21.016 to 8.154 and the within-date share from 93.86% to 68.67%. Those games account for 96.4% of the pooled decline in mean square. Among the other 34 games, mean squares were 21.189 and 21.091 with within-date shares of 93.48% and 93.54%. Display rounding and publisher inputs both differ across versions. This cannot isolate the effect of a market input or establish independence from the market.

Only five date groups are available. The versions reuse games. No hypothesis family, fitted adjustments, selection or change to the Day-0 champion, betting authority, cash ledger or sizing. Preserve the native holdout seal and the original publisher records.

## Verification

All five pinned input tables reproduced from the underlying evidence. An independent check used exact fractions and summed squared differences over all unordered pairs of games within each day, divided by the square of that day’s game count. It recovered the within-date population variance and matched all 170 summary quantities across 34 rows to within 1e−20. [Run report and commands](2026-12-29-nhl-prospective-watch.md#january-1-publisher-disagreement-by-date). SHA-256 uses LF for repository text.

- [MomentumNHL editions](../reproduction/nhl-2026-12-04/momentum_editions.csv) dec4fb0730c526f3fd36e38a50aa5e89467316ff52e0f8cee13d5233aaefa618
- [MomentumNHL receipts](../reproduction/nhl-2026-12-04/momentum_sources.csv) 56a32a268435309cbf131169e985df5fabee7c2693448721e8531b9ecfe7742e
- [PuckCast editions](../reproduction/nhl-2026-12-04/puckcast_edition_audit.csv) 48b5b6a638e2e6b7f2cf7ed11a24036c04fd44e66b2f8df53e05eb7f5904503d
- [PuckCast receipts](../reproduction/nhl-2026-12-04/puckcast_edition_sources.csv) 36525c13968cf35e60d413ae0978ccce54b9a18547e6dc658cef8b4f763a47c8
- [December 29 game day](../reproduction/nhl-2026-12-04/puckcast_dec29_gameday_ml.csv) e8e0e50c8e5c5e184b9bee40c7eb58a3e283255a7ca744fe4e8a82ee902b172c
- [Calculation](../reproduction/nhl-2026-12-04/publisher_by_date.py) 59ce71cc6e0bcede93ac6afc729baeea2bb1d8d3f342e961da8dca4bf0632658
- [Tests](../reproduction/nhl-2026-12-04/test_publisher_by_date.py) 385e568dc1cd536b80b0fc6df9ef55b568fa92b8d31c74c0047bcd632e5c1fe7
- [Weighted results](../reproduction/nhl-2026-12-04/publisher_by_date.csv) 30d19418a833151b824a3ad13e4ffcc41fb0357b75c0be810236db2b4c9372c1
- [Dates](../reproduction/nhl-2026-12-04/publisher_by_date_days.csv) 8c73f937a04a254a667716d642ecce0ded2377d14d5002a07e00f76f8ec7ddb3
- [Omissions](../reproduction/nhl-2026-12-04/publisher_by_date_cuts.csv) b743d8595e710d0c15554ea40c344274e1c2f079aac404443d42703aa01ed060

## Next comparison

For the same 41 games, separate within-date variance into differences in the shape and spread of each publisher’s probabilities and differences in the ordering of games. Center each publisher’s probabilities by its own daily mean. Compare the original squared differences of centered probabilities with the minimum achieved by sorting each day’s two centered lists independently and matching ranks. The excess over this minimum measures the contribution of ordering. Keep physical game matches intact in the primary calculation. Report both fields, equal game and date weights, date omissions and December 28 separately. No outcome grading, fitting or selection.
