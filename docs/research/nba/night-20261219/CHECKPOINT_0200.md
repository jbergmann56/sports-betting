# 2 AM checkpoint for the night beginning December 19, 2026

December20 02:00Central. Resumed a30c31f2b7305c0715caa961da832101af0a35dc. Plan unchanged. Exact fitting/selection records remain unresolved under N19-02. This bounded independent N19-04 test checks the saved feature-to-prediction link, advancing the evidence behind FEAT-01 without claiming complete certification.

## Objective and inputs
Hypothesis is that every candidate's saved structural forecast is reproduced by its saved features, frozen preprocessing and coefficient export. Inputs are CANDIDATE_ADMISSION_0000.json, both saved model feature/forecast CSV pairs in the private December14 modeldata backup SHA256 15c4ef5a8140896148eeddf22aa146b50d8799dbe834639fed63e806e2c7568d, and frozen legacy_models/nba_r3/data/v27_coefficients.json at baseline. The opening check established retrieved R3/R4 coefficient text equality and full parsed-workbook parameter consistency. This run uses the shared export without altering either release.

Use the manifest's fixed28candidate identities from6runs. Select matching features and forecasts by SHA256 of the original Date/Away/Home key, require one feature row and consistent structural values across market rows. Verify24 distinct feature/forecast source pins against both modeldata and manifest. No new game selection, price thresholds, evaluation-outcome or account reads.

## Method and numerical results
For each frozen structural model, apply recorded median imputation only to explicitly missing values, then frozen standardization and coefficient dot product plus intercept. Apply stable logistic transform to home-win logit. Missing columns fail, rather than inventing a value. Tolerance1e-9points for margin/total,1e-12 for probability. Compare against original saved forecasts, not copied prediction fields inside feature snapshots.

| Forecast | R3 comparisons passed | R4 comparisons passed | R3 max absolute difference | R4 max absolute difference |
| --- | ---: | ---: | ---: | ---: |
| Home margin |28/28|28/28|1.77636e-15|3.55271e-15|
| Total |28/28|28/28|0|0|
| Structural home-win P |28/28|28/28|1.11022e-16|1.11022e-16|

All168comparisons pass across56model/game pairs. Zero feature uses required imputation. This supports arithmetic consistency of saved features, preprocessing and predictions, narrowing feature-export mismatch as an explanation for the observed December losses. It does not recompute feature construction from historical results, verify that features were available pregame, recover fitting logs or authenticate clocks.

Negative check changed the copied margin intercept by1point and detected56margin mismatches, leaving112/168unchanged checks passing. No original coefficient source was edited. Synthetic scaling,logistic,imputation and missing-column checks passed. Repeated actual-data summary identical. No model fits or operational test suite ran.

## Cohort, chronology and interpretation
Same28games Dec8=2,Dec10=12,Dec11=1,Dec12=8,Dec13=5,from59paired observations with31repetitions removed by earliest-recorded cutoff/runID without outcomes/prices. No exclusions added. Earlier final-result coverage28/28 remains prior evidence and was not queried again. Source traces cover all6producing runs. Prior-day histories and saved post-core forecast times are recorded evidence; independent time/feature availability remains unresolved. TwoDec8quote pins use earlier external receipt evidence,21manifest finish times retain fixed-clock inconsistency.

Frozen NBA_R3_20261029,NBA_R4_V27_20261030,NBA_V3_FULL_MARKET_20261122 preserved. Prior retrospective R3/R4marginMAE13.583007/13.631843,totalMAE14.621056/14.621056,MLBrier0.272226/0.272618,logloss0.755830/0.754517 are not new results thisrun. Prior AUC0.536458/0.531250 and17/28winnercalls remain descriptive. Fixed0.5lossesBrier0.25/logloss0.693147 outperform both. No new accuracy,calibrationfit,EV,returns,Kelly,prospective or actualcash metrics. Zero newly certified OOSgames. Five sparse dates and unresolved provenance limit performance inference.

## Deliverables and next action
scripts/research/nba_feature_forecast_link.py exposes audit(database,manifest,coefficients),read-only and outcome/account-free. FEATURE_LINK_0200.json is safe aggregate output. Raw feature rows/predictions stay private. N19-01complete atparsedtablelevel,N19-02partial,N19-03evidencemanifestcomplete/certificationpending,N19-04newfeature-linktestcomplete,N19-05pending. Next action independently verify feature construction on saved histories or continue targeted original fit/export discovery. No user input required currently.

FullPlanBMOD-01inprogress,FEAT-01partial,EXT-01–10,MOD-02–09,FEAT-02–11,SIZE-01–09pending. Reporting contract already canonical. PR60draft,no promotion or PlanA/scoring/role/tier/sizing changes.
