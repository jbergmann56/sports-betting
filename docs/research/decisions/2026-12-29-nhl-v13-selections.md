# Which totals selections support the October 8 V13 summary?

December 29, 2026 from 8:03:28 a.m. Central. [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) at 04bc8529756f9a88a258041580f9441a26429313. Main a49a4a255f3df1a775e8b55cc466081980d8decd. [Pregame check](2026-12-29-nhl-prospective-watch.md).

**All 292 selections came from discovery and shrinkage selection.** The two later seasons contain only four selections marked observed, including one push. Even together these supply just three decisive outcomes. They cannot justify a tier change. No historical forecast and timed price were verified together.

## What the archive establishes

Revisited [Gambling training sources and archived NHL Model](2026-12-29-nhl-original-training-sources.md), including Cleanup NHL Dataset Modeling and Continue NHL Model Progress. [NHL Betsheet OLD2](https://chatgpt.com/c/6ac7cf6c-09fc-83e9-a8eb-aa21009499ae) records the three totals tiers on October 8, 17:26 UTC (message 51cf4063-d9d8-4adf-b82d-f5c10d51f375) and names NHL_DAY0_CHAMPION_AUTHORITY_V13.xlsx at 18:10 UTC (ba970053-4fa8-4903-a6a3-0b482076e52a). The [V5 registry cross-check](2026-12-29-nhl-count-input-results.md) ties that workbook to the archived rules.

The [audit](../reproduction/nhl-2026-12-04/v13_selections.py) uses the original V13 columns of NHL-OU-DAY0-AUTH-V5-2026-10-08. Verified dates, teams, scheduled starts and results for 6,551 games against both official club files. The archive contains 719 rule matches and 703 final selections, including 56 from the season ending 2021 outside the validation table. No rules were rerun.

| Season ending | Archived role | Final selections | Observed | Observed pushes | B+ / B / Lean observed |
|---|---|---:|---:|---:|---:|
| 2022 | Discovery | 256 | 245 | 11 | 54 / 78 / 113 |
| 2023 | Shrinkage selection | 171 | 47 | 1 | 8 / 19 / 20 |
| 2024 | Retrospective confirmation | 119 | 1 | 0 | 1 / 0 / 0 |
| 2025 | Retrospective confirmation | 101 | 3 | 1 | 1 / 2 / 0 |

[All 16 count checks](../reproduction/nhl-2026-12-04/v13_selection_counts.csv) agree, including weighted counts. The archived nonpush_games column counts rule matches without pushes. The bets column counts final selections including pushes. In 2022 Lean, 122 matches included six pushes. Three non-push hybrid rows ended as Pass, leaving 119 selections with 113 non-push results. Games 2021020873 and 2021020913 show AwayB2B_low_forecast. Game 2021030312 has a blank guard. Do not infer a reason for the third exclusion.

[Selection ledger](../reproduction/nhl-2026-12-04/v13_selection_membership.csv) covers 296 distinct games. The first 292 span 149 dates and 40 Monday-based weeks, with 159 Overs and 133 Unders. All match literal workbook values with unknown capture times. The later Day-0 control file also includes 271 of these game IDs for totals. The other 21 are playoff games. Of 56 games with two mapped rows, 55 agree on the contract and prices. Colorado at New Jersey on October 28, 2022 has two prices for Under 6.5. V13 used row 2173 at +105. Row 2179 shows -105. Row order cannot determine which came first. The ledger retains alternatives as row/line/Over/Under.

Of the four later games, Boston at the Islanders on March 2, 2024 uses a retrospective SportsbookReview page. The three games on October 15, 16 and 22, 2024 came from the workbook. No overlap with the separate [218-game board set](../reproduction/nhl-2026-12-04/selected_game_boards.csv). Check other original receipts for these four games next.

## Timed Bovada evidence

Reverified 120 archived sides on 20 games against four saved responses. [Four totals overlaps](../reproduction/nhl-2026-12-04/v13_selection_timing.csv) share only two captures. Prices below are Over / Under. The workbook does not establish sportsbook identity.

| 2022 matchup | Workbook | Archived Bovada | Prior league date unfinished at capture |
|---|---|---|---:|
| Feb 28 BOS at LAK | 5.5, -110 / -110 | 5.5, -105 / -115 | 0 |
| Mar 1 EDM at PHI | 6.5, -105 / -115 | 6.5, -105 / -115 | 3 |
| Mar 1 CGY at MIN | 6.5, -105 / -115 | 6, -125 / +105 | 3 |
| May 17 TBL at FLA | 6.5, -135 / +115 | 6.5, -130 / +110 | 0 |

The only exact match was captured March 1 at 02:41:22 UTC, 76,718 seconds before the scheduled start. The [19 official game reports](../reproduction/nhl-2026-12-04/v13_selection_reports.csv) show both teams' most recent games had ended in all four cases. For the two March 1 games, Vancouver at New Jersey, Toronto at Washington and Boston at Los Angeles had yet to finish. A calculation using the full preceding league date would have needed later information. We cannot establish whether those games affected a particular forecast. The screen uses the last league date with games before each target date and requires the entire reported end minute to precede or end at capture. Game completion alone does not establish publication time.

Keep the [October 7 v0.1 replay](2026-12-29-nhl-champion-registry-lineage.md) and dependent discovery blocked pending the original dispatch, exact boundaries, missing-input rules and matched, timestamped pregame evidence. No prospective outcomes opened. No new historical fills, inference of cash results, reclassification, model promotion or sizing changes.

## Verification

From the [reproduction folder](../reproduction/nhl-2026-12-04/v13_selections.py), ran `python v13_selections.py` twice with identical CSV hashes. Requires the original local Gambling archive and Downloads bundle, the saved NHL_WAYBACK_COUPON_RECOVERY cache and Gambling/outputs/NHL_V13_SELECTION_CLOCK_20261229T140525Z. The V13 history ZIP SHA-256 is 956ba6277040d78b9b88247c41db17dc80fed8cd80ce852efb7698c90d521f91. Sorted concatenated report receipt SHA-256 is b2023f35848f24d073046c9612a9a6075c65a3a4cc051e2d067327cdc0271503. Each report URL, receipt time and raw hash is in the ledger. [Five focused tests](../reproduction/nhl-2026-12-04/test_v13_selections.py) passed.

From repository root, `python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py"` passed 374 tests and `python -m unittest discover -s scripts/research -p "test_nhl*.py"` passed 34. Staged scope, local links, pregame ledger and `git diff --cached --check` passed. Registry audit command `python -m unittest discover -s tests -p "test_nhl*registry*audit.py" -q` passed ten tests. Verification completed at 8:12 a.m. Central.
