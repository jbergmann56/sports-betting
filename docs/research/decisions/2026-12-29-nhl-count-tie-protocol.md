# NHL final totals after tied regulation scores — historical protocol v1

December 29, 2026, 3:01 a.m. Central. Fixed after the [distribution comparison](2026-12-29-nhl-count-distribution-results.md) and descriptive finish counts. The historical sample is inspected. This is a new research specification and cannot change any approved probability.

## Hypothesis and fixed transformation

Does accounting for how ties are resolved improve the final count distribution while preserving each forecast mean? Use the locked NHL-COUNT-STRUCT-EXP-v1 and NHL-COUNT-STRUCT-ONE-v1 means in [these rates](../reproduction/nhl-2026-12-04/count_distribution_rates.csv), SHA-256 d12a5aadd7b451a8dadeca47fa6d97f493a6b71735d5a48b52ac8e8e6cab345d. Use the same official club results and no prices. Preserve the earlier training time boundary. Compare each transformed distribution only with its own Poisson parent. Name the variants NHL-COUNT-TIE-EXP-v1 and NHL-COUNT-TIE-ONE-v1.

For this diagnostic assume independent equal-rate regulation team counts. Conditional on n goals, the chance the scores are tied is zero for odd n and binomial(n,n/2)/2^n for even n, including one for n=0. Move that part of the regulation probability to n+1. Each tied game gains one official goal. Verify the observed one-goal finish margins and period labels in the official records. Equal rates are a simplifying assumption, not a fitted team forecast.

For a given original mean m solve for regulation mean r between m−1 and m satisfying r + exp(−r) I0(r) = m. The second term is the probability of a tie for independent Poisson team scores with rates r/2. Use the scaled modified Bessel function and a bracketed root solver. Compare with an independent summation. Keep all final probabilities nonnegative, with zero mass at zero and mean m. Check the mass and mean to 1e−10 using a tail bound. No fitted correction, truncation of observed scores or tuning.

## Locked evaluation

Cover 4,198 games with one record per physical game. Report 2023 descriptively, pool 2024 and 2025 for the primary family, and show per-season and regular-season versus playoff sensitivities. Preserve chronological enrollment and report any missing or impossible outcome. Report exact final count log loss, expected and observed frequencies at six and seven, expected regulation tie frequency versus actual OT/SO, and predicted versus observed odd totals. These describe final goals, not push rates or market performance.

Test six paired contrasts in one family. For each method, compare transformed minus parent exact log loss and transformed minus observed probability of exactly six and exactly seven goals. Use game-weighted means, Monday weeks, G/(G−1) variance correction, two-sided t intervals with G−1 degrees of freedom, Holm at 5%, and leave-one-week-out ranges. Use p=1 for nonestimable tests in adjustment only. Flag fewer than twelve blocks. Check arithmetic independently, including mass conservation, the preserved first moment, scores and uncertainty. Do not promote, reclassify, size, or evaluate live outcomes.
