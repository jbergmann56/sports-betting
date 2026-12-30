# December 30 external goal projections and native totals

December 30, 2026 · Started 2:12:04 a.m. Central. [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) started at 2697422ce12e3a1231eaf35109d5e785f27fa33c. Main a49a4a255f3df1a775e8b55cc466081980d8decd. [Plan and overnight progress](nhl-plan-a-current-progress.md).

**Day-0 and V15 agreed with each publisher on four of five totals, but the exceptions were different.** PuckCast projected Washington at the Islanders below six goals. MomentumNHL projected Buffalo at Florida just 0.042 goals above 6.5. Week 8 favored Over in every game. The three visible PuckCast cards all agreed with Day-0 and V15. The other two projections were available only in the page data.

## Goals relative to the frozen lines

The [registered comparison](2026-12-30-nhl-external-goals-protocol.md) has SHA-256 7451304dcdf16f80fe6e1ff622beab62aa30ee21cf3f58a7e7e3219d7239cb1f. For each publisher subtract the same full-game total from its expected goals. For each native release compare the archived Over and Under probabilities with push mass retained. The sign of a mean minus a line and the more probable side are different quantities. This is a descriptive check of agreement only.

| Game | Line | PuckCast total | Gap | MomentumNHL total | Gap | Day-0 and V15 | Week 8 |
|---|---:|---:|---:|---:|---:|---|---|
| WSH at NYI | 6 | 5.53* | −0.47 | 6.518 | +0.518 | Over | Over |
| BUF at FLA | 6.5 | 6.12 | −0.38 | 6.542 | +0.042 | Under | Over |
| EDM at BOS | 6.5 | 5.60* | −0.90 | 6.085 | −0.415 | Under | Over |
| SEA at VAN | 6.5 | 6.21 | −0.29 | 6.322 | −0.178 | Under | Over |
| TOR at LAK | 6.5 | 6.17 | −0.33 | 6.285 | −0.215 | Under | Over |

An asterisk marks an embedded projection without a visible score pair. Used the source total at full precision, independent of rounding on the team cards. No total-direction ties. Seattle at Vancouver was nearly tied for Day-0 with 50.0155% Under. No thresholds or selections were added.

| Projection group | Available | Mean goals minus line | Day-0 agreement | V15 agreement | Week 8 agreement |
|---|---:|---:|---:|---:|---:|
| PuckCast preliminary | 0/5 | unavailable | — | — | — |
| PuckCast game day | 5/5 | −0.474 | 4/5 | 4/5 | 0/5 |
| Of which displayed | 3/5 | −0.333 | 3/3 | 3/3 | 0/3 |
| Of which embedded only | 2/5 | −0.685 | 1/2 | 1/2 | 0/2 |
| MomentumNHL first display | 5/5 | −0.050 | 4/5 | 4/5 | 2/5 |

PuckCast’s preliminary edition had no goal forecasts. The game-day page added five while leaving all win probabilities unchanged. In both embedded-only games the higher goal projection was for the moneyline underdog. The Islanders had 2.82 expected goals versus Washington’s 2.71, and Boston had 3.00 versus Edmonton’s 2.60. None of the three displayed PuckCast pairs or five MomentumNHL pairs showed this conflict. PuckCast displayed Seattle and Vancouver at 3.1 each, with embedded means 3.13 and 3.08. The data cannot establish why the two cards omitted scores.

For WSH at NYI, push probability at six was 10.91% for Day-0 OU V1, 16.01% for V15 Conditional Count V6 and 16.90% for Week 8 Legacy SegmentChampion (research). Push probabilities were zero at all four 6.5 lines. The [original pairs](../reproduction/nhl-2026-12-04/dec30_export_pairs.csv) retain every vector, release and independent timestamp. The five games are a single slate. The two captures and repeated forecasts are not independent observations. No outcomes accessed, no scores, intervals, clustering inference, multiple testing, sizing or profitability assessment.

## MomentumNHL moneylines

The first verified December 30 edition was nhl-poisson-v2.2. Its timestamp was December 29 at 17:00:40.644887 UTC. The first receipt was December 30 at 08:12:28.149756 UTC, about 15 hours 12 minutes later and 12.79–18.79 hours before scheduled starts. The second receipt was at 08:12:39.658541 UTC. Both copies matched all five official IDs, ordered teams, starts, dates, card values and unrounded projections. Recorded the first edition only. All five had zero missing inputs, no populated publisher market fields, and identical raw and pure home probabilities and totals. Used the displayed probabilities for the comparison. The raw values are retained separately.

| MomentumNHL minus comparator | Signed home gap, points | Mean absolute, points | Largest absolute, points | Different favorites |
|---|---:|---:|---:|---:|
| Day-0 ML V1 | +2.05 | 4.39 | 5.85 | 1/5 |
| Week 8 Structural | +1.94 | 5.14 | 7.98 | 0/5 |
| PuckCast preliminary | +3.26 | 4.42 | 10.58 | 1/5 |
| PuckCast game day | +3.26 | 4.42 | 10.58 | 1/5 |

Only Seattle at Vancouver divided the publishers. MomentumNHL had Vancouver at 52.4% and PuckCast at 41.82%. Week 8 favored Vancouver at 51.24% and Day-0 favored Seattle with Vancouver at 49.67%. No winner can be inferred from agreement.

## Reproduction and controls

Revisited [Gambling cleanup and progress conversations and archived NHL Model](2026-12-29-nhl-original-training-sources.md). Only the current pregame releases entered this exercise. Reproduced the [earlier moneyline audit and publisher sources](2026-12-30-nhl-external-editions-results.md) including both PuckCast v2.0.0 editions and 17 local export files. The Day-0/V15 cutoff excludes December 30. History ends December 27–29. The posted totals lack verified bookmaker receipt times. No retrospective enrollment. SQLite remains 74b160ab38ba97b1ab8c9246f1f122c13a01e053437c0b8fd0069d6c0602eefb. Reverified the 2,080-object registry snapshot. [Schedule and native check](2026-12-29-nhl-prospective-watch.md) preserved all 21 sealed pairs.

The first [MomentumNHL page](https://www.renenunez.dev/nhl/games?check=20261230T081220Z) SHA-256 is 3e365e3e531656af58d4fd43dba4454d7ff71c9d8ef2afec99539e1ca26335b1. A second request initially encountered a same-second directory collision before fetching. Retried in its own directory. The [second page](https://www.renenunez.dev/nhl/games) SHA-256 is 31bcd5c1c6701d94b002e1be1ff662fa020b69fa90fb92da834f2036f662991a. No source overwritten. The ledger includes final URLs, hashes and independent league receipts. A separate check used the Over share conditional on a decisive outcome to confirm all six totals agreement counts and reproduced all four probability gaps within 1e−12.

| Artifact | Rows | SHA-256 |
|---|---:|---|
| [Team means, lines and directions](../reproduction/nhl-2026-12-04/dec30_goals_games.csv) | 15 | b992ae894cafeb5a6450098809cbe91f21abea084d5e0c75620f852136c0c6f2 |
| [Agreement and exclusions](../reproduction/nhl-2026-12-04/dec30_goals_agreement.csv) | 27 | bb306e5fcdbba72b48817e942165c192eb89f4e50a5661f3792cc6dccd3f4b03 |
| [Moneyline comparisons](../reproduction/nhl-2026-12-04/dec30_goals_moneyline.csv) | 4 | 874b2b397752ce7dcf621efbe93ee360090af049beed685cf46eba6764808411 |
| [Publisher and official receipts](../reproduction/nhl-2026-12-04/dec30_goals_sources.csv) | 2 | e1636f70e89159659e170004999585370f35a09f9b41b828e33c2534e05779c2 |
| [First MomentumNHL forecasts](../reproduction/nhl-2026-12-04/momentum_dec30_pregame.csv) | 5 | 727bb1013c8e36c75fa220e2ec25fa43da6522f993a9aefee7dd05c51ab8481b |

Keep Day-0 and all current probability and sizing authorities unchanged. Missing original dispatch rules and historical issuance evidence keep v0.1 replay and dependent discovery blocked. Daily application untouched. Next [measure how PuckCast’s missing score displays affect comparisons across dates](2026-12-30-nhl-goal-display-protocol.md).

From docs/research/reproduction/nhl-2026-12-04 with private sources, these passed. Seven focused tests preceded new archive writes.

```powershell
python registry_dec29_2230.py C:/Github/Sports-Betting/data/gambling.sqlite
python dec29_native.py "$HOME/Documents/ChatGPT/Gambling/outputs" C:/Github/Sports-Betting/data
python dec30_export.py "$HOME/Documents/ChatGPT/Gambling/outputs"
python dec30_editions.py "$HOME/Documents/ChatGPT/Gambling/outputs" --save
python dec30_goals.py "$HOME/Documents/ChatGPT/Gambling/outputs"
python -m unittest test_dec30_goals -q
python dec30_goals.py "$HOME/Documents/ChatGPT/Gambling/outputs" --save
```

From repository root, `python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py" -q` passed 952 tests and `python -m unittest discover -s scripts/research -p "test_nhl*.py" -q` passed 34. Staged scope, local links, pregame ledger and `git diff --cached --check` passed. Registry audit command `python -m unittest discover -s tests -p "test_nhl*registry*audit.py" -q` passed ten tests. Verification completed at 2:17 a.m. Central.
