# NBA Plan B checkpoint — December 28, 2026, 1 AM Central

Night 20261227. Opening [PLAN.md](PLAN.md) preserved. Resume c604710393d547af1e159dc4b8fb12ee69104cba with both workflows passed. [Draft PR60](https://github.com/jbergmann56/sports-betting/pull/60). Opening, 11 PM, midnight and 1 AM checkpoints present.

## N27-03 objective, baseline and predeclared method

Hypothesis: the verified original CSV header contains unambiguous chronology/key roles supporting a later date/season/key-only aggregate. Baseline: exact source identity verified, zero CSV header/rows decoded. [HEADER_PROTOCOL_0100.md](HEADER_PROTOCOL_0100.md), 7a9f68d1f62246ece5c42aaa13551508dab7b09c, preceded header decoding.

Source NBA_DB_MASTER_RECONSTRUCTED_V27_AUTHORITATIVE.csv, 5,794,202 bytes, SHA256 f55989eca558908e6eb7d9075921a17a2fdc9853e0298a14c4b3c36353270485. Read full bytes only for source hash. Decode first logical header record only, strict UTF-8 with optional BOM, comma CSV, limit 65,536 header bytes and 512 fields. No second record, row values, data types, dates, seasons, scores, prices, wagers or account values accessed. Public schema names only, no private raw records.

## New result: schema gate blocked by normalized names

| Header check | Result |
|---|---:|
| First logical header bytes | 1,092 |
| Header fields | 61 |
| Exact duplicate names | 0 |
| Empty normalized fields | 0 |
| Duplicated normalized names | 1: date |
| Raw names causing collision | Date and _date |
| Rows decoded | 0 |
| New evaluated games / fits / certified OOS | 0 / 0 / 0 |

Header SHA256 7c8dd930f10c3c91c273afb58ef18fcf010c9d1e744d4d16b72dba86623550cb. The source is intact; this is an ambiguity under the predeclared normalization rule, not evidence of malformed CSV or duplicate raw columns. Initial strict gate raised ValueError as designed. The diagnostic wrapper then recorded the failure with counts/names and withheld automatic role mapping; source unchanged and no further records decoded.

Names observed include Season, Date, Away, Home, Game_Key, Physical_Game_ID, Holdout_2024_25, Training_Eligible, Holdout_Flag and _date. This identifies potentially useful future metadata fields, but their semantics and values are unverified. In particular, Training_Eligible is not a final-fit execution record. Schema contains score/market/feature fields too; those values remain excluded. Do not assume source flags accurately define fitted/validation membership.

No dataset date coverage, game count, season encoding, row key uniqueness, flag distribution or dtype can be established from a header. The declared development/OOS/holdout counts remain unverified.

## Decision and labeled implementation adjustment

N27-03 header inspection completed with a failed schema gate; chronology mapping remains blocked. Overall nightly priorities unchanged.

Implementation adjustment for next run: preserve exact column names and positional identities; do not normalize away leading underscores. Preregister a precise mapping that keeps Date and _date distinct and flags both as candidate dates. Compare only those two columns for parseability, format and date disagreement with aggregate counts, no selection of a preferred field based on outcomes. No automatic renaming, coalescing or repair. Hash the same source before/after. Use exact Season, Away, Home, Game_Key and Physical_Game_ID names only after explicit scope approval in the next recorded protocol. Exclude all score/price/wager/feature values. Do not infer an October season boundary until Season encoding has been inspected under its own rules.

This is a distinct, safe next research step; no immediate user input needed. Original fit/selection/split execution evidence and historical availability gates remain unresolved, regardless of resolving the schema ambiguity.

## Earlier model identities, cutoffs and metrics — unchanged

Frozen R3 NBA_AUTHORITATIVE_R3_20261029 and R4 NBA_PREVIOUS_PRODUCTION_R4_20261030 share NBA_MODEL_AUTHORITY_V2_V27, original CONFIG coefficient SHA256 df214c5ce427f4d39a86afd2fa301f3498e5eef77617a55e9b9e7b37f8d04771. Core pins R3 d416e0652cab1f25d3ff2b5cee2a4b52268f72b814d80d66a49eeb47343f376e, R4 774d6be233793179e86b8c818108ef0d2bdeb155d96eea0a2b0acde1d1c08864. V3 preserved. Original dataset is exactly equal to pinned original R4 package previous historical master, verified at midnight.

Prior original workbook/CONFIG declarations agree on model, effective date October 7, 2026, dataset fingerprint, 7,588 development, 6,276 chronological OOS and 1,321 validation games. These remain declarations, not newly verified row membership or final-fit execution. Bounded workbook label views found 0/14 searched provenance categories, not universal source absence.

Earlier processed references cover October 16, 2018–November 5, 2026, 10,347 games per lane. All nine fixed November 6 board games included without outcome/error selection, 7–9 prior games per team. Recorded quote captures November 6 21:57:05.950647–22:04:41.160960 UTC precede R4/R3 freezes 22:11:50.257752/22:11:53.081143 UTC. USER_BOVADA_UNTIMESTAMPED provenance leaves original feature/quote availability uncertified. Official finals retrieved December 27 support later retrospective comparison.

| Earlier Nov 6 retrospective n=9 | R3 | R4 baseline |
|---|---:|---:|
| Margin MAE | 11.880177156 | 13.195627491 |
| Margin RMSE | 16.837697697 | 17.916613865 |
| Brier | 0.111675976 | 0.144720890 |
| Log loss | 0.398529641 | 0.473441168 |
| Total MAE | 12.803358189 | 12.803358189 |

All four R3 rankings survived nine single-game deletions. These overlapping diagnostics are retrospective, not confidence intervals or prospective validation. No pooled metric across 9/17/28/11 cohorts. Cumulative evidence remains 65 retrospective games, 390 forecasts, 3,640 independently checked feature values, zero certified untouched OOS. New error/calibration metrics, prospective validation, returns, portfolio/Kelly and actual cash P&L unavailable.

## Tests, artifacts and full status

Function scripts/research/nba_original_header_schema.py SHA256 faed4ee8effc5f3f0418e7f5d63e435b908ec08e17f799e8a2e96584e35e0baf. Aggregate HEADER_0100.json SHA256 691eebd7466c3476244f46e20078af77023b013222d49c0ad69fa9539cbf1085. Call validate(original_dataset_path), sorted keys indent2 newline. Two positive standard/quoted multiline fixtures, three negative duplicate/unterminated/oversized fixtures, first-record-only check, deterministic repeated blocked result and unchanged-source hash passed. Fixtures test parser integrity, not the model. Expected gate failure is preserved, not marked as passed schema. Public readbacks, research-only path diff verified; CI checked after publication.

N27-01 workbook metadata complete. N27-02 bounded authority declarations complete for scope, original chronology still blocked. N27-03 identity complete; header collision documented, exact-name/date reconciliation next. N27-04 evidence-supported remaining gate pending. N27-05 December 28 6 AM close pending. No missing opening, no duplicate outcome evaluation.

Formal MOD-01 in progress, FEAT-01 partial; EXT-01–10, MOD-02–09, FEAT-02–11 and SIZE-01–09 pending. Zero of 39 complete, one in progress, one partial, 37 pending. Global blockers original inputs/provider receipts, final-fit/selection/split records, historical feature/quote clocks, real zero-day/20/25-game transitions, 33 bridge exact-key gaps and original receipts for 47 bridge inputs. Current local blocker: Date versus _date role ambiguity.

Public changes only docs/research and scripts/research, raw/private/account bytes outside public Git. Frozen R3/R4/V3, Plan A scoring, registry roles, tiers and sizing preserved. No merge, promotion or refit. Standing reporting requirements remain persisted in docs/engineering-policy.md.
