# 3 AM checkpoint for night beginning December 19, 2026

Scheduled December20 03:00Central. Resumed0bd31a8b7b89616ef9fbd3f208b4c06333cce4f4. Plan unchanged. N19-02fitrecords still unresolved. Independent N19-04 input verification advances feature construction beyond the prior saved-feature arithmetic check.

## Objective and exact sources
Hypothesis all18totals-model inputs can be rebuilt directly from each saved history using recorded feature definitions. Frozen R3/R4 scoring_core.py read at baseline for definitions,not imported or executed. Private December14modeldata SHA25615c4ef5a8140896148eeddf22aa146b50d8799dbe834639fed63e806e2c7568d. Fixed CANDIDATE_ADMISSION_0000.json selects28games from6runs. Read only whitelisted pinned histories and features_r3/features_r4 CSVs. Verified16distinct source hashes against database and manifest. No evaluation-outcome or account queries. Historical input scores are used only to build features.

## Independent construction and results
Separate stdlib implementation selects strictly earlier game dates,determines latest recorded season,orients points for/against perteam and computes:
- Home/away points for/against rolling5and10 means,8inputs.
- Home/away rest,b2b,3in4,4in6,8inputs.
- Mean prior game count across bothteams and current-season league average total,2inputs.

Requires at least10current-season prior games perteam and no same-day team collision. Actual minimum21. No current-season early fallback or prior-season carry tested.

| Saved model snapshot | Model/game pairs | Feature checks | Passed | Maximum difference |
| --- | ---: | ---: | ---: | ---: |
| R3 |28|504|504|0|
| R4 |28|504|504|0|
| Total |56|1008|1008|0|

Tolerance1e-10,all differences exactly0inparsednumericvalues. This is complete coverage of18totalsinputs for this28gamecohort. It is not all28featurecolumns or complete featureengine certification. Elo,prior/cumulative/rolling margin andEWMA features remain outside this audit. FrozenR3/R4 have known differing fatigue-difference signs for margin/ML;those differencefeatures are also outside these rawtotals-input checks. No source or feature changes.

## Tests and implications
Analytic synthetic10game checks for rollingPF/PA,rest cap,season count andleague mean passed. Adding a future result left features unchanged. Changing a prior result changed rolling means by expected amounts. Unsupported9gamepopulation rejected explicitly. Repeated real-data audit identical. Source SHA,pinned-history strictly prior date and unique feature-key checks passed. No fitting or operational suite.

Combined with earlier168/168saved-feature-to-forecast matches,this reduces evidence for a totals feature-export/arithmetic error in the retained cohort. Poor predictive performance may still reflect estimator quality,dataquality/regime or other causes. This check cannot attribute the observed ML loss because margin/Elo/EWMA inputs remain partly untested.

Cohortunchanged28games Dec8=2,Dec10=12,Dec11=1,Dec12=8,Dec13=5 from59pairedcaptures,31repetitionsremoved byearliest-recorded cutoff/runID without outcome/price selection. Earlier28finaljoins/zeroexclusions unchanged,notrerun. Sourceclock/history evidence asprior;exactfit/selection,33basebridgecorroborations andindependentclockauthenticityunresolved.CertifiedOOSgames0.

Frozen NBA_R3_20261029,NBA_R4_V27_20261030,NBA_V3_FULL_MARKET_20261122preserved.Priorretrospective R3/R4marginMAE13.583007/13.631843,totalMAE14.621056/14.621056,Brier0.272226/0.272618,logloss0.755830/0.754517 notnewresults.AUC0.536458/0.531250 remainsdescriptive.No newaccuracy/calibrationfit/EV/returns/Kelly/prospective/actualcashmetriccomputed.Five sparse dates andprovenancelimitsremain.

Deliverables scripts/research/nba_rolling_feature_audit.py callable audit(database,manifest) and ROLLING_FEATURES_0300.json. Rawrowsprivate. N19-01completeatparsedlevel,N19-02partial,N19-03evidencemanifestcomplete/certificationpending,N19-04totalsinputsubtaskcomplete,N19-05pending. Nextpriority independently verify remaining margin/ML features or target exactfitting records. No userinputcurrentlyrequired. FullPlanBMOD-01inprogress,FEAT-01partial,EXT-01–10,MOD-02–09,FEAT-02–11,SIZE-01–09pending.Reportingcontractalreadycanonical.PR60draft.No promotion or PlanA/scoring/role/tier/sizingchange.
