# Seasonal training population reconstruction — December 12, 2026

Objective: independently verify declared train_last values and expanding population counts for recovered V27.1 challenger. Exact FOLDS/MANIFEST/STRUCTURAL output filenames were searched in authoritative source-catalog.json: zero matches. That bounded catalog search is not proof of global absence. Instead reconstructed boundaries read-only from verified master and prediction bytes.

Inputs: master SHA256 f55989eca558908e6eb7d9075921a17a2fdc9853e0298a14c4b3c36353270485 (8909 games, 2018-10-16–2025-06-22); predictions SHA256 b80eef7441958f3bd00c1438dd5503fccf0377483e020458f16df93073d3ece6 (7597 unique games, 2019-10-22–2025-06-22); reviewed source bc69831825dd78840c734c18afded00fef96ade1c93604913f1cae9ad802d653. PR #60 inspected at da3d1b35106c64c61b23069fc66435c6fc2b3607. Original raw inputs remain private.

Method: csv.DictReader; for each prediction fold take earliest Date, subtract seven calendar days; select master Date strictly before cutoff, excluding current season and 2024/2025. No market eligibility filter, consistent with structural source design. Compare reconstructed max training date with every recorded train_last in fold. No fitting, quote substitution or outcomes-based model selection.

|Fold|Training games|Test games|Reconstructed training end|Recorded training end agrees|Holdout in training|
|---|---:|---:|---|---|---:|
|2019/2020|1312|1143|2019-06-13|yes|0|
|2020/2021|2455|1171|2020-10-11|yes|0|
|2021/2022|3626|1323|2021-07-20|yes|0|
|2022/2023|4949|1320|2022-06-16|yes|0|
|2023/2024|6269|1319|2023-06-12|yes|0|
|2024/2025|7588|1321|2024-06-17|yes|0|

New result: all six reconstructed train endpoints agree; no protected holdout rows selected. This validates membership implied by boundary rules, not actual historical fitting execution, preprocessing parity, feature correctness or hyperparameter-selection independence. Feature cutoffs declared prior-date; contemporaneous availability unverified. Historical median quote timestamps remain unverified. These are season-refitted V27.1 challenger forecasts, not paired frozen NBA_R3_20261029/NBA_R4_V27_20261030. Calibration/errors/EV/returns/Kelly/prospective/cash not newly computed. No uncertainty interval appropriate for deterministic population equality.

Validation: full master/prediction CSV parse, six independent boundary selections and endpoint comparisons; zero model/suite executions. Decision: research only, no promotion, frozen R3/R4/V3 and Plan A unchanged. Next independent test: isolate reviewed feature-construction section in research scratch and perturb same-date outcomes to test prior-date isolation; retain explicit source/transform hashes and never run operational writes. Paired frozen OOS remains blocked pending paired post-selection evidence. Full plan unchanged: MOD-01 in progress; FEAT-01 partial; EXT-01–10, MOD-02–09, FEAT-02–11, SIZE-01–09 pending. Detailed reporting requirement already persisted.
