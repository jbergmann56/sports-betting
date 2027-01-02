# 4 AM checkpoint for night of December18,2026

Resume56959bb73343650b0b9006714bcf053b9b66b775. ProtocolROBUSTNESS_PROTOCOL_0400.md commitd80f9bdac54ed2955a008b92124cfca0454fa749 recorded before computation. N18-04 post-analysis descriptive sensitivity within opening scope,no plan change. Hypothesis small paired loss differences vary across dates and may have weak absolute skill against fixed neutral controls.

Sources same privateDec14backup SHA25615c4ef5a8140896148eeddf22aa146b50d8799dbe834639fed63e806e2c7568d,37verified forecast pins and official ESPN finals. Same28games,59paired captures,31repeat observations removed by earliest-recorded input_cutoff/run_id without outcomes/prices. DatesDec8=2,Dec10=12,Dec11=1,Dec12=8,Dec13=5. All28unique final joins,zeroexclusions. No new data or outcome-based tuning.

Frozen NBA_R3_20261029,NBA_R4_V27_20261030 preserved,V3 NBA_V3_FULL_MARKET_20261122 unchanged and outside structural comparison. Prior saved feature/quote cutoff checks unchanged,training/selection and basebridge provenance unresolved. OOS status uncertified. These retained retrospective forecasts were already examined at3AM,so this sensitivity has no independent validation status.

| Metric | R3 | R4 | Fixed neutral control |
| --- | ---: | ---: | ---: |
| Margin MAE,points |13.583007|13.631843|13.571429 (margin0)|
| Margin RMSE,points |16.898746|16.891659|17.287485 (margin0)|
| ML Brier |0.272226|0.272618|0.250000 (p0.5)|
| ML logloss |0.755830|0.754517|0.693147 (p0.5)|

Both models worse than50/50 on ML loss in this cohort. Both slightly worse on marginMAE than0margin,while both improve marginRMSE. Controls are mathematical references,not market odds or proposed production models. No total control defined. Brier and logloss alone do not isolate calibration from discrimination or sampling variation.

Leave-one-date-out pooled R3minusR4 differences (negative favorsR3),recomputed with game weights:
- MarginMAE range[-0.149262,-0.008264]points,R3favored5/5deletions.
- Brier range[-0.002595,+0.001213],R3favored3/5,R4favored2/5.
- Logloss range[-0.004876,+0.005454],R3favored2/5,R4favored3/5.
DeletingDec10 (12of28games) changes logloss from fullcohort+0.001312 favoringR4 to-0.004876 favoringR3. Not a reason to excludeDec10. Date deletion is sensitivity,not a confidence interval. Five sparse dates and unequal counts limit inference.

New decision implication: R3 small marginMAE edge survives each date deletion but moneyline comparison is unstable and absolute ML loss is poor versus neutral reference. No consistent superiority/calibration/profitability or promotion conclusion. Total errors remain tied from identicalforecasts. CertifiedOOSgames0. EV/ROI/Kelly/prospective results/actual cash unavailable/notcomputed. Priorcheckpoint1 retrospective metrics concern a different cohort.

Validation: repeated SHA-guarded actual-data execution,all3AMmetrics exactly unchanged,analytic neutral-control checks,game-weighted deletion reconstruction within1e-12 PASS. No fits/accounts/operational suite. scripts/research/nba_retained_sensitivity.py callable run(private_database_path),noCLI/network/writes. Safe aggregate SENSITIVITY_0400.json,no raw rows public. Extended diagnostic duplicates original read-only selection to keep prior script unchanged,a maintenance tradeoff limited to research paths.

Night N18-01partial,N18-02partial,N18-03admissiondisposition recorded/pending evidence,N18-04retrospective accuracy and sensitivity complete/OOSreturnscalibrationpending,N18-05pending. Next highest work resolve coefficient cutoff provenance/bridge evidence then closing reconciliation. FullPlanB MOD-01inprogress,FEAT-01partial,EXT-01–10,MOD-02–09,FEAT-02–11,SIZE-01–09pending. Reportingcontract persisted.PR60draft,no user action currently,no promotion or PlanA/scoring/roles/tiers/sizingchanges.
