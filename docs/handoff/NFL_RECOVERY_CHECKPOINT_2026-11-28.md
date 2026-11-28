# NFL recovery checkpoint — 2026-11-28
Status: PROVISIONAL_NOT_CERTIFIED. No production or wager authorization change.

## Executed
The ChatGPT-side parameterized replay executed the 11-game, 66-contract November 28 user board: 132 model-contract records, 39 original-rule records, 11 calibrated records, 4 positive research-proxy records. The integrated run generated CSV, Excel and Markdown; all 132 ledger rows matched the preceding replay exactly. Excel ZIP integrity passed. No refitting or tier changes. This does not replace the repository's Nov 10 frozen golden fixture.

## Transfer archive
`NFL_BETSHEET_RECOVERY_CANDIDATE_20261128.zip` — 12,498,741 bytes; SHA-256 `9b63067602a3b3524d8c66200546c9624d01b737a6e21796eb197d819808619a`. Contains 21 hashed source/input/expected-summary files, manifest and run instructions. Archive integrity and all included hashes checked in ChatGPT workspace. Archive bytes are an external transfer dependency, not currently tracked in Git; the exact archive was uploaded successfully to the existing shared migration folder (Analytics/Gambling/migration_files). Obtain it through your authorized Drive access and verify SHA-256 before extracting. No public sharing permissions were changed. No personal account exports or account SQLite. Do not rename as NFL_BETSHEET_AUTHORITY_V1.zip until certified.

Source SHA-256:
- nfl_run_betsheet.py: a37392b16d6cfeeea328dd200e395092738d047a6b63b915c5f5414dd7c2bf10
- nfl_full_market_output.py: 00b8a5f438b02d07bf0f3edefa98b5ffbede390b7c6e0fb720012319078c4622
- nfl_checkpoint_export.py: 7f996251a11fb394b4c07248bcfbb6a00695dce8dade831a16b0bfbbee564936
- nfl_benchmark_checkpoint.py: 3e74907d74400bdaf4c90fdf0aeb9d70b9fbacbc5eb9ecc7a92dffba6867f9dd
- original November 17 runner: 51fea6193dd17adbd1c6dbc5d29610ad2c8e774b2974020e10c4141d431c3f27
- staged history: 2c91c7f767d4cd594c13c60383db85bf65f863806aeabfae89262d587317e156
- frozen slope configurations: 326e78b15462bcd00c38182356a86eb659bea7a8a374510abe5e63a1675dc8bc
- normalized pasted board: fd1a88a42e946594bc735646f6b5321d40759b9b0aaad3c64eec3aec7844dc99

## Reproduction
From the extracted candidate root, with pandas, numpy, scipy and artifact_tool installed:
```sh
python nfl_run_betsheet.py --quotes inputs/quotes.csv --history inputs/history.csv --runner frozen/nfl_score_week11.py --models inputs/models.json --output output --season 2026 --week 12 --push-proxy inputs/research_push_proxy.csv --segment-archive inputs/segment_archive.zip
```
Expected counts in expected/summary.json. Check complete ledger, not just positives.

## Remaining integration
Use existing gambling/models/nfl/rev2_legacy.py and gambling/betsheets/nfl package; integrate candidate through shared scoring contracts and gambling/modeldata, not a competing database or duplicated authority. The candidate uses staged history, source-string parameterization and a research push proxy. Missing probability values remain missing. Current nfelo forecasts, adjusted Kelly inputs, exact cash segment attribution and live feature freshness are not certified. User-pasted odds lack verified quote timestamps. Independent second-slate validation, repo test suite and CI remain pending. Keep this work draft; no model promotion. Real accounts stay external to Git.

## Clean extraction verification (November 28)

- Archive SHA-256 matched the recorded digest; ZIP integrity passed; all 21 manifest-listed files matched SHA-256 and byte length.
- Executed the documented command from a newly extracted candidate directory. The output summary matched expected/summary.json exactly: 11 games, 66 contracts, 132 model records, 39 rule records, 11 calibrated records, four positive proxy records.
- Compared all 132 CSV records to the prior integrated replay: all fields matched except `quote_source` and `feature_scope`, which reflect the relocated input filenames. Thus scoring-value parity passed; byte-for-byte CSV parity did not.
- `python -m unittest test_nfl_checkpoint_export -v` in the local checkpoint workspace: four synthetic exporter tests passed. The GitHub repository-wide test suite, CI and independent second-slate replay remain unverified.
