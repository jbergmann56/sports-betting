# December19 night close: manual replay and reconciliation

December20,2026 06:00 Central. Parent c189b271b10d6be3612b0dc6e91d09f14a5d0da1. N19-3i and N19-4 complete. PR26 closed/unmerged historical context; current branch research/ncaafb-plan-b-20261129 remains authority. [Opening plan](NIGHT_20261219.md) was recorded before analysis in commit ec1553c53fff51c39872204395bd75b07e3aabcd, retrieved and SHA-matched at close.

## Closing objective, hypothesis and baseline
Independently replay the81 populated rows in the later manual packet from exact original R13 definitions and stored raw slopes/prices, retaining condition states and missing probabilities. Hypothesis: the supplied inputs reproduce stored arithmetic without establishing their historical feature or quote chronology. Baseline is the saved manual export itself, not an outcomes benchmark or operational recommendation.

## Exact data sources and inclusion
Saved NCAAFB_Betsheet_2026-12-19.json, Library libfile_1fbb15f804488191ba6334ef7f384eb0, SHAeee274f0eb307e9170758996b6e820f5e7e52a3deb1febfb531cd1f305fd4873; companion CSV libfile_90f4a34f5d6c81918ec20c50d522705f SHAe00d8826fafc255244efffe922a3fb1a7d4a206b41882813ecbfb43c14e6d939. These400 rows contain40 matchup labels,35 Listed and5 If played. Displayed start coverageDec19,2026 11:00CT–Jan2,2027 18:30CT. Only81 populated rows enter numerical replay:80 Shadow rows (70 Listed/10 If played) and1 Listed totals row. All319 missing-probability rows remain untouched; no independent provider identity admission is inferred from labels.

Exact archive NCAAFB_R13_MODEL_ONLY_GITHUB_IMPORT.zip SHA01d61849512f9422078c7c451f17718b9da5c34fdf58d428da5479ea097fe247; original class source ncaafb_shadow.py SHA564dcc972cf9ee0f5d1fcc8e004bf0d269cb1e9a7859e19c4df12788598ca0fe; totals definition tools/score_all.py SHAc9ad7ae5dd8c2aec4b9b7b377bfdfc0cf6695e4e6e6273caa8714d2ee9fa4547. Original three frozen dependency hashes are validated by the class initializer. Both local research helper modules match current branch bytes.

Exclude cash/account/wager/sizing/parlay fields, outcomes, live lines, missing probability substitution and any promotion or feature refresh. Originals remain external and immutable.

## Models, cutoff and method
Shadow release NCAAFB-KEYAWARE-COHERENT-SLOPE-MLE-SHADOW-v3-20261119, beta0.3930206998877582,sigma15.803,key3/7 multipliers3.091/2.853. Totals identity EXISTING-OU-RESEARCH-UNCHANGED uses original54/99 empirical scalar after its PFPA Under gate. No model parameters estimated.

Execute only checksum-pinned FrozenShadow class AST and original totals scalar AST, not scorer modules or entry points. Pair each exact manual game label's Away/Home spread, require opposite lines and same raw slope/condition, and reproduce stored win,push and expected quote EV. EV is expected net return per dollar at quoted odds, not actual cash P&L; no user stake is used. Original totals gate requires Under and PFPA−line<=−5; half-point total has zero push probability. No unrecorded loss field is backfilled.

This manual packet explicitly says Manual Bovada,time unverified. Exact feature-cutoff,quote-as-of and score UTC fields remain null in this research result; the selected exports supply no independent receipt. Do not assign the earlier native packet's Dec15 22:18:26 cutoff or Dec19 13:00:14 score time to this manual packet. Library modification times and scheduled starts do not prove observation time.

## Closing numerical result
|Original model|Rows replayed|Win/push maximum error|Expected-EV maximum error|
|---|---:|---:|---:|
|Shadow V3|80|0|0|
|Legacy totals Under|1|0|0|

All243 stored win/push/EV cells reproduce exactly in this environment (acceptance tolerance1e-10).20 Shadow matchup pairs have whole-point lines; original push treatment is retained. Conditional10 Shadow rows remain If played. The totals row retains54/99=0.5454545454545454,PFPA56.496212121212125,total61.5; gate difference−5.0037878788. This is formula reproduction, not a wagering recommendation or new calibration.

Five focused tests pass:81-row replay,expected-EV push/odds arithmetic,invalid or changed vectors,original totals gate/integer separation,and both-file corruption. Full result JSON repeats byte-identically. No full application regression-suite claim.

Reproduce from external scratch with helper probability_replay.py/manual_export_audit.py plus new audit/test on PYTHONPATH:
```sh
python3 -m unittest test_manual_probability_replay -v
python3 manual_probability_replay.py --archive inputs/Sports-Betting/NCAAFB_R13_MODEL_ONLY_GITHUB_IMPORT.zip --folder later/Sports-Betting --output fresh_result.json
```
Output is exclusive-create. [Result](evidence/20261220_manual_close/result.json) contains safe aggregate evidence only.

## Overnight summary — opening plan versus verified work
Most important finding: original arithmetic is reproducible, while source timing remains unqualified. Four prior-game additions explain the feature endpoints; fixed-quote source updates average0.048617pp in away-cover probability but exceed the current slope contribution in3/34 games and reverse its direction relative to the same market anchor in2/34 (Baylor–Missouri,Stanford–Oregon State). This supports source-lineage discipline, not predictive superiority.

|Opening priority|Once-counted verified result|Status|
|---|---|---|
|N19-1 recover originals|Exact819-row Dec15 actual-phase schedule,35 raw responses/receipts recovered|Complete|
|N19-2 feature/source/phase parity|All819 identities retained;58 phase transformations explicit;76 prior-event sources match152 stored score fields;48 Dec15 target features/431 intermediate rows reproduced|Complete|
|N19-3 new archive screening and supported diagnostics|Dec19 native packet390 rows/69 vectors authenticated;34-game fixed-quote source/anchor diagnostics; later manual400-row export screened and81 populated rows reproduced|Complete within this night's scope|
|N19-4 evidence/tests/sync/reconciliation|Opening plan plus eight earlier checkpoint commits retrieved/SHA-matched; current closing tests/results/docs published and read back|Complete after closing readback|

### Quantitative findings, without duplicate sample counting
- Native Dec19 packet:234 unique quotes/39 offered events,69 supported vectors (68 Shadow/1 totals) across34 provider-confirmed listed games.35 confirmed cohort entries include unlisted BYU–Georgia. Recorded quote/receipt/score/start chain passes, but retrospective feature cutoff prevents prospective qualification.
- Dec15/Dec19 feature populations:819/823 schedule rows and431/435 intermediate feature rows. Four added prior games fully explain48 target-feature differences under original code; endpoint errors<5.86e-14.
- Fixed34 source sensitivity: mean absolute away-cover change0.048617pp,maximum0.572845pp. Oregon State–Fresno contributes−0.569582pp to Stanford–Oregon State's−0.572845pp.16 inclusion subsets reuse34 games;544 vectors are dependent counterfactuals, not new evaluation games. Maximum joint-minus-singletons interaction0.001368pp.
- Within-model anchor decomposition: mean absolute current slope contribution0.552956pp versus source change0.048617pp. Source change exceeds current contribution in3games;2 direction reversals. No independent market-performance comparison.
- Manual packet:40 labels (35 Listed/5 If played),81 populated rows (70 Listed Shadow/10 If played Shadow/1 totals),319 missing rows preserved. Exact numeric reproduction completed at close; timing/feature/matchup lineage still open.

These populations overlap and are not additive. Earlier completed61/69 finals,111-game paired regular-season analysis and119-game historical postseason evaluation were not rerun or enlarged. No new outcome-evaluation games,held-out observations,prospective admissions or actual cash evidence this night.

### Verified checkpoint ledger
|Central checkpoint|Items|Recorded focused methods|Verified commit|
|---|---|---:|---|
|22:00|N19-1,N19-2a|5|[9dfc4db](https://github.com/jbergmann56/sports-betting/commit/9dfc4db06146a8d17320f15c37694acaf2fa2062)|
|23:00|N19-2b,N19-3a,N19-3b|12|[807a8d5](https://github.com/jbergmann56/sports-betting/commit/807a8d53909d616bafe8c6050d7d84940eb0cdaf)|
|00:00|N19-3c|6|[429f881](https://github.com/jbergmann56/sports-betting/commit/429f881d056be9a05dadf79a3ea73dbddfdb08e4)|
|01:00|N19-3d|6|[d930273](https://github.com/jbergmann56/sports-betting/commit/d930273b1b9d41e321dccbacf48e70635569263a)|
|02:00|N19-3e|6|[c0269e7](https://github.com/jbergmann56/sports-betting/commit/c0269e7cabe287c904ebc92ee660033691cedc51)|
|03:00|N19-3f|6|[048bdda](https://github.com/jbergmann56/sports-betting/commit/048bdda464474886efd0910f5fcde93ec5b9c812)|
|04:00|N19-3g|6|[dd1c0f7](https://github.com/jbergmann56/sports-betting/commit/dd1c0f7ff855a73dd72cce0c449fa23719f3d4e2)|
|05:00|N19-3h|5|[c189b27](https://github.com/jbergmann56/sports-betting/commit/c189b271b10d6be3612b0dc6e91d09f14a5d0da1)|
|06:00|N19-3i,N19-4|5|This closing publication|

There are9 checkpoint slots and57 recorded focused test methods in distinct research modules, counted once by checkpoint; no full-suite or independent-statistical-test claim. All eight prior commits were fetched and SHA-matched at close. The connector does not expose Git parent lists, so no separate ancestry-API assertion is made. The opening plan commit was also retrieved. No missed,failed or unverified prior checkpoint identified in this evidence. Development errors corrected before final passes remain documented in their checkpoint reports; no unresolved test failure.

GitHub returned no workflow/status checks at the earlier checkpoints, so absence was never labelled a CI pass. Current closing checks/readbacks are inspected after publication and reported to the user.

### Uncertainty, missing evidence and decisions
Historical feature/training possession at cutoff remains unverified. Native source observations follow the declared earlier cutoff; manual observation/score/cutoff receipts and event/quote IDs are absent from selected CSV/JSON exports. Independent postseason calibration/domain validity remains unestablished. Conditional listings are scenarios, not confirmed events. The bounded5AM source screen located noDec20 packet/independent timing receipt within4 daily folders,40 raw files,59 native-capture folders and documented Drive/Library queries; broader Library search hit100-result cap, so universal absence is not claimed. Associated manual XLSX/HTML and original writer receipts remain to inspect.

No Brier/log-loss,calibration slope/intercept,accuracy,ROI or actual cash P&L result was added. Numerical parity,sensitivity and attribution are retrospective/synthetic diagnostics. Existing held-out evidence remains separate. Frozen Champion/Challenger/Shadow,tiers,eligibility,sizing,operational betsheet and modeldata authority are unchanged. No model fitting,promotion,wagers or import receipt claim.

### Full Plan B status and carry-forward
B1 segmentation,B2 spread research,B3 moneylines,B4 totals,B5 statistical validation andB8 probability/eligibility remain Partial. B6 portfolio/sizing andB7 promotion/release remain Pending. N19-1–4 andN19-3a–i are complete within this night's scoped work; broader Plan B is not complete.

Exact next research task: recover the related manual XLSX/HTML and original writer/input receipts; independently map stored manual feature/matchup values to checksum-pinned original inputs and inspect any explicit timing evidence. Preserve35 Listed versus5 If played,319 missing probabilities and unknown observation times; do not infer possession from metadata or copy native clocks. Separately check any newly saved originalDec20 packet at the next checkpoint.

Remaining independent blockers: training/feature chronology,older canonical provider-ID authority,Challenger2 release identity,R47 native-ledger recovery and broader supported common-population validation. No user action/new authority is currently required for the bounded source-recovery task. Promotion/new operational scope would require separate authority.
