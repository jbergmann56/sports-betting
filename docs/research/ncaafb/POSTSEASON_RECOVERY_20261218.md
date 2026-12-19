# Postseason source recovery and held-out probability audit

December 18, 2026, opening checkpoint for the night beginning December 18. Items N18-1 and N18-2. [Plan recorded before analysis](https://github.com/jbergmann56/sports-betting/commit/1171b1033d502135e4dbd76493752b25dea02a3f). Live research parent `1171b1033d502135e4dbd76493752b25dea02a3f`. PR 26 remains historical, closed and unmerged.

## Objective, population and provenance

Determine whether the adjacent postseason research has recoverable originals supporting a reproduced historical holdout comparison. The hypothesis is that its reported result can be reproduced independently within its own release domain. It supplies outcome-only candidate estimates, without historical sportsbook prices.

New evidence was found in [the original Drive project folder](https://drive.google.com/drive/folders/1kNqPYGyFAaxna0g1HjNdhnmuLIYeYQnr), including validation and source children. Earlier saved-file filename searches had missed this directory. Library title searches for the receipt, Dec 18 NCAAFB data and holdout forecasts found no corresponding originals. A fresh connected Drive folder search recovered them. This resolves the previously recorded receipt/training/holdout recovery blocker. Scratch originals were absent in this fresh workspace. No data was declared unavailable after Git-only search.

The [source manifest](evidence/20261218_postseason_recovery/manifest.json) records stable Drive IDs, byte counts, branch and model identity. The [new audit](evidence/20261218_postseason_recovery/audit.json) records all validation file hashes and three raw source hashes. Receipt SHA256 5d1f6df9ed21e282c7f95b28acfe560adb426ad3a2d1936c471e60a8e26fff03. Parameters c24438cbf5e3bc4e5eee7f15e53016cc8a5abf42dd551a53fb2dd0f54766981e, training d31aaf3a0cfa0be64e1d07a96807348543c4ba0c5e6227407fbaf38ae4bfd1cd, holdout e8575ace5a7895e7ce473e756d065d04dcfdabb6e343180c9730ebd453d06c3a all match the [adjacent decision](https://github.com/jbergmann56/sports-betting/blob/1e9556d8b29542268d952e6496f3be157db31992/docs/research/decisions/2026-12-18-ncaafb-bowls.md).

Train 274 games in 2015–2019 and 2021–2022. Holdout 119 in seasons 2023/2024/2025 (41/39/39), actual starts December 16, 2023 through January 3, 2026. Verify one unique game and no repeated postseason team within each season. Targets are the first postseason appearance per school, based on regular FBS-v-FBS weeks 1–15. Exclude canceled/nonfinal games, repeat playoff participants, 2020 and the invalid exploratory 2014 source. The regular-week limit may omit Army–Navy. No duplicate training/test IDs.

## Model and chronology

Release NCAAFB_BOWLS_SRS_PFPA_20261218_R1 uses separate least-squares margin (SRS, slope), L2 logistic away-win (SRS, slope, no intercept), and linear total (intercept, PFPA) candidates. Margin baseline is regular-season SRS difference, total baseline frozen PFPA, win baseline training away-win fraction 0.47445255. No market probabilities exist in this cohort.

Parameters and original predictions are read unchanged. The recovered result receipt finished December 18 at 20:04:39.236744 UTC. Held-out source responses were observed December 18 at 19:55:06/16/25 UTC for 2023/24/25. Each source raw digest matches its observation receipt, whose digest also matches the research receipt. All 13 output-file hashes match.

The saved schedules have blank target scores. Each retained cutoff follows the final regular-season scheduled start and precedes its first postseason target. Every target start agrees with its source event. These checks validate declared event ordering. They cannot establish when regular games ended or authenticate historical feature availability. Full reconstruction of the 160 archived responses and original R13 feature computation remains outstanding. The separate pinned archive is .local_archive/NCAAFB_R13_MODEL_ONLY_GITHUB_IMPORT.zip, SHA256 01d61849512f9422078c7c451f17718b9da5c34fdf58d428da5479ea097fe247. It differs from the regular-season R13 authority package.

## Quantitative reproduction

The original independent bowl verifier reproduced all 119 outcomes and exactly matched its saved result. The new audit independently recomputed every prediction and target from the pinned parameters and three archived postseason ESPN responses, with maximum error zero in this environment.

| Loss, lower is better | Baseline | Candidate | Candidate minus baseline |
|---|---:|---:|---:|
| Margin MAE, points | 13.532065 | 13.186829 | −0.345236 |
| Total MAE, points | 13.896181 | 14.069271 | +0.173090 |
| Away-win Brier | 0.244856 | 0.243390 | −0.001467 |

| Season | Games | Wins observed / predicted | Win Brier baseline / candidate |
|---|---:|---:|---:|
| 2023 | 41 | 17 / 19.34 | .246291 / .260622 |
| 2024 | 39 | 17 / 18.42 | .247377 / .245675 |
| 2025 | 39 | 12 / 17.88 | .240827 / .222988 |
| Combined | 119 | 46 / 55.64 | .244856 / .243390 |

The mean prediction is 46.75% vs 38.66% observed, an 8.10 percentage-point overprediction. A smaller paired Brier loss against the training constant does not establish calibration.

Three exploratory, fixed bins provide a descriptive diagnostic. The ranges were chosen for this audit, after the original overall calibration gap was known, and are not a new holdout selection policy.

| Predicted away-win band | Games | Mean predicted | Observed wins | Observed rate |
|---|---:|---:|---:|---:|
| Below .40 | 35 | 31.75% | 11 | 31.43% |
| .40 to below .60 | 68 | 49.88% | 29 | 42.65% |
| .60 and above | 16 | 66.30% | 6 | 37.50% |

Exhaustive equal-season resampling of three clusters reproduces candidate-minus-baseline loss ranges. Margin −.8214 to +.4511, total −.1011 to +.4155, Brier −.01784 to +.01433. These are descriptive extrema, not 95% confidence intervals. Only three seasons and few high-probability cases support limited calibration inference. Away/home ordering at neutral sites may be nonrandom. No new fitted correction or parameter change.

## Tests, decision and remaining plan

Three focused unit tests passed, including four rejection scenarios (changed bytes, NaN feature, wrong outcome, invalid forecast). Exact published metric reproduction passed. A second complete audit output was byte-identical. Source files and prior results remain immutable. Only research scripts/evidence and documentation are committed. Run python3 postseason_audit.py recovered, and python3 -m unittest -v test_postseason_audit from the evidence directory, with the original Drive inputs under recovered. Standard library only.

N18-1 is complete for original training/holdout/parameters, validation schedules, result receipt and held-out raw outcomes. N18-2 has completed prediction/outcome parity, split and schedule checks, paired losses, season diagnostics and probability bins. Upstream feature computation has not been independently reproduced. N18-3 found no new admissible pregame packet in these recovered data. A recent Drive filename query also returned no new NCAAFB files. This is a bounded search, not proof of absence across every source. N18-4 has recorded the checkpoint, pending GitHub readback and checks.

Full Plan B remains B1 segmentation Partial, B2 spread Partial, B3 moneyline Partial, B4 totals Partial, B5 validation Partial, B6 portfolio/sizing Pending, B7 promotion Pending and B8 comprehensive probability/eligibility Partial. Retrospective postseason holdout evidence is now independently reproduced at the forecast/outcome layer. Prospective admissions remain zero. Regular-season 130 verified outcomes, 111 paired games and original 12-test checkpoint are unchanged prior evidence and were not repeated.

No basis for replacing PFPA totals or promoting the win/margin candidates. ROI, sportsbook calibration, Kelly, actual cash P&L and modeldata imports remain unavailable. Frozen production roles, tiers, eligibility and sizing retain authority.

**Next task N18-2b.** Recover the exact model-only R13 package and all source response/receipt pairs. Verify original raw observations and recompute feature inputs against the pinned schedule and feature archive without fitting. If that remains blocked, quantify win calibration stability within the three held-out seasons using declared uncertainty, without optimizing thresholds. Original historical quote/feature clocks, independent new pregame forecasts, four provider crosswalks, distinct Challenger 2 and original R47 ledger/receipt remain separate blockers. No additional user approval is needed for the next read-only audit.
