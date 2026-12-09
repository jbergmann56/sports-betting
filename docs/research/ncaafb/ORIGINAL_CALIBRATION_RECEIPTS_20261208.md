# Original calibration/validation receipt audit — 2026-12-08

## Objective and hypothesis
Continue PR #26 at fb4d073931f7178e35775374fec09fb19d3b6035 after the retained schedule/cutoff audit. Inspect original calibration/validation packages for timestamped upstream retrieval, rating, feature and execution receipts tied to the same historical inputs. Hypothesis: original source receipts may close the2023 dependency-byte gap or establish independently observed feature timing.

Finding: a retained validation source-hash receipt closes the2023 byte-identity gap exactly. No independent historical observation/execution cutoff is recovered from the reviewed packages. A hash receipt, retrospective fold or report titled prospective does not establish historical pregame availability.

## Newly recovered original sources
|Saved package|Source ID|Saved creation time UTC|Members|
|---|---|---|---:|
|NCAAFB_VALIDATION_SUPPORT.zip|libfile_801570b954288191864a6958951a86a1|2026-10-23T22:22:20.433798Z|19|
|NCAAFB_SLOPE_CALIBRATION_SUPPORT.zip|libfile_8700a0ed5de481918c47e70ee9416d8d|2026-10-24T04:05:54.581636Z|22|
|NCAAFB_PROSPECTIVE_SLOPE_REPLAY_20261023.zip|libfile_44e6bef189f88191b6a10822d3b06aea|2026-10-23T21:06:54.287913Z|15|

All three packages were recovered from saved files, not inferred from Git. [Aggregate evidence](evidence/20261208_original_receipts/review.json) records archive hashes,27 CSV member schemas/counts, selected member hashes, source-field states and precise limitations. The56-member inventory includes one nested closure ZIP. Nested original evidence remains unchanged.

Archive SHA256 values:
- Validation:69a56985605ffe36b04ca3a71c7d301c32e2aecd65561172b5b46991a5374b5a.
- Slope calibration:d26edebb597baa5aafa9a470380546fda084d5aba9f6041ad79c1dc16aab84c5.
- Prospective-normalization replay:733f70ba5af85199fcca796cc414f107b8c16e09b03686d2edadf8517d20749f.

No raw financial returns, staking/account data or transaction evidence is published. This is source-provenance work only.

## Recovered2023 original dependency receipt
Validation source_hashes.json SHA256517c063e1245e9cd4e5a03017e87d2757b36b75b6979ff95ff81af79ebe59721 names the exact original path:

project_sources/06-cfb_schedules_2023.txt

Its expected SHA256 is7ffc245da1242fc44c021dae724029074aece78544ba498937cc7703417f0dff, exactly equal to the recovered cfb_schedules_2023.txt bytes. The earlier schedule audit had only field/population agreement and no receipt in the closure ZIP itself. This sibling validation receipt now establishes exact original dependency bytes; it supersedes that specific unresolved byte-identity limitation. The historical audit document remains immutable as its prior checkpoint.

The validation package's prior_evidence/NCAAFB_CALIBRATION_CLOSURE_20261023.zip also matches the retained closure ZIP exactly (SHA25687ba4bed5ed5aa90e11d073fe12d01972914f743d2dd07a1ce8d5ecd80433ea2). Its41-row historical_primary.csv matches the recovered frozen41 by IDs, season/week, teams, selection, price, grade and stage, with Z within1e-12. The slope package's frozen41 member matches the original cb85b4d2119d18e9dbfcece2f8db5fc079a806541797c6660860cf2fd50041c2 hash. No new calibration population is substituted.

## Timing evidence and model boundary
Champion remains NCAAFB-W8PLUS-SPREAD-PARTIAL-POOLING-V2-20261028. These are original predecessor/research artifacts, not new authority for probability, tier or sizing changes. Shadow's separate cohort and Week12/13 forecasts remain untouched.

|Reviewed artifact|Rows|Recovered timing evidence|
|---|---:|---|
|Validation historical_primary.csv|41|No per-row capture, feature-observation or execution timestamp fields|
|Slope frozen_primary_population.csv|41|No per-row capture, feature-observation or execution timestamp fields|
|Validation prospective_register.csv|4|CaptureUTC, KickoffUTC and FeatureCutoffUTC blank in4/4; VerifiedRegistration=NO in4/4|
|Validation candidate_snapshot.csv|4|CaptureUTC blank in4/4|
|Slope outer_predictions.csv|78|Retrospective fold records, not independent capture/execution receipts|
|Slope training_prequential_predictions.csv|138|Training replay records, not independent capture/execution receipts|

The slope comparison report explicitly discloses retrospective candidate/threshold design and chronological replay rather than untouched validation. The prospective-normalization report says current-week features are assumed frozen before included games and that the complete lineage of older native slope values is not independently certified. Its dates, as-of-week fields and denominator audit are useful source structure, not authenticated historical observation clocks. Those assumptions are not promoted into verified timestamps.

The validation report likewise labels unknown quote-capture times and research snapshots. Existing evaluator-verification flags (including a test that excludes post-kickoff captures) describe software checks, not actual successful registration of these four rows. Old protocol and sizing fields are not applied to current releases.

The3 saved package creation times are2026 metadata; they cannot establish when2023–25 native ratings, scores or quotes became available. The newly matched hash proves bytes, not historical availability. Zero independent historical cutoffs and zero prospective games are added.

## Method, results and uncertainty
Read ZIP names and relevant member bytes without executing archived scripts. Inventory CSV schemas/row counts and JSON/report timing declarations. Validate the2023 expected hash against recovered bytes, the nested closure hash against the original archive, the original frozen41 hash and the strict-close source hash. Join the validation historical41 to frozen41 using exact IDs and source fields. Inspect all four register/candidate timing states without filling missing values.

New results are1 exact original external-dependency hash receipt,1 nested-archive match,41/41 matching validation contracts, and4/4 unverified register rows with blank clocks. The historical1158-row schedule/feature comparison is prior evidence, not rerun. No new outcome grading or probability performance experiment occurs. Calibration error, Brier/log loss, confidence intervals, ROI, drawdown and actual cash P&L are not newly calculated.

This closes the2023 original-byte provenance subtask. It leaves historical observation, native quote-capture, rating execution and model-selection chronology uncertified. Absence is scoped to the reviewed packages; it is not a claim that no evidence exists anywhere.

## Verification, plan and next action
Read-only assertions pass for the exact2023 source hash, identical nested original closure, identical frozen41 hash, strict-close source receipt,41-game identity/source-field agreement and all four blank/unverified registration states. Documentation/evidence only; no repository executable or test changes, no scorer/rating fit, no operational release or modeldata import. Prior model tests are not reported as newly run. Inspect this commit's GitHub checks and report their observed state.

B1–B5/B8 remain Partial; B6/B7 Pending. Historical observation chronology remains blocked by missing independent receipts, but independent B5 research is available. Next bounded task: inspect the recovered outer/prequential fold artifacts and source selection procedure for exact game/model denominators, training/test season disjointness and training-only selection boundaries. Keep the retrospective label, treat repeated model/fold records as dependent, and do not recalculate or refit probabilities merely to repeat earlier scores.
