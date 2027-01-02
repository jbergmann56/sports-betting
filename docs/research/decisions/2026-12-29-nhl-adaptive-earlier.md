# Does the Week 8 improvement persist across seasons?

December 29, 2026, starting 7:12:41 a.m. Central. [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) at 51e54b5af8d5b0af93047f07bb50336f2e45135f. Main a49a4a255f3df1a775e8b55cc466081980d8decd. [Frozen comparison](2026-12-29-nhl-adaptive-earlier-protocol.md) · [Archive supplement](2026-12-29-nhl-adaptive-archive-protocol.md) · [Pregame checks](2026-12-29-nhl-prospective-watch.md)

**The adaptive league model improved late regular-season calibration in all four historical seasons. Its advantage over the market did not persist when each bookmaker response received equal weight.** The largest improvement came during discovery, which also had the most chronology exclusions. Keep Day-0 and V15 roles unchanged. This addresses the historical league distribution, separate from the Week 8 structural team model.

## Replication

Revisited Cleanup NHL Dataset Modeling and Continue NHL Model Progress in Gambling and the archived NHL Model thread. The [original V1 specification](2026-12-29-nhl-adaptive-v2.md) defines the previous-season distribution, the 100-game equivalent prior and each validation role. Verified 6,551 physical IDs, dates allowing the UTC day boundary, ordered teams, official final scores and phases. The 952 games ending in 2021 supply the first prior only. Every later season used its entire preceding season, regular and postseason, once. Before Week 8 both methods use that previous-season Over 6.5 frequency. Then the adaptive model combines 100 times that frequency and the number of Overs in completed lower analysis weeks, divided by 100 plus their game count.

The first three seasons use specification-based reconstruction. The previous-season reference agrees with all 4,198 available rate benchmark rows for season ends 2023–25 to ten-decimal rounding. The last season uses the original V2 archived forecasts after exact replication. These outcomes have been examined before. Only the original 2025 cohort has the frozen adaptive series in this check. No independent new holdout.

### Regular season from Week 8

One observation per game. Lower log loss and Brier are better. Bias is mean forecast minus event rate in percentage points. The final column omits each whole analysis week once and shows the range of adaptive minus fixed log loss.

| Season and original role | Games / weeks | Over rate | Bias fixed / adaptive | Fixed loss | Adaptive loss | Omit one week |
|---|---:|---:|---:|---:|---:|---:|
| 2021–22 discovery | 679 / 15 | 48.45% | −9.27 / −5.90 | .710325 | .699802 | −.01182 to −.00847 |
| 2022–23 specification selection | 974 / 21 | 48.97% | −1.72 / −1.23 | .693530 | .693471 | −.00043 to +.00013 |
| 2023–24 forward validation | 986 / 21 | 44.52% | +3.76 / +2.92 | .689978 | .688746 | −.00144 to −.00088 |
| 2024–25 historical test | 998 / 20 | 41.98% | +3.23 / +0.58 | .682357 | .681253 | −.00289 to −.00041 |

Across the 3,637 eligible late regular games, Brier also improved within every season. In forward validation it fell from .248416 to .247801 and in the historical test from .244618 to .244069. [Equal-season summaries](../reproduction/nhl-2026-12-04/adaptive_earlier_balanced.csv) average the within-season effects without pooling releases. Mean late loss differences were −.003938 in the three earlier roles and −.001168 across validation and test. The latter became −.000619 with equal block weights within seasons. The last season alone changed to +.000079 under equal block weights.

[Season and phase metrics](../reproduction/nhl-2026-12-04/adaptive_earlier_metrics.csv) show why the effect cannot be generalized. Weeks 1–7 are identical by design. Playoff loss differences in chronological order were −.01602, +.00373, −.01235 and +.00757 with only three or four groups each. Whole-season differences were −.00780, +.00019, −.00145 and −.00032. Leave-one-block ranges measure sensitivity. No model fitting, additional weight search, hypothesis family, statistical promotion or cash inference.

## Chronology exclusions

Of 5,599 target games, 5,255 in 119 of 129 [analysis blocks](../reproduction/nhl-2026-12-04/adaptive_earlier_blocks.csv) passed the date screen. Left both models out of paired scoring for the other 344 games. [150 input conflicts](../reproduction/nhl-2026-12-04/adaptive_earlier_conflicts.csv) include 34 on the same date as the first game in a block and 116 later. These count conflicting inputs, not target exclusions.

- In 2021–22, 149 source-week entries conflicted with the cutoff for seven regular weeks (311 target games) and two playoff groups (eight games). Preserved recorded labels even where they differ from elapsed weeks or playoff rounds. Later groups may use those games once their dates precede the cutoff.
- In 2023–24, Vegas at Dallas in round one shared May 5 with the start of Carolina at New York in round two. Under the frozen rule, all 25 round-two targets are excluded. No partial-week replacement or date repair. Early-week label overlaps do not supply current-season inputs before Week 8.

## Market-relative check

Verified both prices, original identifiers, response, receipt, cutoff, ordered teams and NHL start on [218 selected totals](../reproduction/nhl-2026-12-04/adaptive_earlier_boards.csv) across 35 Bovada responses. The [source ledger](../reproduction/nhl-2026-12-04/selected_game_boards.csv) retains URLs and outcome IDs. Of 83 lines at 6.5, one failed the historical input cutoff. The other 82 span 33 dates and 27 responses. Of 135 different lines, four also failed timing. Timing exclusions take priority in the ledger. No historical issuance confirmed.

[Ten official reports](../reproduction/nhl-2026-12-04/adaptive_earlier_reports.csv) cover the ends of the 2022 and 2023 seasons and eight closer games preceding the November 28, 2023 and January 16, 2024 captures. All eight ended before capture with a minute allowance. Reused the [previous season-end check](2026-12-29-nhl-original-v2-totals.md) and [15 January game reports](../reproduction/nhl-2026-12-04/adaptive_v2_clocks.csv) for the 2024–25 sample. Earlier scheduled starts at least 24 hours before capture pass a screen only. Original snapshot availability is unproven.

| Matched season | Games / responses | Fixed loss | Adaptive loss | Market loss | Adaptive minus market, equal responses |
|---|---:|---:|---:|---:|---:|
| 2022–23 | 10 / 6 | .69466 | .69357 | .67436 | +.01653 |
| 2023–24 | 42 / 10 | .68884 | .68833 | .69389 | +.00015 |
| 2024–25 | 30 / 11 | .68495 | .69047 | .69345 | +.00179 |

[All market comparisons](../reproduction/nhl-2026-12-04/adaptive_earlier_relative.csv) use normalized two-sided probabilities. Restricting to activated blocks leaves 7, 42 and 13 games. The game-weighted adaptive minus market loss was +.00891, −.00555 and +.01767 respectively. Dropping one response at a time allows a reversal in every activated sample. Shared captures and small samples limit inference. Do not treat the earlier reconstructed series as native deliveries. No v0.1 endpoint definitions or dispatch recovered. Original replay and dependent discovery stay blocked. No changes to betsheet, authorization, tiers, sizing or the sealed prospective holdout.

## Reproduction and follow-up

Run in the [research directory](../reproduction/nhl-2026-12-04/adaptive_earlier.py) with the original archives and private report receipts in Gambling/outputs/NHL_ADAPTIVE_ARCHIVE_20261229T131617Z.

```powershell
python adaptive_earlier.py "$HOME/Documents/ChatGPT/Gambling/outputs" "$HOME/Downloads"
python -m unittest test_adaptive_earlier -q
```

Rechecked [V1 and V2 source identities](2026-12-29-nhl-original-v2-totals.md) and [the V1 export](2026-12-29-nhl-adaptive-v2.md). The verifier pins the clean master, schedule, original release, prior reports and archived controls. SHA-256 for the two protocols after LF normalization is 9a37bc917d5391336a6b4865f14d4d2ae52dba3e793ecd90360642bed6ea1d2c and 3aefbb5380e934a57149e6a218836a8dfa280cd743749f52965ecb2bbd9f3966. SHA-256 for the ten new receipts in ID order is 6ae55cf4d5a1458d4de805dd65205a5445c472442f6e73c89dda27f7b2897b4b. Two full executions reproduced seven [pinned tables](../reproduction/nhl-2026-12-04/test_adaptive_earlier.py). Seven focused tests passed. Next trace the 149 conflicting recorded weeks to the source workbook and check which earlier history features actually relied on those week labels before drawing conclusions about other models.

From repository root, `python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py"` passed 339 tests and `python -m unittest discover -s scripts/research -p "test_nhl*.py"` passed 34. Staged scope, local links, pregame ledger and `git diff --cached --check` passed. Registry audit command `python -m unittest discover -s tests -p "test_nhl*registry*audit.py" -q` passed ten tests. Verification completed at 7:19 a.m. Central.
