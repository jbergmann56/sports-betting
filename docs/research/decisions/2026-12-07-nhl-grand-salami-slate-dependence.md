# NHL Grand Salami game-to-game dependence

December 7, 2026. Research only. This closes the first descriptive dependence
check for the Grand Salami aggregate-total work; it does not close the price,
authority, or promotion gates.

## Frozen inputs and chronology

- Authority IDs: NHL-MODEL-AUTHORITY-V13-2026-10-08 and
  NHL-OU-DAY0-AUTH-V5-2026-10-08.
- Frozen source archive: NHL_DAY0_CHAMPION_AUTHORITY_V13_PACKAGE.zip,
  SHA-256 956ba6277040d78b9b88247c41db17dc80fed8cd80ce852efb7698c90d521f91.
- CSV member: NHL_DB_DAY0_MARKET_COMPLETE_AUTH_V13.csv,
  SHA-256 ae2b264667e91ea1fc16e2b35ca9f840ff8624750cd6d84bc5f65ee10ae5df12.
- Outcomes: 6,551 unique game IDs, January 13, 2021 through June 17, 2025;
  every result_source is NHL API via SportsDataverse. The analyzed fields are
  total_goals and saved day0_structural_total_forecast.
- The package marks season ends 2021–24 as development and 2025 as
  holdout_2025. The 2025 outcomes have appeared in prior research, so this
  is not a newly untouched holdout. Forecast completion time is not pinned
  against game start; the dependence result is descriptive only.
- Scope: 6,116 regular-season games retained; 435 playoff games excluded;
  no regular-season forecast was missing; no quote, price, wager, or P&L field
  was read. Single-game dates remain in the seasonal centering step and add
  no same-date game pairs.

## Method and results

For each regular-season game, residual = official total goals minus the saved
V13 structural total forecast. Center residuals by season to isolate
within-season common slate movement from seasonal forecast bias. For each
multi-game calendar date, calculate residual cross-products for every
unordered game pair. The reported dependence estimate is the mean same-date
pair cross-product divided by the mean squared centered residual among games
on multi-game dates. Percentile 95% intervals resample whole calendar dates
with replacement within season (4,000 replicates; deterministic seed
20261207 plus the season-specific offset). They are descriptive and not
multiplicity adjusted.

| Season end | Games | Multi-game dates | Same-date pairs | Mean residual | Residual correlation (95% date-block interval) |
|---:|---:|---:|---:|---:|---:|
| 2021 | 868 | 118 | 3,239 | +0.035 | -0.0222 [-0.0460, +0.0042] |
| 2022 | 1,312 | 180 | 5,024 | +0.673 | +0.0202 [-0.0118, +0.0523] |
| 2023 | 1,312 | 174 | 5,585 | +0.111 | -0.0139 [-0.0355, +0.0090] |
| 2024 | 1,312 | 176 | 5,716 | -0.076 | -0.0089 [-0.0321, +0.0151] |
| 2025 | 1,312 | 169 | 5,563 | -0.118 | -0.0040 [-0.0266, +0.0202] |

The season-stratified 2021–24 development estimate is -0.0042 across 4,804
games, 676 dates, and 19,564 pairs (95% interval [-0.0183, +0.0084]). The
package-labeled 2025 estimate is -0.0040 across 1,312 games, 178 dates, and
5,563 pairs (95% interval [-0.0277, +0.0199]). Every annual and pooled
interval crosses zero. The 2022 mean residual (+0.673 goals) indicates
season-level forecast bias; centering removes that bias from the dependence
statistic and does not propose a correction.

The estimates show no stable positive or negative same-date residual
dependence in this artifact. They do not establish independence: the intervals
still allow small correlations, and this one residual statistic does not
validate the tails of a Grand Salami total distribution. No dependence
correction, model change, tier, EV, ROI, P&L, or Kelly conclusion follows.

## Reproduction and remaining gates

The read-only runner is
docs/research/reproduction/nhl-2026-12-04/gs_slate_dependence.py. It verifies
the ZIP and CSV member hashes before parsing, requires unique IDs and the
declared official result source, and emits the same analysis as JSON. Reproduce
with:

python docs/research/reproduction/nhl-2026-12-04/gs_slate_dependence.py PATH_TO_NHL_DAY0_CHAMPION_AUTHORITY_V13_PACKAGE.zip
python -m unittest tests.test_nhl_gs_slate_dependence -v

The four focused regression tests pass locally; the hash-pinned run uses 4,000
date-block bootstrap replicates. Historical Grand Salami lines and prices are
still unavailable for a verified cohort. Exact V14 scorer recovery, matched
contemporaneous aggregate moneyline/spread/totals quotes, original v0.1
registry recovery, prospective forecast-time evidence, and the approved joint
Adjusted Kelly uncertainty model remain open. No V13/V14 or production
authority, probability, tier, betsheet, wager, or actual P&L changed.
