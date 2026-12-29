# MOD-01 / N28-04 • December 16 receipt batch

December 28, 2026 Central, manual goal continuation after the [11 PM checkpoint](../night-20261228/CHECKPOINT_2300.md). Same night 20261228 and [plan](../night-20261228/PLAN.md). [Protocol](DEC16_RECEIPT_PROTOCOL.md), [read-only verifier](../../../../scripts/research/nba_dec16_receipts.py) at c9793188b031e1a05023885a2ea7cec662a37f95, [PR 60](https://github.com/jbergmann56/sports-betting/pull/60). This manual record uses no extra scheduled slot.

## Result

Original provider content and archived first-registration evidence now cover 13 distinct paired games across December 15 and 16, up from one at 11 PM. All 12 newly checked pairs passed. They are already among the 89 December 15–27 graded games. No new scores, evaluations, prospective claim or certification. Frozen R4 baseline, R3 challenger and V3 preserved with no role, policy, tier, calibration, sizing or operational change.

## Source, chronology and method

Use the [pinned December 28 gambling model snapshot](CAPTURE_PROTOCOL.md) cc5c0384e97f20b293f0605986ec1574f509c1830a4845d107215337165a2056. Choose the earliest LIVE run whose manifest slate_date equals 2026-12-16, ordered by input cutoff then run ID. UTC cutoff alone is insufficient because the prior Central slate was recorded on December 16 UTC. Selected run 20261216T130314Z, producer 895bb76ae4a3e09e01b4620641457542437c1560.

Compare eight eligible files from each of two Drive slate copies to the pinned model-data bytes and the seven applicable seal entries. Fields include features_r3.csv, features_r4.csv, forecasts_r3.csv, forecasts.csv, inputs/capture_quotes.csv, inputs/nba_history_through_2026-12-15.csv, manifest.json and run_archive.json. Same copies and independent records are corroboration, not extra observations. History has 10,607 unique keys ending December 15, preceding all target games. Exact 12 paired feature identities and three forecast markets per release are checked.

Provider capture 20261216T130310Z_813b50, 0003_NBA_v2_league.body, SHA-256 b9964ae4b7b33b9acd76991d69d02eeebffd6dc5e7da6ad73e92c617ce69c550, 3,922,476 bytes. Ten original receipt fields match database metadata; HTTP 200. All 72 target contracts match event, description, scheduled start, full-game open-market status, market/outcome/price IDs, side, line, American and decimal odds. Two EVEN tokens equal +100 with decimal 2.0, consistent with the [prior resolution](../EVEN_QUOTE_RESOLUTION_20261217.md). An initial strict Decimal conversion rejected those tokens, which was corrected and the entire check rerun. No input prices changed.

Timestamp sequence, all December 16 UTC unless stated. Snapshot 13:02:43, receipt 13:03:11.683826, run start 13:03:14.037945. Earliest scheduled tip December 17 at 00:00 UTC.

|Release|Freeze UTC|First registration UTC|Registration after freeze|
|---|---|---|---:|
|R4 NBA_PREVIOUS_PRODUCTION_R4_20261030|13:03:18.145514|13:03:29.170504|11.024990 sec|
|R3 NBA_AUTHORITATIVE_R3_20261029|13:03:22.353116|13:03:29.170504|6.817388 sec|

Both registered 39,390.829496 seconds (10h 56m 30.83s) before earliest scheduled tip. Exact first-source provenance for every selected file identifies this run. Archive registration and run insertion follow the forecasts and precede tip. V3 and probability outcomes are outside this check.

|Test|Result|
|---|---:|
|Archive byte comparisons|16/16|
|Seal entries|7/7|
|Paired games|12/12|
|Forecast rows per release|36/36|
|Raw contracts|72/72|
|Missing, altered or late evidence rejected|8/8|

Negative controls reuse the seven meaningful cases in the first receipt verifier and add rejection of an identical digest assigned foreign first-run provenance. Python 3.12.16 standard library. Call verify(snapshot_path, [copy1, copy2], body_path, metadata_path). It imports nba_dec15_first_receipt.py. Full run and final rerun passed with identical aggregate. Source bodies and private forecasts are outside Git.

## Interpretation and boundaries

This verifies content and the application-clock ordering for two dates, covering 13 of 93 distinct December capture games, 13 of 89 with recorded finals. The independent recording mechanism is explained in [the 11 PM check](../night-20261228/CHECKPOINT_2300.md). It does not establish trusted external clock synchronization, original complete fitting or selection membership, or when every historical feature became available. The wrapper's finish/seal fields still reuse start time. Preserve original records.

The 154 graded retrospective capture games (65 prior plus 89 newer) stay separate from the 2,632 historical pairs and four pending December 28 outcomes. All previous quantitative errors, calibration, stage attribution and signal grades are unchanged in [the manual review](CHAMPION_REVIEW.md). Predictive performance, bootstrap uncertainty, calibration, simulated returns, ROI and actual cash P&L were not recalculated in this receipt-only iteration. This work cannot authorize promotion.

## Exact next task and plan status

N28-01 complete, N28-02 original fit/selection timing open, N28-03 synthetic tests complete, N28-04 receipt coverage advances to 13/93, N28-05 closing reconciliation pending. At the next slot select the earliest unreviewed December 17 slate by manifest date then cutoff and run ID. Verify original receipt bodies and first-source registration with these rules without reading outcomes. In parallel only if independently eligible, inventory contemporaneous fit/selection metadata before interpreting the recorded sample as untouched. No user input needed for source retrieval.

Formal Plan B remains 0 complete, 1 in progress, 7 partial and 31 pending. MOD-01 in progress. MOD-02–05 and MOD-07–08 partial; MOD-06 and MOD-09 pending; FEAT-01 partial. EXT-01–10, FEAT-02–11, SIZE-01–09 pending. No gate closed merely by discovery. Keep the existing side pane and the previous night's summary. No scheduled slot duplication.

```json
{
  "games": 12,
  "forecasts_per_release": 36,
  "contracts": 72,
  "archive_comparisons": 16,
  "seal_entries": 7,
  "body_bytes": 3922476,
  "history_n": 10607,
  "last_history": "2026-12-15",
  "received": "2026-12-16T13:03:11.683826+00:00",
  "start": "2026-12-16T13:03:14.037945+00:00",
  "snapshot": "2026-12-16T13:02:43+00:00",
  "earliest_tip": "2026-12-17T00:00:00+00:00",
  "forecasts": {
    "R3": {
      "freeze": "2026-12-16T13:03:22.353116+00:00",
      "registered": "2026-12-16T13:03:29.170504+00:00",
      "lag": 6.817388,
      "minimum_pretip_seconds": 39390.829496
    },
    "R4": {
      "freeze": "2026-12-16T13:03:18.145514+00:00",
      "registered": "2026-12-16T13:03:29.170504+00:00",
      "lag": 11.02499,
      "minimum_pretip_seconds": 39390.829496
    }
  },
  "negative_tests": 8,
  "new_evaluations": 0
}
```
