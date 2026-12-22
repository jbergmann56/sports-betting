# 01:00 checkpoint — night beginning December 21, 2026

Recorded December22 at01:07 America/Chicago. NightID20261221, PLAN unchanged. Resumed midnight34b03343c8c9210abeea0295e3a1843676253e37; Research path guard and Verify repository contracts both passed at that head. Protocol committed before outcome admission at4937b6ac03f80f305318f3a2a2752475242ff201. Existing draft research PR60, branch research/nba-oos-metadata-20261208.

## Objective and decision criterion

N21-03 hypothesis is that the fixed eleven December14 candidates have unique retained official finals with source receipts sufficient for a later paired retrospective R3/R4 comparison. This iteration verifies coverage only. The baseline is zero December14 final rows and zero December14 ESPN captures in the previously pinned December14 morning database. Require exact date/home/away identity, unique provider event, valid FINAL scores, provider team IDs, original observed timestamp and retained raw response. No aliases admitted and no outcomes used to select games.

## Sources, discovery and fingerprints

The fixed selection remains DEC14_SOURCE_2200.json SHA25670b85f6b0c9e09a14acbd08a956bcd1f65eff03a7b5c11f7b1cf2dced2ad7d95. Identity comes from the original features_r3.csv SHA256c3ea4222a964084c17491b73d53f9fbadd472eac4104103ba4f67204483c3941. Eleven games, all December14, previously established22 model-game pairs,66 structural forecasts and616 features. No new game discoveries and no outcome-driven exclusion.

The prior database SHA25615c4ef5a8140896148eeddf22aa146b50d8799dbe834639fed63e806e2c7568d contained0 applicable finals/captures. Drive search for December14/15 archives located the following day's backup.
- Drive folder db_backup_20261215T130323Z, ID1YsX8lR-UNdsMxMqFUxQ057gEKu0Gpx21.
- BACKUP_MANIFEST.json ID1lpfzDSmVnsR6QEaBcnEPZyTkKnY9T65Z,1147bytes, SHA256ac262127ba420f5b7fbc3aafd9ecb64b20b74d73e62a623e39b62a62e6b8a2bd.
- gambling.sqlite.xz ID1dLBO7tecsyMvcvbOZM8fcxBTW3_z-1aP,39131672bytes, SHA25619cc0553af80526d6eca7c9ab7c660ed9bd03c09c49039481ac06a53d77d677f.
- Decompressed private model database250294272bytes, SHA2560e903234109cf8f44f04fcbdde4b5b7b720ba1483b3c1e18c2a29735e742dc0f.

Compressed and decoded bytes, sizes and hashes matched the original backup manifest's gambling entry. Backup created2026-12-15T13:03:23.784843Z. Its declared backup method is SQLite backup API, integrity_check and xz. This run validated byte hashes and queried read-only; it does not claim a newly executed integrity_check. The separately listed account database was neither downloaded nor opened. Incidental account metadata from the folder/backup manifest was excluded from public artifacts.

Exact SQL access limited to official_game_results and espn_result_captures, sportNBA/date2026-12-14, including named final and receipt fields. Read-only URI plus PRAGMA query_only=ON; snapshot hash verified before and after.

Original ESPN receipt capture2606b067631f75002f6d88e934b192c06621f3000236d55c323a1f474e8ecb1f, collector gambling.results.espn/1, requested2026-12-14.
URL https://site.api.espn.com/apis/site/v2/sports/basketball/nba/scoreboard?dates=20261214
Retained response261318bytes, SHA2565c5ba953bcf67df83c39ccd58d854844c045a874b6b39325a946963b794e65f5, retrieved2026-12-15T13:00:02.989573Z (07:00:02.989573Central). All eleven official rows have that same observed timestamp and exact espn:capture-prefix source link. This is recovery of a retained historical response, not a fresh web request.

## Model identity and chronology

Protected NBA_R3_20261029 and NBA_R4_V27_20261030 forecasts remain original; NBA_V3_FULL_MARKET_20261122 not evaluated. Model source commit32fcbd0a2783e46eb5bcb0baad3761b6e6581e00. History10594 rows2018-10-16–2026-12-13, strictly before forecast date. Teams23–26 current-season prior games. Quote snapshot2026-12-14T13:02:37Z, received13:02:51.162801Z; run start13:02:53.764276Z; R4 frozen13:02:58.077092Z, R3 frozen13:03:02.249628Z. Recorded predictions precede all eleven starts. This run independently matched every raw ESPN start to the fixed candidate start timestamp and Central game date.

R3 recorded SCORED_UNCERTIFIED, wrapper UNVALIDATED_GENERALIZED_WRAPPER. The source run's finish equals start; this remains an authentication limitation. Official final receipt recovery does not repair final-fit/selection or input-availability chronology.

## New quantitative findings

| Coverage gate | Previous available backup | New verified backup |
|---|---|---|
| December14 official final rows |0|11|
| December14 retained ESPN responses |0|1|
| Fixed candidates with exact one-to-one final + raw receipt |0 verified|11/11|
| Unique official event IDs admitted |0|11|
| Missing, ambiguous or nonfinal candidates |unverified|0|
| Receipt reconciliation issues |unverified|0|
| Alias exceptions required |unverified|0|

Each admitted final passed exact names/sides, team IDs, integral nonnegative distinct scores, FINAL/completed status, original observed/source link, raw body hash/length, exact event start and Central date. No candidate or outcome exclusion. No reuse of an official event across candidates.

This closes December14 outcome coverage. It adds eleven eligible joins, zero new accuracy evaluations and zero certifiedOOS games. The next bounded iteration should preregister and execute paired retrospective diagnostics on all11 games, keeping the November17 and December8–13 n28 cohorts separate.

Earlier evidence unchanged: December14 all66 forecast values and616 features reproduced, maximum feature residual0. Across the three separate reconstruction cohorts56 candidates,3136 feature values and336 forecast values reproduced. Outcome-evaluated populations remain17 and28. Earlier November17 R3/R4 marginMAE7.843268/8.328054,RMSE11.076992/10.419073,Brier0.231197/0.214647,logloss0.644948/0.609856. December8–13 n28 marginMAE13.583007/13.631843,RMSE16.898746/16.891659,Brier0.272226/0.272618,logloss0.755830/0.754517. No pooled accuracy claim.

December14 MAE/RMSE/bias/Brier/logloss remain uncomputed in this coverage-only iteration. Calibration estimates, confidence intervals, significance, returns, portfolio/Kelly metrics, prospective validation and actual cashP&L unavailable. Small selected single-date coverage limits future generalization even when all results are present.

## Tests, artifacts and reproduction

Research function scripts/research/nba_dec14_outcome_coverage.py SHA2565aa974eb1cfb394801c753638d7ba0554f490a700facf27c6058af007b1750e3, committed96c8f0c46d87de9322fde3804823e449daf7ccc5. It adapts the previously audited November receipt checks to the fixed December14 source and adds exact candidate-start and unique official-event checks. No original scorer or application code executed.

Aggregate DEC14_OUTCOMES_0100.json SHA2563375c742e2d2b1a41b38cab85f04929b8ab615f710029f41066b60f978a7e7be, committed78be20e39bf1153886c9a2c745b823cf02abbcce. Includes all eleven opaque candidate keys and official event IDs, exact receipt metadata and admission reasons, without raw response/feature/score rows.

Deterministic repeated full audit passed. One positive final-classifier fixture and10 reason-classifier checks passed (missing, ambiguous, nonfinal, tied, negative, NaN, infinite, fractional scores, missing provenance and naive time). Altered receipt hash, wrong response length and two altered source inputs rejected. Private model database hash unchanged.

Reproduce with exact private snapshot and source bytes using validate(database_path, feature_raw, manifest_raw) from scripts.research.nba_dec14_outcome_coverage. Serialize result with sort_keys=True,indent=2,final newline. No CLI, network fetch, database write or account input required. New-head CI and exact public artifact readback are verified after publication separately from these local checks.

## Plan, blockers and next action

N21-01 bounded original-source admission complete; fullOOS pending.
N21-02 December14 forecast/feature reconstruction complete.
N21-03 official-final coverage complete11/11; paired retrospective comparison next. No plan change.
N21-04 named remaining provenance/coverage condition pending.
N21-05 closing reconciliation pending06:00December22. Verified night slots so far22:00,23:00,00:00,01:00; no missing slot identified.

Remaining blockers are original final-fit/selection record tied to coefficients,33remaining Nov6–11 bridge corroborations,historical input-availability/clock authentication and real zero-day/first10 representative coverage. December14 final receipt availability is now resolved. No user input or file-location action needed.

Formal39-task PlanB remains MOD-01 in progress;FEAT-01 partial;EXT-01–10,MOD-02–09,FEAT-02–11,SIZE-01–09 pending. A coverage subgate does not complete a formal modeling task. No promotion/merge/authorization change. FrozenR3/R4/V3,PlanA scoring,roles,tiers,sizing and original observations preserved. Public edits remain docs/research and scripts/research only. Canonical all-run reporting already persists in docs/engineering-policy.md; unrelated requirements unchanged.
