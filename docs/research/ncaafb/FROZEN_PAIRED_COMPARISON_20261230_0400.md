# 4 AM checkpoint — night beginning December 29, 2026

Scheduled04:00America/ChicagoDecember30. Work began in this checkpoint at approximately03:55. Resume verified HEAD30cf1ee105ac911f37cf1b9d547888acc6953c01. Required evaluator,latestPLAN_B final pending item,probability contract,reporting instructions and Page read first. Same opening plan and approved retrospective-validation refinement. Preanalysis recorded in evidence/preanalysis_20261230_0400.md before evaluation.

## Objective and numbered current plan

1. N29-1 original training/membership/producer recovery remains open;reuse verified originals and preserve exclusions.
2. N29-2b executes the comparison method fixed at3AM. Hypothesis: archived selected-side probabilities may have lower decisive-outcome error than matching original no-vig spread prices. Compare exactly the frozen1075records/963originalkeys. No threshold choice,cohort change or probability update. Deliver paired Brier/logloss,weighting sensitivity,season counts,descriptive intervals and tests.
3. N29-3 follows new receipt-bound December evidence and validates only newly supported records against frozen forecasts/manual quotes.
4. N29-4 hourly records,GitHub verification,Page readback and06:00close continue. Count work/tests once.

Decision criteria: descriptive negative model-minus-market error favors the archived model on this cohort;an interval spanningzero does not establish superiority or equivalence. Unknown original fit/timing prevents untouched-heldout or prospective certification even if a descriptive interval excludeszero. No promotion or operational authority change follows.

## Exact frozen sources,dates,population and exclusions

Verified **single_state_frozen_20261230_0300.csv** SHA256 **a93b703e77149c9575bf87c147d43102f8a100adcdf033f456639f50e03664e8** before reading rows. Hash remains unchanged after analysis. Exact cohort was committed at30cf1ee before these metrics.

Original August30Gambling FINAL_LATE_PROSPECTIVE_AUDIT.csv,SHA0485f509778105cc37b0652505a98bac91ea77abf8d2eb35cef8b8c0bdbf9f12 and NCAAFB_DB_CLEAN.csv,SHA271b7290340747a5501a18728620de9485873a2922579852f944ecdef7272d23 supply archived probabilities and original paired spread prices. Original model version,fit/calibrator receipts and feature/quote capture cutoffs remain unverified. Test-year labels are2021/2022/2024,including preserved original postseason week labels;they are not untouched-test certification.

Population flow stays1123distinctcomplete late forecasts→exclude30raw-inputambiguous→1093single-statecandidates→exclude15pushrecords(14keys),2ambiguous/missingprice records,and1Memphisdateconflict→1075decisive records. No exclusion changed after cohort freeze. There are963originalseason/week/teamkeys,112with2records,max2perkey. These keys are not certified distinct physical events.

Reused outcome tiers in the frozenCSV:846stored-original-score records,50latermaster,55fixtureoverlay,9October audit,1priorprimaryoriginal-line,114pinned saved-event-pool. Not all are newly primary verified. The complete3AMsourcehash/exclusion ledger remains authoritative;no outcome or source verification was repeated this run.

The comparator normalizes implied probabilities from matching original selected/opponent spread prices. It is an original-source two-way decisive market reference,not a new quote,closing-price certification or three-category push model. Both archived scalar and comparator are evaluated on decisive outcomes only.

## Method and new aggregate result

For every frozen row compute Brier=(p−y)^2 and natural-logloss=−[y ln(p)+(1−y)ln(1−p)]. No clipping,refitting,calibration or regenerated prediction. Validate finite0<p<1,0<marketp<1,binaryy,unique originalforecastindex and consistentyear/key. Average per-record losses within each original key before averaging keys for the primary result;do not average probabilities before taking loss. Equal-record weighting is sensitivity only.

Resample963originalkeyclusters with replacement5000times,seed20261230. Preserve the paired model/market errors and all records within each sampled key. Equal-key bootstrap averages sampled key means;record-weighted bootstrap retains sampled cluster sizes in its denominator. Percentile95%intervals are descriptive under key-exchangeability assumptions.

| Weighting / metric | Archived model | Matching market | Model−market | Descriptive paired95%interval |
|---|---:|---:|---:|---|
|Equal original key,Brier|.251745641|.250157847|+.001587793|[−.001099126,+.004193381]|
|Equal original key,logloss|.696676412|.693462922|+.003213489|[−.002203950,+.008459894]|
|Equal record,Brier|.251155076|.250134418|+.001020658|[−.001648562,+.003653085]|
|Equal record,logloss|.695487567|.693416068|+.002071499|[−.003282120,+.007367269]|

The market has slightly lower aggregate error under both weights. All four descriptive intervals includezero. The analysis does not establish predictive superiority for either side or equivalence.

## Season results and weighting sensitivity

| Year | Records / originalkeys | Equal-key modelBrier | MarketBrier | Brierdifference | Loglossdifference |
|---|---|---:|---:|---:|---:|
|2021|327/327|.257726499|.249760412|+.007966088|+.016031010|
|2022|362/278|.250503184|.250188347|+.000314836|+.000648289|
|2024|386/358|.247247490|.250497184|−.003249694|−.006502163|

These are descriptive season means,not separately significant findings. 2021favorsmarket;2024favorsmodel. 2022is nearzero and flips under recordweighting:recordBrierdifference−.000692037 versus keydifference+.000314836. Repeated-key weighting therefore matters to the interpretation. No favorable season is selected as a new release or training rule. No season-specific intervals were calculated in this run.

## Uncertainty,baseline changes and decision

New versus3AM:the exact frozen cohort now has paired performance estimates;at3AMmetrics were intentionally unavailable. Input,outcome,price,roster and exclusion counts are unchanged. Independent flattened-record Brier calculation matches the implementation within1e-12. Sourcehash unchanged.

Unknown original training/calibration overlap,retrospective rule/source selection,source-evidence heterogeneity,physical-event identity uncertainty and season/week dependence remain material. Original-key bootstrap need not capture temporal dependence. Three years are too few for reliable season-level uncertainty inference. Integer-line push behavior is outside this decisive comparison. Results do not generalize to30excluded ambiguous forecasts or prices unsupported by the source.

Prior broader label-sensitivity cohort remains1895forecasts/1736keys,with repaired-minus-original-label equal-key Brierdelta−.000311809,descriptive95%[−.001203780,+.000580038]. That is a different population/question and was not rerun;its small label effect cannot be compared directly with today’s model-minus-market difference. Overall historical some-evidence score coverage remains1938/1939acrossunequaltiers.

Decision: no promotion,parameter/tier/eligibility/sizing change or operational betsheet change. Retain frozen models and use a dependence-sensitivity check to assess the descriptive interval’s limits. Retrospective probability-error diagnostics and synthetic code checks remain separate from certified heldout/prospective evidence and actualcash. New certified heldout/prospectiveperformance,actualcashP&L andmodeldataimportreceipts unavailable. No wager or private account disclosure occurred.

## Historical source and new December checks

Prioritized Gambling exacttitles **NCAAFB Model** and **NCAAFB Data Clean**,August30original artifact names,producer/calibration/train-row receipts and feature/quote chronology. Reused prior verified source statements. New retrieval returned August30 **02:39:41UTC** clean-source declaration and later **15:53:48UTC** HFA-rebuilt-master statement;they do not identify this original probability generator’s fit/index/calibration execution. Separate moneyline tests and later reconstructed reports were not substituted. Exact originating chat titles,original runtime/fit/calibrator and independent capture timestamps remain unrecovered.

FreshboundedDecemberdailyroot search returned27entries,no continuationtoken,latestdatedchildDec27;no newer pointer in that listing,no globalabsenceclaim. Earlier child-byte source failures remain unresolved. NewDecemberadmissions/probabilities0.

December roster34games/204contracts,Dec21 2026–Jan3 2027 remains10admitted/23pending/1quarantined. Frozen P6 NCAAFB_JOINT_ANALOG_P6_20261219_V1,P7 NCAAFB_P7_JOINT_TILT_20261219_V1,Active NCAAFB_POSTSEASON_W8_ACTIVE_V1_20261220. Declared featuresDec15 22:18:26UTC,manualquotesDec20 03:41:49UTC,P7score/seal04:48:28.347240/04:48:29.002828UTC;Activequote13:45:26UTC,freeze17:56:59.454892UTC. Independentclocksunverified;scheduledstartsnotobservationtimes.
|Prior n10decisiveBrier|P6|P7|Same-quote market|
|---|---:|---:|---:|
|ML|.240552|.241449|.180895|
|Spread|.338015|.342881|.246815|
|Totals|.225356|.231722|.248936|
P7-minus-marketspread+.096066,nominal95%[+.006843,+.195727];allP7-minus-P6intervalsspan0. No change.

## Tests,artifacts and reproducibility

Five new focused methods pass,zero skips:known binary losses;different key/record weighting;average losses rather than probabilities;identical forecasts yieldingzero paired intervals;tamperedcohort/nonbinaryoutcome rejection. Real-data evaluation completed with5000paired resamples and independent record-Brier crosscheck. Tonight34distinctmethods=5opening+4at23:00+5midnight+5at01:00+5at02:00+5at03:00+5at04:00. Prior-night37andinteractive6excluded.

Run python scripts/research/ncaafb_frozen_paired_comparison.py docs/research/ncaafb/evidence/single_state_frozen_20261230_0300.csv docs/research/ncaafb/evidence/frozen_paired_comparison_20261230_0400.json
Then python -m unittest discover -s tests -p test_ncaafb_frozen_paired_comparison.py -v.
GitHubexactreadback/HEAD/workflows/status andPageupdate/readback checked separately before finalreply.PR26closed/unmerged,historicalonly.Existing finals/ledger/paired studies were not repeated. All code is research-only.

## Full plan and exact next task

|Area|Status|Remaining|
|---|---|---|
|B1 Segmentation|Partial|Seasonstage,neutral/FBS/FCS and crosswalks|
|B2 Spread|Partial|Frozen-cohort comparison complete;dependence sensitivity,originalfit/calibrator andtiers|
|B3 Moneyline|Partial|Membership,price ranges/consistency/tiers|
|B4 Totals|Partial|Side/line ranges andcalibration|
|B5 Validation|Partial|Original execution/indexreceipts,independent chronology|
|B6 Portfolio/sizing|Pending|Adequate validated evidence andauthorized boundaries|
|B7 Promotion/release|Pending|Validation andexplicit approval|
|B8 Probability/eligibility|Partial|Supported coverage;unknown estimates explicit|

N29-2bcomplete,N29-1originalfitblocked,N29-2chronologypartial,N29-3sourceblocked,N29-4checkpointcomplete. Same plan/scope.
**NEXT N29-2c:**on the same frozenhash,check dependence sensitivity using original season/week blocks,with seasons held separate and their original key weights fixed. Within each year,resample its original week groups with replacement,retain all keys/forecasts in each sampled block,calculate per-season equal-key means,and aggregate using fixedoriginalyearkeyshares. Use5000replicates,seed20261230. These are stored week labels,not independently certified calendarweeks. Compare descriptive intervals with the key-bootstrap result without tuning or selecting favorable subgroups. Original receipts andnewDecemberworkcontinue independently.
Carry415orderedP7tuples,manualwriter/quotedigest,threeP6runtimeidentities,Activefit,independentclocks,missingParquet/repairreceipt,Dec27bytes,Nov2variants,Week11bundle,Texas–Wake/BYUcrosswalks,Memphisdateexclusion andArizonaState–Washingtonquarantine.P6supportrecovered.No userinputneeded.

LastcompletednightDec28–29 remains262recordsadvanced,37distincttests,all9slotsaccountedfor,zeroDecemberadmissions.[Verified close](https://github.com/jbergmann56/sports-betting/blob/9c23909c9c27944532c5fa4d7f1d61ff6f5e2d39/docs/research/ncaafb/OVERNIGHT_CLOSE_20261229.md).
[Current plan and progress Page](https://chatgpt.com/space/page_edd6c0c5d9548191bce476323f6a1ade) refreshed/readback before finalreply.
