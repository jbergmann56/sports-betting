# MOD-01 / N28-04 • December 17 archives and recent feature inputs

Manual goal continuation December 28, 2026 Central, night 20261228. Separate from the scheduled [11 PM checkpoint](../night-20261228/CHECKPOINT_2300.md). [Protocol](DEC17_PROTOCOL.md), [previous batch](DEC16_RECEIPTS.md), [read-only script](../../../../scripts/research/nba_dec17_receipts.py) at 54dc3e620514bbacac9218751e37896f386e8f79, [draft PR60](https://github.com/jbergmann56/sports-betting/pull/60).

## Finding and decision

Three more pregame forecast pairs passed original-content and registration checks. Cumulative receipt coverage is 16 of the 93 selected December pairs, up from 13. These three were already graded in the 89-game retrospective review, so this adds no evaluated games. Recent feature input evidence also advances. All 93 December 1–16 history records match original ESPN responses whose recorded retrievals precede this run. These 93 history rows are a different population from the 93 target forecast pairs. No forecast certification, promotion, operational change or new selection rule.

## Original forecast evidence

The earliest LIVE run with manifest slate date 2026-12-17 is 20261217T182236Z, producer 895bb76ae4a3e09e01b4620641457542437c1560. The immutable [December 28 model snapshot](CAPTURE_PROTOCOL.md) is SHA256 cc5c0384e97f20b293f0605986ec1574f509c1830a4845d107215337165a2056. Baseline frozen NBA_PREVIOUS_PRODUCTION_R4_20261030 versus challenger NBA_AUTHORITATIVE_R3_20261029. V3 remains preserved, outside this validation.

Compare the same eight files and fields as [the December 16 check](DEC16_RECEIPTS.md), using inputs/nba_history_through_2026-12-16.csv. Both saved Drive slate copies match the exact pinned bytes. All seven applicable seal entries verify. History has 10,620 unique records through December 16. Relative to the previous batch history, 13 December 16 records were appended, no records changed or removed.

Provider attempt 20261217T182231Z_97d708, 0002_NBA_coupon_prematch_nolimit.body SHA256 09d1e9dfb01f984485797ec9801e737e0e1a0e6983c89d31d0626929c05f3284, 8,560 bytes, HTTP 200. It contains all 18 eligible open full-game contracts. Both sides of ML, spread and total for all three games agree on event, market, outcome, price ID, side, line and American/decimal odds, and nonlive scheduled start. No contract replacement, price lookup or target outcome access.

|Check|Passed|
|---|---:|
|Paired games|3/3|
|Forecast rows per release|9/9|
|Original contracts|18/18|
|Eight-file comparisons across two saved copies|16/16|
|Applicable seal entries|7/7|
|Negative controls|8/8|

All times December 17 UTC. Snapshot 18:22:26, provider received 18:22:32.020877, start 18:22:36.862310. Earliest scheduled tip is December 18 at 00:00 UTC. As established, wrapper finish and seal reuse start. Separate first-source registration follows the freezes.

|Model|Frozen UTC|Registered UTC|Lag|
|---|---|---|---:|
|R4|18:22:48.682968|18:23:03.881240|15.198272 sec|
|R3|18:22:54.708286|18:23:03.882237|9.173951 sec|

Both registered over 20,216 seconds (5h 36m 56s) before earliest tip. Exact provenance identifies the first recorded source for each digest. Negative controls reject changed/extended bytes, missing or timezone-naive clocks, late receipts, registration at tip, registration before freeze and foreign first-run provenance.

## Recent historical score availability

Exploratory provenance extension within the protocol's historical-input inventory, undertaken without target outcomes. The recent-history source tags reference capture IDs, not body hashes. Join the 93 records dated December 1–16 to espn_result_captures by exact unambiguous capture-ID prefix and to espn_result_observations by capture and official game ID. Strip only the recorded ESPN- ID prefix and normalize the documented LA/Los Angeles Clippers alias.

All 15 original response bodies passed byte count and SHA256. Each capture ID equals SHA256(body plus recorded retrieval time). Total bytes 2,236,496. Every history score, team, date and official event ID agreed with its completed raw ESPN event and stored observation. Original result observations and captures have append-only update/delete guards. These are prior results used as model inputs, distinct from evaluating the target forecast outcomes.

Earliest recorded retrieval 2026-12-04T04:42:00.238141Z. Latest 2026-12-17T18:17:20.148256Z, 316.714054 seconds before scoring started. The latest response supports all 13 newly appended December 16 results. A trial history-count expectation of 10,619 rejected the actual 10,620. Inspection found exactly 13 new prior-day records, so the verifier was corrected to the actual pinned population and rerun. No source rows changed.

## Scope and uncertainty

This corroborates original source content and app-clock availability for recent feature inputs. The captured timestamp is recorded by the application and its ID is tied to that timestamp. It cannot independently authenticate wall-clock accuracy or validate all 10,620 historical rows. Older input score sourcing, complete original training and selection provenance and independent timing remain open. Team normalization is explicit, no silent match. No feature parity refit or market policy change.

The 154 retrospective capture games stay separate from 2,632 historical pairs and four pending December 28 finals. No new Brier/log loss/MAE/calibration, uncertainty interval, profitability, ROI, simulated or actual cash P&L. Previously reported errors and calibration are unchanged in [CHAMPION_REVIEW.md](CHAMPION_REVIEW.md). Eight rejection controls and full execution from saved GitHub code passed on Python 3.12.16 standard library. Call verify(snapshot, [copy1,copy2], body, meta), then verify_recent_history(snapshot, pinned_history). Dependency nba_dec15_first_receipt.py is research-only.

## Plan, blocker and exact next step

N28-01 complete. N28-02 original training/selection time evidence open. N28-03 controls complete. N28-04 now covers 16/93 forecasts and a 93-record recent feature-input subset. N28-05 reconciliation remains at 6 AM Central December 29. This manual check consumes no extra hourly slot.

Next select the earliest unreviewed December 18 slate by manifest date, then cutoff and run ID. Verify original body, sealed files, first-source provenance and receipt times without outcomes. Reuse score captures by digest, do not count them again as new history. In parallel, inventory original V27 fit/selection sources for a dated decision or original membership record. Do not request files from the user while connected discovery can proceed. The remaining gaps require evidence, not an approval to continue.

MOD-01 in progress; MOD-02–05 and MOD-07–08 partial; MOD-06 and MOD-09 pending. FEAT-01 partial. EXT-01–10, FEAT-02–11 and SIZE-01–09 pending. Overall 0 complete, 1 in progress, 7 partial, 31 pending. No change in frozen R3/R4/V3 or Plan A. Update existing Page without removing manual follow-ups, previous night summary or any tracker task.

```json
{
  "games": 3,
  "forecasts_per_release": 9,
  "contracts": 18,
  "archive_comparisons": 16,
  "seal_entries": 7,
  "body_bytes": 8560,
  "history_n": 10620,
  "last_history": "2026-12-16",
  "received": "2026-12-17T18:22:32.020877+00:00",
  "start": "2026-12-17T18:22:36.862310+00:00",
  "snapshot": "2026-12-17T18:22:26+00:00",
  "earliest_tip": "2026-12-18T00:00:00+00:00",
  "forecasts": {
    "R3": {
      "freeze": "2026-12-17T18:22:54.708286+00:00",
      "registered": "2026-12-17T18:23:03.882237+00:00",
      "lag": 9.173951,
      "minimum_pretip_seconds": 20216.117763
    },
    "R4": {
      "freeze": "2026-12-17T18:22:48.682968+00:00",
      "registered": "2026-12-17T18:23:03.881240+00:00",
      "lag": 15.198272,
      "minimum_pretip_seconds": 20216.11876
    }
  },
  "negative_tests": 8,
  "new_evaluations": 0,
  "recent_history": {
    "recent_history_games": 93,
    "original_score_bodies": 15,
    "body_bytes": 2236496,
    "earliest_observation": "2026-12-04T04:42:00.238141+00:00",
    "last_observation": "2026-12-17T18:17:20.148256+00:00",
    "seconds_before_start": 316.714054,
    "date_first": "2026-12-01",
    "date_last": "2026-12-16"
  }
}
```
