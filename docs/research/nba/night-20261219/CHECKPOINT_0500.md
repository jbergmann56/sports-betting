# 5 AM checkpoint for night beginning December 19, 2026

December20 05:00Central,baselinefbfede34c1432d105f39a096adfbfc1ada35fd3b. Same opening plan. N19-04 exact prediction-gap attribution advances after full retained-feature reproduction. Original fitting/selection records under N19-02 remain unresolved.

## Objective and method

Hypothesis verified R3/R4 feature differences explain saved forecast differences algebraically using their shared frozen coefficients. Use fixed CANDIDATE_ADMISSION_0000.json,privateDecember14modeldata SHA25615c4ef5a8140896148eeddf22aa146b50d8799dbe834639fed63e806e2c7568d,savedmodel-specific feature/forecastCSVs and frozenV27coefficientJSON. Verify24distinctsourcepins,match eachfeature/game via candidate fingerprint. No evaluation-outcome/account queries,newprices,refits or thresholdtests.

For each shared feature compute (R3feature-R4feature)*coefficient/scaler_scale. Sum gives exact predicted home-margin difference and structuralMLlogit difference because shared intercept andmean cancel. ML attribution is in log-odds units,not additive probability units. Compare against28original margin gaps and28original logit gaps,tolerance1e-10.

## Findings

Only2of11margin/MLfeature columns differ inthiscohort,Elo andEWMA margin difference. Each differs in28/28games. Other9columns match exactly. Threefatigue-difference fields are0forbothmodels inall28games,so thiscohort does not exercise the known release-specific sign differences. This narrows interpretation of earlier fullfeaturecoverage,zero-valued coverage does not validate all possiblefatiguestates.

| Feature | Mean raw R3minusR4 | Mean margin contribution,points | Mean MLlogit contribution |
| --- | ---: | ---: | ---: |
| EWMA margin difference |-0.450393032|-0.247966230|-0.0290359594|
| Elo difference |-0.000092763|-0.000001661|-0.0000002887|
| Other9inputs |0|0|0|
| Sum |not additive across units|-0.247967890|-0.0290362481|

Maximum margin reconstruction residual2.220446049250313e-15,maximum logit residual5.342948306008566e-16. EWMAaccounts for essentiallyall mean forecastgap. Prior independentlyverified source semantics seed R3EWMA with prior-season margin andR4with0;the difference decays with subsequent games. R3's frozenhistorical scoreoverlay explains the verysmall Elo discrepancy. Both sources were verified in prior4AMconstruction test. This is a mechanistic explanation of outputdifferences,not a causal attribution of predictive loss or financial performance.

Prior meanabsolute margin difference0.334839points and meanhomePdifference-0.671340percentagepoints remain consistent. Probability transformation nonlinear,so do not sum logitcontributions asprobabilitypointcontributions. Totalsstillidentical. No counterfactual component swap,ablation,refit or new model evaluated.

## Validation and cohort limits

PASS synthetic standardized-linear contribution,zero-difference control,analyticlogit,56actual gap reconstructions,coefficientmutation rejection andrepeatability. Same28games Dec8=2,Dec10=12,Dec11=1,Dec12=8,Dec13=5 from59pairedcaptures with31repeatsremoved byearliest-recorded chronologywithoutprices/outcomes. No new exclusions. Source histories/cutoff/timestamps preserve recordedpregame evidence,independentclockauthenticity and exactfit/selection provenance remainunresolved.33basebridgecorroborationsstillopen.CertifiedOOSgames0. No modelfits/operational suite. Rawfeature/forecastrows remainprivate.

Frozen NBA_R3_20261029,NBA_R4_V27_20261030,NBA_V3_FULL_MARKET_20261122 unchanged. Priorretrospective R3/R4marginMAE13.583007/13.631843,totalMAE14.621056/14.621056,Brier0.272226/0.272618,logloss0.755830/0.754517 notrerun. BothMLlosses trail50/50control. Five sparse dates anddate-sensitive comparisons preventconsistent superiorityclaims. No newaccuracy/calibrationfit/EV/returns/Kelly/prospective/actualcashmetric.

Deliverables scripts/research/nba_feature_difference_attribution.py,FEATURE_ATTRIBUTION_0500.json andthischeckpoint. N19-01parsedtablecheckcomplete,N19-02partial,N19-03manifestcomplete/certificationpending,N19-04prediction-gap attributioncomplete,N19-05closingpending. Next priority closewithverifiedrun/item reconciliation and carryforward exactfittingrecords,bridgeevidence anduntestedearly/fatiguestates. No userinputrequiredcurrently.FullPlanBMOD-01inprogress,FEAT-01partial,EXT-01–10,MOD-02–09,FEAT-02–11,SIZE-01–09pending.Reportingcontractcanonical.PR60draft.No promotion orPlanA/scoring/roles/tiers/sizingchange.
