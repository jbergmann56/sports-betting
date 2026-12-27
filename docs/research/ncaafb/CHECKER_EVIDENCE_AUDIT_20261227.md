# Checker evidence and original P6 support — December 26 night, 03:00

N26-2d resumes research/ncaafb-plan-b-20261129 at2e9c308dcf8d8d8a3f8b9b2495b1c853b36fdb9e. Keep December26 night identity in America/Chicago. PR26 is closed/unmerged, historical only. Read required evaluator, latest PLAN_B final pending item, probability contract and reporting instructions first. No plan replacement or repeated performance study.

## Objective, hypothesis and baseline

Test whether saved check_fit.py binds the calibration audit to its exact implementation, whether reported tolerances are enforced, and whether its source pointers recover missing original inputs. Baseline: all3P7lock modules identified; P6support payload and P7fullcalibration training tuples remained missing, with no independent execution/timing certification. This run performs source, stored-tuple and reported-scalar checks only. No fitting, scorer execution, probability fill or performance replay.

## Exact original sources

| Source | Reference | Verified bytes / SHA256 |
|---|---|---|
|check_fit.py|Drive1QSY8QG4-oZSB1uCU1tLkE9FW9DQEbYh4, fit_audit_20261226T070009Z|4376 /020a84ba1f8616bf84c4776b9c9be4d68b8e91cd239f48bfc00b4dc12f69d73d|
|Original P6model.json|Drive1g_UOe09eUNUMomS73IHnEznQXMt-nRdJ, phase6_20261219_verified|132430 /916c190201ca7d639aaf1ab519c94ead071d2b24283e419aae3a8ec4beb2a461|
|P7season_tests.csv|Previously recovered training_evidence/p7_season_tests.csv; commitment Drive1vPgt-39PiDiCPAVv8aQn1zuGQzwXuOE5|839177 /9e5551b2a5fa31dbf6b328230c2bb3bab8c48dd4bfb7cd1d5d6300cfbcdde672|
|Saved results.json|Drive1uZ2cqHtTFawlVQ_TNX0IMjo4U9CzwxYc|1063 /d3fab7c2ee3da75bfe7d23ded5823a84d65234ed80a4f3fc47baac52fdfea66a|

P7lockSHA c469dcf1ce1498920bdef2797ac95e05f7403af9fc574581e34aa3d50be3c10b and calibrationSHA a3b8ad757f73fd8412a58d61a0f6799bc7c2d4625e791ef8e9c083a1f6ce8a76 were verified at preceding checkpoint and remain unchanged. New exact model bytes match the original receipt's parameter-artifact hash. No private raw support or operational/account payload is committed. The first raw model transfer exceeded process argument limits; chunked base64 transport recovered the complete payload and final digest matches, without reserialization.

## Checker inspection and limitations

The saved checker imports P6sample, not P7code. P6sample calls ratings and reconstructs features with least squares. Consequently executing this checker would run feature fits and historical score replay. It was inspected statically, never imported or executed. This run does not adopt its declared gradients or reproduced performance as locally verified results.

The checker verifies lock/support/commitment-file hashes,1306unique training IDs,2851unique support IDs and pre2023 support years, exact calibration tuple hashes, target/train ID separation and three-market coverage. It computes gradient_norm/25 and maximum metric differences, but does not explicitly reject values exceeding the report's claimed1e-6parameter/1e-12metric tolerances. This is an acceptance-check limitation, not evidence that the stored values fail. The new research auditor explicitly checks those recorded scalar thresholds and the norm/bound arithmetic. It cannot certify the underlying gradient/metric computations.

## Newly recovered stored support

| Stored P6support | Verified result |
|---|---:|
|Original seven-field tuples recovered|2851|
|Duplicate target keys / event IDs|0 /0|
|Seasons|2015–2019,2021–2022|
|Counts in that season order|401,399,409,408,433,401,400|
|Ordered keys match preceding schedule audit|Exact|
|Feature values independently rebuilt here|No|

Ordered-keySHA2a13da8036f994e586fc08c49ad7ff6f614fefd1be833dab8050f058ff59903a. Tuple fields are year,week,event,strength,points,margin,total. All tuples have seven fields and finite numeric feature/outcome values. The recovered payload identifies NCAAFB_JOINT_ANALOG_P6_20261219_V1,productionNO. Recovery resolves the original stored P6support-payload gap; it does not reproduce the source fitting process or establish independent observation availability. The distinct1306P7calibration tuples remain unresolved; do not conflate those with2851P6support tuples.

Prior schedule target listed-start range for these training seasons is2015-10-21T00:00:00Z through2023-01-02T22:00:00Z. Listed starts are not observation clocks. Current caller's lower-week/start+24h filter is an algorithmic assumption, not availability attestation.

## Recorded calibration-audit scalar checks

| Target season | Training games reported | Target games / market rows, verified CSV coverage | Reported parameter error bound | Reported maximum metric error |
|---|---:|---:|---:|---:|
|2024|415|443 /1329|1.2014193e-8|5.4400928e-15|
|2025|858|448 /1344|7.5561563e-8|4.9404925e-15|
|2026|1306|387 /1161|3.7000269e-7|4.7739590e-15|

All3saved bounds are below1e-6 and all3saved metric differences below1e-12. Each bound matches saved gradient_norm/25 within explicit floating-point tolerance. These are recorded-value arithmetic checks, not replayed fit/metric results. No claim of numerical independence is made.

The exact season_tests CSV contains3834rows/1278distinct season-event targets with one Moneyline/Spread/Total row per target and no duplicate market keys. It covers target2024–2026, weeks8–16; the calibration records declare strictly prior training seasons2023,2023–24,2023–25. Year2023calibration input feature tuples are not present in this target CSV. Synthetic market grids areMoneyline[0],Spread[-14,-7,-3,3,7,14],Total[40,45,50,55,60,65],not bookmaker quotes. No performance analysis of these targets was rerun. No selection, eligibility or gate was expanded.

## Version, timing and evidence stage

P7is NCAAFB_P7_JOINT_TILT_20261219_V1. Saved checker results declare December26 07:00:42.974601UTC. Original P7lock declares December20 04:48:24.279964start/04:48:29.002828seal, with feature cutoffDecember15 22:18:26UTC and manual quoteDecember20 03:41:49UTC. Matching Gitcode was committed04:51:33UTC,after seal. These declarations and later recovered payloads do not independently certify pregame possession. ActiveNCAAFB_POSTSEASON_W8_ACTIVE_V1_20261220 retains separate13:45:26UTC quote/17:56:59.454892UTC freeze. No new operational release.

This run supplies retrospective source/tuple identity and synthetic recorded-scalar tests. New independently reproduced calibration, held-out/prospective performance, returns and actual cash evidence are unavailable. Exact enumerated matches need no confidence interval; they cannot remove chronology uncertainty. No model/promotion/sizing decision follows.

## Unchanged outcome analysis

New-only connected screens still show29dailyroot entries, latest dated childDecember26 and onlyknownrun20261226T063139Z_8e552d69. No neweligiblefinals;10admitted/23pending/1quarantined remains unchanged. ArizonaState–Washington401874411 retains unresolved01:30→01:40UTC pregame change evidence.

|Prior recorded-lock decisive-game Brier,n10each;not rescored|P6|P7|Market|
|---|---:|---:|---:|
|ML|0.240552|0.241449|0.180895|
|Spread|0.338015|0.342881|0.246815|
|Total|0.225356|0.231722|0.248936|

P7−marketspread+0.096066 nominal95%[+0.006843,+0.195727]; allP7−P6Brierintervals span0. Small sample, dependence and timing limitations persist. No cashP&L, modeldata import, wagers, model changes or authority changes. Champion/Challenger/Shadow,tier,eligibility,sizing andoperationalbetsheet remain frozen;probability support stays separate fromeligibility.

## Tests, plan and next task

Five new focused methods pass,0skips: changed-byte rejection,support identity/duplicate handling,explicit recorded-error tolerance enforcement,norm/bound consistency,and missing/duplicate market handling. Real-input audit passes exactchecker/model/CSV/results hashes,2851orderedtuple keys,3834marketrow coverage and3recordedscalar checks. Night33unique methods,prior28notrerun;no full model regression/CI-pass claim. Safe auditor/tests/evidence/docs synchronized; exactGitreadback/checkavailability inspected afterward.

N26-1 complete. N26-2a/b/c/d bounded source tasks complete; P6originalsupport payload recovered, broader independent runtime/feature chronology/P7tuples remain open. N26-3a incremental outcomes complete; further new-only validation remains pending. N26-4checkpoint/sync ongoing,December27 06:00close pending. B1segmentation/B2spread/B3ML/B4totals/B5validation/B8probability-eligibility Partial;B6portfolio/sizing/B7promotion Pending.

Remaining blockers: original manualwriter;3historicalP6runtimepins;originalP7calibration inputtuples andindependentfeatureconstruction/availability;Activefitidentity;independentfeature/training/quote/forecasttiming;4Nov2manifestvariants;Week11producer/status/finalizedbundle;Texas–Wakecrosswalk;quarantine/laterfinal evidence. Do not continue labeling the now-recovered P6support payload missing.

NEXT N26-3b descriptive feature-support coverage/shift audit: compare stored2851P6support strength/points with the1278storedP7target feature records, by target season and regular/postseason. Bind exact IDs/hashes and deduplicate markets; report finite/missing states,ranges/quantiles and out-of-range counts. No feature fit, probability generation, rescoring, gate/policy change, pregame certification or repeated paired performance. Continue new-only saved-original/timing evidence screens independently. No user authority needed for this bounded retrospective diagnostic.

[Safe evidence](evidence/checker_evidence_audit_20261227.json) · [Auditor](../../../scripts/research/n26_checker_evidence_audit.py) · [Tests](../../../scripts/research/test_n26_checker_evidence_audit.py)
