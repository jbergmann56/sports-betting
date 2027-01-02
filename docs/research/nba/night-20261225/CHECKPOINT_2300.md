# 11 PM checkpoint for the night beginning December 25, 2026

Recorded December 25 at 11:05 PM Central. Night ID 20261225. Resume verified opening `4ca54439a2d7eb34fa9d5fbb7f4e08f3451310fe`; both GitHub checks at that head pass. The original PLAN.md is unchanged. The metadata protocol was committed before this audit at `959565f238f46bf0cc9240bc7576592e33b5c1ad`. Existing draft PR #60 remains the review location.

## Objective, hypothesis and baseline

The opening catalog contained 21 NBA model runs with recorded cutoffs from November 28 onward and zero earlier-than-November-22 leads. N25-04 therefore inspected the older observed-score ledger for original source pointers that could support real early-season research.

The hypothesis was that this separate ledger retained earlier NBA observations. This is source discovery only. A game key, recorded time, model label or source pointer is not an admitted physical game, verified frozen release or authenticated pregame forecast.

## Exact source, population and exclusions

Use the same private December 15 model snapshot, 250,294,272 bytes, SHA-256 `0e903234109cf8f44f04fcbdde4b5b7b720ba1483b3c1e18c2a29735e742dc0f`, previously recovered from Drive model database archive ID `1dLBO7tecsyMvcvbOZM8fcxBTW3_z-1aP`.

Include every model_scores row with sport NBA, with no probability, EV, tier, outcome or performance filter. Read only score/batch/event/game/market identifiers, model labels, recorded quote/score/model-asof times, score-time provenance, release_id and source filename/hash. Do not read source_row_json, probabilities, EV, stakes, sizing, authorization or accounts.

Join source_files and modeldata source metadata only by the selected model-source hashes. No source file contents, historical game scores or feature values were read. SQLite read-only and query_only were enforced. Full snapshot fingerprint matched before and after.

## Methods and numerical findings

Pair metadata only when batch, game key and market match and exactly one row has each exact label NBA_AUTHORITATIVE_R3_20261029 and NBA_PREVIOUS_PRODUCTION_R4_20261030. Retain all other labels in the total inventory, while excluding them from this strict pairing subtotal. Do not infer slate dates from quote times or game-key strings.

| Metadata finding | Count |
|---|---:|
| NBA score rows | 396 |
| Batches | 9 |
| Distinct game keys | 60 |
| Distinct nonempty event IDs | 46 |
| Moneyline / Spread / Total rows | 132 / 132 / 132 |
| Rows missing registry release_id | 396 |
| Exact-label paired market keys | 111 |
| Distinct paired batch/game keys | 37 |
| Distinct paired game keys | 37 |
| Unpaired exact-label market keys | 60 |
| Ambiguous exact-label market keys | 0 |
| Source groups / unique source hashes | 15 / 15 |

The 60 game keys and 46 event IDs must be reconciled before physical-game counting. Neither 60 nor 37 is a newly admitted game sample. They may overlap batches, aliases or previously studied inputs.

| Recorded model label | Rows |
|---|---:|
| NBA_AUTHORITATIVE_R3_20261029 | 171 |
| NBA_PREVIOUS_PRODUCTION_R4_20261030 | 111 |
| NBA_PREVIOUS_PRODUCTION_R4 | 27 |
| PREVIOUS_DEPLOYED_SCORER_RESTORED_R4 | 60 |
| NBA_R3_SRS_CHALLENGER | 27 |

All 396 quote and score timestamps parse as timezone-aware. Quote timestamps span November 6 at 21:57:05.950647 UTC through November 11 at 06:34:56.584081 UTC. Score timestamps span November 6 at 22:11:50.257752 UTC through November 11 at 06:50:08.952166 UTC. These correspond to November 6 afternoon through shortly after midnight November 11 Central.

Model-probability-asof timestamps are present on 162 rows and missing on 234. No malformed timestamp was found in these selected fields.

| Recorded score-time provenance | Rows |
|---|---:|
| MODEL_EXPLICIT | 180 |
| CURRENT_EXECUTION | 120 |
| OUTPUT_FILE_MODIFICATION_TIMESTAMP | 42 |
| RUN_COMPLETION_TIMESTAMP | 54 |

These labels describe how recorded times were populated. File modification, completion time and explicit fields do not independently authenticate feature availability or original model identity.

## Concrete earliest recovery target

The earliest exact-label paired batch is `FIVE_SPORT_20261106_AFTERNOON_V1`. It contains 54 rows, nine game keys and 27 paired market keys, with MODEL_EXPLICIT score-time provenance. Its recorded quotes span November 6 at 21:57:05.950647–22:04:41.160960 UTC.

Its two original forecast-member fingerprints are:
- `15d31a2975eaf524f63788ad5202b435af6d6735942ab6e54145257a027e5529`
- `402f6b0e9a31f5299e575544b25f6b5c8adab32177b6ea219e52c327047a61c2`

Source metadata points to saved Library archive `libfile_e29af8b136d88191abedf5c2d96588f8`, with members under `NBA_R4_R3_current_20261106/`. This pointer is a recovery lead; its archive identity/version and exact member bytes must be verified on retrieval. A later November 7 batch has a second Library pointer `libfile_6e1b925328e48191933bbaeace270213`.

Across all fifteen source groups, ten have an exact source_files hash match; five do not. Four source groups have a Library pointer, referring to two archives. All fifteen have zero retained modeldata payload chunks, so this database cannot supply their original bytes through that chunk store. A source_files pointer does not replace the original file.

## What changed and what remains unavailable

This iteration identifies earlier recorded observations and a concrete archive/member recovery target, extending discovery beyond the opening model-run catalog. It does not add evaluated games or prove real zero-day/first-ten-game coverage. Actual forecast dates, exact release/code identity, original feature/quote cutoffs and prior-team game counts have not been verified.

All rows lack registry release IDs. Protected releases remain NBA_R3_20261029, NBA_R4_V27_20261030 and NBA_V3_FULL_MARKET_20261122. Matching model-version labels alone does not certify those frozen identities. No scoring or source modification occurred.

New MAE, RMSE, calibration, Brier/log loss, returns, Kelly and cash metrics are unavailable for this metadata population. Existing retrospective totals remain 56 game identities, 336 reproduced forecast values and 3,136 features. Certified untouched OOS remains zero.

Earlier December 14 n=11 R3/R4 results remain margin MAE 10.7453/10.8561, RMSE 13.7484/13.8718, Brier 0.19660/0.22421 and log loss 0.57735/0.63490. Those earlier retrospective diagnostics are separate from these source-discovery counts.

## Tests, artifacts and reproduction

Script `scripts/research/nba_observed_score_metadata.py`, SHA-256 `c9e4b95a2838ac8da4ed84df7d547846f24bbf2e16f49384b480bcbab9369059`, commit `dee1cb31b868917c489d419eee37e1867aa74bb8`.

Aggregate `OBSERVED_SCORE_METADATA_2300.json`, SHA-256 `2cde4d1c617b787e1bf6bc78f0403478b65d30ffa115f24e3fe79dc1b1a52aba`, commit `3ce7d8cd6ddea0c1dd41abb02be771c6de88228a`.

Deterministic replay, two missing-time checks, one timezone-equivalence check, five pairing fixtures and two invalid-time rejection checks passed. The database remained unchanged. Tests include duplicate exact-label rows, unrecognized labels, cross-batch mismatch and missing game identity. No operational scoring tests were needed because runtime code was unchanged.

Reproduce with `validate(database_path)` on the exact snapshot, then serialize with sorted keys, indentation of two and a final newline. The function checks the complete database fingerprint and queries only the documented metadata columns. Public readback, research-path diff and new-head CI are checked separately after publication.

## Plan, blockers and exact next action

- **N25-01 complete** for the opening model-run catalog.
- **N25-02 next.** Resolve and recover the November 6 archive using the exact saved Library pointer, verify its version and forecast-member hashes, and inventory only NBA forecasts, history, feature, manifest and release files. Exclude accounts, context and other-sport contents. Preserve originals.
- **N25-03 pending.** Actual dates, prior-game counts and frozen identity must be established before early-season classification or reconstruction.
- **N25-04 this source-discovery step complete.** It found a recovery lead without claiming admission.
- **N25-05 pending** for the December 26 close. Opening and current checkpoints are verified; the same plan continues across midnight.

No user action is required for the identified recovery step. Blockers remain original fit/selection provenance, historical input/clock authentication, 33 bridge exact-key gaps and missing original receipts for 47 inspected bridge inputs, plus real early-season forecast validation.

Formal Plan B remains **MOD-01 in progress; FEAT-01 partial; EXT-01–10, MOD-02–09, FEAT-02–11 and SIZE-01–09 pending**. Detailed reporting remains canonical in docs/engineering-policy.md. No promotion, merge, Plan A scoring change, release/role/tier/sizing change or account access. Public changes stay under docs/research and scripts/research. Raw/private/account bytes remain outside public Git.
