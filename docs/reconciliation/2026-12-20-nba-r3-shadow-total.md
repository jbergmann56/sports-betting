# NBA R3 shadow total fix and rollout plan

December 20, 2026 CT · Operational base `7f8949295122015ba2920f5c65b0cfa73644b52f`.

## Diagnosis and plan

1. Reproduce the failure without changing the saved board. In run `20261221T041535Z`, Chicago at Miami Under 235 at −110 triggered the shared B rule. Frozen R3 demoted it to Shadow and left Model_P blank. The full-market writer changed the label but still emitted the shared tier score as native P(win) 0.5734347772060113. The strict merge correctly rejected that disagreement. Nine additional finals moved the same side to Pass and hid the defect.
2. Keep the broad V3 row and omit the unsupported original-tier basis for R3 Shadow totals in `nba_fullmarket.build_rows`. Keep the native reason, blank native probability, EV and Kelly, and all strict agreement checks. R3 remains challenger, V3 remains shadow and R4 remains champion. No frozen release, source evidence, account data, sizing rule, authorization or registry changes.
3. Exercise a synthetic shadow total on an in-memory copy of the November 28 regression forecasts. Run both captured December inputs through the actual sheet writer in temporary directories. Require intact seals and exact parity of R4 score fields, then check the scheduled checkout.
4. After the December 21 scheduled launch, check the daily origin in morning.log, exit, fresh capture, run and slate seals, both frozen replays, rows and pins, and the certification dashboard. A normal board may have no Shadow totals. The regression fixture covers that case. A failed agreement check must remain blocked. Preserve the failed inputs for diagnosis and never count a manual test as a scheduled success.

## Reproduction evidence

Run `python -B -m unittest tests.test_nba_consolidated_golden.ConsolidatedGolden.test_r3_shadow_under_keeps_only_broad_probability`. Before the change the synthetic Under 219.5 failed with 0.5852272727272727 versus None. After the change the regression passed.

For each saved run under `data/daily/NBA/runs/2026-12-20/<run>/slates/2026-12-21/inputs`, pass its capture_quotes.csv and nba_history_through_2026-12-20.csv as quotes and base_history to `nba_run.run_nba_board` with the original UTC run time, December 21 slate, a temporary output root, scoring_db=None and the local release authority. This prevents newly recorded finals from leaking into the older replay.

| Input run | Result | Parity |
|---|---|---|
| 20261221T041535Z | 48 rows, 0 validation issues, R3 Shadow retained with broad research EV only | 24 R4 rows matched the isolated R4 control 20261221T041614Z |
| 20261221T041651Z | 48 rows, 0 validation issues, one positive signal | All 48 rows matched on release, quote, status, tier, win/loss/push, EV, both Kelly fields, research EV and authorization |

Both runs reproduced all R4 and R3 forecasts and features apart from the execution timestamp. Temporary run and slate seals verified. The first input was an unfinished attempt, not a replacement historical sheet. The scheduled task uses `scripts/morning_nba.bat daily` from the operational checkout with its local virtual environment. No task change or manual morning launch is required.

## Checks on the deployment checkout

The following focused suite loaded 92 tests and exited successfully. The November 11 replay and audit also completed. The two private input replays passed twice. The patched writer SHA-256 on this machine is `00db206e9633f34bffcf1cd7b95bca09cb7bb24da1959ba9fde468f817826bd5`.

```powershell
.venv/Scripts/python.exe -B -m unittest tests.test_nba_consolidated_golden tests.test_nba_r3_integration tests.test_nba_fullmarket tests.test_betsheet_contract_v1 tests.test_nba_priorities tests.test_cli_morning tests.test_nba_intraday tests.test_nba_clv
.venv/Scripts/python.exe -B -m gambling audit
.venv/Scripts/python.exe -B -m gambling replay --date 2026-11-11
```

Full discovery with `python -B -m unittest discover -s tests -v` took 1,116 seconds. Of 1,396 tests, 1,319 passed, 70 skipped, four failed and three errored. No NBA failure or error occurred. Three Windows file locks affected backup and NFL archive cleanup. One NCAABB layout assertion and three parlay archive hash checks failed. Those files and frozen evidence were left untouched. This local deployment does not certify repository-wide CI.

### SHA-256 references

- SQLite file at inspection · `ae6dffbe2dda92c8669c78a42a569155b00069b6e2bdff5a607b97aed65ef387`
- Capture 20261221T041526Z_b17416 quotes · `f4473f5c356bd88c2641b471f0c5365373d7b5df34089cb6df89b51bfef40c58`
- History before finals refresh · `b8854604ca8613e38b7d8228a316a61bcbbd02faff5a74aa88b1c3ac078fb264`
- History after refresh · `442703703e21d57cf60ee13e99f56a2c58cda1e118f68b1ac2cfccec3e902f84`
- NBA_R4_V27_20261030 manifest · `72aba7903aebc4d8595bcb4fb782f44505cf8b05d5cb2439f93d6b88fa8e558a`
- NBA_R3_20261029 manifest · `0b7a7519c686cd576fe61c1aa01672419eca87720b8f8c39b96de54ca91beb22`
- NBA_V3_FULL_MARKET_20261122 code · `5816e61209845c11229833eefba5491a2c5336164eb1b21b8f7832507bf517ff`
- V3 config · `02d89a32ae590558549e876af0d2366fd0eea7fdb8c01386217fa62568356887`
