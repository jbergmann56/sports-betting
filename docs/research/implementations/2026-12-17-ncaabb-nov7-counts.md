# November 7 count repair and totals sensitivity

December 17, 2026. Main 56f331b and draft PR 78 at aa534cd. A7 and A11–12 retrospective diagnostic. Test whether repaired game counts persisted and whether they explain compressed totals probabilities.

## Sources

scripts/research/ncaabb/nov7_counts.py audit(path), SHA-256 6af15cf04d7dc166da025fde9f7559023d647f6c593dedf960f2c99d91e1bc3c. Read data/GAMBLING_ROLLING_AUTHORITATIVE_QUOTES_AND_SCORES.zip (a6ab7b0a36a0bedf6c55a769396034208b1fc98fe83edf4e6ced00b81effa9e1), member GAMBLING_ROLLING_SCORING_HISTORY.sqlite (55e8774b2c286df6d9f80c12b6afd81b2960ae8d37a63366df666a4868773577) in memory, query only. All four NCAABB_20261107_ batches below. Times UTC on November 7, 2026, truncated to seconds. All boards show week 1.

| Suffix | Events | Count observation | Quote | Score completion |
|---|---:|---|---|---|
|040139Z|34|Absent|04:01:39|04:04:51|
|041852Z_COUNTS_FIXED|4|04:18:47|04:18:52|04:30:30|
|060842Z_TOTALS_FWD_SEED|34|06:08:38|06:08:42|06:15:06|
|201640Z_UPDATE|38|20:16:01|20:16:40|20:23:18|

The first board had zero counts on both sides throughout. All four repaired games moved to one per team, identical on the next board. Matched on event ID and checked ESPN ID, orientation and scheduled tip. The 06:08 board retained all 34 games with changes on 32 games, 53 of 68 sides, 60 total earlier appearances. The afternoon board retained 26 games including three of the four repairs. All 52 overlapping side counts agreed. Two afternoon events were already at or past scheduled tip and had no scores. Every saved score checked followed its recorded quote and preceded tip.

## Matched probability comparison

Compare 04:01 to 06:08, the two complete aligned boards. Only count fields, timing metadata and one pair of totals prices changed. Exclude that pair from totals and require probabilities on both captures. Orient V4 to Away or Over by complementing Home or Under. Use V5 Away or Over directly. Absolute probability changes, threshold 1e-9.

| Release / market | Pairs | Changed | Mean absolute | Maximum |
|---|---:|---:|---:|---:|
| NCAABB_V4_THROUGH2025 moneyline |34|7|0.000075354|0.001165255|
| NCAABB_V5_PROSPECTIVE_SHADOW moneyline |30|0|0|0|
| Both spreads, each |34|0|0|0|
| Both totals, each |33|20|0.000002005|0.000007672|

V4 Over ranged from 0.508516536 to 0.508547798 originally and 0.508516536 to 0.508548396 after repair. The count correction leaves compression intact. V5 matched V4 within 1.12e-16 on 34, 4 and 34 totals respectively, repeated games included. The frozen legacy_models/ncaabb_v5/score_ncaabb_v5_shadow.py returns V4 directly for TOT-V4-HGB. These are shared predictions, not independent challenger confirmation.

No linked source snapshot ID in these four capture records or named COUNTS_FIXED member in the archive. The count policy reports completed regular-season D1 games. Neither the underlying opening results nor SRS build times are established. Repeated captures cannot establish causality or predictive accuracy. No outcome, calibration fit, prospective, cash or sizing evidence. Next isolate raw V4 HGB probabilities, calibrated probabilities and final routing on these same 34 events with the frozen artifact, verifying final output before attribution.

The November 1 rating-stage rerun matched the pinned 365 by eight prior byte for byte as in the preceding coverage report. Both source CSV hashes matched. Validation included archive assertions, 38 passing targeted tests, two external environment skips and frozen audit integrity OK with zero foreign-key errors. No authorization change.
