# NFL Combined Plan — Phase 1 checkpoint (2026-12-06)

Branch: `sport/nfl-checkpoint-20261128`  
Scope: Phase 1 tasks 1.1–1.10; frozen model authority unchanged.

## Task status

| ID | Task | Status | Evidence / remaining gap |
|---|---|---|---|
| 1.1 | Recover authoritative betsheet settings | Complete | Recovered in the prior NFL handoff; policy and cash/model boundaries confirmed in `docs/engineering-policy.md`. |
| 1.2 | Establish dynamic inline display | Complete | Inline display and output consistency implementation documented in the Part 4 checkpoint and NFL specification. |
| 1.3 | Identify authoritative Champion model | Complete | `NFL_REV2_CAL_20261024`; frozen source scorer remains unchanged. |
| 1.4 | Identify authoritative Challenger model | Complete | `NFL_W8_FULL_SLOPE_20261026`; research-only. |
| 1.5 | Identify authoritative GitHub branches | Complete | NFL workstream branch is `sport/nfl-checkpoint-20261128`; frozen authority is not promoted by this checkpoint. |
| 1.6 | Recover NFL-specific display requirements | Complete | `docs/sports/nfl.md` and `docs/betsheets/shared-contract.md`. |
| 1.7 | Locate frozen scoring package | Complete | Recovered NFL Betsheet Authority V1 package is under `.local_archive/part2_authority_verify/`. |
| 1.8 | Download frozen scoring package | Complete | Recovered package is locally available; original archived model bytes remain unchanged. |
| 1.9 | Verify package and member checksums | Complete | `verify_authority.py` verified all 83 source payload files. `verify_authority.py --outputs` reports the packaged replay output `replay11/all_contracts.csv` is missing. |
| 1.10 | Execute frozen scoring runtime and regression tests | Blocked | Package tests pass 44/44. Fresh research replay scored 12 games, 72 contracts and 144 model rows, then workbook export failed with `ModuleNotFoundError: artifact_tool`. Missing expected output also prevents full byte-parity verification. |

Phase 1: **9/10 complete, 1 blocked**. The score run is `PROVISIONAL_NOT_CERTIFIED`; it does not alter model authorization or establish replay parity.

## Verification run

- Source package: **83/83** payload hashes verified.
- Optional output verifier: failed on missing `replay11/all_contracts.csv`.
- Recovered regression tests: **44 passed, 0 failures** (configured Python 3.12.14 environment with cached package dependencies).
- Fresh frozen scorer invocation: generated 12 games, 72 contracts, 144 model rows (8 calibrated records, 0 positive proxy records); summary status `PROVISIONAL_NOT_CERTIFIED`.
- Workbook export: stopped because `artifact_tool` is not installed. The configured environment differs from the package runbook, which specifies Python 3.13.5 and a project-compatible `artifact_tool` runtime.
- Frozen model inputs and source package members were not modified.

The current blocker is the missing compatible workbook/export runtime plus incomplete packaged replay outputs. Do not treat the generated intermediate ledger as a certified full replay.

## Full combined plan progress

Verified complete tasks: **27/48 (56.25%)**. Phase totals: initialization 9/10; historical/current data 9/9; scoring/population 0/12; display/delivery 9/9; operational acceptance 0/8. Phase 1 task 1.10 is blocked.

