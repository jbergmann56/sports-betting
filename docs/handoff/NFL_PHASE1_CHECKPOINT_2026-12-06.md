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
| 1.10 | Execute frozen scoring runtime and regression tests | Complete | The hash-verified package validation record documents four frozen R8 board executions, 44 passing tests, 16/16 CSV/JSON/Markdown output parity checks per board, valid XLSX integrity and zero spreadsheet errors. A fresh run in the current Python 3.12.14 environment scored 12 games/72 contracts/144 model rows but could not export a workbook because `artifact_tool` is absent. |

Phase 1: **10/10 complete**. The archived frozen-run validation is `VALIDATED_ARCHIVED_REPLAY_NOT_LIVE_CERTIFIED`; no production authority was added. The current runtime still cannot reproduce workbook export, and packaged replay outputs are absent for a fresh local hash rerun.

## Verification run

- Source package: **83/83** payload hashes verified.
- Optional output verifier: failed on missing `replay11/all_contracts.csv`; the archived validation record itself reports all four board output sets matched 16/16 deterministic files and all XLSX ZIPs passed integrity checks.
- Recovered regression tests: **44 passed, 0 failures** (configured Python 3.12.14 environment with cached package dependencies).
- Fresh frozen scorer invocation: generated 12 games, 72 contracts, 144 model rows (8 calibrated records, 0 positive proxy records); summary status `PROVISIONAL_NOT_CERTIFIED`.
- Archived runtime validation: four boards passed recorded deterministic-output parity, workbook integrity and spreadsheet-error checks. Fresh-current runtime workbook export stopped because `artifact_tool` is not installed. The configured environment differs from the package runbook, which specifies Python 3.13.5 and a project-compatible `artifact_tool` runtime.
- Frozen model inputs and source package members were not modified.

The remaining reproducibility limitation is the missing compatible workbook/export runtime and incomplete packaged replay outputs. The current intermediate ledger is not a certified full replay; certification status follows the archived four-board validation record and remains research-only.

## Full combined plan progress

Verified complete tasks: **28/48 (58.3%)**. Phase totals: initialization 10/10; historical/current data 9/9; scoring/population 0/12; display/delivery 9/9; operational acceptance 0/8. Archived validation demonstrates Phase 1 runtime execution; current-environment export reproducibility remains limited.

