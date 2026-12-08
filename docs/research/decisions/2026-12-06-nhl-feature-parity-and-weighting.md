# NHL feature parity and exploratory weighting

December 6, 2026. Research only. This record concerns the later segment-package
base models; it does not recover historical v0.1 or establish production Day-0
superiority. No release, probability authority, tier, Kelly or betsheet changed.

## Verified reconstruction

The recovered authority archive contains the schedule, rebuilt master, OOS
ledger and source functions. Independent date-batched reconstruction matches
131,020 feature values across 6,551 games at tolerance 1e-8; maximum error is
1.3101e-14. The source converts timestamps to America/New_York league dates.
Using raw schedule dates initially produced 357 rest/slope discrepancies;
applying that documented conversion resolves them. Both replay versions remain
preserved outside Git.

Re-execution of reviewed archived base functions matches all five 2021–2025
folds: 65,510 comparisons across ten forecast/probability fields, zero failures
at 1e-8, maximum error 4.9990e-10. No serialized model was loaded. Independent
standardized ridge calculations additionally reproduce the 1,398-game 2025
raw margin and total forecasts. Earlier-OOS residual calibration matches all
2022–2025 folds; fixed Over6.5 distribution arithmetic matches all 6,551 rows.
These establish numerical reconstruction, not source capture-time eligibility.

Local root: `Gambling/outputs/NHL_RESEARCH_20261206/`.

| Artifact | SHA-256 |
|---|---|
| `independent_feature_replay_v2.py` | `a996d14c8430aa118233b16333ca0b4f17814f799d60a052920a8435b636224d` |
| `feature_parity_checkpoint_20261206T175958205130Z.json` | `c2f8eac6c449d27441ba7d45e3a69a5c9c657fa93a7d712df452bdaa4e144155` |
| `base_fold_parity_v2.py` | `696ca3a80ecee93b1e9e0e9fc1c18d83a7732a914c131104d8cd2d6de1ebfce6` |
| `base_fold_parity_receipt_20261206T180820932074Z.json` (v1 run) | `0981e94c85f00c151539486cfd4a80d43997adfa74e6ff4e904d7c9daed7b382` |

The hardened v2 runner pins archive bytes, checks finite outputs, and rejects
numerical mismatches. Valid-archive replay and changed-archive rejection were
checked locally. The repository command is
`docs/research/reproduction/nhl-2026-12-04/base_fold_replay.py`.
It imports numerical dependencies only after verifying the archive SHA-256.
Two portable tests cover altered evidence rejection and rejection before
dependency loading or archive execution. External data remain unavailable
from a clone; supply the exact recovered authority archive locally.

```powershell
python docs/research/reproduction/nhl-2026-12-04/base_fold_replay.py PATH_TO_NHL_MODEL_CURRENT_AUTHORITATIVE.zip
python -m unittest tests.test_nhl_base_fold_replay -v
```

The numerical run used NumPy 2.3.5, SciPy 1.17.0 and scikit-learn 1.8.0 from
the existing local research environment, with pandas available there. These
are optional research dependencies; the production package does not acquire
them. The command executes selected reviewed functions from the hash-pinned
archive and reports differences; it does not create or register a release.
All five folds passed again after repository integration. The two guard tests
passed. A full suite result is recorded with the integration checkpoint.

## Exploratory experiments

`NHL-RESEARCH-SRS-BLEND50-20261206-V1` replaces each strength feature with
0.5 current SRS + 0.5 prior SRS (missing prior=0), recomputes strength_diff,
and retains the original season-forward fitting/calibration and other features.
No weight search was performed. Historical outcomes had already been inspected;
none of these folds is claimed as a newly untouched holdout.

| Season end | ML Brier baseline | Blend | Paired week-bootstrap 95% difference interval |
|---|---:|---:|---|
| 2021 | .237190 | .235818 | [-.004092, +.001403] |
| 2022 | .228512 | .228031 | [-.003961, +.002884] |
| 2023 | .238060 | .237064 | [-.005056, +.002852] |
| 2024 | .236779 | .234963 | [-.004130, +.000571] |
| 2025 | .238415 | .236316 | [-.004466, +.000233] |

Differences are blend minus baseline. All intervals cross zero. Seed 20261206,
2,000 replicates, 26/37/37/38/37 calendar-week blocks. Intervals condition on
saved predictions, do not refit the entire time series, and are not multiplicity
adjusted. Margin RMSE improves in four folds; totals are numerically unchanged.
The detailed local result is `srs_blend50_checkpoint_20261206T181038556054Z.json`.

Two other exploratory diagnostics provide no stable alternative: same-mean
Poisson beats Gaussian at fixed Over6.5 in three of five seasons; a fixed
trailing-30-day residual bias correction improves totals RMSE only in 2022.
Its week intervals favor the baseline in 2023 and cross zero in three seasons.
These are outcome diagnostics, not verified book contracts or profitability.

## Decision and next gates

Retain existing probability authority. The blend remains an exploratory lead,
with no A/B+/B/Lean wagering qualification. Verify challenger adjustments,
retain the reproducible runner and meaningful tests, document all examined
hypotheses, and lock an independent prospective validation cohort before
promotion evaluation. Market-relative calibration, EV and Kelly require verified
quotes. Historical v0.1 replay remains blocked on its exact registry and cohort.

