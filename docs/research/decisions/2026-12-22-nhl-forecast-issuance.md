# Historical structural forecast issuance audit

At base 440cc5a467a67e334f517f07f5cebde42d71ce5c, 220 historical quote editions cleared the [team-history timing check](2026-12-22-nhl-structural-history-at-quote.md). They cover 206 physical games. The archived package supplies retrospective structural forecasts for those games, but provides zero verified quote-time forecast pairs.

| Package evidence | Rows examined | What can be dated |
|---|---:|---|
| Walk-forward prediction CSV | 639 matched track rows of 13,604 | Scheduled puck drop and a calendar-date feature cutoff. No forecast issue time. |
| Historical scoring board | 282 matched rows of 4,194 | No recorded forecast issuance field. |
| Prospective evaluation ledger | 0 data rows | Header provides scored, quote and result timestamps. There are no observations. |

Across the 639 prediction rows, ML and PL snapshot fields each contain 627 blanks and 12 capture_time_unknown entries. The totals snapshot contains 567 blanks and 72 capture_time_unknown entries. The independently verified archive prices have capture times. None of these three package ledgers establishes when a corresponding prediction became available. Retain these editions for explicitly retrospective research. Exclude them from any claim about contemporaneous forecast performance.

## Replay

Verify the ZIP against package_sha256 in the [archive identity record](../results/2026-12-22-nhl-segment-archive-identity.json). Group the previous-game clock CSV by game_id, capture_utc and response_sha256. Exclude every group with either PRIOR_NOT_STARTED_AT_CAPTURE or BEFORE_END_MINUTE. Take distinct game IDs from the remaining groups and filter WALK_FORWARD_SEGMENT_PREDICTIONS and NHL_2025_SCORING_BOARD by those IDs. Inspect their headers, tabulate the three snapshot columns and count the body rows of NHL_PROSPECTIVE_EVALUATION_LEDGER_TEMPLATE.csv. The procedure uses no outcomes.

The four December 21 pregame pairs remain recorded. The December 22 Drive filename check returned two timestamp folders and no named forecast file. All 34 scoped NHL research tests and 10 registry audit tests passed. Next search independent dated forecast deliveries against these 206 game IDs. Complete original v0.1 registry recovery remains necessary before frozen replay and segment discovery.
