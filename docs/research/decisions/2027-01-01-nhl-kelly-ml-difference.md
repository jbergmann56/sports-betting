# Did Anchor’s differences from Bovada explain the reversal across seasons?

**The reversal was already present in normalized Bovada prices.** Giving each of the 539 overlapping game pairs equal weight, the gap between seasons in the average product of Anchor errors was 0.03252. The market gap was 0.03238. Anchor’s differences from Bovada added just 0.00014. Giving every date equal weight changed the contribution to −0.01228. Neither weighting supports using this historical pattern for portfolio sizing.

## What the comparison measures

Followed the [previously recorded plan](2027-01-01-nhl-kelly-pair-weights.md#next-comparison), SHA-256 99590a2b3b340fd2161f72d9b62231a0114ed8550588643b7470ff5d2ef65014. For each game let m be the home-win indicator minus the normalized Bovada probability. Let d be the Bovada probability minus Anchor_probability. Anchor’s error is m + d. For two different games i and j, the difference in error products is

    Anchor product − Bovada product = (m_i d_j + m_j d_i) + d_i d_j

The first term combines each game’s market error with the forecast difference in the other game. The second uses forecasts alone. The decomposition cancels the shared product of outcomes. The first term still depends on results, so this cannot identify a causal mechanism or separate common shocks from forecasting error. A negative difference has no direct interpretation as better calibration or profit.

The seasonal gap below subtracts the 2024–25 estimate from 2023–24. Columns may differ slightly due to rounding.

| Weight | Scope | Market gap | Mixed terms | Forecasts alone | Anchor minus market | Anchor gap |
|---|---|---:|---:|---:|---:|---:|
| Pair | All dates | +0.032382 | −0.000015 | +0.000150 | +0.000135 | +0.032517 |
| Pair | Regular | +0.028943 | +0.000193 | +0.000182 | +0.000374 | +0.029317 |
| Date | All dates | +0.146616 | −0.011638 | −0.000638 | −0.012276 | +0.134340 |
| Date | Regular | +0.053441 | −0.007599 | +0.000252 | −0.007347 | +0.046094 |

The small difference under pair weights comes from similar contributions in both seasons. Across all dates Anchor minus Bovada averaged −0.001194 in development and −0.001329 in the historical test. With dates weighted equally these were −0.010096 and +0.002180. In the test season the two May playoff dates shared a capture and together accounted for only two pairs out of 295. Removing that group moved the equal-date estimate to −0.001098.

## Sensitivity and limitations

Each row shows the full estimate of Anchor minus Bovada and its range after omitting one group of dates linked by a shared response. The date calculation gives equal weight to each date’s average. The pair calculation weights those averages by the number of eligible pairs.

| Season | Scope | Dates | Pairs | Groups | By date | Omission range | By pair | Omission range |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| 2023–24 | All | 8 | 244 | 8 | −0.010096 | −0.012469 to −0.006333 | −0.001194 | −0.004817 to +0.001541 |
| 2023–24 | Regular | 6 | 242 | 6 | −0.008445 | −0.011438 to −0.002847 | −0.001080 | −0.004692 to +0.001709 |
| 2024–25 | All | 11 | 295 | 9 | +0.002180 | −0.001098 to +0.004176 | −0.001329 | −0.002868 to −0.000118 |
| 2024–25 | Regular | 9 | 293 | 8 | −0.001098 | −0.002915 to +0.000803 | −0.001454 | −0.003064 to −0.000277 |

The pair-weighted difference changed sign in two of eight full-season omissions in 2023–24. In 2024–25 all nine remained negative. The forecast-only pair contribution crossed zero in both seasons under omission. Games recur across pairs and the regular-season views reuse most observations. The 31 omissions measure sensitivity, without confidence levels, hypothesis testing, model search or changes in authority. Joint uncertainty and the [approved Adjusted Kelly inputs](2026-12-30-nhl-kelly-inputs-results.md) remain unresolved.

## Evidence and verification

Reopened [Cleanup NHL Dataset Modeling, Continue NHL Model Progress and archived NHL Model](2026-12-29-nhl-original-training-sources.md). Replayed the historical NHL-ML-DIRECT-V3-2026-10-07 master, source captures and the [prior sample](2027-01-01-nhl-kelly-pair-weights.md#sources-and-checks). Anchor fits end in 2023 for development and 2024 for the previously inspected 2024–25 holdout. No later rebuild entered. The two archived Bovada prices were normalized proportionally and checked against individual start cutoffs. The original forecast issuance times relative to the prices remain unverified.

Of 202 scheduled games, 39 lacked verified moneylines and 30 priced games lacked both start groups on their date. Colorado at Utah was the only one of the remaining 133 games without a partner in the same response and date. This left 58 eligible games in development and 74 in the historical test. Each unordered pair was counted once. No native holdout outcomes or cash results entered the study.

A separate calculation used the product of sums less the sum of same-game products for the mixed terms. For each other product it used half the squared sum less half the sum of squares within each date and capture. This reproduced 350 aggregate and 170 daily values within 1e−12. All three prior tables were checked against their hashes. [Run report and commands](2026-12-29-nhl-prospective-watch.md#january-1-anchor-and-market-differences). SHA-256 uses LF for repository text.

- [Selected contracts](../reproduction/nhl-2026-12-04/anchor_market_pairs.csv) 79b2cf2195be4d63db9059fd9b5711ac36a136b6863b4018a50c34f2ac8cb419
- [Calculation](../reproduction/nhl-2026-12-04/kelly_ml_difference.py) 97fb848b20e2ac2971a37797d923d98ccc62c5d15a9a43264dd925dd1b043d65
- [Fixtures](../reproduction/nhl-2026-12-04/test_kelly_ml_difference.py) fd76f7509c273626ca72a1efb59c51f7835ea8c80b9232296b4e8ff918b86230
- [Season estimates](../reproduction/nhl-2026-12-04/kelly_ml_difference.csv) 160de320861026275c7e3c396adc826b22cedfc835e8750ae669475b426f7193
- [Daily contributions](../reproduction/nhl-2026-12-04/kelly_ml_difference_days.csv) 4c433db694c8bbdac9894dcca42fcf38b32c10070ee605ff0672b507eb06729c
- [Group omissions](../reproduction/nhl-2026-12-04/kelly_ml_difference_cuts.csv) 325e574ed7b17429d8f7cbb3cfc588ccea1bcbaf29567b7e2ff74c32d864a184

## Next comparison

Use the [41 matched pregame forecasts](2026-12-29-nhl-momentum-editions.md) from December 19, 20, 21, 28 and 29. Compare first displayed MomentumNHL home probability minus game-day PuckCast. Decompose mean squared disagreement into the weighted squared daily mean and the within-date variance using population denominators. Report by date, pooled per game and equally per date. Omit each date, report December 28 separately for its market fields, and repeat with the publisher’s pure probability for sensitivity. Check original receipts and exact game IDs. No outcomes, fitting, grading changes, winner selection or claims of independence.
