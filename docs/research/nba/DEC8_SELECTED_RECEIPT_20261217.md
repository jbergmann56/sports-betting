# Selected December 8 receipt verification — December 17, 2026

Objective/hypothesis: test whether recovered quotes derive from their selected original attempt0001, rather than alternate0003. Baseline14308949235f70d234b2ad7f7241d5e709cb1a91. Sources: private original Drive capture20261208T155507Z_11d83c quotes.csv and selected0001 body/meta (Drive IDs1PIKMZidwUbtKIqO-BIxdCma-7wMOiT9m and1hbzYkU1NQJr-sPVmQVbM39g7h_rXo_2m). No new live sportsbook retrieval, outcome or account reads.

Selected body5765 bytes SHA2565029ab9689e84cd72ed963ca637ac178c3515673e906d77d87b077a26a235b5c matches metadata size/hash. Attempt20261208T155507Z_11d83c:0001; snapshot2026-12-08T15:49:59Z; received15:55:07.576355Z; CDN age308sec. Source is retained public-feed observation, not guaranteed executable price or independent clock authentication.

Method: parse original JSON into composite(event_id,market_id,outcome_id,price_id) lookup; require each CSV row to resolve, compare numeric American/decimal prices, applicable handicap line and epoch-millisecond start time converted to UTC. All12/12 rows pass every applicable comparison, covering2 physical games. Prior exact game-description set match against paired December8 forecasts remains unchanged. Starts December9 00:00Z and02:30Z. No quote exclusions or outcome-driven selection.

Population remains59 paired capture observations /28 unique games December8,10–13 after31 repeated observations removed from research view. This iteration validates selected receipt bytes/contracts for2games; does not certify all28. Previous26 recorded pregame forecast games and21 fixed-clock completion inconsistencies unchanged. Zero newly certified OOS games.

Frozen NBA_R3_20261029, NBA_R4_V27_20261030 and NBA_V3_FULL_MARKET_20261122 unchanged; feature availability, independent forecast/scoring-clock provenance and training/selection cutoffs unresolved. MAE/Brier/logloss/calibration/EV/returns/Kelly/actual cash P&L unavailable, not computed. Recovery/contract evidence only; checkpoint1 retrospective, no prospective performance claim.

Validation: stdlib Python hash/size assertions and12 composite-ID/price/line/start comparisons exited0. No fitting or operational suite run. Raw inputs remain private; report only in Git. Reporting standard already persisted.

Decision: December8 selected quote-source byte linkage is now established at retained-artifact level; no need to substitute alternate attempt0003. Next bounded task verify the four selected December9–13 raw bodies against prior recorded hashes, then feature/forecast timestamp generation and training/selection provenance. No user action required.

Full Plan B:MOD-01 in progress, admission/profitability pending;FEAT-01 partial;EXT-01–10,MOD-02–09,FEAT-02–11,SIZE-01–09 pending. PR60 draft; no promotion or Plan A/scoring/role/tier/sizing changes.
