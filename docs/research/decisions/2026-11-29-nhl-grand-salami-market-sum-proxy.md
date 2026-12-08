# NHL Plan A — Grand Salami regular-season market-sum proxy checkpoint

**Research date:** 2026-11-29. **Status:** reproducible exploratory result; **no production release or tier changes**. Supersedes no frozen authority. This file advances the independent Grand Salami and recency-weighting tracks in [Plan A](2026-11-29-nhl-plan-a.md).

## Source and provenance

Input: user research Library file \`NHL_GRAND_SALAMI_DAILY_HISTORY_V1.csv\`, SHA-256 \`bbb0a6944bae7c4993079d842c3d28732ff9e9e5ccec6ccfc68c1d67f99eae4e\` (UTF-8 BOM). **External, not checked into Git.** 1,077 daily slates across 2021–25. There are 850 regular-season daily slates; the remainder are postseason. For this study, retain regular season only, condition on a non-push outcome against \`sum_individual_totals\`, and use all past regular seasons to train each evaluation season. Evaluation non-push counts: 2022=182, 2023=168, 2024=173, 2025=169 (692 total). These match the original \`NHL_GRAND_SALAMI_WALKFORWARD_V1.csv\` population counts; **the model formulas are not claimed to replay V14 exactly**.

Prices/lines in the input are the sum of individual game totals with historical-source confidence weights; **they are not independently captured Grand Salami quotes**. It is impossible to infer actual Grand Salami ROI/EV/Kelly or prove an arbitrage from this data. The model-dependent reconstructed individual lines also do not establish independently wagerable prices.

## Predeclared research-only comparison

Run \`python docs/research/reproduction/nhl-gs-2026-11-29/compare_residual_models.py --input /path/to/NHL_GRAND_SALAMI_DAILY_HISTORY_V1.csv\`. Python standard library only. Train 2022 on 2021, 2023 on 2021–22, etc. All predictions are conditional Over probabilities on non-push slates, at \`sum_individual_totals\`. Candidate specifications:

- \`coinflip\`: 0.5.
- \`sumline_poisson\`: Poisson with mean equal to the sum of market individual totals, with exact integer-line push removal.
- \`pooled_empirical\`: confidence-weighted historical daily residual Over proportion.
- \`bucket_shrunk\`: confidence-weighted bucket proportion shrunk toward pooled empirical with alpha = sum(bucket weights)/(sum(bucket weights)+50).
- \`previous_season\`: historical empirical Over proportion using just the immediately previous regular season.
- \`time_decay_365d\`: pooled history with a 365.25-day half-life.

No parameters are fitted on evaluation-year outcomes. This is nevertheless **retrospective exploratory evidence**: these years and prior patterns have been inspected in past work, so they are not new untouched holdouts.

## Results: Brier score (lower is better)

| Model | 2022 (182) | 2023 (168) | 2024 (173) | 2025 (169) |
|---|---:|---:|---:|---:|
| Coinflip | 0.250000 | 0.250000 | 0.250000 | 0.250000 |
| Sumline Poisson | 0.254010 | 0.250812 | 0.250165 | **0.249128** |
| Pooled empirical | 0.230850 | 0.256982 | 0.258351 | 0.263760 |
| Bucket shrunk | **0.229132** | 0.255490 | 0.255747 | 0.263415 |
| Previous season | 0.230850 | 0.264418 | **0.250134** | 0.250880 |
| 365-day decay | 0.230561 | 0.260430 | 0.256875 | 0.257516 |

The observed non-push Over counts are 122/182 (67.0%) in 2022; 91/168 (54.2%) in 2023; 89/173 (51.4%) in 2024; 79/169 (46.7%) in 2025. Pooling 2022's Over-heavy residuals into later-season fits leaves models too Over-biased, explaining the deterioration. Previous-season-only weighting substantially reduces this bias in 2024–25, without establishing a repeatable edge.

The source's average confidence weight also varies by year (near 1.0 in 2022, ~0.5 in 2024), another reason to preserve line provenance. The original V14 saved walk-forward bucket Brier values differ slightly from this study's; an exact V13/V14 authority replay remains **open**. This is an independently specified proxy test, not evidence that original frozen rows changed.

## Research decision

**Do not promote** a revised Grand Salami probability model or betting tier from these results. Retain historical V13/V14 releases, current authority and Adjusted Kelly governance unchanged. Progress Plan A by (1) exact V14 code/parameter and period-scope recovery, (2) linked daily game-level goals, individual quoted market lines and actual Grand Salami line/price captures, (3) coherent sum-of-game count distribution and cross-game dependence testing at matched quote cutoffs, (4) season-forward calibration, uncertainty and positive-EV evaluation on real GS quotes.

All actual cash P&L requires matched reconciled Bovada transaction IDs, not the hypothetical market-sum proxy. No change to the daily betsheet implementation is requested or authorized.

## Verification

\`python -m unittest discover -s tests -p 'test_nhl_gs_research.py' -v\` — six standalone research tests for Poisson pushes, half-lines, source BOM handling, source validation, training chronology and future-leakage isolation passed in the isolated prototype checkout. Run the repository-wide CI separately on this PR. The private input is not available to GitHub Actions; re-run numeric comparisons locally with the named SHA-256 source.
