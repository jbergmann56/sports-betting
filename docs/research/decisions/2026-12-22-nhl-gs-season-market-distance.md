# Season sensitivity of Grand Salami totals agreement with archived prices

Base 9d88ac0ded43a2c824fddda2229ad7e965a53031. On eight previously examined regular-season boards, which reconstructed distribution lay closest to the bookmaker varied by season. The Poisson comparator had the smallest mean discrepancy in 2023–24, and the parity comparator had the smallest in 2024–25. The prices establish a reference distribution. Measuring predictive accuracy requires separately eligible outcomes.

| Method | 2023–24 (4 dates) | 2024–25 (4 dates) | All 8 | Range omitting one date |
|---|---:|---:|---:|---:|
| Market-sum Poisson | .0038987 | .0053531 | .0046259 | .0040292–.0051785 |
| Integer split | .0059469 | .0038608 | .0049039 | .0030253–.0055966 |
| Parity | .0058258 | .0038350 | .0048304 | .0030511–.0054928 |
| V14 reference | .0061807 | .0041761 | .0051784 | .0033058–.0058789 |

Reproduce from the [40-row forecast panel](../reproduction/nhl-2026-12-04/gs_direct_forecast_comparison.csv), LF-normalized SHA-256 507ef9e128b735900d7801c59fa0ce4b30b141de9bcd880d3ca68ed367a7a31b. Require one row per date and method and training cutoff before the slate. For each method and date compute half the sum of squared differences from the market's normalized Over and Under probabilities. This equals the excess expected normalized ranked probability score if the market distribution generates the result. It preserves the archived V14 push mass. Average equally by date, separately for each of the two seasons and pooled. Drop each entire date from the pooled set once and report the minimum and maximum seven-date means.

All eight direct totals are half lines. No realized outcome, inferred settlement, holdout or tier assignment enters this calculation. These eight selected boards cannot determine model superiority or calibrate a whole-number push probability. Further evidence needs independently dated direct-line forecasts, including integer totals, and confirmed settlement conventions. The December 22 Drive filename check again found only the two previously inspected folders. Six Grand Salami and 34 NHL research tests passed via unittest discovery in tests (*salami*.py) and scripts/research (test_nhl*.py).
