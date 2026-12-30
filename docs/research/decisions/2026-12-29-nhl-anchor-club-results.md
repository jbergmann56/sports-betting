# NHL market comparison after excluding one club at a time

December 29, 2026. Started 8:41:04 p.m. Central. [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) at 4f9a283c75f79dcdc9fbe9d3173b779ead7f4dec, main a49a4a255f3df1a775e8b55cc466081980d8decd. [Plan and progress](nhl-plan-a-current-progress.md).

**The original forecast's small 2024–25 moneyline advantage reversed in four of 32 single-club exclusions.** The same four exclusions changed the direction under all three methods of removing bookmaker margin. Every one retained all eight linked calendar groups. The result depends on which clubs appear in the sample, even though deleting any one calendar group preserved its direction. Keep Day-0 and all existing authorizations unchanged.

## Evidence and chronology

Revisited [the original Gambling cleanup and progress chats and the archived NHL Model chat](2026-12-29-nhl-original-training-sources.md). Applied the [fixed protocol](2026-12-29-nhl-anchor-club-protocol.md), SHA-256 103fadbea394d6b64be70560011d27cd1992e9f8d3bb9741c597f6b8ec0c073b. Checked the model package cf369649bcd18e23375f5903d1bcb89d38db06e0208b00d4a5539d344913ab96 and [14 seasonal inputs](../results/2026-12-29-nhl-package-v3-seasonal-pins.json). Reproduced all five earlier-season fits and 18 original summaries, maximum difference 5.1e−11. Used Anchor_probability, NHL-ANCHOR-PRIOR-v1 and NHL-ANCHOR-UPDATE-v1. The latter combines a prior-season weight of 100 games with current results after seven days. The 2022–23 season initialized the comparison. Both subsequent seasons had been inspected before this diagnostic.

Revalidated the 852-row price ledger, [fixed selection](2026-12-29-nhl-anchor-market-results.md) and [three margin methods](2026-12-29-nhl-anchor-margin-results.md). Verified both sides of the same pregame capture, event, teams, price IDs, official schedule, prior result timing and forecasts. Input hashes were eb1b97c7a075d85f348e9815994ae296a219694ab4a06aefa74bd5be2a1defef for 326 contracts on 174 games and 3090a2f302c04a31ca3523cb35a095f9ddcc4beefc554c8ffced020f440ed3f0 for 54 contrasts. Historical issuance times remain unverified.

## Influence and uncertainty

Each comparison uses one observation per game within its market. Remove all home and away appearances of each participating club once, without refitting. Reconstruct all four full means from retained and excluded games. The omitted game counts sum to twice each full sample. The table counts how many of nine forecast and reference combinations retained the same sign under every omission in each column. A stable result can favor either side.

| Season and outcome | Games | Clubs | Fewest games left | Fewest groups left | Stable by club | Stable by calendar group |
|---|---:|---:|---:|---:|---:|---:|
| 2023–24 home win | 73 | 32 | 65 | 9 | 9 | 9 |
| 2023–24 home −1.5 | 41 | 32 | 36 | 7 | 6 | 6 |
| 2023–24 Over 6.5 | 41 | 30 | 35 | 6 | 6 | 6 |
| 2024–25 home win | 90 | 32 | 81 | 7 | 0 | 3 |
| 2024–25 home −1.5 | 54 | 32 | 48 | 6 | 3 | 0 |
| 2024–25 Over 6.5 | 27 | 26 | 22 | 5 | 3 | 9 |

- **Moneyline.** Against proportional market probabilities, original forecast minus market log loss was −0.004683. Negative favors the forecast. Club exclusions ranged from −0.013561 to +0.001907. The four reversals each removed just four to six games. Deleting a linked calendar group gave −0.010871 to −0.000437. The Brier difference of −0.001993 reversed in five club exclusions. Average home-win overprediction was 4.94 percentage points for the forecast and 5.37 for the market. Both still overpredicted after every club removal.
- **Puck line.** The original forecast continued to trail the market under all individual club exclusions in 2024–25. Against proportional prices the difference ranged from +0.002609 to +0.032563. Calendar group exclusions could reverse it.
- **Totals.** All three forecasts trailed the market in the full 27 games. For each of the two seasonal adjustments one club omission reversed that result under each reference. The original forecast still trailed after each omission.
- **Limitations.** Repeated games across overlapping omissions make the 1,656 rows dependent. No club-specific inference or new significance tests. The prior 27 linked-group intervals all included zero, with six to eight groups and Holm-adjusted p values of 1. For example, the 2024–25 proportional moneyline anchor interval was −0.02476 to +0.01539. Omission ranges are descriptive, not confidence intervals. No evidence for a change of champion, probabilities, app, sizing, segmentation or P&L.

[Detailed omissions](../reproduction/nhl-2026-12-04/anchor_club_detail.csv) SHA-256 5020c42b979f3712390aa67c014f83d861c605da53f82c2ff39b6d342e83c74e. [Summary of all 54 comparisons](../reproduction/nhl-2026-12-04/anchor_club_summary.csv) SHA-256 f10fdc0264ecffce906cebe80a232a82464d5c6d32d107f6f0ff63149a8a7f92.

## Registry, prospective study and next step

The live SQLite digest remained 7b1a6b7ffaf12d2a8dc36347b05cbc762e52aafb417af41a72462215fee7ad96. Rechecked the [dated inventory](../reproduction/nhl-2026-12-04/registry_dec29_2230.py) through 2026-12-29T22:30:35.420761Z. The 2,080 registered model and market objects reproduced digest 91e3f64a8b0f748fb1244d361018ca5845504216caabe6417df9276759820ef8. Still only the known generator hit. No frozen v0.1 rules or verified quote-time issuance cohort. Keep replay and discovery blocked.

[Watch and source receipts](2026-12-29-nhl-prospective-watch.md). All 11 December 29 totals pairs remain frozen. The two late games showed PRE. The Seattle check followed the scheduled cutoff, so its 8:11 p.m. pregame check is retained. Recheck both actual start times. No December 30 pair yet. No holdout outcomes used. Next [test the coverage of the 326 matched contracts against the full historical schedule](2026-12-29-nhl-anchor-coverage-protocol.md).

## Reproduction and checks

From docs/research/reproduction/nhl-2026-12-04 with original local inputs, the commands below passed. Eight focused checks passed before archive creation. Independent direct filtering reproduced all 1,656 retained samples and four metrics within 1e−13.

```powershell
python registry_dec29_2230.py C:/Github/Sports-Betting/data/gambling.sqlite
python price_origin.py
python dec29_native.py "$HOME/Documents/ChatGPT/Gambling/outputs" C:/Github/Sports-Betting/data
python anchor_market.py "$HOME/Downloads/NHL_SEGMENT_CHAMPION_CHALLENGER_PACKAGE.zip" "$HOME/Documents/ChatGPT/Gambling/outputs"
python anchor_margin.py --save
python -m unittest test_anchor_club -q
python anchor_club.py --save
```

From repository root, `python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py"` passed 866 tests and `python -m unittest discover -s scripts/research -p "test_nhl*.py"` passed 34. Staged scope, local links, pregame ledger and `git diff --cached --check` passed. Registry audit command `python -m unittest discover -s tests -p "test_nhl*registry*audit.py" -q` passed ten tests. Verification completed at 8:46 p.m. Central.
