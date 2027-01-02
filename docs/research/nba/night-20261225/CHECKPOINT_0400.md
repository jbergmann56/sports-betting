# NBA Plan B checkpoint • December 26, 2026, 4 AM Central

Night 20261225. [Opening plan](PLAN.md) unchanged. Continue from c4a564d1c92e54d800b6d7cba0693b3c8e9bd580 with both prior CI checks passing. Seven dated checkpoints now recorded through this slot. [Draft PR #60](https://github.com/jbergmann56/sports-betting/pull/60).

## Objective and bounded method

N25-02 tests whether original CSV bytes can be reconstructed from the October 29 R4 base and the 52 added rows retained in the November 7 production export. Target original-input SHA-256 is ff540ad573c71f04d05a7d18a32b8dd00747959080349522f53a4f4d9afe0700, recorded by both November 7 run manifests. Exact byte identity is the decision criterion. Performance is not used.

The [protocol](RECONSTRUCTION_PROTOCOL_0400.md), commit 998267b8dba89b6f2a2eb4e0ed133d7a988b60d8, preceded reconstruction. Preserve all 10,295 original base rows and strings. Include all 52 added production-export rows, convert added scores to integers as documented in the saved November 6 adapter and retain their available exported order. Test the documented CSV default CRLF and one LF compatibility variant. No permutation search, inferred event ordering or row edits to obtain a match. No archived code execution.

## Exact sources and chronology

- Original R4 archive, 6,394,350 bytes, SHA-256 41ba946be54fc4b6203df0f799b891ebd3a6164014bf070a713e187ce00193d6. Select production/data/history.csv and production/nba.py.
- November 7 archive, 1,648,827 bytes, SHA-256 058914eb28849cedc4a376c1872622fd0b57bcb2864635d66691f76889ea7f2c. Select production NBA_HISTORY_THROUGH_OCT28.csv and run_manifest.json under NBA_R4_R3_SCORE.
- November 6 snapshot, 1,860,793 bytes, SHA-256 09a2c9837121da564771beea093705cbe406bf790ebf6cea07708f44699813ef. Select scripts/score_nba_current.py as text.

Historical population is 10,347 unique games, October 16, 2018 through November 5, 2026. Reject candidate-date or future outcomes on or after November 6. No historical records excluded after selection. Preserve all baseline identities and numeric scores. No outcomes from the nine November 6 candidate games, account data or other-sport contents read.

Stored model identities remain NBA_AUTHORITATIVE_R3_20261029 and NBA_PREVIOUS_PRODUCTION_R4_20261030. Code/coefficients/master parity was established at 1 AM. Candidate November 6 recorded quotes span 21:57:05.950647–22:04:41.160960 UTC, R4/R3 freezes 22:11:50.257752/22:11:53.081143. Forecast source fields remain USER_BOVADA_UNTIMESTAMPED. No authenticated feature or quote cutoff was newly established here.

## Findings

| Serialization candidate | Bytes | SHA-256 | Original match |
|---|---:|---|---|
| CSV default CRLF | 1,635,338 | 53ff8821c4c94380b5cafb7c4bc3824ab9f1101b70cae517f8ff775ff8b3d604 | No |
| LF compatibility | 1,624,990 | e1a4aca54b2a44c7f69fd1bbccabd0a786cf18a59595e2aa4d81a93052ff2929 | No |

Two declared candidates tested, zero exact matches. Both have 10,347 records. Neither is returned as recovered original input. The aggregate records only fingerprints and counts; no reconstructed raw rows were published or substituted into scoring.

The November 6 adapter writes existing+additions, with provider event order inherited from daily ESPN payloads October 30 through November 5. The frozen production wrapper sorts hist by date and game_key before the scorer writes its exported history. The exported order is confirmed sorted by game key for this source, and does not preserve original provider event order. The wrapper also applies its historical correction master before exporting. Original base bytes restore the 10,295-row baseline, but the original provider sequence for 52 additions remains unavailable. Sorting is a documented source of lost information. It is not proven to be the sole reason for the mismatch.

An auxiliary exploratory field-format tally was stopped without a result because its implementation repeated an expensive lookup. No finding relies on it. The bounded reconstruction and final validation completed successfully using indexed comparisons.

## Decision and next action

Original input bytes remain unrecovered. A hash mismatch is a failed identity test, not evidence about forecast quality. No feature replay, candidate admission or model comparison should treat either candidate as the original November 6 history.

Next N25-02 step is a bounded source-receipt discovery for nba_espn_20261030.json through nba_espn_20261105.json in retained modeldata metadata and known NBA archive manifests. Those receipts could establish provider event order and historical-source provenance. Query only names, hashes, parent references and chunk lengths, then select exact NBA sources before reading any payload. Do not substitute current provider responses for original captures. If original receipts remain absent, record that limit and advance a separately preregistered descriptive early-season coverage or reconstruction-parity task using clearly labelled processed histories.

## Changes, uncertainty and evidence class

This run tests the reconstruction proposal from 3 AM and records its negative byte-identity result. The processed histories remain available, with 52 additions and 82 numeric R3/R4 score differences. No new forecast reproduced, evaluation game admitted, outcome evaluated or certified untouched OOS game.

Earlier retrospective totals remain 56 games across separate 17/28/11-game samples, 336 forecast values and 3,136 features. December 14 n=11 R3/R4 margin MAE remains 10.7453/10.8561, Brier 0.19660/0.22421. New MAE, RMSE, calibration, Brier/log loss, confidence intervals, return, Kelly, prospective validation and actual cash-P&L metrics are unavailable. Untouched OOS remains zero. The nine November 6 games and 54 forecasts remain candidates with original input/process/clock provenance unresolved.

## Reproduction and tests

Function scripts/research/nba_nov06_history_reconstruction.py, commit d4a70febd972a80c975ae506c5aef91b571899ea, SHA-256 752f79f39c12571ef977c67d5983ef764ca30d39c8a552b6fc800db36ee58b49.
Aggregate RECONSTRUCTION_0400.json, commit 3ea7cc3360207aa12d4108bab4e0bda0e5b34746, SHA-256 ac5d9f81947354e9d670636e63ebed08c600e145b163cef6ab6644bc4fb62cea.

Call validate(R4_archive, November7_archive, November6_snapshot). Serialize with sorted keys, indent 2 and final newline. Deterministic replay, all three unchanged source fingerprints, baseline semantic equality, numeric score constraints and two positive/three rejection fixtures passed. Fixtures verify CSV roundtrip/newline distinction and reject duplicate keys, future outcomes and key mismatch. Exact GitHub readbacks passed. Research-only diff and CI checked after publication.

## Full current status

N25-01 catalog complete. N25-02 partial, with bounded reconstruction attempted and failed original identity. N25-03 pending its original-input/chronology prerequisites. N25-04 ledger-discovery step complete. N25-05 pending the 6 AM close. No change to tonight's plan or formal completion counts.

Formal Plan B remains MOD-01 in progress and FEAT-01 partial; EXT-01–10, MOD-02–09, FEAT-02–11 and SIZE-01–09 pending. Of 39 tasks, zero complete, one in progress, one partial and 37 pending.

Blockers include original input/provider receipts and historical availability, final-fit/selection provenance, representative first-ten coverage, 33 exact bridge-key gaps and original receipts for 47 bridge inputs. No user input required for the next metadata discovery step.

Preserve frozen R3, R4 and V3, Plan A scoring, release roles, tiers and sizing. No promotion, merge, runtime, account or database change. Public writes remain under docs/research and scripts/research. Private source bytes remain outside Git. Detailed reporting already persists in docs/engineering-policy.md.
