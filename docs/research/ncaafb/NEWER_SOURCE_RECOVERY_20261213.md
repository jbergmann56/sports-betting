# Newer-week and postseason source recovery — 2026-12-13

## Objective and hypothesis

Recover the saved Week14/December9 artifacts identified by the latest plan,and determine whether their model vectors,input hashes and quote/feature/build receipts support additional multiweek validation. Hypothesis: newer saved exports may supply both original numerical evidence and chronology. **Numerical source coverage is recovered;native chronology is not. A generic Week14 workbook is NFL and must be excluded.**

Read VERIFICATION_LEDGER_EVALUATOR.md and PLAN_B.md first at branch head `036d9637066899e511461ce5c5d754c553ea4bca`. Completed61-final verification,ledger integration,whole-cohort/band metrics and historical training audits were not repeated. No model runtime is executed.

## Exact recovery and scope

Fresh saved-file searches recovered the two named artifacts and seven targeted companion exports. The original two had no local copy;they were recovered from their saved originals,not reconstructed from Git. Nine current byte hashes/IDs/sizes are recorded in [evidence.json](evidence/20261213_newer_source_recovery/evidence.json). Raw source workbooks and financial values are not committed.

| Reviewed source | Saved source ID | SHA-256 |
|---|---|---|
| week14_updated_betsheet(1).xlsx | libfile_3ccdbd4e09588191899752c32a65ca8b | 9aead789710f5455e16d87b9112c203554d156881cf5f4a4bacba08e2a7e713a |
| NCAAFB_20261209_postseason_research(1).json | libfile_84c616d69ee48191b9ca6b2eb04ffae8 | eaf2cef9b191039e035afe65cf5a6601f7ef9316559bef103c41a6724320630a |
| NCAAFB_Week14_R27.xlsx | libfile_38ca7930e55481919ef551e5a9e28b49 | 3b533ef1b5c44e468e2a52cc817149208e2ad1c52717a6fb0f2920784fef84c7 |
| NCAAFB_Week14_R47.xlsx | libfile_38dc771fafb88191852d847ced851e8d | 4306f85c195952916bb62ee0d5b96c32661fe88867eccf353737ea6e688be5bd |
| NCAAFB_Week14_Updated.xlsx | libfile_7bc6742410348191ab3b8102f5ab660e | 2f7838a7dd469c56292df1d578435e5a8fe819587c4df5a106f4ab703a740bb8 |

Other reviewed sources:unsuffixed December9 JSON,CSV andXLSX,and paired_audit.json. Their exact hashes/IDs are in the evidence manifest. Searches were bounded to the named files,December9/Week14 filename leads and the R47 declared ledger hash. An initial restrictive multi-keyword search found no metadata matches;broader filename searches did recover companions. This is not a global claim that missing native sources do not exist.

Inclusion is source/schema/coverage inspection only. Preserve every model/market-side row,including missing estimates,Pass labels and conditional-only states. Exclude financial evidence sheets,account/wager values,cash/paper P&L,stakes and sizing values from published evidence. No final-score population or current book quote is acquired. Matchup counts below are source date/name tuples,not independently verified provider game IDs.

## Cross-sport exclusion and numerical populations

| Source group | Source matchup tuples | Unique contracts | Model/side rows | NCAAFB use |
|---|---:|---:|---:|---|
| week14_updated_betsheet(1).xlsx | 15 | 90 | 180 | Excluded: NFL |
| paired_audit.json | Declares15 | Declares90 | Declares180 | Excluded: NFL audit |
| NCAAFB Week14 R27 | 9 | 54 | 90 | Source coverage only |
| NCAAFB Week14 R47 | Same9 | Same54 | Same90 | Duplicate representation,not added games |
| NCAAFB Week14 Updated | 10 | 60 | 100 | Revised source coverage only |
| December9 postseason JSON | 41 | 246 | 246 | External ML/point-edge source only |

The generic workbook's structural labels are NFL_REV2_CAL and NFL_W8_FULL_SLOPE;research labels are NFL_CHAMPION_REPLAY_FIXED_INPUT_RESEARCH_V1 and NFL_SLOPE_REPAIRED_RESEARCH_V1. paired_audit.json describes the same NFL scope and its input hashes. Neither is NCAAFB evidence,regardless of filename.

NCAAFB R27/R47 source dates are December4–5,2026. Their whitelisted public rows are equal after explicit numeric-string normalization. R27 stores20 numeric p_win values;R47 stores the same20 as strings. A numeric-type-only scan would incorrectly call those values absent. No values or source files were repaired.

Updated adds North Dakota State at New Mexico to the nine-name set and changes quoted contracts,so it is a revision rather than an independent10-game replication. All100 rows say production=NO,feature_source=RETROSPECTIVE_FEATURES_ONLY,and quote_source says user-pasted updated November30 with capture timestamp unverified. R27/R47 instead declare championship research extrapolation,Week13 finals observed November29,and no certified championship calibration. These are source statements,not independent execution/availability receipts or official scope verification.

## Week14 model coverage and probability contract

| Stored model identity | R27/R47 rows each | Stored win/push pairs each | Updated rows | Updated probability state |
|---|---:|---:|---:|---|
| Shadow V3 | 18 | 18 | 20 | 20 stored win/push pairs |
| Frozen Continuous | 18 | 1 | 20 | 1 conditional-only scalar,no unconditional win/push pair |
| Champion V2 | 18 | 1 | 20 | 1 conditional-only scalar,no unconditional win/push pair |
| EXISTING-W8PLUS-ML-UNCHANGED | 18 | 0 | 20 | No numeric win/push probability |
| EXISTING-OU-RESEARCH-UNCHANGED | 18 | 0 | 20 | No numeric win/push probability |

Exact registered identities retained in source:
- `NCAAFB-KEYAWARE-COHERENT-SLOPE-MLE-SHADOW-v3-20261119`;
- `FROZEN-CONTINUOUS-v1-20261023`;
- `NCAAFB-W8PLUS-SPREAD-PARTIAL-POOLING-V2-20261028`.

The generic unchanged ML/OU labels are preserved as source labels,not promoted into newly authenticated release identities. All9/10 Shadow side pairs pass finite-range,common-push and complementary win-mass checks. This verifies stored vector structure,not numerical scorer replay,feature correctness or calibration.

Under PROBABILITY_OUTPUT_CONTRACT.md,a conditional decisive scalar without push support is not an unconditional P(win/push/loss) vector. Missing ML/totals probabilities remain unsupported,not p=.5 or an inferred loss. All90/100 Week14 baseline statuses are NO_FORECAST_MATCH;baseline_observed_utc is blank. December9 forecasts are not backfilled into earlier December4–5 games.

R47 Read me declares original ledger SHA-256:
`8fb519760acbe3a471fca99bc4c465b60a99e77475fd4da9be13337b036fcf40`.
That native ledger has not been materialized or matched. Updated Read me claims an R13 archive hash check and completed daily executions,but supplies no original execution manifest in these exports. Those statements remain recovery leads,not verified runtime/import receipts. No scorer is run to reconstruct the missing ledger.

## December9 postseason source

The JSON declares date2026-12-09,productionNO,internal_runtime_executed=false,41 games and246 contracts. Its all-records XLSX and CSV match JSON public identity,line,odds,published probability and point-edge values within1e-10. The two JSON copies are byte-identical;they are not independent forecast observations.

| Source market | Matchup tuples | Sides with prices | Published win probabilities | Point-edge-only rows |
|---|---:|---:|---:|---:|
| Spread | 41 | 82 | 0 | 82 |
| Moneyline | 41 | 82 | 82 | 0 |
| Total | 41 | 82 | 0 | 82 |

All41 ML pairs are complementary. All246 Internal EV fields are null. The file's32 positive SP+ML entries are an existing descriptive export count,not a fresh signal calculation,wager recommendation or validated opportunity cohort. Spread/total point edges are not probability vectors,EV or Kelly authority.

Dates range December12,2026 through January2,2027:one Army–Navy matchup/six rows has inferred date/time;36 matchups/216 rows say pasted CT time and SP+ observed December9;four matchups/24 rows assert correction to2027 using an official schedule. Those schedule corrections were not independently reverified here. Names use matchup strings rather than stable provider IDs or explicit home/away identity fields.

The only model label is SP+ baseline (research only). Exact source snapshot hash/forecast IDs/release identity are absent;do not silently assign the older November17 SP+ snapshot identity. Readme explicitly says bookmaker capture timestamp unknown and internal runtime not executed for lack of a complete postseason feature/runtime bundle. It also describes the ML comparison as retrospective descriptive and not independently timing-certified.

Readme's SP+ last-modified value46364.07073234954 decodes as naive Excel2026-12-08 01:41:51.275000. No timezone/native source receipt is supplied. It is not an original quote capture,feature cutoff or proof of when individual forecasts were published. The linked live workbook is not downloaded as a substitute for preserved historical bytes.

## Chronology,blockers and interpretation

Saved-file metadata dates the NCAAFB Week14 exports November29–30 and the postseason exports December9. That is a persistence lead;it does not certify bookmaker quote timing,feature availability,writer execution or a cryptographic historical binding to the current recovered bytes. All newly recorded hashes identify the bytes reviewed now,not independently attest original acquisition times.

Exact blockers:
1. Week14 native ledger matching the declared8fb519… hash and its original writer/input/runtime manifests have not been recovered in this review.
2. Week14 native quote times and independently evidenced feature/build cutoffs are absent;source features are explicitly retrospective/extrapolative and championship scope unverified.
3. December9 source lacks native bookmaker quote IDs/capture clocks,stable event IDs,SP+ snapshot hash/forecast identity,and feature/build receipts;internal models were not run.
4. Historical training observation/execution chronology and Week13 native quote/feature evidence remain unresolved from earlier audits.

A saved-file content search for the full R47 ledger hash returned no indexed match. A targeted member-name scan of three retained archives—rolling authority2111 members,SAP complete539,settings export66—found no week14/week_14/R47/8fb51976/R13 filename matches. This was **member-name inspection only**,not an exhaustive nested-content/hash search. It does not establish global source unavailability.

No new performance or prospective games are admitted. Accuracy,Brier/log loss,reliability/calibration,ROI,EV,Kelly,drawdown and actual cash P&L are not estimated this run. Counts and mass checks are source diagnostics,not validated retrospective/OOS/prospective evidence. No source scores,tiers,eligibility,sizing,Champion/Challenger/Shadow release or operational sheet authority changes. No wager,promotion or modeldata import.

## Validation,privacy and persistence

Source schema/count/unique-key checks,ML complement and Shadow mass checks,duplicate normalization,JSON/CSV/XLSX public-field parity,and source hashes were recorded. A complete second audit is byte-identical. These are read-only data assertions,not unit/model regression tests;no repository code changed and no full regression pass is claimed.

Published evidence is an allowlisted aggregate manifest. Financial evidence sheets and cash/paper P&L,stake and sizing values are excluded;raw workbooks are not copied to Git. Evidence SHA-256:
`da9ecaa1763ae864e9a42eb099bb2516ca3cbd69629c175ae6e9567eee0c870b`.
GitHub readback and checks are inspected after synchronization;no CI success is presumed.

## Full Plan B status and exact next task

| Area | Status | Remaining scope |
|---|---|---|
| B1 | All6 Partial | championship,bowl,CFP,neutral,early/established,FBS/FCS source-qualified comparisons;newer populations not independently qualified |
| B2 | Six Partial;tiers Pending | independent model comparisons,calibration,pooling,key/SRS/line segmentation,tier optimization |
| B3 | Evaluation,SRS calibration,favorite/underdog Partial;three Pending | independent subgroup validation;odds optimization,coherence,tiers Pending |
| B4 | PFPA evaluation Partial;five Pending | offense/defense,over/under,total calibration,line ranges,tiers |
| B5 | All10 Partial | historical/walk-forward/OOS calibration,scores,coefficients,uncertainty,stability,prospective,SP+,historical returns need independent breadth/chronology |
| B6 | All5 Pending | adjustedKelly,jointportfolio,correlation,probability uncertainty,drawdown |
| B7 | Pending | independent validation,Champion comparison,prospective evidence,criteria,explicit approval |
| B8 | All8 Partial | broad probability/eligibility separation,Challenger1/2,Shadow,ML,totals,selective policies,common populations;Challenger2 identity unresolved |

This source recovery checkpoint is complete;broader validation remains open. Next:locate the original Week14 ledger matching8fb519760acbe3a471fca99bc4c465b60a99e77475fd4da9be13337b036fcf40 and its R13 writer/runtime/input manifests in saved project artifacts and retained archive contents. Authenticate original bytes and quote/feature execution receipts without rerunning a scorer or reconstructing a replacement ledger. Preserve conditional-only/missing states and the NFL exclusion. Standing detailed-analysis reporting instructions remain intact.
