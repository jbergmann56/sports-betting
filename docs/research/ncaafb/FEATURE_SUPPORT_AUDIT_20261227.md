# Stored-feature support and shift — December 26 night, 04:00

N26-3b resumes research/ncaafb-plan-b-20261129 at3f5f111a17a0d6657e6bc2cac008fb342f19f214. Preserve December26 night identity in America/Chicago. PR26 closed/unmerged, historical only. Read required evaluator, latest PLAN_B final pending item, probability contract and reporting instructions first. No plan replacement.

## Objective and hypothesis

Determine whether stored P7target strength/points features fall outside the original P6support ranges, and describe location/spread changes by target season and phase. Hypothesis: features can remain within support extrema while their distributions differ. Baseline is the2851physical-game stored P6support, not generated probabilities or market quotes. Five new focused tests and exact input hash guards validate the descriptive census. No fits, scorer/weight calls, probability generation, calibration adjustment, gate changes or performance rescoring.

## Sources, population and inclusion

Original model.json from Drive1g_UOe09eUNUMomS73IHnEznQXMt-nRdJ,132430bytes,SHA256916c190201ca7d639aaf1ab519c94ead071d2b24283e419aae3a8ec4beb2a461. Original season_tests.csv, commitment Drive1vPgt-39PiDiCPAVv8aQn1zuGQzwXuOE5,839177bytes,SHA2569e5551b2a5fa31dbf6b328230c2bb3bab8c48dd4bfb7cd1d5d6300cfbcdde672. Both previously recovered originals read locally; their hashes checked again before new calculations. No Git-only availability assumption and no raw private payload committed.

Support seasons2015–2019,2021–2022,weeks8–16;2577regular/274postseason,2851physicalgames. Target seasons2024/2025/2026,443/448/387games;1200regular/78postseason. Target2024/2025eachhave39postseasonrows;2026has0postseasonrows in this artifact. Include all stored support and target features. Exclude redundant target market copies, not games:3834CSVrows collapse to1278unique season/event records. Require Moneyline/Spread/Total exactly once and identical year/week/phase/strength/points within each game. Reject missing/nonfinite features, duplicate market keys, phase/week conflicts and support-target event overlap. No probabilities, actual margins/totals or return columns are consumed. Existing missing probability/eligibility states are neither inferred nor filled.

The files contain season/week identity rather than independent feature observation timestamps. They are frozen historical artifacts associated with the December20lock; exact calendar quote/capture dates must not be inferred from target week or kickoff. Earlier recovered support schedule listed-start range2015-10-21through2023-01-02is context only,not observation evidence.

## Method and baseline

Use arithmetic means,populationSD and linear quantiles at position(n−1)q. Compute target mean minus pooled support mean divided by pooled supportSD as a descriptive standardized difference; no population test or causal claim. Record inclusive extrema coverage in raw strength, reflected strength and points. P6reflects strength sign; use±max(abs(support strength))for that marginal diagnostic without doubling physical-game counts. A rectangle range check is not a model-support, density, ESS, calibration or eligibility criterion. No estimated probabilities are validated by these checks.

## New quantitative results

|Population|n|Strength median [Q25,Q75]|Points median [Q25,Q75]|Points mean|Mean shift in pooled supportSD|
|---|---:|---|---|---:|---:|
|P6support|2851|−2.364 [−12.956,7.318]|55.875 [51.500,60.337]|56.046|0|
|AllP7targets|1278|−3.223 [−12.391,7.033]|52.577 [48.920,56.442]|52.885|−0.480|
|2024targets|443|−3.591 [−12.237,6.737]|53.486 [49.806,57.399]|53.591|−0.372|
|2025targets|448|−2.369 [−12.456,7.641]|52.500 [48.743,56.463]|52.755|−0.499|
|2026targets|387|−3.658 [−12.259,6.725]|51.786 [48.325,55.646]|52.227|−0.579|

Target points mean differs by−3.161250from support; median−3.297619. Support points populationSD6.591772. Strength mean−3.235365vs−2.939206,only−0.019pooled supportSD. Those are feature differences,not prediction residuals or measured scoring-environment changes.

|Phase|Support n / points median|Target n / points median|Target points mean|
|---|---|---|---:|
|Regular|2577 /55.857|1200 /52.517|52.851|
|Postseason|274 /56.148|78 /53.455|53.411|

Both phase medians are lower in the stored target sample. Different seasons/teams/cohort composition and feature construction may contribute; this analysis cannot attribute the difference.

|Coverage check|Support range|Target range|Outside support|
|---|---|---|---:|
|Raw strength|[−56.723758,68.177011]|[−54.647659,44.235394]|0/1278|
|Reflected strength|[−68.177011,68.177011]|Same target features|0/1278|
|Points|[31.383333,81.383333]|[37.8,75.9]|0/1278|
|Reflected strength/points rectangle|Combined ranges above|1278targets|0/1278|

0missing/nonfinite features;0cross-market feature conflicts;0support-target event overlaps;0duplicate target market keys. Complete archived-file census,not random sample inference. No confidence interval is supplied for exact enumeration or deterministic quantiles. Broad range inclusion cannot establish local feature density or acceptable effective support.

## Model identity, timing and limitations

P6NCAAFB_JOINT_ANALOG_P6_20261219_V1 and P7NCAAFB_P7_JOINT_TILT_20261219_V1 remain frozen. Stored support from pre2023seasons;targetcalibration declares earlier seasons only, but original P7calibration tuple hashes remain unreproduced. Original historical P6runtime pins remain mismatched. Feature values are stored originals,not independently reconstructed availability.

Declared postseason feature cutoffDecember15 22:18:26UTC,manual quoteDecember20 03:41:49UTC,P7score04:48:28.347240/seal04:48:29.002828UTC. Independent feature/training/quote/forecast possession remains unverified. ActiveNCAAFB_POSTSEASON_W8_ACTIVE_V1_20261220 retains separate13:45:26UTC quote/17:56:59.454892UTC freeze. Synthetic historical diagnostic grids are not bookmaker lines. This run uses no new lines and makes no chronology certification.

This is new retrospective feature geometry,not validation of held-out/prospective prediction performance. New calibration/error/return/portfolio metrics and actual cash evidence are unavailable. No superiority,promotion,model/probability/eligibility/tier/sizing change supported. Source values and all frozen authority preserved.

## Unchanged previous evidence and source screen

New-only connected-source check:dailyroot29entries,latest dated childDecember26;that child contains onlyknown20261226T063139Z_8e552d69run. No newoutcome payload or eligiblefinal. Coverage10admitted/23pending/1quarantined unchanged. ArizonaState–Washington401874411requires independent pregame01:30→01:40UTC start-change evidence.

Prior recorded-lock Brier n10permarket,not rescored:

|Market|P6|P7|Same-price market|
|---|---:|---:|---:|
|ML|0.240552|0.241449|0.180895|
|Spread|0.338015|0.342881|0.246815|
|Total|0.225356|0.231722|0.248936|

P7−marketspread+0.096066 nominal95%[+0.006843,+0.195727];allP7−P6Brierintervalsspan0. Small samples,dependence and independent timing limits remain. Existingpaired studies,finalsverification andledgerintegration not repeated.

## Tests and full plan

Five new focused methods pass,0skips:linearquantile oracle,missing/nonfinite rejection,markettriplicate deduplication with missing/duplicate rejection,cross-market feature conflict,and inclusive reflected-range boundaries without sample doubling. Real-input audit completes exact hash verification and all1278feature joins. Night38unique focused methods,prior33notrerun. Safe code/tests/evidence/docs synchronized,exactGitreadback/branchHEAD andavailablechecks inspected afterward. No fullregression/CI-pass claim.

N26-1complete. N26-2a–d bounded source tasks complete;originalP6support recovered,other runtime/tuple/chronology gaps open. N26-3a incremental finals andN26-3b feature-support descriptive audit complete;further new-onlyvalidation open. N26-4checkpoint/sync ongoing,December27 06:00close pending. BroadB1segmentation/B2spread/B3ML/B4totals/B5validation/B8probability-eligibility Partial;B6portfolio/sizing/B7promotion Pending.

Remaining blockers:original manualwriter;3historicalP6runtimepins;originalP7calibrationtuple hashes andindependentfeatureconstruction/availability;Activefitidentity;independenttiming;4Nov2manifestvariants;Week11producer/status/finalizedbundle;Texas–Wakecrosswalk;quarantine/laterfinal evidence. P6support payload no longer missing.

NEXT N26-3c local feature-density diagnostic using only storedstrength/points:compare target nearest distinct physical support-game distance with support leave-one-game-out distances, explicitly respecting P6strengthreflection and fixed5/5bandwidth coordinate scaling. Reportquantiles/tails andseason/phase coverage only. No kernelweight/probability/ESS claims,fitting,rescoring,gate/policychange orpregamecertification. Independentlyscreen new savedoutcomes. No user authority needed for bounded retrospective diagnostic.

[Safe evidence](evidence/feature_support_audit_20261227.json) · [Auditor](../../../scripts/research/n26_feature_support_audit.py) · [Tests](../../../scripts/research/test_n26_feature_support_audit.py)
