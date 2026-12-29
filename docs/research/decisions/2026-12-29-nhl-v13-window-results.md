# Which V13 team histories were available at the historical price?

December 29, 2026 from 8:12:47 a.m. Central. [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) starting head 09982555714da3b55a2c61e724af50f61f11e1a4. Main a49a4a255f3df1a775e8b55cc466081980d8decd. [Current pregame check](2026-12-29-nhl-prospective-watch.md).

**No independent price receipt was recovered for any of the four later observed V13 selections.** The October sample is unusually early. Every one of its 58 observed totals has at least one team with fewer than ten preceding games. The prior-season comparison changes inputs materially on some games. It cannot establish whether the alternative forecasts better.

## Historical inputs

Revisited the [Gambling cleanup, progress and archived NHL Model chats](2026-12-29-nhl-original-training-sources.md), plus the linked NHL Bet Model thread. Cleanup lists NHL_DB_Gamble91.xlsx. Used the byte-verified audit bundle copy, its normalized worksheet mapping and the [October 8 V13 archive](2026-12-29-nhl-v13-selections.md), NHL-OU-DAY0-AUTH-V5-2026-10-08. The archive SHA-256 is 956ba6277040d78b9b88247c41db17dc80fed8cd80ce852efb7698c90d521f91.

The [fixed design](2026-12-29-nhl-v13-window-protocol.md) follows inspection of the four published records. It was pinned before calculating alternatives. Both club schedules reconcile across 6,551 games in seasons ending 2021–25. For all 13,102 team appearances, games before, last history date and all four GF/GA fields agree with the available same-season results strictly before the target date, including playoffs. At 159 team openers the averages are blank. Otherwise the model uses up to five or ten games. A label of ten can therefore mean only two.

[Source and history ledger](../reproduction/nhl-2026-12-04/v13_window_inputs.csv) · [Full season and selection comparison](../reproduction/nhl-2026-12-04/v13_window_summary.csv)

| Season ending | Historical role | Observed totals | Short at 5 / 10 | Selections | Selected short at 5 / 10 |
|---|---|---:|---:|---:|---:|
| 2022 | Discovery | 1,348 | 86 / 169 | 245 | 4 / 5 |
| 2023 | Shrinkage selection | 301 | 63 / 142 | 47 | 8 / 21 |
| 2024 | Retrospective | 13 | 0 / 0 | 1 | 0 / 0 |
| 2025 | Retrospective | 58 | 43 / 58 | 3 | 2 / 3 |

The 2024 totals came from a single March 2 page. The 2025 totals span 13 dates from October 8–23, 2024. All 58 are worksheet controls, 57 labeled Over and one Under. Three V13 selections are Over. These are separate fields. Control labels do not establish wagers or an independent validation sample. The [59 raw Day-0 pairs](2026-12-29-nhl-day0-price-lineage.md) include worksheet row 2630, whose raw 9.5 became 6 in the inferred V13 market. Exclude that game here.

## Current versus prior season

Fill only missing slots with the same abbreviation's most recent prior regular-season games. Compare paired sums of the two team means where both current means exist and both windows can be filled. Do not impute season openers. Of 58 October observations, 18 lack any prior game for at least one team. Of the 43 short five-game windows, 24 support a comparison. Of 58 short ten-game windows, 38 qualify. Mean absolute changes in combined GF / GA were 0.94 / 1.23 goals at five and 0.91 / 0.97 at ten.

| Historical selection | Earlier games away / home | Change in GA5 | Change in GA10 | Price evidence |
|---|---:|---:|---:|---|
| Mar 2 BOS at NYI | 61 / 59 | Full | Full | Retrospective SportsbookReview page |
| Oct 15 PHI at EDM | 2 / 3 | −1.80 | −1.50 | Workbook 2629 |
| Oct 16 BOS at COL | 4 / 3 | −1.82 | −2.42 | Workbook 2632 |
| Oct 22 DAL at BUF | 6 / 7 | Full | −0.31 | Workbook 2642 |

Changes are alternative minus original. Full means the original window was complete. The two short GA5 selections changed by 1.81 goals on average. These descriptive checks use repeated teams and shared dates. No forecast scores, hypothesis tests, ranking, confidence intervals, multiple-testing claims or independent holdout inference. No new model or segment rules executed.

## Independent receipts and timing

Scanned 61 timestamped raw coupon files in Gambling/outputs/NHL_WAYBACK_COUPON_RECOVERY, including empty responses and repeated events. None of 524 hockey game entries had a start within 24 hours of any target. The closest was 58.5 hours away. All four dated totals pages referenced in the master returned HTTP 403. [Separate URL, response hash and receipt times](../reproduction/nhl-2026-12-04/v13_window_receipts.csv) identify the failed checks. Raw responses are retained in NHL_V13_OU_PAGES_20261229T141438Z. No quote IDs or prices were available. An access error cannot establish historical absence.

A supplemental timing check outside the sensitivity design used the ten **other** games with the same line and both prices in the [earlier selected coupon comparison](../reproduction/nhl-2026-12-04/day0_totals_overlap.csv). The ten games share just two captures. [Rebuilt the clock for every prior input](../reproduction/nhl-2026-12-04/v13_window_matches.csv) with [nine official game reports](../reproduction/nhl-2026-12-04/v13_window_reports.csv). Six had unfinished inputs at capture. The other four had at least one team without a current-season game. None had two populated histories fully available. This screen concerns V13 historical averages only.

Three also matched the V2 totals line. At the October 9, 2024 18:11:16 UTC capture, games 2024020014 and 2024020015 depended on prior results ending at 02:07 and 01:40 UTC on October 10 respectively. Game 2024020020 was an opener for both teams. A different frozen model might handle missing inputs explicitly. Do not transfer identities, clocks or missing-value behavior across releases.

**Decision.** Day-0 stays champion. The [v0.1 replay and dependent discovery](2026-12-29-nhl-champion-registry-lineage.md) still need the original boundaries, dispatch order, missing-input handling and verified pregame forecasts paired with eligible quotes. No new market fills, production changes, cash inference or prospective outcome access. Next check original V2/V15 season-opener handling and any alternative capture times against their actual input requirements.

## Reproduction

From the [research folder](../reproduction/nhl-2026-12-04/v13_window.py), `python v13_window.py` reproduced five output hashes on two runs and `python -m unittest test_v13_window -q` passed six tests. Requires the original local archive and Downloads bundle, the two receipt folders above, NHL_EARLY_SRS_CLOCK_20261229T0617Z and NHL_V13_PRAGUE_20261229T141928Z under Gambling/outputs. The script pins the design, historical ledgers, coupon inventory, HTTP receipts and official reports. Design SHA-256 7e3f8f590dfd541cfcd59e57b5b8847b723db716fda85613878ccc03f9e62467. [Tests](../reproduction/nhl-2026-12-04/test_v13_window.py).

From repository root, `python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py"` passed 380 tests and `python -m unittest discover -s scripts/research -p "test_nhl*.py"` passed 34. Staged scope, local links, pregame ledger and `git diff --cached --check` passed. Registry audit command `python -m unittest discover -s tests -p "test_nhl*registry*audit.py" -q` passed ten tests. Verification completed at 8:22 a.m. Central.
