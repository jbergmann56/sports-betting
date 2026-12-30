# Do missing score displays change the PuckCast and MomentumNHL comparison?

December 30, 2026 · Started 2:42:04 a.m. Central. [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) starting head 4113e4bd9bad0755cd1aa9a79d6c4580b5589257. Main a49a4a255f3df1a775e8b55cc466081980d8decd. [Progress](nhl-plan-a-current-progress.md).

**Looking only at displayed scores made the publishers appear closer on projected home margins and win probabilities.** Across 46 games their home-win estimates differed by 3.88 percentage points on average. That fell to 3.69 points on the 37 visible cards. For total goals the difference was much smaller and changed direction when individual dates were removed. The comparison measures agreement, with no information on forecast accuracy.

## What was compared

Followed the [prespecified display analysis](2026-12-30-nhl-goal-display-protocol.md), SHA-256 fdfc5eb29c36fbf31bc2d094279af1b3b90983907b97f892aa58b8219f9ed335. Revisited [the Gambling cleanup and progress conversations and archived NHL Model](2026-12-29-nhl-original-training-sources.md). Used one game-day PuckCast v2.0.0 edition and the first captured pregame MomentumNHL nhl-poisson-v2.2 edition per game. Kept the original study enrollment choices unchanged.

- Reverified IDs, league dates, home and away clubs, starts, release metadata, receipt times and hashes for 12 publisher snapshots and corresponding NHL feeds. Every selected observation preceded its own scheduled game. Both sides of each moneyline matched the published favorite and percentage at display precision. No postgame data or outcome grades entered the calculation.
- Reproduced the 41 earlier game-day projections in [the previous ledger](../reproduction/nhl-2026-12-04/puckcast_edition_audit.csv) 48b5b6a638e2e6b7f2cf7ed11a24036c04fd44e66b2f8df53e05eb7f5904503d. Added [December 30 PuckCast](../reproduction/nhl-2026-12-04/puckcast_dec30_gameday_ml.csv) 30e9771a868898a2b7597e7d60d6d6f1213a359d538f439e49eec4375f39a614 and [first MomentumNHL](../reproduction/nhl-2026-12-04/momentum_dec30_pregame.csv) 727bb1013c8e36c75fa220e2ec25fa43da6522f993a9aefee7dd05c51ab8481b. No duplicate or unmatched IDs. Excluded preliminary pages, later revisions and repeated verification responses.
- Compared PuckCast expectedTotal with MomentumNHL model_total. Home margin is expected home goals minus expected away goals for each publisher. Used embedded values for all 46, keeping sums of rounded cards separate. Compared primary PuckCast home probability with the first displayed MomentumNHL home probability. The raw and pure MomentumNHL fields remain separate. No probability was derived from goals.
- Market information was present on every PuckCast game-day page. Seven MomentumNHL projections had populated market fields, all on December 28. Field presence alone does not identify a model input.

| December 2026 | All games | Score visible | Embedded only |
|---|---:|---:|---:|
| 19 | 9 | 8 | 1 |
| 20 | 9 | 8 | 1 |
| 21 | 5 | 5 | 0 |
| 28 | 7 | 5 | 2 |
| 29 | 11 | 8 | 3 |
| 30 | 5 | 3 | 2 |
| Total | 46 | 37 | 9 |

The December 21 embedded-only comparison is unavailable. Of the nine projections with no visible score pair, all nine gave more goals to the team below 50% in PuckCast’s own win forecast, compared with two of 37 visible pairs. The publishers still agreed on the moneyline favorite in all nine omitted games. The cause of the display omissions remains unknown.

## Differences between publishers

Subtract MomentumNHL from PuckCast. The absolute columns average the magnitude of each game’s difference. Home win gaps are in percentage points. Goal measures are in goals per game.

| Group | Total signed | Total absolute | Margin signed | Margin absolute | Home win signed | Home win absolute | Different favorites |
|---|---:|---:|---:|---:|---:|---:|---:|
| All 46 | −0.2475 | 0.3910 | −0.0620 | 0.5269 | +0.178 | 3.883 | 4/46 |
| Visible 37 | −0.2784 | 0.3843 | +0.0069 | 0.4827 | +0.386 | 3.691 | 4/37 |
| Embedded only 9 | −0.1205 | 0.4183 | −0.3455 | 0.7087 | −0.678 | 4.671 | 0/9 |

The average expected total was 6.022 goals for PuckCast and 6.270 for MomentumNHL. Restricting to visible cards removed nine games on which the publishers agreed about the favorite, so the disagreement rate rose from 8.70% to 10.81% even as average probability differences fell.

## Which games were left out?

First weight all-game date means by the shares of visible games from each date. The change from the full mean measures date composition. The remaining difference comes from which games were visible within each date. Both components sum to the visible-only mean minus the full mean. Rechecked this independently using covariance with the visibility indicator divided by the displayed fraction. All 91 rows, including missing cells, matched to 1e−12.

| Absolute gap | Visible minus full | Date composition | Within dates | Range after removing each date |
|---|---:|---:|---:|---:|
| Total goals | −0.00665 | −0.00434 | −0.00231 | −0.03047 to +0.01224 |
| Home margin | −0.04421 | −0.00625 | −0.03796 | −0.05995 to −0.00426 |
| Home win, points | −0.19180 | −0.07610 | −0.11570 | −0.34001 to −0.10141 |

Removing December 28 leaves 39 games including 32 visible. The total gap rises from 0.3728 to 0.3788 when restricting to visible cards. The home margin gap falls from 0.5158 to 0.5115 and the home probability gap from 3.864 to 3.715 points. The seven December 28 games account for much of the margin effect. The six date omissions are sensitivity checks, not confidence intervals. No tests or multiple-testing family were added for these six selected dates.

## Decision and evidence

Keep visible-card and complete embedded coverage separate. Preserve each first edition and do not treat game-day revisions as additional games. No model ranking, calibration change, staking, cash P&L or promotion. Day-0 remains unchanged. [Pregame watch](2026-12-29-nhl-prospective-watch.md) preserves 21 sealed pairs. SQLite remains 74b160ab38ba97b1ab8c9246f1f122c13a01e053437c0b8fd0069d6c0602eefb. Reverified the 2,080-object registry snapshot. Missing original dispatch rules and historical issuance keep v0.1 and dependent discovery blocked. Next [verify slate completeness and aggregate means for Grand Salami research](2026-12-30-nhl-goal-slate-protocol.md).

| Artifact | Rows | SHA-256 |
|---|---:|---|
| [Matched games](../reproduction/nhl-2026-12-04/goal_display_games.csv) | 46 | 354ba997323142321ec4808081268ff063a9941536e69028753c0b1619293744 |
| [Publisher and league evidence](../reproduction/nhl-2026-12-04/goal_display_sources.csv) | 6 | 66ff5bce9d0177bb89c16f114466992f9e07e722284f553d8c9186ffb17f2deb |
| [Group means and coverage](../reproduction/nhl-2026-12-04/goal_display_summary.csv) | 39 | d2ead37a13b9e8ccd782bbaa33969fb5379a1ce633fa8560a15f466d5e6ebd17 |
| [Weighted differences](../reproduction/nhl-2026-12-04/goal_display_effects.csv) | 91 | ebd182d8acf8d9479d9ad847874d2eeac3bc4b5d6b7d62988a67c8fbb704ef90 |

The first diagnostic run of goal_display.py stopped when an all-zero subgroup produced a floating-point zero in decimal arithmetic. Fixed the zero type, added a regression test and replayed the analysis. The following passed from docs/research/reproduction/nhl-2026-12-04 using private input snapshots. Seven focused tests ran before saving results.

```powershell
python registry_dec29_2230.py C:/Github/Sports-Betting/data/gambling.sqlite
python dec29_native.py "$HOME/Documents/ChatGPT/Gambling/outputs" C:/Github/Sports-Betting/data
python dec30_export.py "$HOME/Documents/ChatGPT/Gambling/outputs"
python dec30_editions.py "$HOME/Documents/ChatGPT/Gambling/outputs" --save
python dec30_goals.py "$HOME/Documents/ChatGPT/Gambling/outputs" --save
python -m unittest test_goal_display -q
python goal_display.py "$HOME/Documents/ChatGPT/Gambling/outputs" --save
```

From repository root, `python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py" -q` passed 959 tests and `python -m unittest discover -s scripts/research -p "test_nhl*.py" -q` passed 34. Staged scope, local links, pregame ledger and `git diff --cached --check` passed. Registry audit command `python -m unittest discover -s tests -p "test_nhl*registry*audit.py" -q` passed ten tests. Verification completed at 2:46 a.m. Central.
