# NHL calibration and game-level probability error

December 29, 2026. Started 10:11:05 p.m. Central. [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) starting head 95bceb3c27c59519b239596874a7f08bd0d130ca, main a49a4a255f3df1a775e8b55cc466081980d8decd. [Progress and overnight record](nhl-plan-a-current-progress.md).

**The rolling adjustment nearly matched the 2024–25 Over 6.5 rate, but the prior-season adjustment had the lowest average squared error per game.** The rolling adjustment overpredicted by 0.076 percentage points overall. Within its 30–40% band it forecast 38.25% on average and 47.39% went Over in 249 games. In the 50–60% band it forecast 51.07% and 21.05% went Over, based on only 19 games in eight weeks. Errors in different directions can cancel in the season average. These historical results do not establish a new champion.

## Sample and method

Followed the [fixed protocol](2026-12-29-nhl-anchor-brier-protocol.md), SHA-256 5a90c965cbd69c2087f750b0ab2d66fafb5cd641ab3d55d45df4fcb2a56bfb0b. Revisited the [Gambling cleanup and progress chats and archived NHL Model](2026-12-29-nhl-original-training-sources.md). Rechecked original model package cf369649bcd18e23375f5903d1bcb89d38db06e0208b00d4a5539d344913ab96, [14 seasonal inputs](../results/2026-12-29-nhl-package-v3-seasonal-pins.json), five prior-season fits and 18 original summaries, maximum difference 5.1e−11. Reproduced the [fixed forecasts](../reproduction/nhl-2026-12-04/anchor_season_games.csv) d282cfe1b955ec1eb2ba4368785b56dbba49f2cb9106e9d53ee4abe9ed37136d and [parent summary](../reproduction/nhl-2026-12-04/anchor_season_summary.csv) 5186c9f571e8fce06d7c2af989df0c8abba4a6ff6575ef55135753869c9a89c1.

The three forecasts are Anchor_probability, NHL-ANCHOR-PRIOR-v1 and NHL-ANCHOR-UPDATE-v1. The first adjustment uses only the preceding season's intercept correction. The second uses a prior weight of 100 games and adds results at least seven calendar days old. The 2022–23 season initialized the comparison. Kept all 1,400 games from October 10, 2023 to June 24, 2024 and all 1,398 games from October 4, 2024 to June 17, 2025. Playoffs included. Each physical game contributes once per market. No price filter, imputation, re-estimation or prospective outcomes. Historical issuance remains unverified. Both seasons have been inspected.

For each forecast use fixed 10-point probability bands. Reliability measures squared gaps between forecasts and observed rates within bands. Lower is better. Resolution measures how much band event rates differ from the season average. Higher indicates greater separation, though sparse bands can exaggerate it. Both terms weight by game count. The Brier score equals outcome variance minus resolution plus reliability plus a remainder for variation within bands. That remainder is the weighted within-band forecast variance minus twice its covariance with outcomes. Checked this identity for all 18 full samples and 675 weekly exclusions. Maximum absolute residual was 8.33e−17. Of 180 bands, 70 were empty and left unestimated.

## Brier scores

Lower is better. Omission ranges compare the prior-season and rolling forecasts separately with the unadjusted anchor, in that order. Negative differences favor the adjustment.

| Season and outcome | Anchor | Prior season | Rolling | Prior minus anchor, omit one week | Rolling minus anchor, omit one week |
|---|---:|---:|---:|---:|---:|
| 2023–24 home win | 0.236779 | 0.237700 | 0.237123 | +0.000762 to +0.001170 | +0.000176 to +0.000442 |
| 2023–24 home −1.5 | 0.215290 | 0.215322 | 0.214796 | −0.000679 to +0.000492 | −0.000997 to −0.000139 |
| 2023–24 Over 6.5 | 0.248326 | 0.248193 | 0.247822 | −0.000151 to −0.000115 | −0.000656 to −0.000325 |
| 2024–25 home win | 0.238415 | 0.237731 | 0.237625 | −0.000775 to −0.000551 | −0.000877 to −0.000526 |
| 2024–25 home −1.5 | 0.225981 | 0.226292 | 0.226308 | +0.000076 to +0.000571 | +0.000076 to +0.000570 |
| 2024–25 Over 6.5 | 0.247455 | 0.246213 | 0.246862 | −0.001619 to −0.000777 | −0.001002 to +0.000033 |

- **Moneyline.** Both adjustments increased error in 2023–24 and reduced it in 2024–25. Neither direction changed after deleting any single week in its respective season.
- **Puck line.** The 2023–24 prior-only comparison reversed under 15 of 38 exclusions. In 2024–25 the anchor retained lower error than both alternatives under all 37 exclusions.
- **Totals.** For 2024–25, prior-only reliability error was 0.000610 against 0.001952 for the anchor and 0.002921 for rolling. Rolling had higher resolution (0.001046 versus 0.000050 prior-only), with three occupied bands per model. Removing the 52 games in the week of March 31, 2025 reversed the rolling advantage over the anchor. The prior-only difference remained negative in all 37 deletions.

The ranges measure sensitivity, not confidence. Calendar weeks preserve complete dates. Clubs recur, and deleting one week leaves highly overlapping samples. The [parent study](2026-12-29-nhl-anchor-season-results.md) used calendar-week clustering and Holm adjustment for nine log-loss tests. None passed at 5%. This descriptive breakdown adds no tests or multiplicity family. No release, tier, authorization, probability, app, sizing or P&L change. Next [separate same-date and between-date forecast variation](2026-12-29-nhl-anchor-dates-protocol.md).

## Evidence and checks

| Output | Rows | SHA-256 |
|---|---:|---|
| [Probability bands](../reproduction/nhl-2026-12-04/anchor_brier_bands.csv) | 180 | 9d7852b3223db73a19e063a7c73195863f4fc1d10957d386d047091c57148b3a |
| [Full scores](../reproduction/nhl-2026-12-04/anchor_brier_summary.csv) | 18 | 336f7640bcf8b839f5a2b2647fcdb92833fd00aa3fbf4ce9ce3c09cb973c9dfd |
| [Week omissions](../reproduction/nhl-2026-12-04/anchor_brier_omissions.csv) | 675 | 858b24edb2a0d7a1e56b595aa28c04fb482edbb127b468458e5e321b9fcc6ebd |
| [Paired omissions](../reproduction/nhl-2026-12-04/anchor_brier_differences.csv) | 450 | fb27574b20c253534ef0cb5fbe72437296256d1166883b7a8241e5345c3ed5f2 |
| [Ranges and sign changes](../reproduction/nhl-2026-12-04/anchor_brier_ranges.csv) | 30 | e42a8d31b582aa3bbfb03d3c0518a70b0de32da4382277aa77f6cce7d303c3a5 |

[Forecast watch](2026-12-29-nhl-prospective-watch.md). All 16 prospective pairs remain sealed. December 30 has zero verified pairs so far, five games scheduled, first at 3 p.m. Central. SQLite SHA-256 c96818a1e8adf578798e9ac5c47c15cb18b7c9eef971fd8c939bcab7a8a8539f. The 2,080-object market/model inventory reproduced 91e3f64a8b0f748fb1244d361018ca5845504216caabe6417df9276759820ef8. Only the known generator matched. Keep v0.1 and dependent discovery blocked pending original routing rules and verified issuance evidence.

From docs/research/reproduction/nhl-2026-12-04 with original sources mounted, the following commands passed. Eight focused tests passed before saving. Independently checked all full-sample components by raw moments and all weekly Brier levels and contrasts by direct game filtering.

```powershell
python registry_dec29_2230.py C:/Github/Sports-Betting/data/gambling.sqlite
python price_origin.py
python dec29_native.py "$HOME/Documents/ChatGPT/Gambling/outputs" C:/Github/Sports-Betting/data
python anchor_market.py "$HOME/Downloads/NHL_SEGMENT_CHAMPION_CHALLENGER_PACKAGE.zip" "$HOME/Documents/ChatGPT/Gambling/outputs"
python anchor_margin.py --save
python -m unittest test_anchor_brier -q
python anchor_brier.py --save
```

From repository root, `python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py"` passed 889 tests and `python -m unittest discover -s scripts/research -p "test_nhl*.py"` passed 34. Staged scope, local links, pregame ledger and `git diff --cached --check` passed. Registry audit command `python -m unittest discover -s tests -p "test_nhl*registry*audit.py" -q` passed ten tests. Verification completed at 10:16 p.m. Central.
