# V13 aggregate margin bias and residual dependence, protocol v1

December 29, 2026, 1:38 a.m. Central. [The primary margin comparison](2026-12-29-nhl-gs-margin-results.md) found a positive average home margin error. This follow-up is exploratory and uses that same previously examined historical season. The [prior structural analysis](2026-12-20-nhl-gs-margin-residual-dependence.md) evaluated a different model. The present calculation conditions the per-game mean and variance on the original V13 away moneyline bins.

Reopen the [original sources](2026-12-29-nhl-original-training-sources.md), reproduce the exact [178-date protocol](2026-12-29-nhl-gs-margin-protocol.md), validate both clubs' finals, the stored ledger and all three earlier tests. Fit unchanged on 2,621 games ending in 2023 and 2024. Include all 1,312 games in the season ending 2025. Use one observation per league date, retain single-game dates with zero cross-game term and all official goals. No training updates or price substitutions.

For each game compute the home margin mean and variance of its smoothed V13 histogram. Let e be the observed minus expected home margin and V the sum of game variances on a date. Require positive V. Predeclare three two-sided tests of date-level means against zero.

1. Bias in goals, sum of e.
2. Relative aggregate squared error minus one, (sum of e)^2 / V - 1.
3. Cross-game contribution, ((sum of e)^2 - sum of e^2) / V.

Verify the last term by summing twice the pair products independently. Report the average individual contribution sum of e^2 / V and check the decomposition. Check means and variances against the convolved distribution. Separately summarize the pooled comparator under identical inputs and calculate leave-one-week-out ranges for all three V13 means. Use 28 Monday-start calendar-week clusters, centered sums with G/(G-1) variance correction, pointwise t intervals and Holm adjustment over the three V13 tests using the previous protocol's inference gates. Summarize the pooled comparator descriptively. No extra subgroups or tests.

Residual products combine dependence with shared errors in the means. Neither those products nor interval coverage can establish the true covariance or support a Kelly adjustment. The historical prices remain unverified at the first start. No prospective outcomes, contract grading, discovery, production changes or sizing.
