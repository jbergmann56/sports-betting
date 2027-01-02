# League-wide SRS timing at historical Bovada captures

December 28, 2026, 10:44–10:50 p.m. Central. PR #80 started at 1c3ba30c9d485e2729a2ac714591b5f717c6d86c, with main at a49a4a255f3df1a775e8b55cc466081980d8decd.

The original two-team history screen missed **31 games on ten dates**. Their archived home-minus-away strength differences used other league results that were still unavailable when Bovada prices were captured. Exclude the corresponding 66 matches from comparisons that require that strength input at quote time. The raw market boards and the earlier two-team audit remain valid for their own purposes.

| Screen | Games | Home ML | Home PL | Over | Total matched contracts |
|---|---:|---:|---:|---:|---:|
| Side and line | 218 | 218 | 135 | 83 | 436 |
| Also both teams' preceding results | 206 | 206 | 125 | 78 | 409 |
| Also league SRS timing | 175 | 175 | 104 | 64 | 343 |
| Of those, original development | 85 | 85 | 50 | 38 | 173 |
| Of those, original 2025 holdout | 90 | 90 | 54 | 26 | 170 |

For comparisons requiring every game on a date to clear both timing screens, 23 of the 30 complete dates remain, covering 130 games and 256 side-and-line matches. The other 87 matches comprise 14 on dates with at least one failing game and 73 on partial dates. Side-and-line agreement varies by market within these dates.

For example, the March 6, 2023 boards for games 2022021006 and 2022021007 were captured at 23:27:34 UTC March 5. Both teams on each board had finished their previous games. Four other games in the archived ratings ended later. Two had yet to start, including [game 1004](https://www.nhl.com/scores/htmlreports/20222023/GS021004.HTM) at 00:11 UTC and [game 1005](https://www.nhl.com/scores/htmlreports/20222023/GS021005.HTM) at 02:08 UTC March 6.

## Evidence and reproducibility

Use the [original training conversations and V3 master](2026-12-29-nhl-original-training-sources.md), [pinned structural prediction archive](../results/2026-12-22-nhl-segment-archive-identity.json), [selected boards](2026-12-29-nhl-selected-game-boards.md) and [three contract ledgers](2026-12-29-nhl-five-excluded-date-contracts.md). The archived rebuild_nhl.py in NHL_ANALYSIS_AND_AUDIT_BUNDLE.zip has SHA-256 761bd9e1a345672f79edd2f150dc1aeca5b06b8c7ffcf633e29f0005ee337b3b. Its prior has weight five and its regular-season results are batched by league date. Reproduce each preceding season from 1,312 regular-season goal margins, with Arizona mapped to Utah. Refit the regular-season schedule through the preceding league date for current-season ratings. Playoff results never update this rating. Retain the archived previous-season versus current-season indicator per game.

For 2022–23 through 2024–25, the reconstructed team ratings matched both the master and all 654 structural track rows within 1e-8 goals. There were 42 previous-season and 176 current-season games. For the latter, check all preceding-date regular-season inputs scheduled from 12 hours before the quote onward. Archive each NHL Game Summary and receipt, resolve its local 12-hour start against the scheduled start and convert the final minute to UTC. Require the entire end minute to precede or finish at capture. The 105 reports yielded 67 distinct late inputs affecting 36 target games, five already excluded by the team screen. All 31 overlapping observations in the earlier previous-game ledger agreed on the end minute. The 12-hour lookback leaves unusually long delays from older starts unverified. This is a one-sided exclusion screen. Neither input publication times nor issuance of the forecasts at those prices has been demonstrated.

As a sensitivity check only, omit late inputs and repeat the strength solve. The absolute change in the home-minus-away gap for the 31 newly flagged games ranged from 0.00000782 to 0.01345104 goals. The size of the change never determines exclusion. The ledger records archived minus reduced gap. No adjusted prediction was scored. These deterministic counts use original development and holdout labels without outcome comparisons, statistical testing, clustering, confidence intervals or model selection. No native prospective outcomes entered the audit.

Run [league_srs_clock.py](../reproduction/nhl-2026-12-04/league_srs_clock.py) from an empty output directory with three paths in order, NHL_ML_DIRECT_RECONSTRUCTION_PACKAGE_V3.zip, NHL_SEGMENT_CHAMPION_CHALLENGER_PACKAGE.zip and Gambling/outputs/NHL_SRS_LEAGUE_CLOCK_20261229T0446Z. The last directory contains original HTML and JSON receipts named by game ID. Two runs agreed on both LF-normalized files.

- [218 game rows](../reproduction/nhl-2026-12-04/league_srs_clock.csv) SHA-256 48ec025d74b04e8448101036f4e288bcf56ea53eb6c98ae21ec808c35453247b
- [105 official reports and individual retrieval times](../reproduction/nhl-2026-12-04/league_srs_end_reports.csv) SHA-256 6a0b4d667cf92f9397965425c352cacc184718cd4d77b87d2b3c654ca9496c00

Verification passed with python test_league_srs_clock.py from the reproduction directory and python -m unittest discover -s scripts/research -p "test_nhl*.py" -q (34 tests). The initial full PR path check flagged additions to two shared documents. The [research roadmap](../ROADMAP.md) retains those entries under research scope.

For each of the 31 newly excluded games, the [all-edition ledger](../reproduction/nhl-2026-12-04/historical_market_reference_all_editions.csv) contains zero later captures by game ID. Earlier captures cannot repair an outstanding final. The next recovery target is an independently retained later board before the applicable cutoff, with the forecast receipt for that edition. The 343 remaining matches are an upper bound for this screen. Original v0.1 definitions, dispatch order and pre-quote issuance evidence remain missing. Replay, discovery, authority changes and sizing remain blocked.
