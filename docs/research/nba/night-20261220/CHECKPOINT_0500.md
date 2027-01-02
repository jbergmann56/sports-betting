# 05:00 checkpoint — night beginning December 20, 2026

Night ID 20261220, December21. Began at04:57Central and completed around05:00. Resumed verified04:00 head79ab8f00983f27b9252bc059d92690cedb299768. Existing PLAN.md unchanged. N20-04 influence protocol recorded before analysis atc693e8c90ff59f2fe2198d99f822c14a2ff5b110. Existing draft research PR60; no merge.

## Objective, hypothesis and method

Explain the paired MAE-versus-RMSE contrast and inspect sensitivity of the November ML rankings. Hypothesis: a few game-level contributions may concentrate the loss gap. Preserve all17 primary games and original predictions. Compute every leave-one-game-out comparison (17 overlapping n16 subsets) and both leave-one-date-out comparisons (remaining n7/n10). These are diagnostics, not new observations, trained challengers, selected exclusions, jackknife confidence intervals or independent experiments.

For each game compute R3-minus-R4 margin absolute error, squared error, Brier and natural-log loss. Sum paired contributions and verify they reproduce the baseline mean differences. Report positive/negative sums and largest contributions. Concentration fractions use positive-contribution sums, not causal attribution or percentages of actual financial performance. Full17 remains the primary retrospective result.

## Exact inputs, cohort and chronology

Private original NBA_V414_CONSOLIDATED_OFFLINE.zip, Librarylibfile_1419ee17373481919b416e7261e861d7 version1, SHA25652ed64a11d1befbe8d85f662bac5581edc2cccde8e02dfa2c6e027fe97f76e65.
Fixed NOVEMBER_COHORT_0000.json SHA256ee76fffe3d58fb9e5f259fe77a26e869c2cc2803361cdb1dd96c45daf6332846.
Private December14 modeldata snapshot SHA25615c4ef5a8140896148eeddf22aa146b50d8799dbe834639fed63e806e2c7568d, read-only/query_only.
04:00 baseline NOVEMBER_RETROSPECTIVE_0400.json SHA25625d25d55ad12f2cac531e4828e908c1020bc2288ff9040890330e5191d40202b, reproduced exactly before influence calculations.
Research helpers scripts/research/nba_november_retrospective.py SHA256e4870a5fab31dec9fdf582cd93683acc6eee178dcb72575f99ccb9261eb90b8c and nba_november_outcome_coverage.py SHA256b1d77db81366c88fa0ec1fe2a2bffe4564777079132fdc58ba5616635bffa13c, pinned at verified baseline.

Source outputs: original model-specific frozen_r3/frozen_r4 NBA_V27_OCT29_FEATURES.csv and PREDICTIONS.csv for selected batches0507e090db46448dbee606da ande50793d0f367aaaebc88a28c. Source hashes checked against fixed manifest. Outcomes retain16 exact-name verified joins and one preregistered result-only November23 Clippers-Houston join to ESPN401910043, providerIDs12/10. Original labels and frozen feature histories remain intact.

Two original ESPN responses are reverified, SHA256dd1bf61f10c5e44756bbd00bb449f7e22cdd70070e3d9d49c3b3d1ccd2812b9e (November22,167194bytes) and3843296837ecb602a85d15032647ef609d39d13fbe2aca6d1c4e7a5349f3e7e1 (November23,239077bytes). Captured November28 at04:34:34.096724+00:00 and04:34:34.332768+00:00; these are original retained bodies, not new result retrievals.

Population unchanged:7games November22,10games November23,17included,0primary exclusions. Midnight selection reduced36game-capture observations by19 repeats, using earliest timezone-aware receipt/scoredtime/batchID without outcomes/prices. Histories end November21/22; receipts range November22T19:48:30.740079+00:00 toNovember23T13:45:37.169475+00:00. Current-season team counts14–18; no real0-day/first10 validation. Recorded clocks/input availability and original fit/selection provenance remain uncertified.

Protected NBA_R3_20261029,NBA_R4_V27_20261030,NBA_V3_FULL_MARKET_20261122 unchanged. Structural forecasts only; Broad/V3 mapped probabilities, tiers, Kelly and wagering authorization excluded.

## Reproduced 04:00 baseline — not new performance observations

| Metric, full17games | R3 | R4 | R3 minus R4 |
| --- | ---: | ---: | ---: |
| Margin MAE |7.843268|8.328054|-0.484786|
| Margin RMSE |11.076992|10.419073|+0.657919|
| Total MAE |17.147402|17.147402|0|
| Total RMSE |23.735556|23.735556|0|
| ML Brier |0.231197|0.214647|+0.016550|
| ML log loss |0.644948|0.609856|+0.035092|

Neutral0margin MAE10.352941/RMSE12.314506 and0.5ML Brier0.25/logloss0.693147 remain comparison controls. Both models lower than these overall controls; that is descriptive, not a betting or significance claim.

## New influence findings

| Paired loss | Games favoring R3 / R4 | Net summed R3-R4 contribution |
| --- | ---: | ---: |
| Margin absolute error |11 /6|-8.241354 points|
| Margin squared error |11 /6|+240.425421 points squared|
| ML Brier |8 /9|+0.281351|
| ML log loss |8 /9|+0.596569|

One November23 game (opaquehashb1e358ca61d4a7c892bcfddffe34ae0ee71d83dd5ff35057d85ade8929c33ad2) has the largest contribution in all four comparisons. Its paired squared-error delta is+232.674139points squared. Total positive squared-error deltas sum390.245229; negative deltas sum-149.819808, leaving+240.425421net. The largest positive contribution is59.6225% of positive contributions. Large cancellation means this concentration fraction is not a causal share of model error.

Deleting that game still leaves R4 with lower margin RMSE by0.024323points; no single-game deletion flips any overall ranking.

| All17 leave-one-game-out comparisons, n16each | Comparisons favoring R3 | Comparisons favoring R4 | Range of R3-R4 |
| --- | ---: | ---: | ---: |
| Margin MAE |17|0| -0.893243 to -0.230213 |
| Margin RMSE |0|17| +0.024323 to +0.787845 |
| ML Brier |0|17| +0.006030 to +0.023452 |
| ML log loss |0|17| +0.010499 to +0.050057 |

These17 highly overlapping comparisons are not17 independent validations. Primary cohort is never replaced by one of the subsets.

| Date deleted | Remaining n | Margin MAE R3-R4 | Margin RMSE R3-R4 | Brier R3-R4 | Logloss R3-R4 |
| --- | ---: | ---: | ---: | ---: | ---: |
| November22 |10|+0.041444|+1.139757|+0.022111|+0.046308|
| November23 |7|-1.236542|-0.058536|+0.008606|+0.019070|

Both margin rankings change across the retained dates; R4's ML ranking holds on both dates. Interpretation: single-game removal does not overturn the overall metric rankings, but evidence across slates is weak. Only two dates support no reliable regime-stability or precision claim. Maximum additive mean residual8.881784197001252e-15.

## Earlier December evidence and limits

The separate December cohort remains28uniquegames from59captures after31repeatsremoved,sixruns; December8=2,December10=12,December11=1,December12=8,December13=5. All28officialfinaljoins,zerooutcomeexclusions. Originalpins ../night-20261219/CANDIDATE_ADMISSION_0000.json,privateDBhashabove; prior-date histories,26directpregamechecks andtwoexternalDecember8receipt references,withfixed-clockcompletion-field limitation.

| Earlier December retrospective metric, not rerun here | R3 | R4 |
| --- | ---: | ---: |
| Margin MAE |13.583007|13.631843|
| Margin RMSE |16.898746|16.891659|
| Total MAE |14.621056|14.621056|
| ML Brier |0.272226|0.272618|
| ML log loss |0.755830|0.754517|

No45gamepooling or new evaluation sample. November sensitivity adds0newgameobservations and0certifiedOOSadmissions. Brier/logloss measure probability loss, not proof of calibration. No calibration fit/slope/intercept, formal confidence interval,pvalue,prospectiveforecast,quoteROI,EV,Kellyvalidation or reconciled actual cash P&L available. No superiority/promotion decision follows.

## Tests, reproducibility and GitHub

New script scripts/research/nba_november_influence.py at650cf3b0e906d8070682e71f80d52b5ff3dfb18c; aggregate NOVEMBER_INFLUENCE_0500.json ate87c8854e09c1105c7a585bd825212239a8e7ea5.
ScriptSHA25605b8c488735ecfa616d4125f7b7d708b579017764b7d66b59b504454c2deae95;
aggregateSHA2562343b358d6eefbfc39bb2df8cc791faf8abd1c86619ba9716e23d3b7be30e7a7.
Reproduce from repository checkout with pinned helpers: import as modulea; r=a.validate(private_snapshot_path,archive_bytes,midnight_manifest_bytes,exact_0400_aggregate_bytes); json.dumps(r,indent=2,sort_keys=True)+'\n'. No CLI,network,originalscorer,DBwrite,fit or accountreads.

Tests pass fullrepeat,exact04:00baseline reproduction,four additive loss identities,three analytical synthetic influence checks,two invalid/duplicate opaque-key rejections,alteredbaseline rejection and unchangedDBhash. The original17 outcome gate is reverified before calculations. Originalraw/private data remain outsideGit; public outputs only code,aggregates andopaque evidence references.
04:00head Researchpathguard andVerifyrepositorycontractsbothsuccess,verifiedfresh;new-headCIseparate/pendingatpublication. Existing draftPR60,no merge.

## Decision, full plan and next action

Research-only decision: retain mixed rankings and the observed concentration; do not remove the influential game, retune a model or promote a challenger. Immediate November outcome-label blocker remains resolved only for the explicit event-bound mapping. Broader chronology certification remains open.

N20-01 selectedsourceinspectioncomplete; original final-fit/selection record tied to frozen coefficients,33of47November6–11bridgecorroborations andclock/inputavailability limitations remain blockers.
N20-02 bounded syntheticboundarycomplete; realzero-day/first10validationpending.
N20-03 Novemberselection/coveragecomplete; fullOOSadmissionpending.
N20-04 Novemberparameter,feature,outcome,retrospectiveandinfluencechecks complete for this bounded slice.
N20-05 next:06:00 finalcross-artifact reconciliation, verify all nightly checkpoints and changes against opening baseline,then record explicit carry-forward decision and entire-night summary. No task completion inferred from file existence.

Full39formal PlanBtasks remainMOD-01inprogress,FEAT-01partial; EXT-01–10,MOD-02–09,FEAT-02–11,SIZE-01–09pending. Opening through05:00 checkpoints accountedfor;06:00notyetdue. No userinput required now. Frozenreleases,PlanAoperational scoring,roles,tiers,sizingandauthorizationunchanged. Canonicaldetailedreportinginstructionalreadyexistsandpreserved;independentresearch remains available.
