# Fitting-source candidate qualification — December 29, 2026

**Manual continuation at 05:12 Central, night 20261228**, after the verified scheduled 5 AM checkpoint. Same nightly plan; this is not a 6 AM run. MOD-01 / N28-02 remains focused on original executed training/selection provenance. [Plan](DRIVE_FIT_LOOKUP_PLAN.md), commit **66f2d94f633f14129a14e75774cf84b727a51c27**, was recorded before the lookup; bounded broadening/pagination was recorded at **5fe9edfea50c32f5913676db3feedc1892e7a7ec**.

## Objective, hypothesis and baseline

Hypothesis: migrated connected files or the next unexamined Library page may reveal an original NBA V27 fitting/build script. Baseline is verified historical data/reconstructed membership with original executed fit/selection records still unresolved.

A candidate must be tied to original executed membership, model/release identity and selection chronology. Source code alone does not establish execution. Frozen **NBA_PREVIOUS_PRODUCTION_R4_20261030** remains baseline, **NBA_AUTHORITATIVE_R3_20261029** challenger and **NBA_V3_FULL_MARKET_20261122** separate. No fitting or refitting was authorized or performed.

## Search coverage and exact sources

Two metadata-only connected Drive filename queries returned **zero files**, with no continuation cursor:
1. NBA Python/notebook filenames containing fit/train/V27/authority terms.
2. Broader NBA Python/notebook filenames without fitting-name restrictions.

This is the result of those exact accessible-source queries, not proof that original code does not exist elsewhere. No Drive file bodies were read.

One explicit continuation of the previous unfiltered Library query returned **20 new snippets across five distinct files**. The earlier batch was not repeated. Two concrete code candidates were read in full; workbook, secondary catalog and later betsheet bodies were not opened. The Library continuation still has an unexamined cursor.

| Candidate | Library reference/version | Bytes | SHA-256 |
|---|---|---:|---|
| ablation.py | libfile_0f3a2568e37c8191afb055363d2aff5a / v3 | 3,177 | a557e9ee04e5e6029438c58162840dc673752b02a66d714847010314ad216e15 |
| reduced.py | libfile_27b171f967788191891b266ff61fef66 / v1 | 3,612 | 2f8453b4333bc926a7656d027d9ea3903bd21937598c74888c8e8c935b0cc78b |

Both were privately materialized using returned file/version identities, exact sizes and byte hashes. Their Library creation metadata is November 27:16:50:07 UTC and18:03:47 UTC respectively. Storage dates do not establish original execution dates.

The frozen comparison is CONFIG SHA-256 **df214c5ce427f4d39a86afd2fa301f3498e5eef77617a55e9b9e7b37f8d04771**. No original source code, raw data, private/account rows or wagering values were published. [Safe query/source results](DRIVE_FIT_LOOKUP_RESULTS.json), commit **03333b5326e78138a7e4dea149434e3784866808**, preserve exact filters, references and classifications.

## Method and quantitative source findings

The read-only [static auditor](../../../../scripts/research/nba_candidate_fit_source_audit.py), commit **3243b6e6fca0ba8ef62b0b8ef7874ed0cded14fd**, verifies the two source hashes and frozen CONFIG pin, parses the candidate Python AST and extracts literal estimator arguments. It never imports or executes the candidate code.

| Declared setting | ablation.py | reduced.py | Frozen V27 |
|---|---:|---:|---:|
| Logistic regression C | 0.1 | 0.1 | 10 |
| Margin ridge alpha | 100 | 100 | 10 |
| Total ridge alpha | 100 | 100 | 1,000 |

**Both scripts specify a different research configuration from frozen V27.** They consume an archive member ending in corrected_prior_day_features.csv and iterate feature-removal/reduced-feature variants. Each contains one static fit call site inside loops; that is not an execution count. Neither was run here.

The source uses an earlier-date training condition and writes comparisons, predictions and input provenance. Those declarations do not reveal which invocation actually ran, executed fold membership or original selection timing. Their generated output ledgers were not queried, graded or adopted as original authority evidence.

This closes qualification of these two specific candidates as sources for the original frozen fitting gate: they provide research configuration evidence, not original authoritative execution certification. It does not establish that every possible original record is missing.

## Reproducibility and limits

The static auditor was saved to GitHub, retrieved byte-for-byte and repeated against the same two private sources and frozen CONFIG. The complete safe result matched exactly. This is a **two-file static source audit**, not a new synthetic control suite or model test. No previous suite, model cohort, package/workbook inventory, grades or historical attribution was repeated.

Reproduction:

    python scripts/research/nba_candidate_fit_source_audit.py PRIVATE_CANDIDATE_DIRECTORY FROZEN_CONFIG_PATH

Data population and performance sample size are **zero** for this iteration: no input dataset rows, target outcomes, forecasts or execution ledgers were evaluated. Model data date coverage, actual candidate training counts, pregame feature/quote availability and execution timestamps cannot be inferred from these source files. No new MAE/RMSE, Brier/log loss, calibration, returns/ROI, Kelly or cash-P&L result.

## Decision and actual model evidence

**Original execution gate remains open.** The two concrete sources differ from the frozen configuration and do not supply an original fit receipt or model-selection ledger. The requested Gambling chats remain unaccessed. Independent source/clock authentication and disjoint prospective eligibility remain separate gates.

| Actual evidence | Prior | New | Current |
|---|---:|---:|---:|
| Historical R3/R4 pairs | 2,632 | 0 | 2,632 |
| Graded retrospective captures | 154:65 +89, unpooled | 0 | 154 |
| Pending December28 finals | 4 | 0 queried | 4 |
| Certified untouched pairs | 0 | 0 | 0 |

No numerical change versus real R4 performance is supported here. The earlier24-group synthetic admission/evaluation bridge remains engineering evidence, counted once; its fictional grade is excluded.

## Full status and exact next task

Formal tracker remains **39 tasks:0 complete /1 in progress /7 partial /31 pending**. MOD-01 in progress; MOD-02–05, MOD-07–08 and FEAT-01 partial; MOD-06, MOD-09, FEAT-02–11, EXT-01–10 and SIZE-01–09 pending. N28-01/N28-03 complete substeps; N28-02 original execution and actual N28-04 prospective admission open; N28-05 due6AM.

Last scoped source inventory remains the scheduled5AM observation at04:57:40Central:16backups/latestDec28T160646Z,23NBAdatefolders/latestDec28,120capturefolders/117date-named,no newer date-named captures orcursors. Prior57LIVE/zero target records carried,not rescanned.2AM remains unverified.

At6AM refresh scoped sources and reconcile the same night against the opening plan, counting manual work once and preserving gaps. Genuine new candidates require authentication/eligibility,normalization,binding and private locks before admitted unique finals. Do not rerun these two candidate audits or completed cohorts without changed inputs/new failure. Further original-source work can use a separately bounded continuation of the remaining Library cursor or a concrete original execution reference; do not assume another research script proves original membership.

Update/read back the same Page with both headings,last completed night,all39tasks and a dated manual note. PR60 stays draft/unmerged; frozenR3/R4/V3 andPlanA unchanged. No refit,promotion,registry/runtime/capture/tier/sizing change.
