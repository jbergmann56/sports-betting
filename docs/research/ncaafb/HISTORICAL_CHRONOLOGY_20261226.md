# Historical feature chronology audit — N25-1d

December25 night, December26 02:00 Central checkpoint. Baseline commit 714d6e42ba03a4d68cd97719fa704562b4e38970, research/ncaafb-plan-b-20261129. PR26 closed/unmerged, historical only.

## Objective and hypothesis
Test whether the two recovered historical packages bind declared quote/feature clocks to archived inputs and stored feature arithmetic. Hypothesis: target-week features use only prior-week results and agree with stored ratings, allowing a bounded retrospective diagnostic even while independent possession timing remains unresolved. This is feature validation, with no new outcome/performance evaluation.

## Exact sources and inclusion
Read the required evaluator/PLAN_B/probability contract/reporting instructions first. Reused the saved migration ZIP with SHA256 dcb419a078af9848d80fb7da23146e410cfc8186fb1ee207d52b3697e23e2968, and verified nested GAMBLING_DAILY_FEATURE_SOURCE_REPRO_20261112.zip SHA25677d7637777806501e8bf47b62003e7d48864d85bf0a4cd63ee5e23287f2ac46a before extraction. Only nov02_production_feature_rebuild and nov08_week11_rollforward were extracted. The70 file hashes/sizes are in evidence/20261226_chronology/result.json; raw quotes, authority account/exposure text and original payloads stay private.

Feature files contain174 Week8–10 rows and241 Week8–11 rows, respectively. Target populations are62 Week10 and67 Week11 FBS-versus-FBS games. Shared historical feature rows do not enlarge independent sample size. Comparators for duplicate screening were committed111-row 20261218_two_week/paired.csv and original119-row postseason holdout.csv (Drive1WHMScy3qt4VCXIbNbk6uz4dzYjbzTSnD; SHA256e8575ace5a7895e7ce473e756d065d04dcfdabb6e343180c9730ebd453d06c3a). Each target cohort has0event-ID overlap with either completed study, and0overlap with the other target cohort. No outcomes were joined or finals reverified.

## Model identity and declared chronology
Historical authority identifies spread NCAAFB-W8PLUS-SPREAD-PARTIAL-POOLING-V2-20261028 and frozen continuous challenger FROZEN-CONTINUOUS-v1-20261023. ML and totals are shared components. Archive labels confer no new operational authority. Both verification records declare no refit.

| Scope | November2 package | November8 package |
|---|---:|---:|
| Target games / stored market rows | 62 / 186 | 67 / 201 |
| Declared quote clock UTC | Nov2 15:13:19.962243 | Nov9 03:31:31 |
| Feature cutoff | Completed Week9 / Oct31 | Completed Week10 / Nov7 |
| Prior completed schedule rows | 500 | 562 |
| Prior rows with listed start at/after declared quote | 0 | 0 |
| Raw events with listed start after declared quote | 62 | 67 |
| Raw event lastModified after declared quote / missing | 0 / 0 | 0 / 0 |
| Independent response/possession receipt | Unavailable | Unavailable |

Raw payload top-level keys are path/events. Event lastModified is provider event metadata, not observation time. Listed starts support only internal ordering checks. They do not prove capture time, feature availability or exact outcome-finalization time.

## Method and arithmetic results
Auditor never executes archived code, fetchers or fitting routines. It reconstructs four-checkpoint slope differences from stored weekly ratings using weights(-0.3,-0.1,0.1,0.3), computes PFPA averages from completed rows with week strictly below target, and checks expanding Week8+ sample-standard-deviation Z against stored features. This does not independently refit or validate the stored SRS ratings or original scorer execution.

| Maximum absolute error | November2,174rows | November8,241rows |
|---|---:|---:|
| Slope difference | 3.553e-15 | 3.553e-15 |
| PFPA total | 7.105e-15 | 7.105e-15 |
| Z | 8.882e-16 | 8.882e-16 |

All stored feature comparisons pass1e-9 tolerance. This is an arithmetic diagnostic on recovered variants.

## Integrity and unsupported states
November2 FILE_HASHES.json matches19of23 entries. Four derived files differ: results/feature_parity.csv, results/weekly_ratings.csv, results/features_weeks8_10.csv and results/result_update_provenance.csv. Exact expected/actual hashes are retained. A targeted scan of the outer migration archive and four nested ZIPs found0copies matching those four expected digests. CRC success does not resolve manifest drift. Preserve these variants; no original bytes repaired or certified.

November8 has no analogous manifest in this subdirectory. All201 stored market rows retain ScoringStatus='Unscored — Week11 features require update', although26 Champion/Challenger probability cells are populated. Original status is preserved. The reviewed score_both.py writes a different relative output filename; an original execution receipt binding the201-row export to that producer is absent.

| Market | Nov2 Champion / Challenger populated rows | Nov8 Champion / Challenger populated rows |
|---|---:|---:|
| Spread | 6 / 6 | 0 / 0 |
| ML | 6 / 6 | 11 / 11 |
| Total | 2 / 2 | 2 / 2 |

Missing probabilities remain missing. Probability presence neither overrides eligibility nor clears an UNSCORED state. No new accuracy, calibration, ROI or cash P&L computed. Temporal proof and producer binding remain incomplete, so held-out/prospective validation is unsupported.

## Change and decision impact
N25-1d advances from two prose leads to source hashes, exact coverage, arithmetic replay, internal clock checks and explicit integrity/status conflicts. These129distinct target IDs could support separately labeled historical diagnostics only after source/status review. They are not129new validated games. No predictive fit, model promotion, tier, sizing, eligibility or daily betsheet change.

Existing postseason checkpoint remains8admitted,25pending,1changed-start quarantine. Earlier P7/P6/market Brier and paired analyses unchanged, not rerun. P7 NCAAFB_P7_JOINT_TILT_20261219_V1/P6 NCAAFB_JOINT_ANALOG_P6_20261219_V1 still use declared Dec15 22:18:26Z features and Dec20 03:41:49Z manual quotes; separate Active quote13:45:26Z. No new independent pregame possession or modeldata-import receipt.

## Validation and plan
Command python3 -m unittest test_n25e_chronology_audit -v passes5tests,0skips. Tests enforce timezone awareness, offset equivalence, strict prior-week/completed membership, manifest mutation detection and absent-manifest handling. Auditor source run completes with above metrics. Night total31unique focused methods; earlier26notrerun. Source/hash/arithmetic checks are not added as unit-test counts. No full-suite/frozen-regression/CI-success claim. Git readback and available workflows/statuses inspected after publication.

Fresh daily-root inspection still24direct entries,latest datedDecember24;no neweligible finals. BroadB1–B5/B8Partial,B6/B7Pending. N25-1d bounded chronology/arithmetic audit complete with unresolved integrity/timing/producer states. N25-2laterobservations/independenttiming and N25-3remainingvalidation remain open. N25-4checkpoint/sync ongoing,06:00close pending.

NEXT N25-1e bind the129 archived raw-event quote records to normalized quoted_lines.csv by original event IDs and market/side/line/price, read-only. Retain missing/status states and determine whether any normalization discrepancy explains source limits. Seek original manifest-matching feature variants or execution/response receipts only through new saved-artifact leads. No live odds, original fitter/fetcher execution, probability fills or repeated outcome studies. Keep existing manual/P6runtime/fulltuples/Activefitidentity/Texas–Wake/start-change blockers. No user decision needed for this independent archive work.
