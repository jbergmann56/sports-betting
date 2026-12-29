# Tonight’s analysis plan — closing reconciliation, night20261228

**Scheduled December 29, 2026, 6 AM America/Chicago. Night opened December 28 at 10 PM.** Same [opening plan](PLAN.md), with the [6 AM bounded plan](PLAN_0600.md) recorded before analysis. Closing slot executes N28-04 source refresh and N28-05 reconciliation. Seven prior runtime completions plus this saved research close verify **8 of 9 checkpoints**; current 6 AM runtime was in progress when inspected, not falsely reported as delivered. **2 AM remains unverified.**

## Objective, hypothesis and decision rule

Compare frozen R3 NBA_AUTHORITATIVE_R3_20261029 with baseline R4 NBA_PREVIOUS_PRODUCTION_R4_20261030 on the same physical NBA games. Hypothesis: R3 reduces margin MAE without adverse probability-loss tradeoffs. Preserve V3 NBA_V3_FULL_MARKET_20261122 separately. No refit, promotion, operational scoring, registry, runtime, capture, tier, sizing or Plan A change.

The fixed [prospective protocol](../manual-20261228/PROSPECTIVE_PROTOCOL.md) targets Central slate dates **December 29–January 25**. Primary endpoint is paired R3−R4 margin MAE; secondary Brier, natural-log loss, total MAE/RMSE and fixed-band calibration. At window end use Monday-week paired block bootstrap, 3,000 draws/seed2911 and game-date sensitivity. A primary interval below zero supports reduced error within that window; spanning zero is inconclusive; above zero favors R4. Report secondary tradeoffs. No automatic promotion and no performance-driven window extension.

Select earliest genuine paired forecasts by input cutoff/run ID before outcomes. Require original source/index/provider/receipt/registration/history/features and release pins, prior-date history no older than seven days, pregame timing, normalized fixed stage/fatigue metadata, bound proofs and immutable private admission lock before finals. Exclude incompatible/missing/late/conflicting/nonphysical records; preserve reasons, never substitute later favorable captures. Source PASS alone cannot establish original training disjointness or untouched status. No new external trusted-time rule.

## Six AM iteration: actual source check, no invented model result

At **06:03:47 Central** complete scoped metadata listings returned:

| Source boundary | 5 AM baseline | 6 AM result |
|---|---:|---:|
| Backup folders |16|16|
| Latest backup |Dec28T160646Z|unchanged|
| NBA run-date folders |23 through Dec28|unchanged|
| Capture folders / date-named |120 /117|120 /117|
| Latest date-named capture |20261228T130344Z_d2f4a2|unchanged|
| Newer date-named captures / cursors |0 /0|0 /0|

Roots: Gambling/db_backups; Gambling/run_archive/daily/NBA/runs; Gambling/run_archive/captures. Separate latest model-file metadata confirmed **70,823,064 bytes**, modified **Dec28 16:07:09.451 UTC**, SHA256 **e116ca07db0cf654c9f01aae53395a608403fdf9d76e374d831eca061badc66f**. No database, account bodies, old cohort, capture payload or target final was read in this slot. Prior snapshot content count **57 LIVE manifests / zero target-window records** is carried, not rescanned. No new source candidate identified in these locations; this is not a global absence or operational-failure claim.

**This scheduled slot adds zero game evaluations, admissions, finals or model/control-suite reruns.** It adds a verified source horizon and whole-night reconciliation. Exact evidence: [results](RESULTS_0600.json), [checkpoint](CHECKPOINT_0600.md). No duplicate credit for prior source or manual work.

## Whole-night sample reconciliation

| Evidence class | Opening | Closing | New unique game credit |
|---|---:|---:|---:|
| Earlier retrospective capture cohorts, separately retained |65|65|0|
| Dec15–27 pinned-snapshot retrospective capture cohort |not yet evaluated in this night|89|89|
| Dec28 results-tool supplemental retrospective cohort |4 finals subsequently identified as pending|4 evaluated|4|
| Total unique retrospective capture games, three cohorts unpooled |65|158|93|
| Historical reconstructed R3/R4 comparison |separate historical work|2,632 pairs|not added to capture count|
| Certified untouched / prospective pairs |0|0|0|

Original pinned Dec28 snapshot contains 89 grades and lacks four Dec28 finals. That image was not rewritten. The four now have **NBA_RESULTS_TOOL_FEED_SUPPLEMENT** grades, separate from snapshot official_game_results. Future primary-source confirmation reconciles their scores/provenance without counting them again.

### Historical comparison — descriptive, not certified OOS

The [same-day R3/R4 replay](../manual-20261228/SAME_DAY_R3_R4.md) and [current decision](../manual-20261229/MOD01_DECISION.md) compare 1,319 games in 2024/25 and 1,313 in 2025/26, after excluding two stale opening games per season. Same frozen coefficients, prior-date seven-day history, paired outcomes; no current close rerun. Lower is better.

| Cohort | Endpoint | R3 | R4 | R3−R4 | Descriptive 95% week interval |
|---|---|---:|---:|---:|---|
|2024/25 N1,319|Margin MAE|11.066108|11.315867|−0.249760|[−0.366493,−0.135593]|
|2024/25|Brier|0.210093|0.213814|−0.003721|[−0.006355,−0.001154]|
|2024/25|Log loss|0.606544|0.615383|−0.008839|[−0.014709,−0.002978]|
|2024/25|Total MAE|15.082004|15.080871|+0.001134|[0,0.003768]|
|2025/26 N1,313|Margin MAE|11.409894|11.562710|−0.152816|[−0.257844,−0.052304]|
|2025/26|Brier|0.205598|0.206703|−0.001105|[−0.003701,+0.001510]|
|2025/26|Log loss|0.598521|0.601587|−0.003066|[−0.008785,+0.002585]|
|2025/26|Total MAE|15.407267|15.402215|+0.005052|[0,0.016665]|

Week bootstrap 3,000 draws/seed2911; prior selection not accounted for. Historical fatigue-sign attribution explains 84.5% /76.2% of observed margin improvement; 82 score-source differences resolved. These already reviewed analyses were not repeated.

Same-day V27 sensitivity: 1,107 of 1,321 reserved rows changed under prior-date league-total replacement; mean absolute forecast shift 0.002049 points, max0.129411; MAE +0.000188/RMSE +0.000298. Conditional feature sensitivity does not prove training contamination or resolve historical pregame availability. Recovered original execution/fold/selection evidence is still missing.

### Actual retrospective capture comparisons — unpooled

The 89-game cohort spans **Dec15–27, 12 slate dates** in the verified Dec28 snapshot. Selected-source audit covers 93 pairs: 89 graded plus the four then-pending Dec28 games. 228 captures across36LIVE runs were traced to16selected runs. Content/forecast/index/registration checks are distinct from independent timing and original training certification.

The Dec28 supplement uses exact original run **NBA_LIVE_20261228T130346Z_2026-12-28**. Input cutoff **12:59:52 UTC**, recorded start13:03:46, R4 freeze13:03:51/R3 freeze13:03:55, history throughDec27. Two forecastCSV pins **0cd3be2e3f36d222e7e3ff34dc7b42974819b30c1ad0913801586de2f45621f6** and **b71446aed7fbccafbb425a9500746eea6d3e51b73b12c23053f29d8f714a8098**; quoteCSV **2d6b3f8f0e5b69750ce4bf09e559037aabd4d93c0a03d1ee0b66041c7d656278**. Each forecastCSV12marketrows reduces to4unique games; quotes24contracts. Used structural home probability, home margin and total, not tier Model_P or V3 outputs. All four included; no EV/result filter.

[Selection](https://github.com/jbergmann56/sports-betting/blob/50edc0cd155c9a366c04981a1e0453e79688c000/docs/research/nba/manual-20261228/PENDING_DEC28_SELECTION.json) fixed identities/forecastpins before new final queries. This is outcome-blind selection for a retrospective analysis, not an original pregame prospective lock. NBA results tool supplied NOP@TOR95–108, CLE@BOS120–134, GSW@PHX107–110, MIN@DEN113–101. Exactdate/team/uniqueUTCtip matched archived pregame identities. DirectESPN API inaccessible/public pages robot verification; no bypass. Feed did not return original ESPN final bodies or eventIDs. Source class was admitted before metrics at de1aafb015e9745e7f93e8c4e0feac5c34b8a996.

| Retrospective cohort | Metric | R3 | R4 | R3−R4 |
|---|---|---:|---:|---:|
|Dec15–27 N89|Margin MAE|11.36755|11.42438|−0.05683|
|Dec15–27|Brier|0.233087|0.233746|−0.000659|
|Dec15–27|Log loss|0.655734|0.656434|−0.000700|
|Dec15–27|Total MAE|13.45257|13.45257|0|
|Dec15–27|Fixed-bin ECE|10.74pp|8.69pp|+2.05pp|
|Dec28 N4|Margin MAE|6.316422|7.332196|−1.015774|
|Dec28|Brier|0.135244|0.167641|−0.032397|
|Dec28|Log loss|0.441989|0.516976|−0.074987|
|Dec28|Total MAE|16.527105|16.527105|0|
|Dec28|Total RMSE|18.031392|18.031392|0|
|Dec28|Fixed-bin ECE|34.23pp|16.22pp|+18.01pp|

N89 margin day-cluster interval **[−0.535,+0.487]** spanszero. Mean homeprobability R3/R4 **57.20%/56.61%**, observed **48.31%**. N4 mean **68.17%/63.11%**, observed **75%**; onlyone date/week, so no meaningful cluster interval or calibration winner. R3 has better observed losses/margin error in N4, but worse ECE. Do not pool cohorts or call either untouched.

Prior fixed-$100-risk paper-return/tier analyses remain retrospective assumptions about archived prices, not fills or actualcash. No new price/return/ROI/Kelly/cash metrics computed in the N4 supplement or6AMclose; unavailable actualcash metrics stay unavailable. V3 broad-market and original tier outputs remain separate from structural R3/R4.

## Source/data preparation and engineering — distinct from model validation

Actual source preparation verified once: 10,295 base model values;99extension identities (94exact+5Clippersaliases),198scores across24digest-bound archived bodies (22,270,360bytes),zero content differences. Recorded Nov22 clocks precede associated run; HTTPDate/provider quote timing absent in24/24. Dec21 archive pin precedes prospective window, not independent original-Nov22/pre-Dec17 proof. No new timing requirement.

Original training evidence: 8,909 master games (7,588development/1,321reserved),reconstructed7,597forecasts=6,276development+1,321validation. Matchingpopulation/seasoncounts do not prove original executed folds. Two Oct24 frozen references resolve to10,252result-input rows and48marketrows/eightgame rebuilt/research replay, notoriginal execution. Static fit candidates C0.1/alpha100 differ from frozenC10/margin-alpha10/total-alpha1000. Recovery producer writes Original_Fold_ID=NOT_IN_MASTER; unrecovered flags are source literals, not executed global absence findings. Named Gambling NBA Model/NBA Data Clean chats were not accessed; limited searches cannot prove absence.

Engineering delivered synthetic membership/admission/normalization/provider/receipt/registration/history/feature/report-binding/evaluation controls and connected them to actual research-flow interfaces. Mixed-history producer passed34unit+16integration groups plus relevant47changed-flow regressions/byteparity and exact30-module repeat;21fictional history rows/3routes/6reports/1context/5readonlymocks/onefictionalpendingadmission. The bridge passed24synthetic controls, exact31retrieved/29imported sources. Fictional admissions/outcomes count **zero** toward NBAvalidation. Relevant regression repeats count as regressions, not new tests or cohorts.

The four-game saved-source JS reconstruction and metric repeat matched its private normalized selection SHA **335e1bac90865debf3d624cfa22ba65cbb6ad9a6252669408d872d564701c5a8**. After executor recovered, existingPython pure metrics matched **19scalar endpoints and20calibration rows**, maximum absolute difference **8.881784197001252e-16**. [Cross-language evidence](../manual-20261228/PENDING_DEC28_CROSS_LANGUAGE_VALIDATION.json) at dea55a6ecf0a223e6d145150944dda8e7da982bc; [decision reconciliation](../manual-20261228/DECISION_RECONCILIATION_REVIEW.md). These validate implementation onthe same4records, no extra gamecredit. No completed evaluator61/reference11 or65/89cohort rerun to close.

Executor transport interruptions blocked some commands before start; those attempts remain interruptions, never retroactive passes. ConnectedDrive fallback supplied exact pinned forecast/source bytes. Executor later recovered for cross-language validation. GitHub workflow CI is separate from research arithmetic; final-head path guard/contracts are checked after final research write.

## All nine slots and manual separation

| Scheduled Central slot | GitHub / runtime evidence | Status |
|---|---|---|
|Dec28 22:00|CHECKPOINT_2200.md; completed runtime|verified|
|23:00|CHECKPOINT_2300.md; completed runtime|verified|
|Dec29 00:00|CHECKPOINT_0000.md; completed runtime|verified|
|01:00|CHECKPOINT_0100.md; completed runtime|verified|
|02:00|no checkpoint / no record in returned history|**unverified**|
|03:00|CHECKPOINT_0300.md; completed runtime|verified|
|04:00|CHECKPOINT_0400.md; completed runtime|verified|
|05:00|CHECKPOINT_0500.md; completed runtime|verified|
|06:00|CHECKPOINT_0600.md / RESULTS_0600.json; actual runtime started12:01:03UTC|current close saved/verified, runtime delivery not yet completed at inspection|

Detailed runtime IDs/start clocks are in RESULTS_0600.json. Manual discoveries, historical diagnostics, source work and tests retain their separate dated records and count once; no manual work fills2AM. Seven prior completed runtimes plus currentclosing research evidence gives8/9verified checkpoints. No observed failure is invented for2AM; statusisunknown.

## Opening-plan disposition and full tracker

| Plan item | Verified completion | Remaining work / disposition |
|---|---|---|
|N28-01 targeted discovery|bounded source/candidate searches and qualification saved|discovery iteration complete; not proof of global absence|
|N28-02 original execution receipt|release/data references pinned; false provenance candidates distinguished|**open**: original executed training/selection/nested forecasts|
|N28-03 membership contract|28synthetic membership cases and later admission/evaluator controls verified|engineering substep complete; zero real untouched certification|
|N28-04 next chronology gate|historical/source attribution,89+4capture diagnostics, original history routes and full synthetic flow advanced|**partial**: historical timing and actual prospective admissions remain|
|N28-05 whole-night close|fresh6AMsources,9-slot reconciliation and thisclose|complete asreportingcycle;2AMgapretained|

Formal39taskstatuses: **0complete /1inprogress /7partial /31pending**.

| IDs | Status |
|---|---|
|MOD-01|In progress|
|MOD-02–05, MOD-07–08|Partial|
|MOD-06, MOD-09|Pending|
|FEAT-01|Partial|
|FEAT-02–11|Pending|
|EXT-01–10|Pending|
|SIZE-01–09|Pending|

No challenger promotion decision can be completed withNuntouched0. Originalfit/selectionexecution,nestedfoldforecasts,historicalfeature/quoteavailability andactualtargetwindowinputs are exact blockers. Researchdata exists; the missing part is source-linked original execution/availability evidence and untouched certification, not a blanket missing-training-data claim.

## Carry forward and next task

Keep overall goal and existing nightly job active. Next opening **Dec29 22:00Central,night20261229** reads thisclose/currentdecision/livePage andrecords thatnight'splan beforeanalysis. Refreshscoped target-source metadata; ifchanged,authenticateonlycandidate sourceinputs,normalize/bind/private-lock before unique admittedfinals. Ifunchanged,followoneconcreteaccessibleoriginalexecutionreference oranotherindependenteligiblegate. Do not repeat completedsourceinventories/cohorts/suites withoutchangedinputs/failure. ReconcilefourDec28feedgradeswithlaterprimarysource withoutnewgamecredit. Preserveall39tasks/manualnotes andthislastcompletednight summaryonPageacrossmidnight.

## Overnight summary

Most important finding: evidence grew from65to158unique retrospectivecapturegames (**+93=89+4**), while genuine untouched pairs remain **zero**. R3's historicalmarginMAE advantage is−0.249760/−0.152816points byseason;89capturemargin difference−0.05683isinconclusive,andfourgames show−1.015774butN4/one-date cannotestablishsuperiority. Originalexecution/availabilitygatesremainopen. Sourceandengineeringworkmadefutureadmissionreproduciblewithoutchangingfrozenmodels oroperations. **8/9checkpoints verified;2AMunverified**. Carry forwardMOD-01 originalexecution andauthenticatedprospective admissions;no promotion/refit/actualcashclaim.
