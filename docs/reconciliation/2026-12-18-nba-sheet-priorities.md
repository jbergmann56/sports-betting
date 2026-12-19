# NBA sheet verification — 2026-12-18 CT

Base 6cb93e80b6b0eb81559e96dea09501325ca5e35b. This is implementation verification,
not a new training cohort, authorization, calibration study, or settlement analysis.
No model binaries, release parameters or schema migrations changed.

## Evidence

- Local SQLite SHA-256 at inspection: 529b5e67d2c5700fb834259868e0871811797340102fb4996de623c8ca674654.
- R4 NBA_R4_V27_20261030 champion manifest 72aba7903aebc4d8595bcb4fb782f44505cf8b05d5cb2439f93d6b88fa8e558a.
- R3 NBA_R3_20261029 challenger manifest 0b7a7519c686cd576fe61c1aa01672419eca87720b8f8c39b96de54ca91beb22.
- NBA_V3_FULL_MARKET_20261122 research code 5816e61209845c11229833eefba5491a2c5336164eb1b21b8f7832507bf517ff
  and config 02d89a32ae590558549e876af0d2366fd0eea7fdb8c01386217fa62568356887.
- Morning 20261218T130307Z, quote cutoff 13:02:14 UTC, capture CSV
  eb4ec528c9a3997d3f691073651ee5bc7588621e9dfc1796b5ba3f4a64437e0a,
  history 11a4de8b78cca31b88341be4c0cbc1a59a640649156b6e4c63f9b6ce7f524d75.
  Twelve Clippers–Heat rows remain unscored for split identity even with complete prices.

## Checks

- python -m gambling audit and python -m gambling replay --date 2026-11-11 exited 0.
- python -m gambling.pipeline.nba_certification with the operational data and read-only Drive backup
  at 19:23 CT verified Dec 12, 13, 16, 17 and 18 (96, 72, 156, 36 and 144 ledger rows).
  Dec 14 and 15 failed after capture. Three consecutive clean days. Future unpriced
  Dec 18 was disclosed on Dec 16 and 17. These historical runs predate this branch.
- Re-rendered the sealed 20261218T193129Z pasted ledger outside its archive.
  Six signals, four contracts, 9.56% mean signal EV. Node DOM stub checked signed odds,
  new-only (2), champion (3), EV sorting, D&T-only (0), and reset (6).
  No live wagering, data import or substitution. Original paste retrieval time was unverified.
- Initial incomplete-board and signed-column tests failed before implementation.
  Replay then exposed timestamp precision and null CSV serialization differences.
  Aligning the replay serialization preserved strict value comparisons.
- python -m unittest tests.test_nba_priorities tests.test_nba_master_view tests.test_nba_n3_n5 tests.test_nba_run tests.test_nba_reproduction tests.test_nba_policy_fields tests.test_cli_morning tests.test_nba_runtime tests.test_nba_adapter
  ran 104 tests in 246.833s, 103 passed and one skipped.
- python -m unittest tests.test_nba_n3_n5.PartialBoard tests.test_nba_priorities tests.test_nba_master_view
  ran 15 tests in 42.260s after the final partial identity guards, all passed. Includes mixed-board
  native and V3 replay and a total-only slate. The entire repository suite was not run.
- Integration and observation of the revised Windows batch remain pending. No production deployment.
