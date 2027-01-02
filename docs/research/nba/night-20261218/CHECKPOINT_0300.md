# 3 AM checkpoint for night of December 18, 2026

Slot December19 03:00Central. Baseline44a08efe1ba7e9aa58b2037b6835bb956be81a81. N18-03 admission decision and N18-04 retrospective diagnostic advance within opening plan. ACCURACY_PROTOCOL_0300.md committed be5b01310d5552847311f8bd8a3a160b50112577 BEFORE accessing evaluation outcomes. No cohort/metric selection after outcome inspection.

Objective/hypothesis: R3 has lower margin and structural moneyline loss than R4, following checkpoint1 direction. Identical paired predictions from frozen NBA_R3_20261029 and NBA_R4_V27_20261030. V3 NBA_V3_FULL_MARKET_20261122 preserved and excluded from this structural comparison. This retained retrospective sample has unresolved OOS provenance, no newly certified OOS games.

Sources private Dec14 modeldata SHA25615c4ef5a8140896148eeddf22aa146b50d8799dbe834639fed63e806e2c7568d; SHA-verified forecasts.csv and forecasts_r3.csv reconstructed from md_source_file_chunks with37unique forecast source pins across inspected NBA runs. Order timezone-aware input_cutoff_utc/run_id, intersect Date/Away/Home, earliest recorded pair pergame. 59paired captures reduce28games with31repetitions removed. Outcome official_game_results matched exact game keys, final status,nonempty official ID/observed time,nonnegative integer decisive scores. All28match uniquely,zero exclusions,all espn source. Dates Dec8=2,Dec10=12,Dec11=1,Dec12=8,Dec13=5. Outcome observations Dec9 13:53:09.419022UTC through Dec14 13:00:02.298788UTC.

Chronology: per prior evidence saved histories precede slates and source traces cover6selected runs/4producing versions. Quotes216/216board contracts previously matched,not rerun. Exact coefficient fit/selection dates and33of47base-bridge corroborations remain unresolved. Saved local post-core forecast timestamps are not independent clock authentication. These are retrospective provenance limits shared by all28games. No outcome-based exclusions or replacement captures.

Methods signed error=forecast minus outcome. Margin outcome=home-away,total=home+away,y=home win. Structural0<p<1 required,no clipping/refit. MAE,RMSE,bias,Brier and natural-log loss. Same observations for bothmodels.

| Metric | R3 | R4 | R3 minus R4 |
| --- | ---: | ---: | ---: |
| Margin MAE,points |13.583007|13.631843|-0.048836|
| Margin RMSE,points |16.898746|16.891659|0.007086|
| Margin bias,points |-0.733757|-0.485789|-0.247968|
| Total MAE,points |14.621056|14.621056|0|
| Total RMSE,points |18.643263|18.643263|0|
| Total bias,points |-0.452895|-0.452895|0|
| Structural ML Brier |0.272226|0.272618|-0.000392|
| Structural ML logloss |0.755830|0.754517|0.001312|

R3 lower absolute margin error15games,R4lower13,ties0. R3 slightly lowerMAE/Brier but R4slightly lowerRMSE/logloss. Totals exactly tied from identical predictions. Mixed evidence does not support a consistent challenger advantage. Prior checkpoint1 R3minusR4marginMAE -0.184647,Brier -0.003432,logloss -0.007515 were on different7597game historical cohort,not directly comparable magnitudes. New small-sample direction differs for logloss. No confidence interval/significance claim;28games across5dates are sparse and correlated. No calibration superiority implied by Brier. No market-baseline,EV,ROI,Kelly,prospective or reconciled actual cash results computed. Zero newly certified OOS games.

Validation: databaseSHA,sourcepin checks,permarket structural consistency,28cohort/59observation assertions,unique final coverage,repeatability,synthetic home/away orientation,analytic Brier/logloss and invalid0/1/NaN probability rejection PASS. Initial code checked literal FINAL while source uses Final, yielding0included. Corrected case normalization and reran all checks,final28included/zeroexclusions. That discarded empty output was never used as evidence. No operational suite/fits/accounts read. Source scripts/research/nba_retained_accuracy.py commitc388e4a01ec13da645b1d2b5a5641f845620c015;safe aggregate ACCURACY_0300.json commitcfb2c34944aabe55970b7c1a9945b2a1cdb27619. Callable run(private_database_path),read-only,noCLI/network/writes. Raw predictions/outcomes remain private.

Decision N18-03 admission disposition recorded pending provenance,not approved.N18-04 first retrospective accuracy diagnostic complete,OOS/calibration/profitability remain pending.N18-01–02partial,N18-05pending. Next highest work resolve exact coefficient training/selection boundaries and bridge receipts,or add uncertainty/baseline context to this fixed cohort without tuning. No user action needed. Full Plan B MOD-01in progress,FEAT-01partial,EXT-01–10,MOD-02–09,FEAT-02–11,SIZE-01–09pending. Reporting contract already canonical. PR60draft,no promotion or Plan A/scoring/roles/tiers/sizing changes.
