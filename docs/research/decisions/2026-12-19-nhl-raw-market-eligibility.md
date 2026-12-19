# Historical NHL raw market eligibility and team orientation

Base 432c73549dd6da55ae64b616ee97c8767dd470c8 on PR #80. The earlier offline check matched prices and identifiers. This pass also verifies which raw period was offered, the published status of each market and side, and which competitor a side identified.

All 1,218 selected records across 203 games came from HCKY / GAMEEVENT events carrying status U and live=false. The display group was Game Lines. Every period had description Game, main=true and live=false. Each market and outcome had status O. Among the 812 team-side records, 406 away selections resolved uniquely to a competitor with home=false and 406 home selections to home=true. The other 406 records are totals sides. No eligibility discrepancy was found. These observations describe native bookmaker flags at archive capture. They do not establish wager acceptance.

The [extended offline verifier](../reproduction/nhl-2026-12-04/wayback_v4_verify_raw.py) takes the private NHL_WAYBACK_COUPON_RECOVERY directory. It again matched all 33 original response digests to the [selected side ledger](../reproduction/nhl-2026-12-04/wayback_v4_selected_sides.csv). Twenty-six bodies required gzip decoding. Added regression cases for a suspended market, suspended outcome, non-main period and reversed competitor orientation, retaining the price-change check. All 30 NHL research tests passed. Existing broader-suite exceptions remain recorded.

Coverage remains 203 games and 27 full schedule dates. No holdout outcome, model result, stake, or tier was evaluated. The original v0.1 rule payload and freeze identity remain outstanding.
