# Should early NHL scoring averages include the prior season?

December 29, 2026 from 8:32:23 a.m. Central. [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) starting head e3214b24bcd118f44e2386777f6c8c503ed96140. Main a49a4a255f3df1a775e8b55cc466081980d8decd. [Pregame ledger](2026-12-29-nhl-prospective-watch.md).

**Keep current-season scoring windows.** Extending short windows with prior regular-season results gave no reliable advantage. The direction reversed between seasons. The parent forecast had the smallest average absolute goal error and the best Brier score at 6.5 among these Poisson variants. No authority or daily betsheet change.

## Design and population

Revisited the [Gambling project cleanup and progress chats and archived NHL Model](2026-12-29-nhl-original-training-sources.md). The [opener study](2026-12-29-nhl-opener-results.md) found no primary timed observations with short but populated histories. The [fixed study design](2026-12-29-nhl-short-history-protocol.md) instead uses goals from all eligible historical games. Protocol SHA-256 9b90d8906ed7c75c9cc58533622716e450c9723bc9f363f86375be951a349c2d.

Verified the October 8 V13 master (SHA-256 ae2b264667e91ea1fc16e2b35ca9f840ff8624750cd6d84bc5f65ee10ae5df12) against both club schedules across 6,551 games. Reproduced the 4,198 [parent structural rates](../reproduction/nhl-2026-12-04/count_distribution_rates.csv). Require prior league dates, earlier scheduled starts at least 12 hours apart and the same team abbreviation to extend scoring history. The shortest primary interval was 21 hours. This is a chronology screen. It cannot verify result publication times.

[History ledger](../reproduction/nhl-2026-12-04/short_history_windows.csv) covers regular-season games with at least one result per team and a smaller team history of one through nine. Use the previous regular season's last games to fill only missing slots in each five- and ten-game average. Eight Seattle training games and eight Utah test games lacked matching prior scoring histories. Leave original training inputs unchanged there. Preserve the parent's existing strength series separately.

| Season ending | Historical role | Comparable games | Training games | Training histories changed in REFIT |
|---|---|---:|---:|---:|
| 2023 | Development | 150 | 1,401 | 138 |
| 2024 | Development, primary | 147 | 2,801 | 288 |
| 2025 | Previously examined holdout, primary | 141 | 4,201 | 435 |

The [fit ledger](../reproduction/nhl-2026-12-04/short_history_fits.csv) records exact cutoffs, transformations, coefficients and hashes. Each fit starts with season end 2022 and ends before the target season. NHL-COUNT-CARRY-FIXED-v1 applies the original NHL-COUNT-STRUCT-EXP-v1 parameters to the extended windows. NHL-COUNT-CARRY-REFIT-v1 changes the same features during training. Both use the identical ten structural fields and exclude prices. The league comparator uses the previous full season's mean as the Poisson rate.

## Results

[Matched forecasts](../reproduction/nhl-2026-12-04/short_history_rates.csv) cover 288 primary games on 49 dates, October 12, 2023 through November 3, 2024. Actual average 6.382 goals. Seven or more occurred in 49.65%. Lower errors are better.

| Method | Mean goals | Mean absolute error | Count log loss | Predicted Over 6.5 | Brier |
|---|---:|---:|---:|---:|---:|
| Prior league mean | 6.276 | 1.935 | 2.28258 | 43.79% | 0.25394 |
| Current scoring windows (EXP) | 6.258 | 1.919 | 2.28099 | 43.50% | 0.25187 |
| Extended windows (FIXED) | 6.251 | 1.925 | 2.28084 | 43.39% | 0.25295 |
| Extended and retrained (REFIT) | 6.251 | 1.924 | 2.28111 | 43.39% | 0.25288 |

[Paired count loss tests](../reproduction/nhl-2026-12-04/short_history_tests.csv) use one row per physical game and Monday-based calendar blocks. Only nine weeks, four in the earlier season and five in the later season, with repeated teams. Intervals are fragile. All three Holm-adjusted p-values are 1.00.

| Difference | Mean | 95% cluster interval | 2023–24 | 2024–25 |
|---|---:|---:|---:|---:|
| FIXED minus EXP | −0.00015 | −0.00678 to +0.00647 | +0.00291 | −0.00335 |
| REFIT minus EXP | +0.00012 | −0.00693 to +0.00717 | +0.00333 | −0.00322 |
| REFIT minus FIXED | +0.00027 | −0.00042 to +0.00097 | +0.00041 | +0.00013 |

Leaving out one week reverses the sign of each comparison against EXP in at least one case. [By history length](../reproduction/nhl-2026-12-04/short_history_metrics.csv), extending the inputs increased mean absolute error from 2.011 to 2.025 goals on the 130 games with one to four previous results. At five to nine results it changed from 1.843 to 1.842 on 158 games. No subgroup tests. Over 6.5 is a fixed diagnostic. No inference about price, returns or market superiority.

## Supplemental checks after seeing the results

**Regulation ties.** Reproduced the archived [tie-aware distribution](2026-12-29-nhl-count-tie-results.md) without fitting anything. [Both clubs' final-period records](../reproduction/nhl-2026-12-04/short_history_finishes.csv) show 122 games already above 6.5 after regulation. Another 17 overtime and four shootout decisions followed a 3–3 tie, bringing the final count to 143. NHL-COUNT-TIE-EXP-v1 raises the forecast from 43.50% to 45.86% while preserving the mean. Brier improves from 0.25187 to 0.24951. The tie estimate remains low at 16.54% versus 19.44% observed. This exploratory check shares the same sample. No additional significance claim.

**Original v0.1 inputs.** The [October 6 source archive](2026-12-29-nhl-october-registry-delivery.md) precedes the [October 7 proposal](2026-12-22-nhl-original-chat-rule-evidence.md). Verified model_nhl.py (e051d1665616c51e038a73cdc8a38f7c37c976bb4b73f3c8ab5d5aea71f90bfa) and segment_nhl.py (daff0ce38266d27d0567b1f452c1cda53743c6739acc18e4bf21470206e28657). The [4,198-game source comparison](../reproduction/nhl-2026-12-04/short_history_lineage.csv) verifies that form_net_diff used prior regular-season scoring in all 978 weeks 1–7 games. The old source maps Utah to Arizona for that feature. Of 474 games with ten prior results per team, 473 differed from the current ten-game net difference. All 446 shorter comparisons differed and 58 openers had undefined current form. The old totals gap equals total_forecast minus the track line. No original blended-total definition is established by those fields.

**Price overlap.** [Linked the original price rows](../reproduction/nhl-2026-12-04/short_history_prices.csv) to the [264 retained editions](../reproduction/nhl-2026-12-04/edition_market_pairs.csv) using the older archive's phase labels only. Of 79 early PL snapshots on 42 games, two games overlap original PL price rows. Both were captured October 21, 2022 at 01:05:30 UTC. Winnipeg at Vegas has a home −1.5 in both files, but workbook +125/−145 versus Bovada +115/−135 (home/away). Tampa Bay at Florida has home −1.5 in the workbook and +1.5 in the response. None of 172 late regular-season totals snapshots on 163 games overlaps an original OU price row. The 13 playoff snapshots are outside these phase comparisons. These findings concern only the October 6 archive, not the availability of standalone quotes. No hypothetical segment assignments.

The frozen replay and dependent discovery remain blocked. Need the original dispatch, exact boundaries, missing-input rules, net and blended-total definitions and timed pregame forecasts for eligible contracts. Next trace the blended-total definition in dated exports and compare regulation tie calibration across seasons. No prospective outcomes opened, historical fills, production changes or cash inference.

## Verification

Ran [python short_history.py](../reproduction/nhl-2026-12-04/short_history.py) and [python short_history_sources.py](../reproduction/nhl-2026-12-04/short_history_sources.py) twice in the reproduction directory. All eight ledgers reproduced by hash. The code requires the original Gambling archive, Downloads packages and pinned research files. Rate ledger SHA-256 1865832d7b45a90a635e6a71686bf4fb7218fc084d81cd9f5f3af853586ab0bc. [Eight focused tests](../reproduction/nhl-2026-12-04/test_short_history.py) passed with `python -m unittest test_short_history -q`.

From repository root, `python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py"` passed 395 tests and `python -m unittest discover -s scripts/research -p "test_nhl*.py"` passed 34. Staged scope, local links, pregame ledger and `git diff --cached --check` passed. Registry audit command `python -m unittest discover -s tests -p "test_nhl*registry*audit.py" -q` passed ten tests. Verification completed at 8:40 a.m. Central.
