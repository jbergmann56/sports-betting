# NBA Model Authority V3 — full-market probability layer — provenance

Copied byte-for-byte on 2026-11-28 from `NBA_V414_CONSOLIDATED_OFFLINE.zip` (SHA-256 `52ed64a1…`), member
`platform/live_platform/frozen_v3/`. Effective 2026-11-22 (ChatGPT).

* `nba_v3_full_market_scoring.py` (`5816e612…`) and `NBA_MODEL_AUTHORITY_V3_FULL_MARKET_CONFIG.json` (`02d89a32…`)
  are hash-checked by `gambling.models.nba.fullmarket.load_v3`.
* Pure function of a structural forecast (home margin, total, structural home-win P) plus the six prices.
  Broad spread/total/ML probabilities: authoritative for complete scoring, **shadow for wager authorization**.
  Original V27 tier rules unchanged; tier P is the V27 segment rate conditional on a decisive result, made
  unconditional with the frozen push table (line-specific for spreads, regime-based for totals).
* Config `data_sha256` = R4 `previous_historical_master.csv` (`f55989ec…`), i.e. the
  "NBA_DB_MASTER_RECONSTRUCTED_V27_AUTHORITATIVE" dataset.
* `NBA_V3_NOV22_2026_FULL_MARKET_BETSHEET_1136CT.xlsx` is ChatGPT output evidence, not an input.
