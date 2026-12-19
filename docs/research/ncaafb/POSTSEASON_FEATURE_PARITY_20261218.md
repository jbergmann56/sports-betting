# Postseason source-to-feature reproduction

December 18, 2026, 23:00 Central checkpoint. Night begins December 18. Plan item N18-2b, after [opening checkpoint c2c9601](https://github.com/jbergmann56/sports-betting/commit/c2c960112a507d9028eb11c04a110f128fb08f9b). The [same nightly plan](NIGHT_20261218.md) remains in effect. No completed finals or paired-loss evaluation repeated.

## Objective and hypothesis

Test whether the original source observations and exact model-only R13 engine reproduce all archived inputs for NCAAFB_BOWLS_SRS_PFPA_20261218_R1. Baseline is the hash-pinned training.csv/holdout.csv and ten schedule CSVs recovered at the opening. Exact parity strengthens reproducibility. It does not authenticate historical feature availability.

## Sources and inclusion

Recovered NCAAFB_R13_MODEL_ONLY_GITHUB_IMPORT.zip from saved project artifacts, Library ID libfile_480e9b6317b48191bbeefbd85cc4f172. Exact SHA256 01d61849512f9422078c7c451f17718b9da5c34fdf58d428da5479ea097fe247. This clears the exact archive blocker. No substitute R13 authority bundle used. Feature engine member src/sports_platform/models/cfb_features.py hashes to 855ca8bb81c1d119b26d59bfda02564b6d2226ecbd09db22ace5abe4955a5ab4.

[Original Drive folder](https://drive.google.com/drive/folders/1kNqPYGyFAaxna0g1HjNdhnmuLIYeYQnr) supplies 160 source responses and 160 receipt pairs for 2015–2019 and 2021–2025, plus 15 validation outputs. The source child contains 352 files including 2014 exploratory observations. Excluded all 2014 files and season2020 before download. The [335-file manifest](evidence/20261218_postseason_features/download_manifest.json) pins each downloaded byte count/hash and original Drive ID, totaling 11,418,087 bytes. Original sources remain in Drive. Raw source files are not republished to Git.

Population and exclusions follow the pinned bowl_candidates.py generator, whose SHA256 c1b0582021af68d1190622d642785723c15d457125d2551b052118d096d7226c matches the receipt. Only its reviewed schedule/features functions and original sides/stamp helpers execute. No fitting, evaluation or network fetch functions execute. Restrict to completed FBS-v-FBS regular weeks1–15, first postseason appearance per school, no canceled or repeat playoff games. Preserve neutral-site status. No bookmaker quote, synthetic missing probability or account data enters.

## Method and chronology

Validate each of160 source receipt hashes against research_receipt.json. Validate each decompressed response digest, URL, season and phase using original bowl_history.read with fetch=False. Reconstruct all ten schedules from the archived responses. Validate the original schedule hashes and compare every CSV field to each regenerated schedule.

The original Windows CSVs have CRLF endings. Regenerated Linux CSVs use LF. Thus raw schedule hashes differ. All parsed rows and fields agree exactly; no original bytes were rewritten. Both hashes are retained in results.

Use the archive's original compute function at week16 in retrospective mode. Reproduce SRS strength ratings, rolling SRS slope difference, standardized Z and prior PF/PA, as well as margin/total targets. Strength ratings require least-squares computation as part of feature construction. Candidate regression/logistic parameters are unchanged and are not fitted. Compare all393 archived rows by exact ID/year, start and cutoff, with finite values and tolerance1e-10. The baseline is the original stored feature input, independent of result quality.

All observations were captured December18,2026,19:53:47.952781–19:55:25.849236 UTC. They are later observations of historical games. Each cutoff lies between the final regular scheduled start and first postseason scheduled start. These gaps range140.5–306 hours and exceed the source's24-hour requirement. Start times do not prove actual completion or capture time. The feature cutoff is a retrospective construction; no pregame claim follows.

## Results

| Year | Regular games | Postseason targets | Split |
|---|---:|---:|---|
| 2015 | 724 | 40 | Training |
| 2016 | 719 | 40 | Training |
| 2017 | 736 | 39 | Training |
| 2018 | 733 | 38 | Training |
| 2019 | 733 | 39 | Training |
| 2021 | 732 | 37 | Training |
| 2022 | 734 | 41 | Training |
| 2023 | 750 | 41 | Holdout |
| 2024 | 751 | 39 | Holdout |
| 2025 | 761 | 39 | Holdout |
| Total | 7,373 | 393 | 274 train /119 holdout |

| Quantity | Compared values | Maximum absolute error |
|---|---:|---:|
| SRS strength difference | 393 | 1.599e−13 |
| Raw slope difference | 393 | 6.706e−14 |
| Standardized slope Z | 393 | 2.504e−14 |
| PFPA scoring projection | 393 | 0 |
| Margin and total targets | 786 | 0 |
| Start and cutoff strings | 786 | Exact |

[Complete results](evidence/20261218_postseason_features/result.json) retain each source observation, raw and receipt hashes, season counts, schedule hashes, cutoff gaps and component residuals. This run adds input reproducibility evidence. It adds zero new evaluation games, candidate fits or prospective admissions.

The opening forecast/outcome-layer results remain prior evidence: margin MAE13.5321 baseline/13.1868 candidate, total13.8962/14.0693, win Brier.244856/.243390 on119 games. They were not rerun or counted again. All three equal-season loss ranges include zero. The known 55.64 expected away wins vs46 observed remains a calibration concern. No basis for changing frozen tiers, betting eligibility, sizing or production model authority.

## Validation, limitations and next task

Four focused tests pass: complete reproduction, changed raw response, changed receipt and wrong archive. A complete second execution produced byte-identical result JSON. Versions NumPy2.3.5, pandas2.2.3. OPENBLAS_NUM_THREADS=1. No full application suite or operational scorer was run. Source functions are executed in isolation, using AST selection to avoid running candidate fitting or the CLI. No mutable original source was edited.

[Audit script](evidence/20261218_postseason_features/feature_reproduction.py) and [tests](evidence/20261218_postseason_features/test_feature_reproduction.py) are research utilities. To reproduce, recover the manifest-listed files into recovered/, the exact archive into inputs/, and fetch the pinned bowl_candidates.py/bowl_history.py and bowl_inputs.py from branch feature/ncaafb-bowl-automation-20261218 at1e9556d8b29542268d952e6496f3be157db31992. Put bowl_inputs.py at bowl_inputs_source.py. Run OPENBLAS_NUM_THREADS=1 python3 feature_reproduction.py recovered inputs/Sports-Betting/NCAAFB_R13_MODEL_ONLY_GITHUB_IMPORT.zip new_feature_run. Tests require original inputs and an unused output directory. Retain all originals unchanged.

N18-1 original recovery, N18-2a forecast/outcome parity and N18-2b source/feature parity are complete. N18-3 remains ongoing. Bounded Drive searches for newly modified NCAAFB/pregame filenames since04:00UTC and saved-file searches for NCAAFB_20261218/19 returned no new packet. These searches cannot establish universal absence.

Full Plan B remains B1 segmentation Partial, B2 spread Partial, B3 moneyline Partial, B4 totals Partial, B5 validation Partial, B6 portfolio/sizing Pending, B7 promotion Pending, B8 comprehensive probability/eligibility Partial. The downstream historical reproducibility blocker is cleared. Independent historical timing, new prospective forecasts, four provider crosswalks, distinct Challenger2 and original R47 ledger/receipt remain unresolved. Quote-level calibration, EV/ROI, Kelly and actual cash P&L remain unavailable. No modeldata import occurred.

Next N18-2c. Quantify the previously observed win calibration gap by the three held-out seasons with uncertainty and leave-one-season-out sensitivity, preserving the original probability bins and all119 games. No threshold optimization or refit. Continue N18-3 pregame screening. No additional user authority needed.
