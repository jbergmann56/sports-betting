# November benchmark comparator identity and historical training overlap

Base 5304c81525f948707d4cb704f709f2440d244b63 on PR #80. Inside the November 17 package the October 27 rollout has SHA-256 c6fadc43611f616b348b8e03983606901cca043d66277f045c00da50ba978e91, identical to the original previously recovered in the [Grand Salami authority audit](../../sports/nhl-grand-salami-recovery.md). The embedded V13 ZIP likewise matches the earlier 956ba6277040d78b9b88247c41db17dc80fed8cd80ce852efb7698c90d521f91. This establishes identical archives across the two recovery routes.

The benchmark builder loads the rollout's day0_production.py and DAY0_2026_27_FROZEN_SEGMENT_PARAMETERS.json. The latter names NHL_DAY0_THREE_MARKET_K200_PRIOR_THROUGH_2025, created October 26 at 23:41:48 UTC. Verified implementation SHA-256 ae1f9c5bf3b26deb5b421a235c14bbb28a259429edfa198db422f05265107579 and controls SHA-256 4b6119a04f2b4129b4fda4e3511d5c5b3dc9b083ed5368cf2d52c42a28be8b15 against the embedded artifacts. Its 22 coefficient groups (eight ML, eight PL, six OU) matched the archived training-row counts in every group. The separate NHL_OU_V13_SEGMENT_REGISTRY.csv contains three totals rules associated with NHL-OU-DAY0-AUTH-V5-2026-10-08. Neither file supplies the original v0.1 router or an identity link to its freeze.

| Historical quote season | Selected game IDs in the Day-0 training controls | Selected game IDs |
|---|---:|---:|
| 2022–23 | 20 | 21 |
| 2023–24 | 82 | 90 |
| 2024–25 | 87 | 92 |

The 20,470 control rows represent 6,111 distinct games, with season endings 2021 through 2025. Across the three seasons, 189 of 203 verified quote games appear in this release's training controls. Matching a game ID establishes game-level exposure, without establishing that the same side, price or bookmaker was used. Excluding the 14 nonmatching IDs from this statement confers no holdout status on them. The 2024–25 season predates the cutoff of this comparator. A fresh evaluation requires a model frozen before the evaluation period or prospectively locked later forecasts. This finding concerns this specific release and leaves the original-registry-first replay gate intact.

Run the [identity and overlap verifier](../reproduction/nhl-2026-12-04/november_rollout_lineage.py) with the original November 17 ZIP path. It checks archive identity, joins exact game IDs and verifies group counts. No price, outcome, profitability or holdout score was used. All 28 NHL research tests passed. Broader-suite exceptions remain recorded separately. No new tier or authorization follows.
