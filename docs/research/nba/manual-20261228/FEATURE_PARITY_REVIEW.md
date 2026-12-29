# N28-04 — Frozen feature parity and pre-lock team counts

Manual continuation December29,2026 after **02:18:57 Central**,night **20261228**. Same nightly plan,latest verified scheduled slot1AM,2AM unverified. Resume [history adapter](HISTORY_AVAILABILITY_REVIEW.md) at5c7666a7341139f7cb8282cf1217b705ecc56520. Read live Page/no Agent Instructions and latest GitHub successor before work. [Protocol](FEATURE_PARITY_PROTOCOL.md) at058bdcb65bf37e97ee2c7529f30f939931d4a7ec saved before implementation.

## Objective, hypothesis and baseline

Generate feature_parity only if saved features and structural forecasts agree with independent prior-history reconstruction and frozen parameter arithmetic. Hypothesis: even mutually consistent saved predictions and normalized fields fail when they disagree with independent reconstruction;missing/foreign reference pins and unproved stage counts cannot substitute.

R4 **NBA_PREVIOUS_PRODUCTION_R4_20261030** remains baseline,R3 **NBA_AUTHORITATIVE_R3_20261029** challenger,V3 **NBA_V3_FULL_MARKET_20261122** separate/frozen. No original fitting,refit,promotion,registry,runtime,capture,tier,sizing or PlanA change.

## Exact references, data population and chronology

Verify four existing frozen references byte-for-byte:
|Reference|Bytes|SHA256|
|---|---:|---|
|R3 scoring core|9,778|d416e0652cab1f25d3ff2b5cee2a4b52268f72b814d80d66a49eeb47343f376e|
|R4 scoring core|9,302|774d6be233793179e86b8c818108ef0d2bdeb155d96eea0a2b0acde1d1c08864|
|Shared V27 coefficients|20,581|df214c5ce427f4d39a86afd2fa301f3498e5eef77617a55e9b9e7b37f8d04771|
|R3 corrected historical master|5,758,566|2b9ce96b7f63140468e2e03acecf58dff8080ce553676e4ba0f4e007858e692a|

These match existing legacy_models/nba_r3 andnba_r4 source references;their dated-content evidence is in [selection review](SELECTION_REVIEW.md). Original fitting execution remains separate. The correction master contains8,909reference entries and is parsed only as the frozen overlay dependency. Those entries are **not** new target evaluations or a replay of the historical cohort. No new raw data are published.

Pin the three already reviewed research math sources at their exact SHA values:
margin5ca1ddb3a9ed29f5a9d03a776eeccde2862c38245c65f91c232c42cbe3c28d56;
rolling539a664ab0b5fa16a0247206e9feda129ccc6f38e3f1a4bda71cfdeb4da303ce;
parameter5152760dc134be8d4b1c2e20c515270ae6d018fcede87fa9bf07f05fe6a1adf2.

All forecast verification here uses **one fictional December29 candidate** and **21synthetic current-season history rows datedDecember1–28**. Candidate home has11prior games,away10;homeB2B true,away false. A controlled overlay variant adds one altered original correction-key history input and uses the same fictional target. No reviewed real target cohort is rescored/regraded. No actual target outcomes,quotes,accounts or database reads/writes.

No new source inventory in this iteration. Last after02:02:32Central refresh still16backup folders/latestDec28T160646Z,23NBA date folders/latestDec28,zero newer capture folders/no cursors. Prior57LIVE manifests/zeroDec29–Jan25 target records are carried evidence. Scheduled2AM remains unverified.

## Method and cutoffs

Verify exact four reference hashes and three reconstruction-code file hashes on each production call. The producer executes no frozen full-script side effects. Parse pinned complete history schema;require canonical key/date/team consistency,valid season/scores,unique keys/physical identities,strictly prior slate dates and history_last age1–7.

Apply only the frozen exact-key correction overlay for R3;R4 uses original supplied history. Rebuild margin/Elo/fatigue and rolling totals features from the separately pinned research functions. Require consistent overlap/count and all28features. **Both teams need>=10current-season games**;early/no-current-season fallback is explicitly unsupported.

Re-run normalization from the four pinned feature/forecast CSVs and require exact normalized prediction,segment and provenance consistency. Release fields,blank target Results,source hashes,scoring start/freeze/registration chronology and market anchors remain the existing fixed rules. Structural fields only;never Model_P,EV,tier,no-vig or sizing.

Compare all **56paired feature values** at1e-10. Compute six structural values from independent features/shared frozen coefficients and compare all **24saved structural fields**(feature row plus three market rows per model),using1e-9for margin/total and1e-12for probability. Require zero imputation in this bounded complete-feature case.

Added a noncircular content-evidence helper:derive individual current-season counts from pinned history **before normalization and selection hashing**,hash its separate proof,and provide the normalizer-compatible record. If supplied stage counts exist,producer requires exact independently derived proof and counts. If not supplied,the preexisting UNAVAILABLE stage remains explicit. The helper refuses locked/outcome-contaminated contexts;it does not certify source availability.

## Independent oracle and test results

The synthetic expected board comes from a restricted AST of each exact hash-pinned original core. Only imports withoutSciPy,state/feature/predict definitions and the first two historical update loops execute. Quote,tier,market,betsheet,write and fullscript output code are excluded. This is an implementation oracle separate from the research reconstruction,not a model fit or reviewed game replay.

[Producer](../../../../scripts/research/nba_feature_parity_report.py) at **abfcd87e76480c2efa66874d0dc4937ad24501b5** and [tests](../../../../scripts/research/test_nba_feature_parity_report.py) at **d0f13d1737633973049796e45e538ed7da718fae** passed **78groups**,then an exact **15module GitHub-source repeat** with all four pinned reference inputs. An initial74-group development pass was extended by four count-proof/locking controls before publication;78is the final count.

|Synthetic verification|Result|
|---|---:|
|Feature comparisons|56/56|
|Maximum feature absolute difference|0|
|Distinct structural outputs|6|
|Saved structural-field comparisons|24/24|
|Maximum structural absolute difference|8.881784197001252e-16|
|Home/away current-season games|11/10|
|New real reports/admissions/evaluations|0|
|Target game results queried|0|
|Certified untouched pairs|0|

For transparency,the **fictional** board's rebuilt values are:
|Output|R3|R4|
|---|---:|---:|
|Home margin|3.701135853409453|7.463924549907842|
|Total|212.5638627385207|212.5638627385207|
|Home-win probability|0.5868395987348158|0.6822636050010682|

These are fixture outputs,not empirical accuracy or a model preference. No actual result exists for the fictional game.

Controls cover all28saved feature mutations,consistently wrong structural fields for both models,required R3 overlay,all reference/source/code pins,history cutoff/age/keys/season/scores/duplicate/same-team-day collisions,unsupported nine-game boundary,normalization/context/blankResults,prehash stage proof,swapped individual counts with the same average,lock/outcome contamination,determinism/immutability and required binder integration. One generated feature report binds with **five fictional** other report fixtures. Existing completed suites and reviewed cohorts were not rerun.

## Interpretation, decision and missing evidence

All **six categories now have individually tested producer paths**;this does not establish a jointly verified pipeline or six real reports. History remains ESPN-only,feature parity is bounded toten-plus current-season games,and actual mixed/base history provenance remains unresolved. Original source availability,archival/clock authenticity,fit/selection execution,nested fold forecasts and new prospective records remain separate open gates.

Close only this synthetic feature-parity/count-evidence substep. No new real MAE/RMSE,Brier/log loss,calibration,return/ROI,Kelly or cash P&L. Preserve **2,632historical pairs**,**154graded retrospective captures**(65prior+89Dec15–27unpooled),**fourpendingDec28 finals**,**zerocertifieduntouched** separately. No promotion or operational decision.

## Full plan and exact next task

N28-01 discovery/N28-03 eligibility controls complete,N28-02 original execution open,N28-04 six individual producer paths tested but full pipeline,base provenance and actual prospective admission/evaluation open,N28-05 due6AM. Manual continuation adds no scheduled slot;latest verified scheduled1AM,2AM unverified.

All **39tasks:0complete,1in progress,7partial,31pending**. MOD-01 in progress;MOD-02–05,MOD-07–08,FEAT-01 partial;MOD-06/MOD-09,EXT-01–10,FEAT-02–11,SIZE-01–09 pending.

**Next substep refinement within unchanged N28-04:**test an outcome-blind combined six-producer flow,deriving/pinning counts and normalized context before generating reports,binding and locking private decisions. Individual interface tests do not prove the full path. Use synthetic raw evidence only if target sources remain absent;never count fictional fixtures as model validation. Then resolve mixed/base original-source provenance where evidence permits. At next scheduled slot refresh newer target-source metadata;with actual eligible candidates complete original/source/index/receipt/registration/history/feature verification and private admission lock before querying admitted unique finals.

Save safe artifacts on [draft PR60](https://github.com/jbergmann56/sports-betting/pull/60),update active hourly handoff and read back same Page preserving both headings,last completed night,all39tasks and dated manual follow-ups. Preserve frozenR3/R4/V3 andPlanA.
