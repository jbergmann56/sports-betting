# Issued V15 totals compared with two external forecasts

December 30, 2026 · Started 3:42:05 a.m. Central on [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) at 11942e10d0f74afdbee825ccad367476ee6c30b6. Main a49a4a255f3df1a775e8b55cc466081980d8decd. [Progress and overnight summaries](nhl-plan-a-current-progress.md).

**V15 projected more goals than PuckCast and fewer than MomentumNHL on both complete dates.** On December 29, V15 and MomentumNHL differed by only 0.053 goals across 11 games, yet their average absolute difference per game was 0.305 goals. Opposing differences canceled 98.4% of the sum of absolute differences that day. Similar slate totals alone say little about individual games.

## Which forecasts qualified

Applied [the December 30 protocol](2026-12-30-nhl-goal-v15-protocol.md) 664d0199ed3428d7d2fb54c740e03a7752c85ba8e01005f9e0e0099063ddfc00 from the prior commit. Reproduced the four [six-slate reports](2026-12-30-nhl-goal-slate-results.md) against their published hashes, then matched the three dates with frozen pairs. Used only original V15 Conditional Count OU V6, game-day PuckCast v2.0.0 and first pregame MomentumNHL nhl-poisson-v2.2. Day-0 OU V1 identifies the enrolled pairs. No additional enrollment, score, price comparison or inference from probabilities.

| Date | Verified pregame evidence | Decision |
|---|---|---|
| Dec 21 | [First ledger](../results/2026-12-21-nhl-native-first-pairs.json) 111b1042cb74951109b93f6b0607e4971dd5e28f230804c64cf48616b25b7733. Original storage timestamp 16:04:29 UTC. | Five original V15 Over vectors lack explicit expected goals and the paired raw side records. Exclude all five here. Keep the [original enrollment and its timing history](2026-12-21-nhl-native-recovery.md). |
| Dec 29 | [SQLite first run](../reproduction/nhl-2026-12-04/dec29_native_pairs.csv) 83fcce803d16f8cdc3a53ed6b6bb30335bad11493a1dbfb9be60b662b7397eb8. V15 file registered 13:13:54 UTC. | All 11 games, 22 sides. Native Bovada capture. |
| Dec 30 | [Delivered export](../reproduction/nhl-2026-12-04/dec30_export_pairs.csv) cb3e0fd8a4d3bc78d61cf995da3cbba9eac205ba6ecc25066e0b1bc63046f239. V15 file received 06:43:13 UTC. | All five games, ten sides. User-pasted lines lack bookmaker timestamps. |

The December 21 private original could not be reopened. No matching original JSON in local ChatGPT documents, the main checkout or Downloads, dated V15 file under Gambling outputs, matching catalog digest or dated run, or dated export in the Drive name search. The archived file digest alone cannot establish a missing field. No use of the later Grand Salami copy.

For December 29 and 30 verified official ID, date, ordered matchup, scheduled start, exclusive feature cutoff, release, line, Over/push/Under probabilities and complementary opposite side. Both sides had identical explicit expected_goals. Each game contributes once. All three forecast receipts preceded the first scheduled start each date. V15 registration or retrieval followed PuckCast and MomentumNHL by 293.6 and 312.7 minutes respectively on December 29. On December 30 V15 preceded them by 59.3 and 89.2 minutes. These are [receipt differences](../reproduction/nhl-2026-12-04/goal_display_sources.csv). Publication times and simultaneous market information remain unverified.

Revisited [the requested Gambling conversations and archived NHL Model](2026-12-29-nhl-original-training-sources.md). The verified V6 fit included 5,599 games ending 2022–25, including 1,398 originally labeled holdout. None enters this comparison. Publisher training cutoffs are unknown. Keep their editions separate from original training, V13/V14 aggregate authority and later rebuilds.

## Forecast differences in goals

| Date | Games | V15 sum | PuckCast sum | MomentumNHL sum | V15 − PuckCast | V15 − MomentumNHL |
|---|---:|---:|---:|---:|---:|---:|
| Dec 29 | 11 | 68.733 | 66.130 | 68.786 | +2.603 | −0.053 |
| Dec 30 | 5 | 31.272 | 29.630 | 31.752 | +1.642 | −0.480 |

| Compared with | V15 higher / lower / tied | Mean signed per game | Mean absolute per game | Mean signed per slate | Mean absolute per slate | Canceled within dates |
|---|---:|---:|---:|---:|---:|---:|
| PuckCast | 13 / 3 / 0 | +0.265 | 0.404 | +2.122 | 2.122 | 34.27% |
| MomentumNHL | 8 / 8 / 0 | −0.033 | 0.255 | −0.267 | 0.267 | 86.93% |

Sum unrounded game inputs first. Cancellation equals one minus the sum of absolute slate differences divided by the sum of absolute game differences. Omitting either date leaves the other row above. Both directions persist but the magnitude varies substantially. Two date clusters cannot support a stable interval or a ranking of accuracy. No outcomes, fitting, statistical tests, multiplicity selection, calibration, cash P&L or sizing. These sums of individual forecasts do not establish an aggregate probability distribution.

## Reproduction and decision

[Implementation](../reproduction/nhl-2026-12-04/goal_v15.py) and [checks](../reproduction/nhl-2026-12-04/test_goal_v15.py). SQLite SHA-256 74b160ab38ba97b1ab8c9246f1f122c13a01e053437c0b8fd0069d6c0602eefb. Reverified the pinned 2,080-object registry audit. [Watch receipts and next start](2026-12-29-nhl-prospective-watch.md). All 21 pairs remain sealed. Day-0, model releases, original authorizations, sizing and the daily application remain unchanged. Original dispatch and historical issue evidence still block v0.1 and dependent discovery. Next [compare game ordering within a date and line](2026-12-30-nhl-goal-order-protocol.md).

| Output | Rows | SHA-256 |
|---|---:|---|
| [Coverage and original source digests](../reproduction/nhl-2026-12-04/goal_v15_coverage.csv) | 3 | 5a7c185469637a98afc0df87e6a76264b366b8472d6626573befc16d685da9dd |
| [Game means and receipt gaps](../reproduction/nhl-2026-12-04/goal_v15_games.csv) | 16 | aef06e980620e91599603e8e8e070d41eedcdaf23e86e5d0d731d0f82572869c |
| [Full and omitted dates](../reproduction/nhl-2026-12-04/goal_v15_summary.csv) | 6 | 60a6e1e7c7da49e26758775686433bdb9ef1ca33a9ab5c9c08862908e958a1c9 |

From docs/research/reproduction/nhl-2026-12-04 with private sources, these commands passed. Eight focused tests preceded saving the new comparison. Independently recalculated the six summary rows to 1e-12.

```powershell
python registry_dec29_2230.py C:/Github/Sports-Betting/data/gambling.sqlite
python dec29_native.py "$HOME/Documents/ChatGPT/Gambling/outputs" C:/Github/Sports-Betting/data
python dec30_export.py "$HOME/Documents/ChatGPT/Gambling/outputs"
python dec30_editions.py "$HOME/Documents/ChatGPT/Gambling/outputs" --save
python dec30_goals.py "$HOME/Documents/ChatGPT/Gambling/outputs" --save
python goal_display.py "$HOME/Documents/ChatGPT/Gambling/outputs" --save
python goal_v15.py "$HOME/Documents/ChatGPT/Gambling/outputs" C:/Github/Sports-Betting/data
python -m unittest test_goal_v15 -q
python goal_v15.py "$HOME/Documents/ChatGPT/Gambling/outputs" C:/Github/Sports-Betting/data --save
```

From repository root, `python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py" -q` passed 975 tests and `python -m unittest discover -s scripts/research -p "test_nhl*.py" -q` passed 34. Staged scope, local links, pregame ledger and `git diff --cached --check` passed. Registry audit command `python -m unittest discover -s tests -p "test_nhl*registry*audit.py" -q` passed ten tests. Verification completed at 3:48 a.m. Central.
