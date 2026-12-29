# December 28 four-game retrospective supplement

**Manual continuation completed December29 at approximately05:47Central, night20261228**, after the scheduled5AMcheckpoint. Same nightly plan;not6AM. MOD-01/MOD-07. This resolves a bounded independent research task while prospective inputs and original execution provenance remain blocked.

## Objective, pre-outcome plan and baseline

Do the four already-selected pending December28capture games now have unique final evidence that permits a separate frozen R3/R4 retrospective comparison? Frozen **NBA_PREVIOUS_PRODUCTION_R4_20261030** remains baseline; **NBA_AUTHORITATIVE_R3_20261029** challenger; **NBA_V3_FULL_MARKET_20261122** remains separate.

[Protocol](PENDING_DEC28_PROTOCOL.md), commit **f41493788c0a237ddabe0625a6a508b14ea0bccf**, preceded new final queries. [Outcome-blind selection](PENDING_DEC28_SELECTION.json), commit **50edc0cd155c9a366c04981a1e0453e79688c000**, fixed all four exact date/team identities, archived ESPN IDs, scheduled tips and original forecast pins at **11:38:06UTC**, before new final retrieval. This is selection before this analysis's outcome access,not a claim of a new pregame/prospective admission lock.

The original Dec28snapshot's89graded games/fourmissingfinals remain facts about that extract. This supplement uses a new final-source class and doesnotrewrite the original89grades. The earlier65captures and2,632historical pairs are not recomputed or pooled.

## Exact sources, sample and chronology

Restored only the known private model backup:
- gambling.sqlite.xz:70,823,064bytes;SHA-256 e116ca07db0cf654c9f01aae53395a608403fdf9d76e374d831eca061badc66f.
- Decompressed snapshot:505,602,048bytes;SHA-256 cc5c0384e97f20b293f0605986ec1574f509c1830a4845d107215337165a2056.
- Both hashes matched before model-only reads. No account tables or source-context account bodies were queried.

The [previous selected-source review](ALL_CAPTURE_REVIEW.md) already identifies December28run20261228T130346Z as the source of these four selected games. Its93-pair audit was not rerun. Only this run's two archived structural forecast CSVs, manifest,captured identity rows and December28pregame scoreboard were restored/read. No December29scoreboard body or actual target-window finals were queried.

| Original source artifact | SHA-256 |
|---|---|
| forecasts_r3.csv,12rows |0cd3be2e3f36d222e7e3ff34dc7b42974819b30c1ad0913801586de2f45621f6|
| forecasts.csv,12rows |b71446aed7fbccafbb425a9500746eea6d3e51b73b12c23053f29d8f714a8098|
| inputs/capture_quotes.csv,24rows |2d6b3f8f0e5b69750ce4bf09e559037aabd4d93c0a03d1ee0b66041c7d656278|
| slate manifest |9aeebb27d6b25642767415e54eb9cd0c0f92ed163a7f5a5dbe11592eb5160a03|
| pregame scoreboard_20261228.json |ed6f83dd1d0bd9fcb5378b4d4298637f51a4609925ba152e7eac7bba54460426|

Input cutoff was **December28 12:59:52UTC**;recorded start13:03:46UTC,R4freeze13:03:51UTC,R3freeze13:03:55UTC andmodel-run insertion13:04:02UTC. History throughDecember27 is prior verified evidence,not rescanned. Recorded finish/seal reuse of start remains a known limitation;no timing rule was changed.

Inclusion is all four previously selected pending games,with three consistent structural forecast rows per release per game. Predictions use Structural_Home_Win_P,Model_Home_Margin andPredicted_Total,not tier-adjusted orV3broad probabilities. No EV,tier,price orfavorable-result filter. Six captured physical/nonlive contract rows per game establish one original identity/tip;no quote-return analysis.

New NBA results-tool feed was queried only for **December28,2026**. It returned these unique finals with times matching the pinned pregame schedule:

| Away at home | Scheduled tip,Central Dec28 | Final away–home |
|---|---|---:|
| New Orleans at Toronto |18:30|95–108|
| Cleveland at Boston |19:00|120–134|
| Golden State at Phoenix |20:00|107–110|
| Minnesota at Denver |21:30|113–101|

[New final evidence](PENDING_DEC28_FINAL_EVIDENCE.json), commit **01631c76f15a0ca579fc1e3e838484a85aa6e65b**, records the exact sports-tool query and retrieval bounds. [Source decision](PENDING_DEC28_SOURCE_DECISION.md), commit **de1aafb015e9745e7f93e8c4e0feac5c34b8a996**, was saved before calculating metrics. Final joins use exact date,away/home andunique scheduled tip. Archived ESPN IDs were not returned by the new feed and are not falsely presented as independently reconfirmed final IDs.

**Source change/limitation:** this is NBA_RESULTS_TOOL_FEED_SUPPLEMENT, separate from pinned-snapshot official_game_results. Direct ESPN API retrieval was inaccessible and public game pages returned JavaScript/robot-verification screens. No bypass occurred. Original ESPN final response bytes are unavailable. Feed final status/scores/teams/times are the evidence used;this provenance must remain visible. Precise fetch-clock was not captured;retrieval is bounded after selection commit andbefore the observation receipt. No invented exact retrieval time.

## Methods and numerical results

Primary diagnostic:mean paired R3 minusR4 absolute home-margin error. Secondary:home-win Brier,natural-log loss,total MAE/RMSE,mean predicted/observed home wins andfixed ten-point calibration bands. Allfourgames enter every endpoint;no fitting,newscoring,threshold selection ornew calibration.

**New actual retrospective supplement, N=4,one slate date:**

| Metric | R3 | R4 | R3 minusR4 |
|---|---:|---:|---:|
| Margin MAE,points |6.316422|7.332196|−1.015774|
| Total MAE,points |16.527105|16.527105|0|
| Total RMSE,points |18.031392|18.031392|0|
| Home-win Brier |0.135244|0.167641|−0.032397|
| Natural-log loss |0.441989|0.516976|−0.074987|
| Mean home-win probability |68.17%|63.11%|+5.06pp|
| Observed home-win rate |75.00%|75.00%|0|
| Fixed-band ECE |34.23pp|16.22pp|+18.01pp|

R3 has lower observed margin/probability losses on these four games;R4 has lower fixed-band ECE. Four games cannot support a calibration winner or a general superiority conclusion. There is one calendar date/one week,so cluster uncertainty intervals are unavailable. No prospective fixed-window conclusion,promotion,ROI,paper return,Kelly oractual cashP&L.

The older89-game margin difference−0.05683 remains prior evidence only;not recomputed or pooled with this four-game−1.015774.

## Verification, reproducibility and interruption

The executor disconnected after successful snapshot restoration and forecast-file extraction,before an attempted private identity-manifest process could start. That command supplied no result. A subsequent connection probe remained unresolved and was stopped;no pass oranalysis result was claimed. Connected archive tools then supplied the exact same CSV bytes;their hashes matched both provider metadata and the verified snapshot pins.

A JavaScript research helper provides portable source reconstruction andanalysis while execution is unavailable. Its standard checksum known-answer cases(empty andabc) passed;all actual source checksums also matched independent Drive metadata andoriginalsnapshot pins. These are functional checksum checks,not model tests.

[Analysis and input builder](../../../../scripts/research/nba_dec28_supplement.js), commit **eec384f4460089c4f62c994a5d1fd30defa4ee51**, reconstructs the private normalized selection exactly from the public immutable selection andoriginal private CSVs. Reconstructed private SHA-256 remains **335e1bac90865debf3d624cfa22ba65cbb6ad9a6252669408d872d564701c5a8**. No private model rows oraccount data need to be committed.

Run buildSelection(publicSelectionText,r3Csv,r4Csv,captureCsv),then analyze(privateSelectionText,finalEvidenceText). The saved code was retrieved fromGitHub and repeated;the private normalized serialization andcomplete results matched exactly. Mean paired margin-loss difference independently matched the difference of release means within1e-12. No65/89-game cohort,evaluator suite,93-pair source audit,paper grading orhistorical attribution was rerun. [Safe results](PENDING_DEC28_RESULTS.json), commit **f1312107ea7b3f1a4b425acf4f6808de84641b83**, include allfixed-band bins andexplicit no-promotion/zero-prospective counts.

## Decision, population reconciliation and full status

Close this four-game **feed-sourced retrospective supplement**. Preserve the older snapshot as89graded/fourfinals absent in that image. These four are now evaluated separately;future primary-source confirmation reconciles them andmust not count them asfournewgames again.

| Evidence population | Prior | New | Current interpretation |
|---|---:|---:|---|
| Historical replay pairs |2,632|0|2,632,separate|
| Earlier capture cohort |65|0|65|
| Dec15–27 snapshot-graded cohort |89|0|89|
| Dec28 feed supplement |0|4|4,separate new source class|
| Unique retrospectively evaluated capture games |154|4|158,three unpooled cohorts|
| Certified untouched pairs |0|0|0|

Original fit/selection execution,nested forecasts,historical feature/quote availability andactual Dec29–Jan25prospective inputs/admissions remain open. This source supplement establishes neither original training membership norindependent prospective validation. V3/market profitability andactual cash evidence didnotadvance.

Formal39tasks remain **0complete /1inprogress /7partial /31pending**:MOD-01inprogress;MOD-02–05,MOD-07–08,FEAT-01partial;MOD-06,MOD-09,FEAT-02–11,EXT-01–10,SIZE-01–09pending. N28-01/N28-03complete;N28-02originalexecutionopen;N28-04nowadds thisfour-game descriptive supplement butprospectivegateopen;N28-05due6AM. Latestscheduled5AM,2AMunverified.

At6AM refresh scoped sources and reconcile allscheduled/manualwork once. Retain original154-plus-four-source distinction andnew158unique count;do not regrade these four asnew. Authenticate/normalize/bind/private-lock genuine target-window candidates before theirunique finals. Update/read back samePage,bothheadings,lastcompletednight,manualnotes andall39tasks. PR60draft/unmerged. No frozenR3/R4/V3,PlanA,refit,promotion,registry/runtime/capture/tier/sizingchange.
