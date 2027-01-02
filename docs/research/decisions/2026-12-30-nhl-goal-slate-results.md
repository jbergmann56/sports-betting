# Grand Salami inputs across six complete external slates

December 30, 2026 · Start 3:12:05 a.m. Central. [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) started at 272ccaa7c3216ebacc2d1c58bc1f18c456f692bd. Main a49a4a255f3df1a775e8b55cc466081980d8decd. [Progress and previous night](nhl-plan-a-current-progress.md).

**All six dates qualified for a pregame comparison of aggregate means.** Summing PuckCast’s game forecasts gave fewer goals than MomentumNHL on every date, by 1.90 goals per slate on average. On December 30 the sums were 29.63 and 31.75. Summing only the three visible PuckCast score cards would give 18.50 and omit 11.13 expected goals. Whether either forecast is accurate remains untested.

## What qualified

Followed [the fixed slate protocol](2026-12-30-nhl-goal-slate-protocol.md) 6d0791b93caed775159c15d061b28d9d155c574face2f14b10661356b45823b0. Revisited [the original Gambling conversations and archived NHL Model](2026-12-29-nhl-original-training-sources.md), and checked earlier Grand Salami studies including [historical empirical means](2026-12-29-nhl-gs-empirical-mean-results.md) and [margin windows](2026-12-29-nhl-gs-window-results.md). Here the inputs are game-day PuckCast v2.0.0 and first pregame MomentumNHL nhl-poisson-v2.2. The sums are research calculations from individual games. They carry no Grand Salami release identity, market assumptions or V13/V14 authority.

Reproduced all four [display tables](2026-12-30-nhl-goal-display-results.md) from source, including [46 forecasts](../reproduction/nhl-2026-12-04/goal_display_games.csv) 354ba997323142321ec4808081268ff063a9941536e69028753c0b1619293744 and [publisher and NHL receipts](../reproduction/nhl-2026-12-04/goal_display_sources.csv) 66ff5bce9d0177bb89c16f114466992f9e07e722284f553d8c9186ffb17f2deb. Compared both associated NHL schedule snapshots with the NHL daily count and the selected games. December 20 shares one NHL capture between publishers. The two schedule checks are not independent evidence of availability.

Each game had regular-season type 2, status FUT and schedule state OK at collection. Zero missing, additional, duplicate or rescheduled IDs. League dates, ordered teams and starts matched. Every publisher and schedule receipt preceded the earliest scheduled start. Retained all 46 games, no exclusions. No later revisions, preliminary editions or target scores. The shortest lead was 66.31 minutes on December 28.

## Summed projections

Home margin is expected home goals minus expected away goals. Gaps subtract MomentumNHL from PuckCast. The final column counts expected goals from games with no visible PuckCast score pair, using the embedded total. These figures exclude card rounding.

| December | Games | PuckCast goals | Momentum goals | Goal gap | PuckCast margin | Momentum margin | Margin gap | Goals omitted |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 19 | 9 | 53.37 | 56.23 | −2.86 | +2.13 | +2.24 | −0.11 | 6.23 |
| 20 | 9 | 53.82 | 55.08 | −1.26 | +4.21 | +1.75 | +2.46 | 5.65 |
| 21 | 5 | 30.43 | 31.78 | −1.35 | −2.79 | −2.03 | −0.76 | 0.00 |
| 28 | 7 | 43.64 | 44.76 | −1.12 | +0.75 | +2.78 | −2.03 | 13.67 |
| 29 | 11 | 66.13 | 68.79 | −2.66 | −1.98 | +1.94 | −3.92 | 18.90 |
| 30 | 5 | 29.63 | 31.75 | −2.12 | +2.85 | +1.35 | +1.50 | 11.13 |

Only December 29 had opposite signs for the two aggregate margins. Over the six dates the projected totals summed to 277.02 and 288.405 goals. Nine missing PuckCast cards accounted for 55.58 expected goals. All five score pairs were visible only on December 21. The largest discrepancy between a PuckCast slate total and the corresponding sum of embedded team goals was 0.02. For MomentumNHL it was 2e−14. The largest absolute rounding differences from summing displayed team goals on available cards were 0.07 and 0.0163 respectively. The [means table](../reproduction/nhl-2026-12-04/goal_slate_means.csv) separates away, home, total, card rounding, omissions and pure totals.

December 28 was the only date with populated MomentumNHL market fields. Its model_total summed to 44.7641 versus 44.0634 for pure_model_total, a difference of +0.7007. Excluding that date, the other 39 games averaged −0.2631 goals and −0.0212 home margin per game. The five-date mean slate differences were −2.0521 goals and −0.1657 home margin.

## Weighting and offsetting differences

| Comparison | Signed total gap | Absolute total gap | Signed margin gap | Absolute margin gap |
|---|---:|---:|---:|---:|
| Mean slate gap | −1.8974 | 1.8974 | −0.4756 | 1.7964 |
| Per game, dates weighted equally | −0.2593 | 0.2593 | −0.0395 | 0.2307 |
| Per game, dates weighted by game count | −0.2475 | 0.2475 | −0.0620 | 0.2343 |
| Individual games before summing | −0.2475 | 0.3910 | −0.0620 | 0.5269 |

For each date subtract the absolute summed gap from the sum of absolute game gaps. Across the six dates opposing signs offset 6.6008 of 17.9854 goals (36.70%) and 13.4605 of 24.2387 margin goals (55.53%). December 19 illustrates the effect. A net margin difference of only −0.108 concealed 3.692 goals of offsetting differences. December 21 and 30 had no offset in total goals.

Omitting one date at a time left the mean slate total gap between −2.0521 and −1.7040. The mean slate margin gap ranged from −1.0629 to +0.2129. With game weights, signed per-game ranges were −0.2735 to −0.2259 and −0.1436 to +0.0304. These are descriptive date omissions. No confidence intervals, multiple testing, model ranking or promotion on six selected dates. A separate calculation checked the 12 slate differences and offsets using twice the smaller of the positive and negative sums in magnitude, then reproduced all 14 weighted summaries within 1e−12.

## Evidence and decision

| Report | Rows | SHA-256 |
|---|---:|---|
| [Eligibility and receipt timing](../reproduction/nhl-2026-12-04/goal_slate_clock.csv) | 6 | 3ad9e2cc087567b7a5d6bb550926c4f973774e79445c52cd34e7ffa672255c70 |
| [Aggregate means](../reproduction/nhl-2026-12-04/goal_slate_means.csv) | 6 | fd9e38c07de74fe87c3dc84190d701d2102e69272f6a16ff706caf24f9db0fba |
| [Gaps and offsets](../reproduction/nhl-2026-12-04/goal_slate_gaps.csv) | 12 | 090c740f6e784bfc900cb7e20be1cb33a666ca01671001a08c230bdec0597eed |
| [Weights and date omissions](../reproduction/nhl-2026-12-04/goal_slate_summary.csv) | 14 | e48383560d111eb60b7de833ed097d24efa72586b6560a603085b4880c0afa8e |

[Watch and receipts](2026-12-29-nhl-prospective-watch.md). All 21 native pairs remain sealed. SQLite remains 74b160ab38ba97b1ab8c9246f1f122c13a01e053437c0b8fd0069d6c0602eefb. Reproduced the 2,080-object registry snapshot. Missing original dispatch and issuance records keep v0.1 and dependent discovery blocked. Leave Day-0, statistical authorities, sizing and daily application unchanged. No market price or settlement assessment. Next [check original V15 expected goals for comparable complete slates](2026-12-30-nhl-goal-v15-protocol.md).

From docs/research/reproduction/nhl-2026-12-04 with private snapshots, the following passed. Eight focused tests preceded new report writes.

```powershell
python registry_dec29_2230.py C:/Github/Sports-Betting/data/gambling.sqlite
python dec29_native.py "$HOME/Documents/ChatGPT/Gambling/outputs" C:/Github/Sports-Betting/data
python dec30_export.py "$HOME/Documents/ChatGPT/Gambling/outputs"
python dec30_editions.py "$HOME/Documents/ChatGPT/Gambling/outputs" --save
python dec30_goals.py "$HOME/Documents/ChatGPT/Gambling/outputs" --save
python goal_display.py "$HOME/Documents/ChatGPT/Gambling/outputs" --save
python goal_slate.py "$HOME/Documents/ChatGPT/Gambling/outputs"
python -m unittest test_goal_slate -q
python goal_slate.py "$HOME/Documents/ChatGPT/Gambling/outputs" --save
```

From repository root, `python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py" -q` passed 967 tests and `python -m unittest discover -s scripts/research -p "test_nhl*.py" -q` passed 34. Staged scope, local links, pregame ledger and `git diff --cached --check` passed. Registry audit command `python -m unittest discover -s tests -p "test_nhl*registry*audit.py" -q` passed ten tests. Verification completed at 3:17 a.m. Central.
