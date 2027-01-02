# Complete pregame slates narrow the totals comparison to a tie

December 29, 2026 · [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) from 707e8ee94928b2d074005900eb626fc1053f8dbc · main a49a4a255f3df1a775e8b55cc466081980d8decd

**The count model and the no-vig market had nearly identical log loss across 121 decisions.** Giving each date equal weight reversed their ranking. Only 23 of 678 dates had one complete archived response with all required historical inputs available. These dates cannot establish performance across the league. Day-0 retains its authority. No probability, tier, sizing or betsheet change.

## What could be reconstructed

The [Gambling training sources](2026-12-29-nhl-original-training-sources.md) and [October workbook revisions](2026-12-29-nhl-october-drive-fields.md) distinguish original historical fields from later retrievable prices. The [protocol](2026-12-29-nhl-complete-lines-protocol.md) was fixed after the [earlier sample analysis](2026-12-29-nhl-mean-attribution-results.md) and before this comparison. SHA-256 2068c513a454b85257261f2157dc4662f4577203d6bee4f7bed0579b261ec6c9.

| Season | League dates | Dates with any retained game | Scheduled games on those dates | Games with prices | Before first start | Complete dates | Dates ready | Games ready |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 2022–23 | 222 | 9 | 59 | 21 | 14 | 2 | 2 | 4 |
| 2023–24 | 232 | 19 | 116 | 93 | 80 | 12 | 9 | 55 |
| 2024–25 | 224 | 19 | 130 | 104 | 92 | 16 | 12 | 71 |
| Total | 678 | 47 | 305 | 218 | 186 | 30 | 23 | 130 |

Verified 4,198 games across 96 team schedules. No eligible archived game on 631 dates. Rechecked 264 game observations from 39 archived Bovada responses with 1,584 sides. No new odds were fetched. Checked [NHL start reports](../reproduction/nhl-2026-12-04/slate_starts_reports.csv) for all 305 games, including those missing prices. Actual starts were 4–33 minutes after scheduled times. The closest retained capture was 518 seconds ahead of its reported start minute. Using first reported start in place of first scheduled start adds zero games. We require both and enforce book starts separately.

[Date coverage](../reproduction/nhl-2026-12-04/slate_starts_dates.csv) · [Every capture and exclusion](../reproduction/nhl-2026-12-04/slate_starts_games.csv) · [390 two-sided markets](../reproduction/nhl-2026-12-04/complete_lines_pairs.csv)

Forty complete date and response combinations covered 30 dates and 168 distinct games. Selected the latest single complete response before the first game on each date. Excluded seven dates with 38 games when at least one game failed the team history or league strength checks, including the uniform 24-hour check. The remaining 23 dates draw on 22 responses. Captures preceded first scheduled starts by 1,009 to 368,482 seconds. One game in the evaluation changed capture from the individual selection. Colorado at Utah on December 27, 2024 moved from 22:20:26 to 21:59:46 UTC. The moneyline changed. The total, its prices and both price IDs stayed the same.

The original structural contracts matched 130 moneylines, 81 puck lines and 45 totals. All three matched for 28 games. The separate workbook price comparison retained only [two exact totals](2026-12-29-nhl-four-workbook-delivery-leads.md), Chicago at Utah and the Rangers at Pittsburgh, rows 2599 and 2601. The two other leads lost their dates when other games failed. **No verified historical forecast receipt.** The original dated v0.1 registry, exact endpoints, missing-input rules and dispatcher remain unresolved. Keep replay and subsequent segment discovery blocked.

## Historical calibration

NHL-COUNT-TIE-OFFSET-v1 is the reference count model. NHL-COUNT-MEAN-RATIO-v1 adds the prior-season correction. Recreated expanding forecasts and the original 163-game comparison. Each correction used 1,400 preceding-season games. Cutoffs June 14, 2023 at 02:56 UTC and June 25, 2024 at 02:54 UTC precede applicable captures. The four games from 2022–23 are training-season observations only. The 2024–25 holdout has been inspected before. These are exploratory reconstructions. Prospective outcomes remain sealed.

[Forecasts and lines](../reproduction/nhl-2026-12-04/complete_lines_forecasts.csv) · [Full calibration metrics](../reproduction/nhl-2026-12-04/complete_lines_metrics.csv) · [Four paired tests](../reproduction/nhl-2026-12-04/complete_lines_tests.csv)

Conditional Over log loss at the posted total, lower is better. The market normalizes both implied probabilities. The six-hour group is included in the 24-hour group.

| Sample | Games | Decisions | Dates | Blocks | Market | Offset | Ratio |
|---|---:|---:|---:|---:|---:|---:|---:|
| Original game selection | 163 | 156 | 30 | 19 | .695264 | .694634 | .698984 |
| Complete dates | 126 | 121 | 21 | 17 | .698349 | .698341 | .703180 |
| 2023–24 | 55 | 52 | 9 | 8 | .701684 | .702016 | .706835 |
| 2024–25 | 71 | 69 | 12 | 9 | .695836 | .695572 | .700426 |
| Within six hours | 86 | 81 | 9 | 8 | .703574 | .700933 | .705229 |
| Within 24 hours | 119 | 114 | 17 | 15 | .699278 | .698048 | .702843 |
| Beyond 24 hours | 7 | 7 | 4 | 4 | .683221 | .703124 | .708666 |

Overs won 47.93% of decisions against 50.10% from the market, 50.36% from offset and 49.71% from ratio. Both models expected 5.76 pushes and five occurred. With dates weighted equally, market loss was .693697, offset .694286 and ratio .699715. The apparent advantage within six hours rests on eight blocks. Both season splits and the longest lead times also fall below 12 blocks. Treat these as descriptive.

Each physical game enters once. Monday calendar weeks sharing a response form one block. Offset minus market was −0.000008 with a 95% cluster interval of −0.016478 to +0.016462 and Holm p=1.00. Omitting one block at a time moved this between −0.006076 and +0.002539. Ratio minus market was +0.004831 and also crossed zero. Ratio lost to offset in all single-block omissions on binary and three-way scoring. Their full differences were +0.004839 and +0.004622 respectively. Both Holm p-values were 0.1099. No comparison passed the four-test correction. No realized cash performance is inferred.

**Next.** Check the 21 additional observations from earlier complete responses on eligible dates for changes in prices and contracts across all three markets. Keep them paired to the same games and preserve the original selection.

## Reproduction and verification

Run started 15:19 UTC. From docs/research/reproduction/nhl-2026-12-04 with the pinned Gambling archives, run [python slate_starts.py](../reproduction/nhl-2026-12-04/slate_starts.py), [python complete_lines.py](../reproduction/nhl-2026-12-04/complete_lines.py) and [python earlier_drive_fields.py](../reproduction/nhl-2026-12-04/earlier_drive_fields.py). All eight outputs reproduced byte for byte. [Nine focused tests](../reproduction/nhl-2026-12-04/test_complete_lines.py) passed with python -m unittest test_complete_lines -q.

Gambling/outputs/NHL_SLATE_STARTS_20261229T152033Z retains 187 new reports with individual receipts. Reused 118 archived reports. For [Prague](https://www.nhl.com/scores/htmlreports/20242025/GS020001.HTM) verified byte equality to the earlier archive and converted October 4, 2024 19:14 CEST to 17:14 UTC separately. Source folder map, receipt hashes and individual report hashes are pinned in the code and report ledger.

| Output | SHA-256 |
|---|---|
| Starts, reports | c21ccafaeefb2692aecb577e34584d7ddb4a47c0eb204455d57f606d0729b656 |
| Starts, dates | 693ed06351668e9c60540abb45b2be47623088adbd12cf73e0bec2f7000cf5e8 |
| Starts, games | b76b72f3ed8b8080294cdf4de03b98f2da3058cb222f63276ab641428ef8d958 |
| Market pairs | f1311d2bee79bd347adbb10b89ed54f4723b8795e8994f88734f7973d6ef4bd0 |
| Forecasts | 5fc9f6423d79683fe1200e9e7f0aa90bb6019af8ccdeed6a977ade8ec1acc2dd |
| Metrics | a8d0fd0f440da7e879d11e85fb9493147d1c24be55f62465f650ac7a7f6f1f14 |
| Tests | 55c9a27b8bcbe5ab312dfa538d4d9436bb212414f4103021fb452102c010976c |

From repository root, `python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py"` passed 437 tests and `python -m unittest discover -s scripts/research -p "test_nhl*.py"` passed 34. Staged scope, local links, pregame ledger and `git diff --cached --check` passed. Registry audit command `python -m unittest discover -s tests -p "test_nhl*registry*audit.py" -q` passed ten tests. Verification completed at 9:32 a.m. Central.
