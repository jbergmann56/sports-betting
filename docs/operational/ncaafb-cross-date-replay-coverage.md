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

## CI enforcement

- `tests/test_ncaafb_cross_date_coverage.py` asserts the current NCAAFB golden-fixture inventory and its declared scope.
- `tests.golden.replay --fixture NCAAFB_20261102` runs the unchanged archived Week 10 scorer against the pinned inputs and compares every expected CSV.
- The replay uses the pinned `requirements-models.txt` environment.
- A skipped replay is not a pass. A successful run must report `PASSED` and every output comparison must be `IDENTICAL`.

## Authority

This work verifies existing implementation only. It does not refit, recalibrate, re-tier, promote or alter R13. Model research and calibration remain in Plan B.
