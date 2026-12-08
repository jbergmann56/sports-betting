# NBA R3 challenger (`NBA_AUTHORITATIVE_R3_20261029`) — provenance

Copied byte-for-byte on 2026-11-28 from ChatGPT's consolidated package
`NBA_V414_CONSOLIDATED_OFFLINE.zip` (SHA-256 `52ed64a11d1befbe8d85f662bac5581edc2cccde8e02dfa2c6e027fe97f76e65`),
member `platform/live_platform/frozen_r3/`. `nba.py` (`d11df938…`) also matches the R3 copy recorded in the
v0.8.10 asset map (`NBA_NOV18_FULL_REPRODUCIBLE_REFRESH.zip`). `RELEASE_HASHES.json` verifies every file; the
scorer checks it on each run.

* Same V27 coefficients as R4 (`v27_coefficients.json` `df214c5c…`); different `scoring_core.py` (feature
  definitions) and score-corrections master (`corrected_historical_master.csv`).
* Role: **challenger only** (registry `NBA_R3_20261029`). Totals are `SHADOW_ONLY` per its own `ACTIVE_RELEASE.json`.
  Not wager-authorized. Historical V27 segment P&L is **not** assigned to R3.
* Run on the same quotes JSON and history file as R4 (V4.14 `nba_live.py` does the same).
* Not edited. Do not "clean up".
