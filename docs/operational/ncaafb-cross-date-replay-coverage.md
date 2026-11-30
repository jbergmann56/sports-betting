# NCAAFB operational cross-date replay coverage

## Current verified repository inventory

As of this audit, the repository contains exactly one NCAAFB golden scoring fixture:

- Fixture: `NCAAFB_20261102`
- Scoring slate: November 2, 2026, Week 10
- Board: 62 games / 186 markets
- Expected scored output: 186 rows
- Reconstructed rolling feature output: 174 rows across Weeks 8–10

The fixture pins the original scorer files, authority file, all committed input and expected-output hashes, and the original model release identifiers. Its model-change declaration is NONE.

The Week 8 and Week 9 final-result files and historical inputs support reconstruction of rolling features for the Week 10 scoring run. They are not independent Week 8 and Week 9 scoring snapshots.

## Certification boundary

| Period | Evidence in current golden fixture | Independent scoring replay |
|---|---|---|
| Week 8 | Final results / rolling feature history | Not present |
| Week 9 | Final results / rolling feature history | Not present |
| Week 10 | Captured board, inputs and expected outputs | Available through the pinned golden replay |
| Week 11 | No separate NCAAFB golden capture | Not available |
| Week 12 | No separate NCAAFB golden capture | Not available |
| Week 13 | No separate NCAAFB golden capture | Not available |
| Week 14 | No separate NCAAFB golden capture | Not available |

Do not describe the current evidence as cross-date parity for Weeks 10–14. Week 10 is a single-date golden replay; Weeks 8–9 are feature-history inputs only. Weeks 11–14 require additional independently captured, pregame inputs and expected outputs before they can be certified.

## Week 10 replay result — 2026-11-30

The pinned GitHub Actions replay completed with status `PASSED` under Python 3.13.18 and the committed `requirements-models.txt` environment. All nine generated CSV outputs were `IDENTICAL` to their archived expected outputs:

| Output | Rows | Max absolute numeric difference | Result |
|---|---:|---:|---|
| `ALL_62_GAMES_BOTH_MODEL_TIERS.csv` | 186 | 2.55e-14 | IDENTICAL |
| `CURRENT_PRICED_FEATURES.csv` | 62 | 7.87e-14 | IDENTICAL |
| `POSITIVE_EV_BOTH_MODEL_TIERS.csv` | 13 | 1.87e-14 | IDENTICAL |
| `feature_parity.csv` | 56 | 6.13e-14 | IDENTICAL |
| `features_weeks8_10.csv` | 174 | 7.90e-14 | IDENTICAL |
| `published_srs_gates.csv` | 6 | 0 | IDENTICAL |
| `result_update_provenance.csv` | 112 | 0 | IDENTICAL |
| `updated_schedule2026.csv` | 761 | 0 | IDENTICAL |
| `weekly_ratings.csv` | 828 | 1.51e-13 | IDENTICAL |

The maximum observed numeric difference across all compared outputs was approximately `1.51e-13`, below the fixture's `1e-9` tolerance. This confirms exact practical parity for the archived Week 10 scorer and the associated Weeks 8–10 rolling feature reconstruction.

This result does not create independent Week 8, Week 9, Week 11, Week 12, Week 13 or Week 14 scoring captures.

## CI enforcement

- `tests/test_ncaafb_cross_date_coverage.py` asserts the current NCAAFB golden-fixture inventory and its declared scope.
- `tests.golden.replay --fixture NCAAFB_20261102` runs the unchanged archived Week 10 scorer against the pinned inputs and compares every expected CSV.
- The replay uses the pinned `requirements-models.txt` environment.
- A skipped replay is not a pass. A successful run must report `PASSED` and every output comparison must be `IDENTICAL`.

## Authority

This work verifies existing implementation only. It does not refit, recalibrate, re-tier, promote or alter R13. Model research and calibration remain in Plan B.
