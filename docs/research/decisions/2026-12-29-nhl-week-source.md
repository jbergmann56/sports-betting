# How original week labels enter NHL training

December 29, 2026, from 7:27 a.m. Central. [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) at 082287838b6df9393cb871a14d10c90af6a7243e, main a49a4a255f3df1a775e8b55cc466081980d8decd.

**Retain the original weeks.** All 149 lower-week inputs flagged in 2021–22 can be traced to worksheet cells. Their dates make them unsafe for the [adaptive totals comparison](2026-12-29-nhl-adaptive-earlier.md) at the respective block cutoffs. Changing only these labels in a diagnostic copy left the structural totals features and frozen Day-0 group estimates identical. A blanket switch to elapsed weeks would change 370 other training rows.

## Source and design

Reviewed the [Gambling training sources](2026-12-29-nhl-original-training-sources.md), specifically Cleanup NHL Dataset Modeling, Continue NHL Model Progress and archived NHL Model. Used the original analysis bundle and segment package, separate from later direct moneyline repairs. This audit concerns feature construction across ML, PL and OU. It adds no prices or verified quote times. The original league totals design uses 2020–21 for the first prior, 2021–22 for discovery, 2022–23 for specification selection, 2023–24 for validation and 2024–25 for the historical test. The first four seasons are development in the master. Day-0 controls run through season end 2025. No fresh holdout or performance test here.

- Verified all 2,654 normalized records against cached column B in NHL_DB_Gamble91.xlsx. Of 2,131 linked games, 2,130 had a recorded week. B731 had a broken reference and the original process used elapsed week for 2021020216. The other 153 rows lack game IDs. Checked source week, fallback rule, phase and physical identity against the 6,551-game master and original base features. The original scripts read the workbook value and prefer the recorded week. Without one, they use elapsed weeks for regular games or 90 plus official round for playoffs.
- The [151 source rows](../reproduction/nhl-2026-12-04/week_source_cells.csv) represent 149 distinct conflicting inputs. Games 2021020535 and 2021020518 appear twice with consistent labels. There are 148 exact source matches. Retained the documented date shift on row 1334, missing date recovery on 1460 and opponent correction on 1851. These are source mappings, with no new repairs.
- All 141 regular-season rows covering 139 games subtract one week in a formula anchored to C496. Resolved shared Excel references and reproduced each cached value. Row 1460 uses C1459, the other 140 use the same row. All 139 fall one label below elapsed week. Ten playoff games have literal labels, five at 92 for round three and five at 93 for round four. This verifies how the inputs were built. It does not establish why the convention was chosen.

## What depends on week

| Model component | Direct check | Consequence |
|---|---|---|
| Adaptive league Over 6.5 | Nine affected 2021–22 blocks use lower weeks that include games dated on or after the block start. | Keep 319 targets excluded. The separate 25 playoff targets in 2023–24 remain excluded for overlapping rounds. |
| Structural totals | Rebuilt date-ordered histories twice, varying only the 149 labels to elapsed week or official round. Compared every phase and feature vector with the original, including the earlier warmup season. | Zero changes. The 139 regular games remain after Week 7 and the ten playoff games remain playoffs. |
| Frozen Day-0 | Matched 20,470 controls by ID, date, ordered teams, week and early flag. Across the 139 regular games, varied week on 832 rows in a temporary copy. No controls on the ten playoff games. | All 22 fitted parameter groups exactly identical. Grouping uses market, side and the existing segment. This does not test upstream regeneration of segments. |
| Broad sensitivity | Apply elapsed week or official round to the full structural input history in memory. | [370 other games](../reproduction/nhl-2026-12-04/week_source_phase.csv) changed phase and attack or defense input. 339 in 2020–21 and 21 in 2022–23 moved from early to late. Ten in 2021–22 moved from late to early. |

These are deterministic equality checks. No statistical inference, probability changes, staking, cash results or segment tier decisions. v0.1 and dependent discovery remain blocked on dated rules, dispatch and verified historical quote and forecast timing. Next trace the original prior-season and current-season inputs for the 370 games and identify which enter each training fold before any weighting comparison.

## Independent pregame receipt

GitHub returned HTTP 200 at **13:27:28 UTC (7:27:28 a.m. Central)** on December 29 for the [exact saved pairs at commit 0822878](https://github.com/jbergmann56/sports-betting/blob/082287838b6df9393cb871a14d10c90af6a7243e/docs/research/reproduction/nhl-2026-12-04/dec29_native_pairs.csv). Contents API request DDDD:3A3CB2:1DEA0F8:5689F51:6B33B540, blob 3e194dec77c50f65d11f799a83db54f59bb82af8. The decoded 9,874 bytes matched SHA-256 83fcce803d16f8cdc3a53ed6b6bb30335bad11493a1dbfb9be60b662b7397eb8. This establishes an independent upper bound on availability before all 11 scheduled starts. Preserve the separate feed, registration and local check times. Actual starts and settlement remain pending. No grading. [Original run details](2026-12-29-nhl-native-freeze.md).

## Reproduction

In the [research directory](../reproduction/nhl-2026-12-04/week_source.py) with the two original Downloads archives and the Gambling authority packages, run

```powershell
python week_source.py "$HOME/Documents/ChatGPT/Gambling/outputs" "$HOME/Downloads"
python -m unittest test_week_source -q
```

The verifier pins the master, schedule, conflict ledger, workbook, source map, base features, original scripts and frozen Day-0 inputs. Two executions produced identical tables. [Five checks](../reproduction/nhl-2026-12-04/test_week_source.py) passed, including shared formula rejection and the saved pairs digest.

From repository root, `python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py"` passed 348 tests and `python -m unittest discover -s scripts/research -p "test_nhl*.py"` passed 34. Staged scope, local links, pregame receipt digest and `git diff --cached --check` passed. Registry audit command `python -m unittest discover -s tests -p "test_nhl*registry*audit.py" -q` passed ten tests. Verification completed at 7:31 a.m. Central.
