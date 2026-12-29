# Historical NBA training evidence • December 28, 2026

Manual follow-up after the [10 PM opening](../night-20261228/CHECKPOINT_2200.md), America/Chicago. MOD-01 and N28-02 under the [same plan](../night-20261228/PLAN.md). No extra scheduled slot. This supersedes the description of historical evidence as season counts alone. The first candidate inspection is complete. The original execution and selection chronology remains open.

## What was recovered

Question — Can the original V27 authority, its reconstruction and the two frozen scoring releases be tied together by game identity and quantitative results? Baseline was five matching season counts. The October data-cleaning record described a reserved 2024/25 season. Earlier V22 files had 2,878 training and 363 holdout records. V26 had 7,526 development and 1,321 holdout games. All 1,321 V26 holdout keys matched the V27 holdout. These are successive versions, never additive.

The October 7 V27 workbook AUTHORITATIVE_STATUS names the source checksum, FOLD_METRICS defines next-season evaluation after earlier development seasons, and VALIDATION reports 2024/25 separately. The October 29 forensic archive contains reconstructed code and game-level forecasts. Its RECOVERY_REPORT explicitly says the original fit script and original prediction ledger were missing. Strong numerical support for reconstructed folds does not establish the exact original process or when model choices were made.

The [read-only verifier](../../../../scripts/research/nba_v27_recovery_evidence.py) pins all seven inputs by SHA-256. Call verify with private paths in order, using original basenames. No archive code ran. No fitting, scoring changes or private rows published.

1. NBA_DB_MASTER_RECONSTRUCTED_V27_AUTHORITATIVE.csv
2. NBA_MODEL_AUTHORITY_V2_V27_CONFIG.json
3. NBA_MODEL_AUTHORITY_V2_V27.xlsx
4. NBA_V27_FORENSIC_RECOVERY_2026_10_29.zip
5. NBA_V27_1_INDEPENDENT_WALK_FORWARD_PREDICTIONS.csv
6. NBA_AUTHORITATIVE_R3_20261029.zip
7. NBA_PREVIOUS_PRODUCTION_R4_20261030.zip

## New checks

All 18 manifest entries verified. Archived source, config and workbook matched the separately recovered files byte for byte. Both R3 and baseline R4 contained the identical V27 coefficient file. R3 uses corrected history and recovered features. R4 restored the previous scoring implementation and historical inputs. The two releases are distinct from the historical replays.

All 8,909 physical games from 2018-10-16 through 2025-06-22 entered the source check. Development contains 7,588. No holdout game is training eligible. Only the first 1,312 games serve exclusively as initial history. Both prediction ledgers matched all remaining 7,597 source keys, season, date, teams and scores without duplicates. No price filter. Each reconstructed training set uses the union of earlier seasons. The independent V27.1 ledger's train_last agrees with each boundary.

|Evaluation|Earlier N|Last train date|Test start|Test N|
|---|---:|---|---|---:|
|2019/20|1,312|2019-06-13|2019-10-22|1,143|
|2020/21|2,455|2020-10-11|2020-12-22|1,171|
|2021/22|3,626|2021-07-20|2021-10-19|1,323|
|2022/23|4,949|2022-06-16|2022-10-18|1,320|
|2023/24|6,269|2023-06-12|2023-10-24|1,319|
|2024/25 validation|7,588|2024-06-17|2024-10-22|1,321|

Recovery code uses fold-specific medians and scaling, logistic C=10 and ridge penalties 10 for margin and 1,000 for totals. Recomputed home-win Brier and natural-log loss, home margin and total absolute and root mean squared errors from recovered_predictions.csv. Errors in points except probability metrics.

|Historical V27 reconstruction|N|Brier|Log loss|Margin MAE|Margin RMSE|Total MAE|Total RMSE|
|---|---:|---:|---:|---:|---:|---:|---:|
|Five development folds|6,276|0.221732|0.634036|10.81157|13.76219|15.04073|19.08052|
|Reserved validation|1,321|0.210039|0.606427|11.06742|14.17599|15.08185|18.81670|

All 42 checks against original authority passed (5 × 6 workbook fold values plus 2 × 6 CONFIG aggregates), as did all 48 against structural_metrics.csv. Largest absolute difference in each set was 3.56e-15 or less, tolerance 1e-10. All 216 stored parity comparisons agree at recorded precision. No new fits. Negative controls rejected a blank key, duplicate key and swapped release archives. [December 14 V27.1 verification](../ALL_FOLD_REPRODUCTION_20261214.md) previously reproduced 22,791 forecasts on these same games with a distinct prior-day-only engine and seven-day training embargo. Do not pool these runs.

## Limits and next action

The reconstructed V27 totals feature league_avg_total uses season-to-date scores ordered by date and Physical_Game_ID. Rebuilding it matched all evaluation rows. Prior same-date rows contributed to 5,259 of 6,276 development predictions and 1,107 of 1,321 validation predictions. The average differed from a prior-day-only value in 5,258 and 1,107 respectively. The field occurs only in the totals model. This measures exposure, not proven leakage or its impact on error. Completion times relative to predictions remain unknown.

N28-02 candidate NBA_V27_2026_10_24_PREGAME_FREEZE_MANIFEST.json, SHA-256 32271aaddc6378c017c56ac04de76e8fa4d6829b870c839df00f8041f9835acc. Scope recorded before value inspection covered source and coefficient identity, model, cutoff, generation time, history count, quote timestamp and parity flags and presence of fit/split/selection fields. Generated 2026-10-24 14:48:41 UTC for October 24 with history through October 23 (10,252 games). Both hashes matched V27. Rebuilt features lacked original game-level parity, quotes lacked timestamps, and no original fit membership or selection clock was supplied. History count is not a training size.

Next, trace the freeze's chronology_sha256 and prior_replay_sha256 to their original artifacts, checking identity and time coverage before relying on them. Seek contemporaneous per-fold training and evaluation IDs or digests, model-selection times and pregame feature/quote availability. If missing, continue the planned N28-03 synthetic membership checks. N28-04 real chronology and N28-05 close remain outstanding.

Decision — Historical data and reconstructed evaluation membership are established. Untouched paired R3/R4 remains 0, retrospective games 65 (9/17/28/11), 390 reproduced forecasts and 3,640 checked features. No new R3/R4 metric, prospective validation, returns or cash evidence. No release, V3, Plan A, role, tier or sizing change. Formal tracker remains 0/39 complete, MOD-01 in progress and FEAT-01 partial. EXT-01–10, MOD-02–09, FEAT-02–11 and SIZE-01–09 remain pending. Other open evidence includes original November 6 inputs, provider clocks, real zero-day/20/25 transitions, 33 bridge key gaps and 47 original receipts.
