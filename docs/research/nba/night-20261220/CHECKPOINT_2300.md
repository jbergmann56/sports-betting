# 23:00 checkpoint — night beginning December 20, 2026
NightID20261220. Resume verified opening27e3531648c4a277d3718c2ffdc17b85457e6c1a and unchanged PLAN.md. N20-01 bounded original-source audit, predeclared at ee79b14fe6424df69d9815eaf89fcb6cf5b41169 before numerical aggregation. N20-02 opening synthetic boundary remains complete; do not repeat it. Existing research-labelled draftPR60, branch research/nba-oos-metadata-20261208. Canonical detailed reporting requirement already persisted in docs/engineering-policy.md.

## Objective, hypothesis and decision criteria
Test whether remaining original build/export evidence supplies coefficient final-fit/selection provenance for chronological R3/R4 admission. Independently test whether two adjacent fold summaries agree with the original authority config in populations, metric references and arithmetic. Accept chronology only from actual fit/selection evidence tied to frozen parameters, not aggregate agreement or filenames. Inspect all four selected sources completely, include all five fold summaries without metric/outcome exclusions. This is a reported-summary/source-role audit, not a new model performance run.

## Exact sources and retrieval coverage
All are existing NBA source-catalog objects; private retrieved source texts stay outside Git.
| Source | Library ID | Inspected coverage |
| --- | --- | --- |
| NBA_CANONICAL_BUILD_ENGINE.py | libfile_9dfba7f11a208191a008e770f03e6e2f | all361lines; extends prior1–90inspection by271lines |
| NBA_MODEL_AUTHORITY_V2_V27_CONFIG.json | libfile_10e6ee2addf8819189c218de10d886d5 | all606lines |
| NBA_V27_FROZEN_COEFFICIENT_FOLD_METRICS.csv | libfile_dd2368d07ea08191ac46ce045fd3cd08 |31lines including30metricrows |
| NBA_V27_FOLD_COMPARISON_DIAGNOSTIC.csv | libfile_c94c54b599c08191a9415893e4c781b3 |6lines including5foldrows |

Total1004retrievedlines across4objects, not1004dataobservations. Engine retrieved with Library warning that full-text fetch was unavailable and backing file parsed directly. SHA256 values below identify normalized retrieved UTF8text with one trailing newline, not independently authenticated original bytes:
engine1050d6a52d2b8f35b36b2a3bf781ab4c333f8c0df87096ad16017805c942d5f4;
config726c4725a23452812b5548e250398d5305891b731440ee6c6baaab2d68d6e2f0;
foldmetrics156fe74eb7ed854d8e516b50b2ae0e47fc7db65deeefd74fb3915a16927b357e;
diagnostic9334f5bdc946c0dd44ba4993c807f297c9dd2658d749b8b8499563914e4b02b9.

Target frozen coefficients SHA256df214c5ce427f4d39a86afd2fa301f3498e5eef77617a55e9b9e7b37f8d04771. Frozen NBA_R3_20261029,NBA_R4_V27_20261030,NBA_V3_FULL_MARKET_20261122 unchanged. No source fitting code, original CLI, scorer, database or account code executed. No new quotes or score times; this iteration cannot validate event-level chronology.

## Methods and new audit results
AST inspection and literal extraction classify the engine as a data/feature builder:8functions,56outputfields,zero fit/fit_transform/partial_fit attribute calls. Full manual inspection finds result canonicalization, prior-game features, NULL market fields and CSV/QA exports, not coefficient fitting/export records. Declared seasons2021/22–2024/25 contain5620rawrows,5283canonicalgames,337duplicates removed,3962training and1321validation games. These are code declarations, not a freshly executed data build. They must not be substituted for the later8909gameV27master or its7588developmentgames. Engine source labels and checks alone do not prove a fit used those splits.

The five fold summaries cover2019/20–2023/24,with1143,1171,1323,1320,1319games=6276. Thirty rows are6metrics*5folds, not30independentcohorts. Original reference values match config exactly; difference arithmetic residual0; rounded diagnostic maximum residual9.431863846609545e-7,under2e-6tolerance. Game-weighted Brier/logloss/MAE and pooled RMSE=sqrt(weightedfoldRMSEsquared) reproduce original config aggregate summaries within1.7763568394002505e-15. Historical per-game membership, fold coefficient bytes and forecast timestamps were not recovered.

| Historical reported summary | Walk-forward reference | Frozen final-coefficient reconstruction | Reconstruction-reference |
| --- | ---: | ---: | ---: |
| ML Brier |0.221732|0.227645|+0.005914|
| ML log loss |0.634036|0.648275|+0.014239|
| Margin MAE |10.811573|11.111294|+0.299721|
| Margin RMSE |13.762191|14.154770|+0.392579|
| Total MAE |15.040725|14.974218|-0.066507|
| Total RMSE |19.080522|18.978394|-0.102128|

These aggregates are newly checked from previously recorded tables, not newly scored outcomes. Their explicit methodology says final coefficients differ from fold models and this is not a direct parity test. Higher ML/margin losses and lower total losses do not establish leakage, implementation error, model superiority, R3vsR4performance or cash performance. No standard errors/confidence interval can be recovered from these summaries alone. Historical reference labelOOS is a source claim, not a new certified admission.

## Earlier December cohort, unchanged
Private December14 modeldata SHA25615c4ef5a8140896148eeddf22aa146b50d8799dbe834639fed63e806e2c7568d and original pins in ../night-20261219/CANDIDATE_ADMISSION_0000.json. Earliest timezone-aware input_cutoff_utc/run_id among pairedDate/Away/Home without outcomes or prices:59captures,31repeatcapturesremoved,28games across6runs. DatecountsDec8=2,Dec10=12,Dec11=1,Dec12=8,Dec13=5. All28officialESPNfinaljoins,zerooutcomeexclusions; prior-day histories.26direct pregame quote/forecast checks plus2December8 external receipt references. Recorded finished-time field uses a fixed start clock and is not independent completion evidence.

| Earlier retained retrospective metric | R3 | R4 |
| --- | ---: | ---: |
| Margin MAE |13.583007|13.631843|
| Margin RMSE |16.898746|16.891659|
| Total MAE |14.621056|14.621056|
| ML Brier |0.272226|0.272618|
| ML log loss |0.755830|0.754517|

These earlier values were not rerun tonight. Both ML losses exceed fixed50/50 Brier.25/logloss.693147. Small correlated28game/fivedate sample and prior ML date-sensitivity limit conclusions. Certified untouchedOOSgames0,newrealgames0,newadmissions0. No new calibration fit, prospective forecasts, EV/ROI, Kelly validation or actualcashP&L. Opening432synthetic checks also remain earlier evidence, not extra observations.

## Verification and reproducibility
scripts/research/nba_source_fold_summary_audit.py at3796d6b42df6e0f02f55ca0f453ba58cb9b3d6b2;
SOURCE_FOLD_AUDIT_2300.json atd6198397a73c8c4cbdf96a09f8e6645ce62bcb63.
ScriptSHA2565e4257c6bcfcfdfc4310ace40f91de5dda3c9c47ca956a5aec973185aefccc85;
aggregateSHA256795441f2d966510988a4842040e1d28e3f99cfee5aee08597146cab4d226c5f3.
Standard-library Python3.12 research functions, no entry point/CLI, input source execution or filesystem access. Recover all four named sources, normalize retrieved text to one trailing newline, verify recorded hashes, import script, call validate(texts) with keys engine,config,fold_metrics,fold_diagnostic; serialize indent2/sort_keys with newline. validate() includes deterministic repeat and6negative cases: wrong count,wrong metric,duplicatekey,nonfinite metric,missing source,wrong aggregate. All reject as expected. No operational parity suite or original raw-data build ran.
Opening head CI both passed: https://github.com/jbergmann56/sports-betting/actions/runs/50726304209 and https://github.com/jbergmann56/sports-betting/actions/runs/50726304071 . New checkpoint CI to be checked separately. Public changes restricted to research docs/scripts; no private source tables, DBs, account or game rows published.

## Decision, blockers and remaining nightly plan
Decision research-only. N20-01 full-engine and adjacent-summary inspection complete for selected objects; exact original final-fit/selection timestamps remain unrecovered. Close this inspected source lead rather than re-read it next hour. Source searches for combinedNBAfit/export/selectiontitles returned0; simplerNBA_V27title search returned30paginated metadata matches, which is not an exhaustive absence claim. Catalog identifies other archives still available.

N20-01 chronology gate remains blocked on original fit/selection records tied to coefficient hash,33of47Nov6–11bridgecorroborations and recorded-clock/input-availability limitations. These are evidence limits, not proof of leakage. No user file-location action required.
N20-02 bounded synthetic boundary complete; real early-season performance pending.
N20-03 next priority: inspect recovered November22–23original paired archive history coverage and source pins for deterministically selected eligible real cohort; report coverage/exclusions before scoring. No fabricated untouchedOOSlabel.
N20-04 follow-up pending;N20-05 closing reconciliation pending06:00December21. Same plan across midnight. Opening and23:00records verified, later slots not yet due.
Full39task PlanB remainsMOD-01inprogress,FEAT-01partial;EXT-01–10,MOD-02–09,FEAT-02–11,SIZE-01–09pending. No challenger promotion, PlanAoperational scoring, frozenrelease, role, tier, sizing or authorization change.
