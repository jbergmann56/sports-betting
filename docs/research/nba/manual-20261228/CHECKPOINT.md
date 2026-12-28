# NBA Plan B · N27-04 manual follow-up · December 28, 2026, 9:24 AM Central

**All five season counts agree under the start-year interpretation.** The [December 27 night](../night-20261227/PLAN.md) remains closed with nine verified slots. This manual continuation follows the [6 AM close](../night-20261227/CLOSE_0600.md) at a46f4b2a421af8f30fb2352fbacd6103c75d0eb4 and is outside the nightly totals. [Draft PR #60](https://github.com/jbergmann56/sports-betting/pull/60).

## Decision and evidence

The strict comparison failed because integer labels differ from source strings. Preserve that result. The new [protocol](PROTOCOL.md) at 3230418f2c3e3e0a8ca15e5733e8b638786b0477 tested whether each integer is the season start year and specified an end-year contrast. Both sets of counts had already been observed. This descriptive test addresses representation only. It adds no outcome evaluations, fitted models or certified out-of-sample games.

The complete five season/n declarations from NBA_MODEL_AUTHORITY_V2_V27_CONFIG.json in [FOLD_COUNTS_0600.json](../night-20261227/FOLD_COUNTS_0600.json) were compared with all seven season groups from NBA_DB_MASTER_RECONSTRUCTED_V27_AUTHORITATIVE.csv in [SEASON_FLAGS_0300.json](../night-20261227/SEASON_FLAGS_0300.json). Protocol and result pin both inputs. All 8,909 source records span 2018-10-16 through 2025-06-22. Of 7,588 training-eligible records, exclude the earliest 1,312 (2018/2019) from the target set. Exclude 1,321 holdout records (2024/2025). Neither exclusion establishes actual training or test usage.

| Label | Source dates under start year | Declared | Source | Difference | End-year difference |
|---|---|---:|---:|---:|---:|
| 2019 | 2019-10-22 to 2020-10-11 | 1,143 | 1,143 | 0 | -169 |
| 2020 | 2020-12-22 to 2021-07-20 | 1,171 | 1,171 | 0 | +28 |
| 2021 | 2021-10-19 to 2022-06-16 | 1,323 | 1,323 | 0 | +152 |
| 2022 | 2022-10-18 to 2023-06-12 | 1,320 | 1,320 | 0 | -3 |
| 2023 | 2023-10-24 to 2024-06-17 | 1,319 | 1,319 | 0 | -1 |
| Total | Five seasons | 6,276 | 6,276 | 0 | +7 |

Differences are declarations minus source counts. Start years produced no missing, extra or holdout labels and zero absolute discrepancy. End years matched 0/5 with 6,269 source records, 353 summed absolute discrepancies, an extra 2018/2019 and missing 2023/2024. No confidence interval applies to exact arithmetic. Counts cannot identify which games were used or whether selection reused validation data.

## Reproduction and limitations

[Research script and tests](../../../../scripts/research/nba_fold_start_year.py) 106123f0d175ea4e5c31b7549fce49504166c6c1, SHA-256 171a8f09c7fa86a7b7319347ef1eef0f2c59212e43e49a34bf9d9e6fb0697e19. [Aggregate](RESULT.json) ac6414c259e3fe0e0b532f7af3b2851a1346a28c, SHA-256 aab10c410511557a7b7fb63b0063fb13ba20c9d062e913b9913f1c109d0a577a.

```sh
python -m unittest scripts.research.nba_fold_start_year -v
python -c 'from scripts.research.nba_fold_start_year import evaluate; import json; print(json.dumps(evaluate(), indent=2, sort_keys=True))'
```

Five tests passed locally, covering repeatability and order, a wrong season allocation preserving the sum, invalid labels and counts, inconsistent partitions and the contrast. Both input hashes unchanged. Synthetic mutations test software behavior only.

Frozen NBA_AUTHORITATIVE_R3_20261029 versus baseline NBA_PREVIOUS_PRODUCTION_R4_20261030, shared V27 authority. No new features or quotes. The prior November 6 nine-game retrospective comparison used processed histories through November 5, with quote captures 21:57:05.950647–22:04:41.160960 UTC before R4/R3 freezes 22:11:50.257752/22:11:53.081143 UTC. USER_BOVADA_UNTIMESTAMPED and missing original feature clocks prevent certification. Prior R3/R4 margin MAE 11.880177/13.195627 and Brier 0.111676/0.144721 remain descriptive. Across four separate cohorts (9/17/28/11), 65 retrospective games, 390 reproduced forecasts, 3,640 checked features, zero certified untouched OOS remain unchanged. No new calibration, prospective, return, portfolio, Kelly or cash evidence. R3, R4, V3, Plan A, authorization and sizing unchanged.

## Next action

N27-01 through 03 and 05 remain complete for scope. N27-04 count consistency resolved conditionally. MOD-01 still needs actual fold membership, fit and selection chronology. Next, preregister a metadata-only search for the original V27 training or split artifact using the frozen coefficient and source identifiers. Check for an execution record linking exact training and evaluation IDs, fit cutoff, selection time and frozen parameters per fold. Avoid repeating completed catalog scans. If unavailable, document the missing receipt and test the proposed membership checks on synthetic fixtures only. No further workbook rows inspected or authorized here.

Formal status stays 0/39 complete. MOD-01 in progress, FEAT-01 partial, EXT-01–10, MOD-02–09, FEAT-02–11 and SIZE-01–09 pending. Other gaps include original November 6 inputs and provider receipts, historical feature and quote clocks, real zero-day and 20/25-game transitions, 33 exact-key gaps and original receipts for 47 bridge inputs.
