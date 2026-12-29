# NHL Grand Salami totals bias and dependence protocol v1

December 29, 2026, 3:43 a.m. Central. Prespecified follow-up to [456 historical slates](2026-12-29-nhl-gs-count-results.md). Prior observations include tail imbalance and a negative average cross-game term. The same outcomes have been examined. This is exploratory, with no independent holdout or selection of a betting model.

## Fixed data and definitions

Consult the [historical Gambling conversations and training source map](2026-12-29-nhl-original-training-sources.md). Reproduce the [date ledger](../reproduction/nhl-2026-12-04/gs_count_dates.csv), SHA-256 2525b099d70e33fda8fb819d66cdc528cc29ea75445492122c60565dec8066d7, score comparisons and [timing screen](../reproduction/nhl-2026-12-04/gs_count_clock.csv). Keep all 2,798 games on 456 dates, both phases and original 2024 development and inspected 2025 holdout roles. Use only NHL-COUNT-TIE-EXP-v1. Official scoring convention, feature cutoffs and season-forward fits remain unchanged. Use 2023 only as history. No quote or settlement claims.

For each slate take signed game errors e = expected minus observed, game variances v and V = sum(v). Retain one-game dates. For each date compute the following four quantities.

1. Mean bias in slate goals, sum(e).
2. Relative aggregate squared error, sum(e)^2 / V − 1.
3. Individual contribution, sum(e^2) / V − 1.
4. Cross-game contribution, (sum(e)^2 − sum(e^2)) / V.

Verify (2) equals (3) plus (4) independently with unordered pair products. All four primary means are equally weighted over dates. One Holm family at 5% against zero, paired dates kept intact in Monday calendar weeks with G/(G−1) variance adjustment, two-sided t intervals and leave-one-week-out ranges. Assign p=1 for adjustment only when not estimable. Flag fewer than 12 weeks.

## Sensitivity and limits

Show descriptive results by season, regular/playoff and 1–3, 4–7, 8+ game slates. For each evaluated season, subtract from each game error the average per-game signed error in the preceding completed season (all phases), with no same-season estimates. Report both prior offsets, recomputed decomposition and sign changes descriptively only. Compare against unadjusted results. This diagnostic changes no forecast or production probability. Dependence, shared bias and omitted variables can affect cross-products. Do not infer a portfolio covariance structure or Kelly inputs. Preserve the live holdout, frozen releases and v0.1 block.
