# Tonight’s analysis plan — 5 AM continuation, night20261230

Scheduled December 31, 2026, 05:00 America/Chicago, identified by December 30's 10 PM start. Same N30-01–05 opening plan across midnight; no amendment. [Plan recorded before analysis](https://github.com/jbergmann56/sports-betting/blob/99fd02ad5f6d7e1faac78edafd3735e15f51b04d/docs/research/nba/night-20261230/PLAN_0500.md); opening plan b6e2f04bbfe30fcada7610a33282df6023fd46e1. Resume [verified 4AM checkpoint](https://github.com/jbergmann56/sports-betting/blob/ac9e919d73a28545de474052f1599f5ab81f183c/docs/research/nba/night-20261230/CHECKPOINT_0400.md).

1. N30-01: scoped source metadata refresh.
2. N30-02 / MOD-01–09: original fit/selection/nested and historical timing authentication remain open.
3. N30-03: first-run registration/origin tracing is this run's highest eligible unfinished substep.
4. N30-04: one bounded, reproducible check plus targeted controls; completed older work is not replayed.
5. N30-05: safe checkpoint/PR/Page synchronization; 6AM reconciliation remains pending.

**Objective and hypothesis:** establish whether the first Dec29 run's recorded registrations trace to the source origins and obey recorded chronology. The scientific hypothesis remains lower chronological OOS paired margin loss and acceptable calibration/stability for frozen R3 versus R4. This iteration tests provenance, with no new performance evaluation. Baseline: 4AM had completed one receipt's10/10field equality, but this isolated source-origin/chronology check was unfinished. R4 NBA_PREVIOUS_PRODUCTION_R4_20261030 remains baseline; R3 NBA_AUTHORITATIVE_R3_20261029 challenger; separate V3 NBA_V3_FULL_MARKET_20261122/Plan A unchanged.

## Exact sources, population, cutoffs and exclusions

Three complete approved direct-root listings, no cursors, completed by05:01:45Central: Gambling/db_backups15folders/latest db_backup_20261230T215327Z; Gambling/run_archive/daily/NBA/runs25datefolders/latest2026-12-30; Gambling/run_archive/captures129folders/126dated/latest20261230T215202Z_583790. Unchanged from4AM. Two nonmodel backup files and three nondate capture folders excluded/unopened; no global absence or capture-failure inference.

Cache existence checked FIRST: absent. Reacquired only authorized model backup,72,986,524bytes/compressedSHA b0dbd76669101a22706f3a4139b0bf006ace9691675789009de43b9c1f37b810. Restored541,032,448bytes/SHA ea07be6a7256e109842d756dfa8c3d560c5edae1f238de93bf788d0fc46ab36c. Fresh hashes matched; restoration is recovery, not new scientific credit. Private cache outside Git; survival is not assumed.

Only selected run **NBA_LIVE_20261229T130617Z_2026-12-29**, eight required source records: features_r3.csv/features_r4.csv, forecasts_r3.csv/forecasts.csv, inputs/capture_quotes.csv, inputs/nba_history_through_2026-12-28.csv, manifest.json,run_archive.json. Pin baseline is [midnight RESULT_0000](https://github.com/jbergmann56/sports-betting/blob/8fbb724437ab1536c38b42d211d3b72c4c24c6b3/docs/research/nba/night-20261230/RESULT_0000.json); original source/index copy and content results remain carried, not rerun.

Query scope: md_model_runs,md_run_inputs,md_source_files, and NBA LIVE origin joins for these source hashes; extractor filters origin insertions to no later than selected-run insertion. No chunk/body/result/score/final/account/context reads. Population is **eight source registrations, eight origin rows, one model run**, not eight new games. Carried model population8paired identities/24forecast rows per model; capture9physical events/54contracts is separate. Manifest-blocked Clippers@Pacers remains unresolved. No new admission or candidate selection.

Recorded UTC chronology, Dec29: quote snapshot/input cutoff13:05:23; request13:06:15.630986; receipt13:06:15.856084; modelstart13:06:17.043796; R4freeze13:06:24.088633; R3freeze13:06:30.339230. Source registration/index/insertion below are newly checked with direct projection; provider/content/receipt clocks are carried from prior steps. Historical input coverage10706rows2018-10-16–Dec28 carried, feature truth/availability not authenticated.

## Method, new findings and controls

[Exact research checker](https://github.com/jbergmann56/sports-betting/blob/ab06ffcf5f04a5e35eb6d10e7a8871d1a5362185/scripts/research/nba_first_registration_origins.py) executes existing nba_recorded_registration_report.extract from seven exact current GitHub module byte strings, immutable mode=ro&immutable=1/query_only with before/after snapshot SHA. Current module SHA256 identities and checker SHA f154ae9ef74bf244f8e8a2b7cea8881704b90f1352636ceff10bda82cfd9818f are in [safe result](https://github.com/jbergmann56/sports-betting/blob/91b48055d9553c17a3ede36e918097b267552e84/docs/research/nba/night-20261230/RESULT_0500.json).

Direct private projection SHA256 **81c04de194d4cb84ff49d023814384ef187732c57191de27f114601eb7a22cd5**. It traces each source's exact provenance string to an origin run/path/insertion, checks source pins/path against midnight baseline, unique origins, core registration by index and cutoff<=freeze<=forecast registration<=index<=run insertion. The private projection remains outside Git.

| Source | Registered UTC Dec29 | Traced selected first origin | Registered by index |
|---|---|---:|---:|
|features R3|13:06:41.038332|1|Yes|
|features R4|13:06:41.039451|1|Yes|
|forecasts R3|13:06:41.039451|1|Yes|
|forecasts R4|13:06:41.039451|1|Yes|
|capture quotes|13:06:41.041448|1|Yes|
|history|13:06:41.065241|1|Yes|
|manifest|13:06:41.073046|1|Yes|
|archive index|13:06:41.076169|1|Yes|

**8/8 traced selected first sources,8origin rows,8/8registered by index,2/2recorded forecast chains consistent**. Run insertion13:06:41.077172UTC; index-to-insertion0.001003seconds. Freeze-to-registration R3 **10.700221seconds**, R4 **16.950818seconds**. These are recorded ingestion intervals, not latency benchmarks or independent archival proof.

One positive check and **nine negative controls** passed: foreign provenance, late core registration, missing origin, duplicate origin, changed source pin, cutoff after insertion, later origin, freeze after registration, wrong snapshot pin all rejected. Mutations are in memory, not DB/model writes. An initial local staging helper added terminal newlines; exact GitHub bytes were restored and verified before definitive execution. Exploratory extraction/staging is not separate result/test credit. No completed10receipt-field/54contract/3copy/27source-blob/sentinel/cohort suite replay.

This verifies only the recorded registration/origin substep. **Full nba_recorded_registration_report.produce/source/provider producers were not invoked; no full PASS report/binding/admission/untouched certification.** The isolated extractor/checker identities are pinned to current code. Full-flow version identities, including the changed11PMnormalizer, still must be derived before any actual checked flow; no stale cached PASS is reused.

## Earlier model evidence — carried, unchanged and unpooled

| Separate prior population | N | R3 margin MAE | R4 margin MAE | R3−R4 |
|---|---:|---:|---:|---:|
|2024/25 historical reconstruction|1319|11.066108|11.315867|−0.249760|
|2025/26 historical reconstruction|1313|11.409894|11.562710|−0.152816|
|Dec15–27 retrospective snapshot|89|11.36755|11.42438|−0.05683|
|Dec28 feed supplement|4|6.316422|7.332196|−1.015774|

These numbers are carried from the verified4AMreport, not recomputed. Historical original execution/timing limits remain; none certified untouched. N89recorded week interval[−0.535,+0.487]includes zero. N4one date/week has no reliable clustered interval/winner. N89R3/R4 Brier0.233087/0.233746; logloss0.655734/0.656434; ECE10.74/8.69percentage points; totalMAE13.45257both. N4Brier0.135244/0.167641; logloss0.441989/0.516976; ECE34.23/16.22pp; totalMAE16.527105/RMSE18.031392both. Lower R3margin errors do not establish superior calibration, profitability or promotion.

**2,632historical pairs remain separate;158retrospective unique captures=65+89+4 in three UNPOOLED cohorts;0certified untouched. Change this run:0new admissions,0grades,0final queries,0new model metrics/formal completions.** Original Dec28snapshot still89grades/fourfinals absent; supplement four already counted once; originalESPNfinalbodies/eventIDs unavailable. New MAE/calibration/error intervals/ROI/Kelly/actual cash P&L unavailable. Prior paper three portfolio views are one shared contract/one game, hypothetical100risk/95.24return each, not cash and never summed.

## Limitations, decision, complete status and next task

Recorded source origins and clocks are consistent; independent archival time, source historical availability/truth and original training exclusion remain external/open. These ingestion timestamps do not establish a pre-outcome admission lock. No backdating/new trusted-time rule. Original fit/selection/nested execution and historical feature/quote availability remain unverified. LastG15signedout is carried; no fresh browser/auth probe; unread conversations are not absence evidence.

Four-run earliest membership previously14distinct identities is scoped only to four registered runs, not fullcaptureuniverse. Preserve Clippers@Pacers blocked model identity. EarlyDec30required capture quote registration AND index path missing; history filename throughDec29 actually endsDec28. Later snapshot's9additional Dec29date rows are not9grades and cannot replace earliest-source failures. Missing technical inputs block without permanent lock.

| Plan item | Current status | Exact remaining work |
|---|---|---|
|N30-01|Scoped refresh complete|Advance genuinely new eligible metadata only|
|N30-02 / MOD-01–09|Blocked/open|Original executed fit/selection/nested and historical timing evidence|
|N30-03|Partial; new registration/origin substep verified|Historical feature/history truth/availability; complete earliest-capture ordering; actual source/provider authentication and report binding/private admission|
|N30-04|This bounded iteration complete|No replay without changed inputs/code/new failure|
|N30-05|5AMreport/PR/Page upkeep complete;6AMclose pending|Reconcile entire night at close|

All39formal statuses unchanged: **0complete/1inprogress/7partial/31pending**. MOD-01inprogress;MOD-02–05/MOD-07–08/FEAT-01partial;MOD-06/MOD-09/FEAT-02–11/EXT-01–10/SIZE-01–09pending. REC-01technicalrecovery is not MOD-06completion.

**Next bounded priority:** first-run historical feature/history availability and frozen release/fixed stage-fatigue metadata, outcome-blind, using pinned sources; complete capture-universe earliest ordering. Preserve earliest failures without later fallback. Then derive current full-flow verifier identities, source/provider/registration reports, normalized fixed metadata and binding, PRIVATE fullyeligible pre-outcome lock BEFORE unique admitted finals. Do not reconstruct missing technical evidence or backdate admission.

Night20261230verified checkpoints22/23/00/01/02/03/04/05count once each;6AMpending. Lastcompletednight20261229remains9/9; oldernight20261228's2AMgap persists. Manual notes remain separate. Same [Page](https://chatgpt.com/space/page_ce91f1a00c408191a83dc87ab29c9f25) updated and read back: both top headings, latest5AMslot/nightdate,39formalrows,157protectedoriginalblocks,useredits/manualnotes and lastcompletednight20261229 preserved. No manual changes since the initial live read; one5AMentry only. Draft [PR60](https://github.com/jbergmann56/sports-betting/pull/60) unmerged/researchpaths only. FrozenR3/R4/V3/PlanA/no-refit/no-promotion/registry/runtime/capture/tier/sizing/threshold restrictions and standing substantive reporting preserved. No user input required for the next eligible source check.


Repository verification at 4390d589d69de6c9562928813243160ecc4fbac4: [Research path guard](https://github.com/jbergmann56/sports-betting/actions/runs/52953273716) and [Verify repository contracts](https://github.com/jbergmann56/sports-betting/actions/runs/52953273518) both passed. Five changed paths are within docs/research/ and scripts/research/. These repository checks do not certify model evidence. Final delivery checks are reported in chat.
