# NBA Plan B • December 28, 2026 • 11 PM Central

Night 20261228. MOD-01 / N28-04. Same [opening plan](PLAN.md). [10 PM opening](CHECKPOINT_2200.md), [manual review](../manual-20261228/CHAMPION_REVIEW.md), [clock decision](../../decisions/2026-12-28-nba-paired-clock.md), [11 PM protocol](RECEIPT_PROTOCOL_2300.md), [read-only verifier](../../../../scripts/research/nba_dec15_first_receipt.py) at 568d1552c6091f27fe6455abd5fff6aedb6fb398. [Draft PR 60](https://github.com/jbergmann56/sports-betting/pull/60).

## Result and decision

The first December 15 pair passes archive content, original provider response and separate file registration checks. The raw body absent from the model-data store was recovered from a saved capture. This improves the evidence for one of 93 selected games, already included in the December retrospective review. No new evaluated games. The recording clock is independent of the reused wrapper start parameter. It remains an application clock with no independently authenticated external time source. Keep original records unchanged and preserve zero certified untouched comparisons.

## Method and scope

Select the earliest NBA LIVE run from December 15 UTC by input cutoff then run ID in the [December 28 model snapshot](../manual-20261228/CAPTURE_PROTOCOL.md) SHA-256 cc5c0384e97f20b293f0605986ec1574f509c1830a4845d107215337165a2056. One paired game on slate 2026-12-15. No substitutions or outcome reads. Use run 20261216T015112Z, both saved Drive copies of slates/2026-12-15, and capture 20261216T015109Z_7072be. Two copies are corroborating content, not two games or two independent pregame witnesses. Check only run_archive.json, manifest.json, features_r3.csv, features_r4.csv, forecasts_r3.csv, forecasts.csv, inputs/capture_quotes.csv and inputs/nba_history_through_2026-12-14.csv. Exclude unrelated contracts, live or nonphysical events, private context, accounts and stakes. History contains 10,605 records through December 14. Latest history date alone cannot establish the availability of every feature.

Frozen NBA_PREVIOUS_PRODUCTION_R4_20261030 baseline and NBA_AUTHORITATIVE_R3_20261029 challenger. V3 NBA_V3_FULL_MARKET_20261122 manifest identity checked only. No new scoring, policy, sizing or calibration. Python 3.12.16, standard library. Call verify with the snapshot Path, list of two slate directories, 0003_NBA_v2_league.body and its .meta.json. First run and rerun from the saved GitHub source returned identical aggregates.

|Check|Verified|
|---|---:|
|Archive bytes versus hash-checked model store|16/16|
|Archive index entries verified, excluding the index itself|7/7|
|Captured provider response|559,404 bytes, HTTP 200|
|Pregame contracts matching raw event, market, outcome, price ID, side, line and American odds|6/6|
|Paired forecast files registered between freeze and scheduled tip|2/2|
|Append protection checks, update/delete on four tables|8/8|
|Negative controls rejected|7/7|

Provider SHA-256 ba4ccf19f377d837046e2db9b9c12165e14ec4280fa7477597dbcf3877ba2fc2. The original metadata agreed with ten receipt fields including requested/received times and source URL. Both sides of spread, moneyline and total match the original open game markets. This authenticates archived quote content to the saved receipt. Historical fills, price availability at execution and independent model selection remain unverified.

## Timing

All times below are UTC, December 16, corresponding to the December 15 Central slate. Snapshot 01:51:04, received 01:51:10.385064, wrapper start 01:51:12.444528. Scheduled start 04:00. The manifest finish and archive seal reused wrapper start, as previously established.

|Release|Frozen UTC|Registered UTC|Lag, seconds|Seconds before tip at registration|
|---|---|---|---:|---:|
|R4|01:51:16.815642|01:51:27.274923|10.459281|7712.725077|
|R3|01:51:21.181571|01:51:27.276143|6.094572|7712.723857|

Archive index registered at 01:51:27.285471 UTC. Both forecast provenance strings identify this run. At the producing revision, [nba_runs.py](https://github.com/jbergmann56/sports-betting/blob/895bb76ae4a3e09e01b4620641457542437c1560/gambling/modeldata/nba_runs.py#L59-L87) verifies the seal before pinning files. [store.py](https://github.com/jbergmann56/sports-betting/blob/895bb76ae4a3e09e01b4620641457542437c1560/gambling/modeldata/store.py#L188-L201) records a fresh [UTC reading](https://github.com/jbergmann56/sports-betting/blob/895bb76ae4a3e09e01b4620641457542437c1560/gambling/modeldata/store.py#L48-L49) on first insertion of distinct bytes. A previously registered digest retains its old timestamp, so future checks must require matching first-source provenance. Append-only triggers cover source records and chunks, model runs and input links. This does not establish external clock synchronization or protect against all administrative changes. Negative controls cover appended and modified bytes, missing and timezone-naive timestamps, registration at tip or before freeze, and late receipt.

## Baseline, scope and next action

Manual advances since the opening remain separate. The earlier 89-game retrospective R3/R4 comparison yielded margin MAE 11.36755/11.42438, Brier 0.233087/0.233746, log loss 0.655734/0.656434 and total MAE 13.45257 for both. The paired day interval for margin difference was −0.535 to +0.487. No new metrics or inference from the single evidence check. Keep 2,632 historical pairs separate from the 154 graded retrospective captures (65 earlier and 89 December 15–27). Four December 28 games lack finals in the pinned snapshot. No new prospective results, calibration estimates, simulated returns, ROI or actual cash P&L. No refit or promotion, no Plan A changes.

N28-01 complete. N28-02 original training and selection timing still open. N28-03 completed manually with 28 synthetic cases. N28-04 advances one receipt. At midnight keep night 20261228. Check the earliest remaining December 16 Central slate batch by cutoff then run ID. Group the previously selected pairs by provider attempt. Verify unique original bodies, forecast bytes, first-registration provenance and pre-tip ordering using the same rules, without outcomes. Count any reused or missing artifacts separately. If unavailable, test rejection of reused digests with foreign first-run provenance. N28-05 closes December 29 at 6 AM.

[Plan B](../PLAN_B.md) remains 0 complete, MOD-01 in progress, MOD-02–05, MOD-07–08 and FEAT-01 partial, MOD-06, MOD-09, EXT-01–10, FEAT-02–11 and SIZE-01–09 pending. No user action required for the next check. Standing reporting requirements are already in docs/engineering-policy.md.

## Reproduced aggregate

```json
{
  "archive_comparisons": 16,
  "seal_entries": 7,
  "append_guards": 8,
  "history_n": 10605,
  "history_last": "2026-12-14",
  "snapshot": "2026-12-16T01:51:04+00:00",
  "received": "2026-12-16T01:51:10.385064+00:00",
  "start": "2026-12-16T01:51:12.444528+00:00",
  "tip": "2026-12-16T04:00:00+00:00",
  "body_bytes": 559404,
  "contracts": 6,
  "forecasts": {
    "R3": {
      "freeze": "2026-12-16T01:51:21.181571+00:00",
      "registered": "2026-12-16T01:51:27.276143+00:00",
      "registration_lag_seconds": 6.094572,
      "pretip_seconds": 7712.723857
    },
    "R4": {
      "freeze": "2026-12-16T01:51:16.815642+00:00",
      "registered": "2026-12-16T01:51:27.274923+00:00",
      "registration_lag_seconds": 10.459281,
      "pretip_seconds": 7712.725077
    }
  },
  "archive_registration": "2026-12-16T01:51:27.285471+00:00",
  "negative_tests": 7
}
```
