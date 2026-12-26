# Midnight checkpoint — night beginning December 21, 2026

Recorded December22 at00:03 America/Chicago for the00:00 slot. NightID20261221 and PLAN.md unchanged. Resumed verified f35e46e02538e742b27bdf17e672bb70306a96db. Both previous-head CI checks passed. N21-02 protocol committed before computation at7026ca6efcf230bd5700cd513ea0eba12a9e233f. DraftPR60, research/nba-oos-metadata-20261208.

## Objective, hypothesis, method and baseline

Determine whether independent prior-history state construction reproduces all28 saved features for each of11 December14 games and two frozen models. The baseline is the original model-specific features_r3.csv and features_r4.csv. Use audited research margin/Elo/fatigue and rolling-total functions, applying the original frozen R3 correction master before reconstruction. R4 uses the original history. Tolerance1e-10 absolute feature units. No fitted change, imputation, outcome selection, original scorer execution or calibration adjustment.

Reconstruction includes prior-season margins, cumulative and EWMA margins, Elo, last5/10 scoring, league total mean, season stage and fatigue/rest inputs. Both independent component functions must agree on their shared season_stage feature and prior-game minimum. Report a separate omission-of-R3-overlay control.

## Sources, coverage and chronology

Fixed cohort from DEC14_SOURCE_2200.json, SHA25670b85f6b0c9e09a14acbd08a956bcd1f65eff03a7b5c11f7b1cf2dced2ad7d95, exact bytes rechecked against GitHub. Original Drive run20261214T130253Z/slates/2026-12-14, folder1E2YcfFVuXstr0TtVoJdiezZRfmxT7T6f.

- History nba_history_through_2026-12-13.csv, Drive1LtbNqPh7nYnl9gWi5rIw0ePnxutyuX9l, SHA256bbb146f2ac857e4772eebfe0bf496f19d873034cbd78ea0a106e204c616b2ed4.
- Saved features_r3.csv, Drive1mT67R-GrPIqc0T44W5nssVG_Y7wQ-Zmk, SHA256c3ea4222a964084c17491b73d53f9fbadd472eac4104103ba4f67204483c3941.
- Saved features_r4.csv, Drive1U6hZuEMmELjBpbgs4XvJb6WXT_gtbi5v, SHA2562ca7d30b014232819aa6c8525f3597360e1b075d52240aa0b31bc711c5667b55.
- Original NBA_V414_CONSOLIDATED_OFFLINE.zip, Librarylibfile_1419ee17373481919b416e7261e861d7 version1, SHA25652ed64a11d1befbe8d85f662bac5581edc2cccde8e02dfa2c6e027fe97f76e65.
- Archive member platform/live_platform/frozen_r3/data/corrected_historical_master.csv, SHA2562b9ce96b7f63140468e2e03acecf58dff8080ce553676e4ba0f4e007858e692a.

History has10594 unique rows spanning2018-10-16 through2026-12-13. All history strictly precedes the December14 forecast date. Eleven unique candidates,22 model-game pairs,28 distinct features each,616 checks. Selected teams have23–26 prior current-season games. The correction master matches8909 history keys and changes82 score rows in memory. This is original frozen behavior, not a new data correction. No game excluded from this fixed eleven-game cohort. Same-day/future rows, duplicate keys, missing or nonfinite features are rejected.

Protected identities NBA_R3_20261029, NBA_R4_V27_20261030 and NBA_V3_FULL_MARKET_20261122. V3 is not evaluated here. Source producing commit32fcbd0a2783e46eb5bcb0baad3761b6e6581e00. Accepted raw capture0002 quote snapshot2026-12-14T13:02:37Z, received13:02:51.162801Z, run start13:02:53.764276Z, R4Frozen13:02:58.077092Z, R3Frozen13:03:02.249628Z, recorded before all eleven starts. Opening gate linked all66 selected quotes. The stale0001 response and six out-of-slate December18 quote rows were excluded at opening. Recorded run finish equals start, so it cannot authenticate completion. R3 recorded SCORED_UNCERTIFIED and wrapper UNVALIDATED_GENERALIZED_WRAPPER.

## New numerical results

| Comparison | R3 passed | R4 passed | Maximum absolute difference R3 / R4 |
|---|---|---|---|
| Original frozen semantics |308/308|308/308|0 / 0|
| Control omitting R3 correction overlay |297/308|308/308|0.0010376623476986424 / 0|

Primary616/616 exact, no feature mismatch. The control fails exactly eleven R3 elo_diff_home values. Applying the original82-row correction overlay resolves them all. The residual is consistent with retained historical Elo influence; it does not justify changing original frozen evidence.

Previous23:00 result remains66/66 structural forecast arithmetic checks with maximum point difference1.7763568394002505e-15 and ML difference1.1102230246251565e-16, zero median imputations. Those checks are carried forward once. This run adds616 feature checks and0 games to performance evaluation.

Across separate validated reconstruction cohorts,17November +28earlierDecember +11December14 identities give56 candidate game identities,3136 distinct feature values and336 structural forecast values reproduced. This is consistency evidence. Outcome-evaluated populations remain17 and28 in separate retrospective cohorts. Certified untouchedOOS remains0.

Earlier performance evidence remains unchanged. November17 R3/R4 marginMAE7.843268/8.328054, RMSE11.076992/10.419073, Brier0.231197/0.214647, logloss0.644948/0.609856. December8–13 n28 marginMAE13.583007/13.631843, RMSE16.898746/16.891659, Brier0.272226/0.272618, logloss0.755830/0.754517. Date sensitivity and small selected populations limit interpretation. No pooling or new comparison is performed.

## Tests and reproduction

Final function-only script scripts/research/nba_dec14_history_features.py SHA256bade423f9ca62b92d314923d7325b758b3af422425aa9a917d32dd011b9c60dd. Aggregate DEC14_HISTORY_0000.json SHA256d88ae3d53340056c1f0c051f16852a5c4f1ac8119205f76cfa7c1d574b1590f6.
Script commit7e57906a97b4b16f206f001e375a1a0cc6a6f54d; aggregate commit9f29fcb3ff84bbfe0fbe354c847e8157ab5ceb4c.

Deterministic repeated full audit passed,12 analytical synthetic feature checks passed,16 negative guards passed. Guards cover altered source/three inputs/archive/correction bytes, missing input whitelist, missing/duplicate feature identities, missing feature field, NaN saved feature, duplicate history keys, same-day/future history, infinite history score and same-day team collision. Exact local dependency contents matched all three GitHub helper files. An initial local copy had an extra trailing newline and correctly failed the dependency hash guard; restored exact pinned bytes before successful computation. Final published script exposes research functions only.

To reproduce from a checkout of this research head, provide the exact private bytes named above and call validate(files, source_raw, archive_raw) from scripts.research.nba_dec14_history_features, where files maps exactly history.csv, features_r3.csv and features_r4.csv to bytes. JSON serialize the return with sort_keys=True, indent=2 and a final newline. No database or account access is required. Tests execute inside validate. Repository CI for this new checkpoint is checked after publication and remains separate from these local test results.

## Decision, remaining evidence and plan

N21-01 bounded source admission complete; full OOS pending.
N21-02 feature and forecast reconstruction complete for all eleven games. No formal PlanB task completed solely by this substep.
N21-03 next priority is locate original retained official-final receipts for December14, verify one-to-one coverage and immutable source hashes, then preregister the outcome comparison before metrics.
N21-04 remains pending. Blockers are original final-fit/selection provenance tied to frozen coefficients,33of47 Nov6–11 bridge corroborations, historical input-availability/clock authentication and representative real zero-day/first10 coverage.
N21-05 final-night reconciliation remains due06:00 December22. Opening,23:00 and00:00 now have verified artifacts. No missing night slot identified as of this checkpoint.

December14 MAE, RMSE, bias, Brier, logloss and calibration diagnostics unavailable until result coverage is verified. Returns, Kelly/portfolio metrics, prospective validation and actual cash P&L unavailable in this iteration. Successful reconstruction does not establish input authenticity or final-fit chronology. No user file-location action required at this checkpoint.

Full formal PlanB remains MOD-01 in progress; FEAT-01 partial; EXT-01–10, MOD-02–09, FEAT-02–11 and SIZE-01–09 pending. Research-only decision, no promotion or merge. PlanA scoring, R3/R4/V3, roles, tiers, sizing and original evidence unchanged. Raw/private/account data remain outside public Git. Canonical all-run reporting is already preserved in docs/engineering-policy.md, unchanged blob730b27d89aff1a7b4d5c8f6143f56fd3c1e13f40. Research branch restrictions take precedence over routine ROADMAP edits.
