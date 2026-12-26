# 1 AM checkpoint for night beginning December 19, 2026

December20 01:00Central. Resumed1be4ce175cf5ac84353264abb547904cb698d558. N19-02originalfitting evidence remains unresolved,so advanced independent N19-04 under unchanged plan. Protocol ML_DIAGNOSTIC_PROTOCOL_0100.md committed4849aec7ea4667e78590ae106037e5eebc3fd10f before computation. Outcomes were already examined in prior night,so this is an explicit post-analysis descriptive diagnostic.

## Sources and method
Private December14modeldata SHA25615c4ef5a8140896148eeddf22aa146b50d8799dbe834639fed63e806e2c7568d. Maintenance removed scratch inputs; saved-file search had0matches,known original Drive backup restored privately and hashverified. Same37forecastpins,59pairedcaptures,earliest-recorded28gamecohort,31repeatsremoved without prices/outcomes. DatesDec8=2,Dec10=12,Dec11=1,Dec12=8,Dec13=5. Same28unique officialESPNfinal joins,zeroexclusions. No accounts or newlivequotes read.

Frozen NBA_R3_20261029,NBA_R4_V27_20261030 retained;V3 NBA_V3_FULL_MARKET_20261122 excluded from structuralMLcomparison. Perprior source checks prior-dayhistory and locallyrecordedpost-coreforecast times. Exactfit/selection provenance,33bridgecorroborations and independentclock authenticity unresolved;certifiedOOSgames0.

Predictedhomewinner whenp>0.5. AUC is pairwise positive-negative concordance withhalfcreditforties. Reliabilitybinsfixed [0,.2),[.2,.4),[.4,.6),[.6,.8),[.8,1]. No fitting,smoothing,thresholdoptimization,binselection or productionchange.

## New descriptive findings
Observedhomewins12/28=42.8571%.

| Diagnostic | R3 | R4 |
| --- | ---: | ---: |
| Mean home-win probability |48.7278%|49.3992%|
| Mean prediction minus observed home rate |+5.8707pp|+6.5420pp|
| Winner accuracy |17/28=60.7143%|17/28=60.7143%|
| Mean predicted winner confidence |62.5042%|62.1390%|
| ROC AUC |0.536458|0.531250|
| Minimum home probability |14.6704%|15.6304%|
| Maximum home probability |83.6506%|82.9660%|

AUCdifference0.005208equalsoneconcordance-equivalent over192home-win/home-loss pairs;these pairs share games and are not independent sample units. Weak ranking is visible even with17correct winnercalls. No population skill conclusion from28games.

| Home-probability bin | N (each model) | R3 mean P | R4 mean P | Observed home-win rate |
| --- | ---: | ---: | ---: | ---: |
|0–20%|1|14.6704%|15.6304%|100%|
|20–40%|7|32.2552%|33.3808%|28.5714%|
|40–60%|13|48.9662%|49.8194%|38.4615%|
|60–80%|5|64.4296%|64.3427%|60%|
|80–100%|2|82.6066%|82.2575%|50%|

Binmembers/countscoincide forbothmodels inthiscohort. Lowtailhomewin andonehigh-tailhomeloss are2unexpectedresults among3highconfidence forecasts. Tailn1/n2cannot support calibrated rates or global overconfidence diagnosis. Meanwinnerconfidence exceeds winnerhit rate by1.7899ppR3/1.4247ppR4,but alignment of two averages is not calibrationcertification.

Prior metrics unchanged exactly: R3/R4Brier0.272226/0.272618,logloss0.755830/0.754517,marginMAE13.583007/13.631843,totalMAE14.621056/14.621056. Fixed0.5Brier0.25/logloss0.693147 remain lower. No calibrationintercept/slopefit,confidenceinterval,EV/ROI/Kelly/prospective/actualcashmetric computed. Five sparse dates,post-analysisdiagnosticselection and provenance limits require caution. These results motivate broader eligible evaluation without authorizing refit or promotion.

## Validation and status
PASS allprioraccuracy metrics identical;28finals/zeroexclusions;bin counts sum28foreachmodel;repeatability;synthetic AUCperfect=1,reversed=0,tied=.5,singleclassunavailable;fixedbinboundary checks. Initial codeextension introduced an earlyreturn that omitteddiagnostics;resultchecks caughtit,corrected and reran alltests. No resulting empty report was usedasevidence. Nooperational suite or modelfit.

Script scripts/research/nba_retained_ml_diagnostic.py and safeaggregate ML_DIAGNOSTIC_0100.json published. It extends the earlier read-onlyselection logic,adding another research copy;future selection changes must keep these diagnostics synchronized. No rawgame rows public. N19-01parsedcomparisoncomplete,N19-02partial,N19-03evidencemanifestcomplete/certificationpending,N19-04newdescriptivediagnosticcomplete,N19-05closingpending. Next priority exactfitting/source evidence or targeted fixed-cohort input checks,not another rerunofsameaccuracy. FullPlanBMOD-01inprogress,FEAT-01partial,EXT-01–10,MOD-02–09,FEAT-02–11,SIZE-01–09pending. Reportingcontractalreadycanonical.PR60draft.No useractionrequired,frozenreleases andPlanA/scoring/roles/tiers/sizingunchanged.
