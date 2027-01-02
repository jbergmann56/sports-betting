# How much did later games contribute to Grand Salami accuracy?

**Later games accounted for 68.3% of games and 95.9% of the historical Brier improvement over pooling every game.** Their share of the log-loss improvement was 96.0%. Across 507 decisive dates, using game-specific information for later games alone came close to using it for every game. The earliest group helped in 2022–23 and 2024–25 and hurt in 2023–24.

The comparison concerns aggregate home wins conditional on a non-tie. The historical prices describe matchups. Their timestamps do not establish whether the same information was available before the first game. These results cannot establish look-ahead, executable returns, or a reason to discard early-game prices.

## Scores by season

NHL-GS-LATER-ONLY-2Y-v1 uses pooled margin probabilities for every game at the earliest scheduled instant and the stored moneyline group for each later game. Full uses the stored groups for every game. Pooled uses none. Fixed is the decisive home-win rate over the preceding two regular seasons. Each date receives equal weight. Lower is better.

| Brier error | Dates | Later only | Full | Pooled | Fixed | First only |
|---|---:|---:|---:|---:|---:|---:|
| 2022–23 | 164 | 0.230814 | 0.228902 | 0.246995 | 0.248411 | 0.244607 |
| 2023–24 | 174 | 0.224265 | 0.226164 | 0.245018 | 0.244605 | 0.246567 |
| 2024–25 | 169 | 0.224480 | 0.222907 | 0.232907 | 0.236135 | 0.231216 |
| All | 507 | 0.226455 | 0.225964 | 0.241621 | 0.243013 | 0.240816 |

| Log loss | Dates | Later only | Full | Pooled | Fixed | First only |
|---|---:|---:|---:|---:|---:|---:|
| 2022–23 | 164 | 0.652665 | 0.648413 | 0.687144 | 0.690032 | 0.682573 |
| 2023–24 | 174 | 0.640051 | 0.642839 | 0.683276 | 0.682321 | 0.686619 |
| 2024–25 | 169 | 0.640971 | 0.638873 | 0.658635 | 0.665283 | 0.655051 |
| All | 507 | 0.644438 | 0.643320 | 0.676314 | 0.679136 | 0.674788 |

## Contribution to the full improvement over pooling

Followed the [comparison specified before this run](2026-12-31-nhl-gs-first-start.md#next-comparison), SHA-256 c9f3e3ab92ad7ed9655784242190a37f44743e0d1d3779d648273a3dc493b15f. For each group, average its reduction in loss when added first and when added second. For example, later games reduced Brier error by 0.015166 from the pooled starting point and 0.014852 from the first-only starting point. Their average contribution was 0.015009. The earlier study's 12.9% used a different denominator, the gain over a fixed rate, and only one order of addition.

| Season | First / later games | First Brier gain | Later Brier gain | First log gain | Later log gain |
|---|---:|---:|---:|---:|---:|
| 2022–23 | 409 / 811 | +0.002150 | +0.015944 | +0.004411 | +0.034320 |
| 2023–24 | 396 / 872 | −0.001724 | +0.020578 | −0.003065 | +0.043503 |
| 2024–25 | 382 / 870 | +0.001632 | +0.008368 | +0.002841 | +0.016921 |
| All | 1,187 / 2,553 | +0.000648 | +0.015009 | +0.001322 | +0.031672 |

Summing the date contributions and dividing by games in each group gives 0.000277 versus 0.002981 Brier and 0.000565 versus 0.006290 log loss per game, earliest then later. These descriptive ratios do not adjust for slate size, team mix or price dispersion. The two group contributions sum to 0.015657 Brier and 0.032994 log loss per date. Calculations use unrounded values.

## Historical evidence and uncertainty

Rechecked [Cleanup NHL Dataset Modeling, Continue NHL Model Progress and archived NHL Model](2026-12-29-nhl-original-training-sources.md). Reproduced the stored [two-season fits](../reproduction/nhl-2026-12-04/gs_window_fits.csv) from pinned V13, direct V3 and earlier moneyline records. Preserved SportsbookReview multi-book prices and opening fallbacks, six Seattle derivations and the recorded 2022020949 disagreement. V14 production authority and historical aggregate Bovada prices remain unverified.

[Cutoffs and exclusions](2026-12-31-nhl-gs-prior-rate.md#chronology-and-exclusions) remain unchanged. Each fit used the preceding two regular seasons through May 1, 2022, April 14, 2023 or April 18, 2024. The earliest included shortened 2020–21. The first two evaluations are development, the last a previously inspected holdout. Of 3,936 regular-season games, 25 were on three incomplete dates, December 17, 2022, January 18 and March 29, 2024. Excluded 29 ties from 536 complete dates. No postseason or native holdout outcomes entered.

A second floating-point convolution reproduced integer win and tie probabilities within 1e−12. Later-only matched pooling exactly on all 28 dates with no later games. All four prior scores reconciled by season and omission. A separate daily calculation reproduced both contributions and their per-game values in all 87 rows within 1e−12.

Omitting one Monday-based week at a time within season kept the later contribution positive in all 84 checks. Its range was +0.005850 to +0.022656 Brier and +0.011682 to +0.047888 log loss. The first group's Brier contribution was positive in 28, 0 and 27 of 28 checks by season. Later-only beat the pooled and fixed benchmarks on both metrics in every omission, and beat full grouping on Brier in 30 of 84 and log loss in 28 of 84. These overlapping checks measure sensitivity. They provide no confidence level. No tuning, significance tests, release selection or change to authority, Kelly or the daily app.

## Reproduction

See [run report](2026-12-29-nhl-prospective-watch.md#december-31-later-game-contributions) for commands and receipt details. SHA-256 uses LF for repository text.

- [Calculation](../reproduction/nhl-2026-12-04/gs_later_only.py) 7b5dedbf72e0550b237c27e2b56a1c7bfcd2c8dcc863cbf61e3896414f11b413
- [Fixtures](../reproduction/nhl-2026-12-04/test_gs_later_only.py) f762824829412ba84783eee077182294a06b0bd364d83bb9752eec42189796c7
- [Season comparisons](../reproduction/nhl-2026-12-04/gs_later_only.csv) 7e4c8f885236f65202fb3a87ad1c3a9c0369d3910e39e8df25ade24d1700a6e4
- [Daily ledger](../reproduction/nhl-2026-12-04/gs_later_only_days.csv) d9627dda27ff411001836ecde8589c1db4b83cd19f51830e82955d1e72e358c2
- [Weekly comparisons](../reproduction/nhl-2026-12-04/gs_later_only_weeks.csv) aaec3af6d5995cb3aa946faf5876c95e255107bfc056fe4f5c11ac53cc3526f4

## Next comparison

Return to individual-game calibration. For the [163 verified historical moneylines](2026-12-31-nhl-ml-slate-size-results.md), classify first and later scheduled starts using each full date's schedule, including games without prices. Verify physical IDs and report missing starts separately. Compare the frozen Anchor, Prior and Update home-win probabilities to normalized Bovada on identical rows. Report Brier and log loss differences, bias, number of games and distinct dates by season and start group. Repeat with one Monday-based week omitted at a time. Preserve original roles and postseason labels. No refit, timing inference, selection or native holdout access.
