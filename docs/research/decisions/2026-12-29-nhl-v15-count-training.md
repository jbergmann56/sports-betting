# Which games reproduce V15 Conditional Count V6?

December 29, 2026, 2:40–2:46 a.m. Central. [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) starting head 44a7bd4d7bb1f3198ea9a64dc72cd3c3b9d06e99. Main a49a4a255f3df1a775e8b55cc466081980d8decd. [Current forecast watch](2026-12-29-nhl-prospective-watch.md).

**The V13 master for season ends 2022 through 2025 reproduces the entire V15 Count V6 fit.** All 1,398 rows marked holdout_2025 in that master contribute to this reconstruction. Treat them as in-sample for this specific final binary. Keep the source labels for earlier studies. Earlier rolling predictions, separately fitted seasonal adjustments and the production binary have different training histories. This evidence does not settle their respective validation claims.

## Reconstructed population

| Season end | Games | Playoffs included | Observed class | Hybrid | Inferred | Games with imputation |
|---|---:|---:|---:|---:|---:|---:|
| 2022 | 1,401 | 89 | 1,348 | 53 | 0 | 23 |
| 2023 | 1,400 | 88 | 301 | 0 | 1,099 | 19 |
| 2024 | 1,400 | 88 | 13 | 0 | 1,387 | 19 |
| 2025 | 1,398 | 86 | 58 | 0 | 1,340 | 20 |
| Total | 5,599 | 351 | 1,720 | 53 | 3,826 | 81 |

[Game IDs, unchanged prior roles and seasonal candidate flags](../reproduction/nhl-2026-12-04/count_v6_fit_membership.csv) · [Dates and counts](../reproduction/nhl-2026-12-04/count_v6_coverage.csv).

Exclude the 952 games ending in 2021. Rows span October 12, 2021 through June 17, 2025. Each game appears once. The master calls 68.3% of these totals inputs model-inferred, including 95.9% of the 2025 group. An observed label does not establish a timed Bovada observation. The two stored market features are used only to check the archived fit. No prices were reconstructed, accepted for replay, or used for profit or sizing calculations.

## Independent estimation

Read the [original Gambling project source map](2026-12-29-nhl-original-training-sources.md), including Cleanup NHL Dataset Modeling, Continue NHL Model Progress and the archived NHL Model. The [Gambling Model overview](https://chatgpt.com/c/6adfd6ea-a168-83ea-97ca-49b504cbeaa4) distinguishes the 3,936 regular games in the enriched master and the already inspected 2025 results. The [earlier four-game replay](2026-12-29-nhl-oct28-seasonal.md) established how the executable transforms features. This study independently fits the pinned V6 parameters from historical rows.

- Match the feature order and sample count in the frozen binary. Rebuild rolling goal environments and acceleration, matchup rates, strength sum and absolute difference, rest difference, back-to-back count, early weeks and playoff status. Use the archived Day-0 line and fair Over fields unchanged. Check both team history dates precede the game where provided. This date check cannot establish intraday availability.
- Impute column medians before population standardization. Six fields have missing values in the same 81 games. Verify all 12 medians, means, variances and standard deviations against the binary. Maximum absolute error across 48 checks was 2.19e-13 or less.
- Minimize average Poisson loss with log link, unpenalized intercept and L2 coefficient penalty of 10 times half the squared norm. Use L-BFGS-B, log average goals for the initial intercept and zero slopes. The independent fit took nine iterations, matching the binary. The maximum absolute difference across all 12 slopes and intercept was 4.45e-16 or less. No archived model code was executed or estimator saved.
- Negative control using the same method through 2024 only, 4,201 games. All 12 input means and all 13 fitted parameters differ. Maximum coefficient or intercept difference was 0.00758. [Field-level errors](../reproduction/nhl-2026-12-04/count_v6_fit_errors.csv). The reconstruction is strong evidence of training membership. The original fitting script and exact data processing log were not located. It is not proof of unique file provenance.

## Separate seasonal estimation sample

The 3,936 regular games in the enriched release match the V13 rows on ID, date, season, teams, goals, pregame SRS and days since last game. Restrict to season ends 2023 and 2024 with a paired ML record. This leaves 1,311 and 1,310 games respectively. Excluded Ottawa at Detroit (2022020485), Chicago at Buffalo (2023020691) and New Jersey at Buffalo (2023021164). The separate ledger confirms the 2,621 paired identities. Pair presence is only a sample identifier. There are no authenticated quote times in the enriched master.

[Training checks](../reproduction/nhl-2026-12-04/seasonal_fit_checks.csv) match the stored mean and population standard deviation for each of four fields and the aggregate of 16,492 goals implied by the T1 scale and stored mean. The matching transformations are season end minus 2023, pregame home SRS minus away SRS, days-rest difference with missing differences filled at zero and capped at ±5, and elapsed calendar days **through day 30 inclusive** with the opener at day zero. That last convention gives 395 games, compared with 381 for strictly fewer than 30 elapsed days. These transformations were identified by comparison with archived moments. They are exploratory reconstruction evidence.

**Seasonal fit remains partial.** The frozen V15 regression evaluated on those inputs gives mean 6.25472 goals and standard deviation 0.09086, while the saved seasonal parameters imply 6.34215 and 0.13359. The difference rules out direct substitution of these fitted means. It does not identify the original prior forecast vector. Keep T5 and T6 post hoc for 2025. Seek the actual historical feature and forecast generation code before claiming to reproduce the seasonal coefficients.

No outcome performance comparison, date-clustered test, multiplicity family or tier assignment applies to a deterministic training reconstruction. It does not change the prospective holdout, v0.1 replay block, approved releases, daily application or Kelly authority. A [separate forward protocol](2026-12-29-nhl-count-forward-protocol.md) freezes a structural comparison before evaluation.

## Reproduction

The [audit](../reproduction/nhl-2026-12-04/count_v6_training.py) checks SHA-256 for the following members of Gambling/GAMBLING_RECOVERED_AUTHORITIES_EXISTING_MODELS_20261117.zip and uses the [October 28 parameter archive](2026-12-29-nhl-october-kelly-cohort.md). The Count binary matches in both packages. The two nested ZIPs are identified by content and their paths under original_archives.

| Member | SHA-256 |
|---|---|
| NHL_original_Day0_V13_history.zip | 956ba6277040d78b9b88247c41db17dc80fed8cd80ce852efb7698c90d521f91 |
| NHL_DB_DAY0_MARKET_COMPLETE_AUTH_V13.csv | ae2b264667e91ea1fc16e2b35ca9f840ff8624750cd6d84bc5f65ee10ae5df12 |
| NHL_original_V15_daily_scorer.zip | 6e082546c2f4e257a5edb33e86a978dcb46a0b0fd2311e10e82a06faecdbf850 |
| UNIFIED_NHL_GAME_MASTER.csv | dba15b68bfaaf36e8dfc4738e5d64ce00663e148b42f96d9ddb6ce628621054b |
| OBSERVED_ONLY_MARKET_LEDGER.csv | b859ddcdd46f8cfd38774ec0ed8b25245aabb019293f33f6d301041634b15693 |
| V15_CONDITIONAL_COUNT_V6.joblib | 88dde89dcd47d4264e455bbc313cc79571eaf4be3547faf9ef7ce6fd4f1166ff |

From docs/research/reproduction/nhl-2026-12-04 with NumPy 1.26.3, pandas 2.2.0 and SciPy 1.15.3. Use numerical tolerances across environments. The digests below describe this run.

```python
from pathlib import Path
from count_v6_training import reports
for name, body in reports(Path.home()/"Documents/ChatGPT/Gambling/outputs").items():
    assert Path(name).read_text(encoding="utf8") == body
```

LF SHA-256 for coefficient errors, seasonal coverage, seasonal checks and game membership respectively.

```text
7ece0e571a804b505627f1bd14f53b3ad79a1cca83eeabd94a5ad3479222be82
09744d26526ef23c2ded97a3feab1d2bdada4e0ddd42a2a99c695f837bc25687
dc73505c5cf6a902655245750c257a8e00b5197a6a013d1c5f15db45d88f8780
08954589653d7414a358795cf9f2d0552289aae981506017a08cd447aaac640b
```

Initial exploration failed on missing opening-game back-to-back flags during integer conversion. Retaining missing values through the median step reproduced all 48 preprocessing values. All four files reproduced. The [six new tests](../reproduction/nhl-2026-12-04/test_count_v6_training.py) check release identity, objective, chronology, physical membership, controls and seasonal discrepancies. From the checkout, 166 reproduction tests and 34 scoped NHL research tests passed with no failures. Scope, added links, enrollment and whitespace checks passed.

```text
python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py"
python -m unittest discover -s scripts/research -p "test_nhl*.py"
```
