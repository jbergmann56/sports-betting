# Which historical forecasts depend on the original week labels?

December 29, 2026, from 7:32:08 a.m. Central. [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) head a4d596c481b36e5bcaede30e872bed15a3e65a24. Main a49a4a255f3df1a775e8b55cc466081980d8decd. [Pregame watch](2026-12-29-nhl-prospective-watch.md).

**All 370 games enter the base training and earlier-season calibration samples for both later seasons. None is a target in those two seasons.** A later forecast could still change through training. The archived totals price adjustment includes only 29 of these games. Keep the original inputs and distinguish each model's training sample.

## Source reconstruction

Reopened [Cleanup NHL Dataset Modeling, Continue NHL Model Progress and the archived NHL Model chat](2026-12-29-nhl-original-training-sources.md). Checked the original October 6 [segment package](../results/2026-12-22-nhl-segment-archive-identity.json) for the six historical outcome and price tracks. Used the same pinned source scripts, schedule, 6,551-game master and base history as the [week-label audit](2026-12-29-nhl-week-source.md), without the later market repairs. Verified the 156-row registry by digest and checked the six sets of top-level counts. The archived package describes an earlier model than the [October 7 v0.1 proposal](2026-12-22-nhl-original-chat-rule-evidence.md).

[Reconstructed 740 team records](../reproduction/nhl-2026-12-04/week_inputs_sides.csv). For the previous season use regular games only. Estimate team strength by least squares on home goal margins, with separate centering in each connected group of opponents. For each league date solve again with a five-game prior weight using strictly earlier regular games. Rebuild the seven-day change against the last league date at least seven days earlier. Track each team's last ten game IDs and goals scored and allowed, excluding the current date. Compare original strength, prior, form and slope inputs to the archived records. Maximum observed discrepancy about 5 × 10⁻¹⁰. These are calendar cutoffs. The original forecast issue time remains unknown.

| Original season | Games | Dates | Original input | Elapsed week would use |
|---|---:|---|---|---|
| 2020–21 | 339 | Mar 28–May 15, 2021 | Prior season | Current |
| 2021–22 | 10 | Nov 28–29, 2021 | Current | Prior season |
| 2022–23 | 21 | Nov 25–26, 2022 | Prior season | Current |

Current strength still includes the five-game prior weight. The margin model also retains a separate prior-strength input. For prior-season mode the seven-day change is zero. Of the ten November 2021 games, seven pair teams from separate groups with no chain of shared opponents in the prior regular season. There are four such groups. The original calculation centers them separately, so results alone cannot establish their relative strength. Seattle at Buffalo on November 29 has no prior Seattle history. The current rating was −0.51704. The prior is blank in the evidence ledger. The archive uses zero for its missing prior-strength field and retains a missing indicator.

## Season-forward sample counts

[Annual samples](../reproduction/nhl-2026-12-04/week_inputs_folds.csv) show the earlier games whose inputs depend on the week definition. Count the base sample once per annual fit, across all six rows. The 1,200 warmup games enter each base fit. The 2021 fold has no prior out-of-season predictions for calibration. Its original margin and totals residuals use the warmup fit. Segment training uses only earlier years with resolved targets.

| Season ending | Base fit | Prior predictions | Affected in both | Affected targets | Affected in ML / PL / OU price training |
|---|---:|---:|---:|---:|---|
| 2021 | 1,200 | 0 | 0 | 339 | No segment fit |
| 2022 | 2,152 | 952 | 339 | 10 | No segment fit |
| 2023 selection | 3,553 | 2,353 | 349 | 21 | 349 / 349 / 10 |
| 2024 validation | 4,953 | 3,753 | 370 | 0 | 370 / 370 / 29 |
| 2025 historical test | 6,353 | 5,153 | 370 | 0 | 370 / 370 / 29 |

All 339 affected in 2020–21 lack original eligible Over prices. Two of the 21 in 2022–23 are totals pushes. Checked eligible target IDs against 13,604 prediction rows. There are no price targets in 2023–24. In 2024–25, 37 ML, 12 PL and 54 resolved OU targets remain. The 59 OU records include five pushes. Eligibility under the historical rules cannot verify a bookmaker, receipt or contemporaneous forecast. No odds substitutions or additional market records.

## Decision and verification

The local file delta since December 28 at 10 p.m. Central in Gambling, Downloads and project data yielded three registry filenames, one NBA and two NFL. The newly modified hockey ZIP found by name contains 96 club JSON files. Drive returned no NHL or hockey registry, v0.1 or composite filename matches. These bounded checks leave the exact rules, dispatch, timed historical prices and issuance unresolved. Leave v0.1 replay and dependent discovery blocked. Day-0, all releases, sizing and the app remain unchanged. No cash results inferred. No performance estimate or significance test applies to this deterministic input audit. The [fixed sensitivity protocol](2026-12-29-nhl-elapsed-phase-protocol.md) specifies a separate historical comparison before any model change.

In the [research directory](../reproduction/nhl-2026-12-04/week_inputs.py) with the original archives run

```powershell
python week_inputs.py "$HOME/Documents/ChatGPT/Gambling/outputs" "$HOME/Downloads"
python -m unittest test_week_inputs -q
```

Two executions matched both output hashes. [Five tests](../reproduction/nhl-2026-12-04/test_week_inputs.py) passed. Input phase ledger SHA-256 3f257b542fb2d45da3b3e0a237f79f38c7f7c992f8394c449f3aa64900cf78e8. Team ledger 7f2d87badea07d0ec18e24bcbd96fd4075c043bfbd41234f88c0e9169576f0fb. Fold ledger f3cb4a47316cc5056713d115658de965a1e3cf76744da1c6fd59da227aab6e68. Hashes use LF.

From repository root, `python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py"` passed 353 tests and `python -m unittest discover -s scripts/research -p "test_nhl*.py"` passed 34. Staged scope, local links, pregame ledger and `git diff --cached --check` passed. Registry audit command `python -m unittest discover -s tests -p "test_nhl*registry*audit.py" -q` passed ten tests. Verification completed at 7:38 a.m. Central.
