# Opening result for night of December 19, 2026

10 PM Central checkpoint. Baseline5856cdd15984bab5bddd2c543a7d567b63b6d817. PLAN.md committed85acdb0e38170188239eaf4c3e45e055d04e2df2 before analysis. N19-01 completed for parsed parameter consistency. No opening gap or plan change.

Objective/hypothesis original authority workbook's structural parameter/preprocessing tables agree with both frozen exports. Sources original NBA_MODEL_AUTHORITY_V2_V27.xlsx Librarylibfile_c10d02ed259c81918e524890b052bab9,66411bytes,all162parsedlines/10tabs read. Compared legacy_models/nba_r3/data/v27_coefficients.json at baseline; fetched R4 counterpart and verified retrieved text equality. Freeze IDs NBA_R3_20261029,NBA_R4_V27_20261030 and NBA_V3_FULL_MARKET_20261122 remain unchanged. This iteration did not read private outcomes/accounts.

Method parse ML_PARAMETERS,SPREAD_PARAMETERS,TOTAL_PARAMETERS from Library-rendered text. Require exact feature names/order and counts11/11/18. Per feature compare Imputer_Median,Scaler_Mean,Scaler_Scale,Coefficient_Standardized,plus model intercept. Require finite values,positive scales,absolute tolerance1e-12. No refit or recalibration.

| Model | Feature rows | Numeric comparisons | Maximum absolute difference |
| --- | ---: | ---: | ---: |
| Structural ML |11|45|0|
| Home margin |11|45|0|
| Total |18|73|0|
| Total |40|163|0|

All163values equal at parsed float precision. This extends prior3intercept check to full original parameter and preprocessing tables. It does not verify binary workbook cells/formulas,all workbook parameters outside these tables,regularization settings,original fitting executable,training-date provenance or point-in-time feature availability. Library parsed text retained privately;its UTF8SHA2564900003f617eb21c5ee0b2441bce269bae6251a118abbc0c49cf125e2f956c4c is a fingerprint of this rendered text,not the originalxlsx file. Catalog/source timestamps do not independently authenticate fit dates.

Validation repeated audit identical,40feature/163value assertions passed. Three negative tests independently changed a coefficient,removed a feature,reordered features,all correctly rejected. Initial intercept regex captured a trailing sentence period and stopped; corrected numeric-token parsing and reran complete positive/negative tests. No mismatch or skipped model remains. No operational suite. Source scripts/research/nba_workbook_parameter_audit.py exposes audit(parsed_text,coefficients),pure/read-only/noCLI/network/fitting/writes. Aggregate PARAMETER_AUDIT_2200.json. No raw workbook or pergame rows published. Text extraction can limit numeric precision even when values match; do not label this independent binary verification.

Comparison baseline stays prior28game retrospective diagnostic,not rerun. Same datesDec8=2,Dec10=12,Dec11=1,Dec12=8,Dec13=5. Earliest recorded paired captures59 reduce28games with31repeats removed without prices/outcomes,all28final joins/noexclusions. R3/R4marginMAE13.583007/13.631843,totalMAE14.621056/14.621056,Brier0.272226/0.272618,logloss0.755830/0.754517. Moneyline loss exceeds fixed0.5controlBrier0.25/logloss0.693147,rankings date-sensitive. These are earlier results,not new opening metrics. No confidence interval,calibration fit,EV/returns/Kelly/prospectiveperformance/actualcash computed. CertifiedOOSgames0.

Decision parameter export linkage subtask resolved at parsed table level. Next N19-02 inspect fitting/selection records tied to this export and remaining33/47bridge verification,then N19-03 standaloneadmissionmanifest. N19-04 independentdiagnostics permitted with descriptive limits,N19-05 closingpending. No new userinput needed. Exactfit/selection history and independent source/clock/feature provenance remain open,so no OOSadmission or promotion. FullPlanBMOD-01inprogress,FEAT-01partial,EXT-01–10,MOD-02–09,FEAT-02–11,SIZE-01–09pending. Reportingcontractalreadycanonical. PR60draft,no PlanA/scoring/role/tier/sizingchanges.
