# NFL Plan A — CP65 independent acceptance request

Status: internal research acceptance complete; independent second-assistant acceptance pending.

## Immutable input

Private Drive release: https://drive.google.com/file/d/1Ajl5CIg3dT4bW-JjVcfACrys3kEsGdXs/view
Filename: NFL_PLAN_A_CP64_HANDOFF.zip
Bytes: 16,104,063
SHA-256: ec593c71ab739bfd9e1ce56734a8ace91a8a508b672fd9f11d4c9739cb0b25cd
Pinned source: ca5ebc626bd97c179f44162bbdec9789a20cf41b
Drive readback confirmed byte count, SHA-256 and private sharing status. Existing package unchanged.

## Instructions to independent assistant

Download the ZIP using authorized access or a user-provided local copy. Verify its SHA-256 before extraction. Follow its README.md from a new workspace, using the supplied preparation script and the documented runtime. Record Python and dependency versions; artifact_tool_v2 2.8.66 is separately required from an authorized source. If unavailable, report the runtime blocker; do not substitute a scorer or silently change the workbook writer.

Execute the ten named regression test modules from the README, then the archived November 29 manual runner command. Do not use previous output as a substitute for execution. Do not retrieve sportsbook prices, change models, recalibrate, import accounts data, or promote anything.

Report observed values versus the following acceptance criteria:
- Outer SHA-256 matches; 8/8 handoff payloads and 63/63 source files verified.
- 140/140 selected tests pass; zero failures/errors.
- Runner exits 0; 83 frozen authority payloads verified.
- 72 contracts, 144 model rows, 132 scored, 12 blocked, 1 historical positive record.
- All six run-report output hashes match generated files.
- Eight workbook sheets, zero error cells.
- Verify the new scoring archive with gambling.betsheets.nfl.scoring_archive.verify using the directory named by archive_receipt.json.
- Compare the ledger with both CP56 archives having the same paste hash and 132 scored rows. Only quote_source temporary paths may differ. Do not require identical run IDs, timestamps, workbook bytes or chat JSON.
- Verify production_authority and wagering_authorized remain false.

Return actual test and replay logs, runtime versions, each gate's PASS/FAIL/BLOCKED status, and all differences. Do not mark independent acceptance passed without independent execution.

## ChatGPT CP65 fresh verification

Actual new workspace preparation: 63 source files and 8 handoff payloads verified. Python 3.13.5, artifact_tool_v2 2.8.66, numpy 2.3.5, pandas 2.2.3, scipy 1.17.0, scikit-learn 1.8.0, openpyxl 3.1.5. 140 selected tests passed, replay exit 0; 83 authority payloads, 72 contracts, 144 records, 132 scored, 12 blocked, 1 historical positive. All 6 output hashes, 8 workbook sheets, zero error cells, new scoring archive verified. Ledger comparison with both matching CP56 snapshots differed only in quote_source.

Limitations: this is a new ChatGPT run, not an independent Claude run. No current board or production certification. Verified cash attribution, authenticated quote receipts and calibrated adjusted Kelly remain gated. No model changes, calibration, SQLite or deployment. Plan A remains 8/8 within internal research-operational scope.

## Windows builder follow-up

The release-builder's seven tests were rerun on the local Windows worktree after CP65 was merged. Three initially failed because the local filesystem denied hard-link publication of the verified candidate ZIP (`WinError 5`). The builder now publishes by exclusive rename on Windows and retains hard-link publication elsewhere. All seven tests then passed. This validates the packaging mechanism in this environment; it does not independently accept the private CP64 handoff or certify the current board.
