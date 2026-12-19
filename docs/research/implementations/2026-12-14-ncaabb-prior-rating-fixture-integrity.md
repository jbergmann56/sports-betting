# NCAABB prior-rating fixture integrity — 2026-12-14

**Evidence class:** descriptive inspection of an archived expected-output fixture; no independent source rebuild, model evaluation, or authorization change.

## Objective and hypothesis

Check whether the 365-team prior-rating reference identified for A7 is internally complete and keyed uniquely before any external-source parity attempt. Hypothesis: each expected team has one finite rating triple and consistent metadata. This does not imply that the upstream SRS reconstruction is correct.

## Source and population

At `main` `56f331ba9cfe32a5d6b62df8930c87606850c64f`, read `tests/golden/fixtures/NCAABB_V4_20261101/expected/prior_2026_ratings.csv`, SHA-256 `e1e3cc4dbef8a08b30154e0d68069df1a3ea9966854ecd9808e00889acb16efa`. Its manifest fixes release `NCAABB_V4_PROD_THROUGH2025` and the November 1, 2026 13-game, 35-market-row replay. All 365 CSV rows were included; none were filtered. These are team-level prior ratings, not game observations. Quote cutoffs, November 8–10 current-season feature cutoffs, and results are outside this integrity check. The source files for an independent rebuild remain uncommitted as identified in `docs/research/decisions/2026-12-14-ncaabb-prior-srs-fixture-boundary.md`.

## Method and findings

Using a read-only CSV load, count unique team IDs, missing cells, distinct rating seasons, method strings and baselines; summarize the three rating columns. As a diagnostic, calculate `abs(srs - (osrs - def_allowance))`. This algebraic diagnostic is **not** a declared parity rule for separately solved ridge components.

| Check | Result |
|---|---:|
| Rows / distinct team IDs | 365 / 365 |
| Missing cells across 8 columns | 0 |
| Rating season | 2026 on 365/365 |
| Distinct method / league baseline values | 1 / 1 |
| League baseline per team | 74.717229 |
| SRS min / median / max | -29.216903 / -2.576648 / 31.059320 |
| OSRS min / median / max | -16.376917 / -0.261025 / 23.225785 |
| Defensive allowance min / median / max | -18.591343 / 1.626553 / 16.146144 |
| `abs(srs - (osrs - def_allowance))` median / max | 0.000161 / 0.000746 |

The rating components are close under the diagnostic but not identical: 242/365 deviations exceed 0.0001. Therefore an independent replay must compare the three archived columns separately under the manifest's declared 1e-9 row/column rule; it must not manufacture SRS by subtracting the other two fields. The source algorithm and raw dated inputs are still needed to explain component differences.

## Decision

The expected-output fixture passes this limited completeness and key-uniqueness screen. A7 current-season reconstruction and A8 slope certification remain 0/56 on the named November 10 physical population; original source-week comparison remains 0/56. The earlier 94-game November 8–10 V4/V5 Brier results are unchanged and retrospective. New prediction error, calibration, return, out-of-sample, prospective or actual cash metrics are unavailable. Next task: recover the manifest-pinned external source package, verify its SHA-256, and reproduce all three prior-rating columns without changing the frozen scorer or expected fixture.
